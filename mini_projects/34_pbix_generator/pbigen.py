"""pbigen: turn a CSV or Excel file into a ready-made Power BI project (PBIP) with a data model, DAX measures and report pages.

usage:  python pbigen.py data.csv [--name Sales] [--out ./out] [--title "Sales dashboard"] [--sheet Sheet1]
                                  [--date COLUMN] [--metrics a,b,c] [--dims x,y,z] [--culture en-US]

What it does
  1. profiles the file with pandas (types, distinct values, missing values, which columns are IDs, dates, categories, measures);
  2. writes the semantic model as TMDL (one table loaded with Power Query from the file, typed columns, DAX measures);
  3. writes the report as PBIR (a title, slicers, KPI cards, a line chart over time, bar charts, a donut and a details page);
  4. you open `<name>.pbip` in Power BI Desktop, click Refresh once, and use File > Save as to get the .pbix.

Power BI has no supported way to write a .pbix directly (the data model inside is a compressed binary), so the project format is the
route Microsoft documents for generating reports from code. The file formats follow the public schemas in
https://github.com/microsoft/json-schemas (the same versions that the installed Power BI Desktop writes).
"""
import argparse
import base64
import csv
import gzip
import importlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pandas as pd

NS = uuid.UUID("6f0c3a52-0c1e-4c0b-9a55-7d1a2b3c4d5e")
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
V_REPORT, V_PAGE, V_PAGES, V_VISUAL, V_VERSION = "3.3.0", "2.1.0", "1.1.0", "2.13.0", "1.0.0"
IMPORT_VERSIONS = {"visual": "2.13.0", "report": "3.4.0", "page": "2.3.1"}
FALLBACK_THEME = "Fluent2-CY26SU09"
PAGE_W, PAGE_H = 1920, 1080          # the layout below is designed on a 1280 x 720 grid and scaled up to this page size
K = PAGE_W / 1280

DATE_FORMATS = [  # (python strptime, .NET format for Power Query)
    ("%Y-%m-%d", "yyyy-MM-dd"), ("%Y-%m-%d %H:%M:%S", "yyyy-MM-dd HH:mm:ss"), ("%Y-%m-%dT%H:%M:%S", "yyyy-MM-ddTHH:mm:ss"),
    ("%d.%m.%Y", "dd.MM.yyyy"), ("%d.%m.%Y %H:%M", "dd.MM.yyyy HH:mm"), ("%d/%m/%Y", "dd/MM/yyyy"), ("%m/%d/%Y", "MM/dd/yyyy"),
    ("%Y/%m/%d", "yyyy/MM/dd"), ("%d-%m-%Y", "dd-MM-yyyy"), ("%Y-%m", "yyyy-MM"),
]
AVERAGE_HINT = re.compile(r"(rate|ratio|pct|percent|share|avg|average|mean|price|score|rating|age|temp|density|per_|_per|index|margin)", re.I)
ID_HINT = re.compile(r"(^id$|_id$|^id_|uuid|guid|\bkey\b|_key$|^index$|^nr$|number$|code$)", re.I)
METRIC_HINT = re.compile(r"(amount|sales|revenue|total|value|cost|profit|price|quantity|qty|count|units|spend|income|salary|score|population|gdp)", re.I)


# ------------------------------------------------------------------ profiling
def read_table(path, sheet=None):
    path = Path(path)
    if path.suffix.lower() in (".xlsx", ".xlsm", ".xls"):
        return pd.read_excel(path, sheet_name=sheet or 0, dtype=object), {"kind": "excel", "sheet": sheet}
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp1250", "latin-1"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    try:
        delim = csv.Sniffer().sniff(text[:20000], delimiters=",;\t|").delimiter
    except csv.Error:
        delim = ","
    df = pd.read_csv(path, sep=delim, encoding=enc, dtype=object, keep_default_na=True, na_values=["", "NA", "N/A", "null", "NULL"])
    return df, {"kind": "csv", "delimiter": delim, "encoding": 65001 if enc.startswith("utf") else 1250 if enc == "cp1250" else 28591}


def classify(df, culture):
    """Return a list of column profiles with a kind: int, float, date, datetime, bool, text."""
    cols = []
    for name in df.columns:
        s = df[name].dropna()
        n, nuniq = len(s), s.nunique()
        info = {"name": str(name).strip(), "orig": name, "non_null": n, "distinct": int(nuniq), "missing_pct": 100 * (1 - n / max(len(df), 1)),
                "kind": "text", "decimal_comma": False, "date_format": None,
                "avg_len": float(s.astype(str).str.len().mean()) if n else 0.0}
        if n == 0:
            info["kind"] = "empty"
        elif s.map(lambda v: isinstance(v, (datetime, pd.Timestamp))).all():
            info["kind"] = "datetime" if (pd.to_datetime(s).dt.normalize() != pd.to_datetime(s)).any() else "date"
            info["date_format"] = None
        elif s.astype(str).str.lower().isin(["true", "false"]).all():
            info["kind"] = "bool"
        else:
            txt = s.astype(str).str.strip()
            if txt.str.fullmatch(r"-?\d+").all() and not txt.str.fullmatch(r"-?0\d+").any():
                info["kind"] = "int"
            elif txt.str.fullmatch(r"-?\d+([.]\d+)?([eE][-+]?\d+)?").all():
                info["kind"] = "float"
            elif txt.str.fullmatch(r"-?\d+,\d+").all():
                info["kind"], info["decimal_comma"] = "float", True
            else:
                for py, net in DATE_FORMATS:
                    try:
                        parsed = pd.to_datetime(txt.head(2000), format=py, errors="coerce")
                    except (ValueError, TypeError):
                        continue
                    if parsed.notna().all():
                        has_time = "%H" in py
                        info["kind"], info["date_format"] = ("datetime" if has_time else "date"), net
                        break
        cols.append(info)
    return cols


def pick_roles(cols, n_rows, args):
    """Decide which columns are the date, the dimensions and the metrics."""
    by_name = {c["name"]: c for c in cols}
    usable = [c for c in cols if c["kind"] != "empty"]

    def is_id(c):
        if c["kind"] in ("int", "text") and c["non_null"] and c["distinct"] / c["non_null"] > 0.9 and c["distinct"] > 30:
            return True
        return bool(ID_HINT.search(c["name"])) and c["kind"] in ("int", "text") and c["distinct"] > 0.5 * c["non_null"]

    dates = [c for c in usable if c["kind"] in ("date", "datetime")]
    date = by_name.get(args.date) if args.date else (sorted(dates, key=lambda c: (not re.search(r"date|time|day|month|data", c["name"], re.I), c["missing_pct"]))[0] if dates else None)

    dims_pool = [c for c in usable if c["kind"] in ("text", "bool") and 2 <= c["distinct"] <= 40 and not is_id(c)]
    dims_pool += [c for c in usable if c["kind"] == "int" and 2 <= c["distinct"] <= 12 and not is_id(c) and not METRIC_HINT.search(c["name"])]
    dims_pool.sort(key=lambda c: (c["missing_pct"] > 30, abs(c["distinct"] - 8), c["name"]))
    if args.dims:
        dims = [by_name[x] for x in args.dims.split(",") if x in by_name]
    else:
        dims = dims_pool

    metric_pool = [c for c in usable if c["kind"] in ("int", "float") and not is_id(c) and c not in dims_pool[:0]
                   and not (c["kind"] == "int" and c["distinct"] <= 12 and not METRIC_HINT.search(c["name"]))
                   and not (re.fullmatch(r"(year|rok|yr)", c["name"], re.I))]
    metric_pool.sort(key=lambda c: (not METRIC_HINT.search(c["name"]), c["missing_pct"] > 30, cols.index(c)))
    metrics = [by_name[x] for x in args.metrics.split(",") if x in by_name] if args.metrics else metric_pool
    if args.only_custom:
        metrics = []
    dims = [d for d in dims if d not in metrics]
    return date, dims, metrics[:4]


# ------------------------------------------------------------------ names and small helpers
def gid(*parts):
    return str(uuid.uuid5(NS, "|".join(parts)))


def oid(*parts):
    return uuid.uuid5(NS, "|".join(parts)).hex[:20]


def tq(name):
    """TMDL object name: single quotes when it has anything but letters, digits and underscores."""
    return name if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) else "'" + name.replace("'", "''") + "'"


def tv(value):
    """TMDL text property value."""
    return '"' + value.replace('"', '""') + '"'


def dax_col(table, col):
    return f"{table}[{col.replace(']', ']]')}]"


def m_str(value):
    return '"' + value.replace('"', '""') + '"'


def literal(text):
    return {"expr": {"Literal": {"Value": "'" + text.replace("'", "''") + "'"}}}


def table_name(path, given):
    base = given or Path(path).stem
    base = re.sub(r"[^A-Za-z0-9_]+", "_", base).strip("_") or "Data"
    return base if not base[0].isdigit() else "T_" + base


# ------------------------------------------------------------------ semantic model
def parse_custom_measures(items, table):
    """--measure "Name=DAX|format": {T} in the DAX stands for the table name."""
    out = []
    for item in items or []:
        name, _, rest = item.partition("=")
        dax, _, fmt = rest.rpartition("|") if "|" in rest else (rest, "", "#,0")
        out.append((name.strip(), dax.strip().replace("{T}", table), fmt.strip() or "#,0", "custom"))
    return out


def build_measures(table, rows_name, metrics, custom=()):
    """(name, dax, formatString, kind) for each measure; the first one for each metric is the headline."""
    measures = [(rows_name, f"COUNTROWS({table})", "#,0", "rows")] + list(custom)
    taken = {m[0] for m in measures}
    for c in metrics:
        col = dax_col(table, c["name"])
        fmt = "#,0" if c["kind"] == "int" else "#,0.00"
        total, avg = (f"Total {c['name']}", f"Average {c['name']}")
        if total not in taken:
            measures.append((total, f"SUM({col})", fmt, "total"))
        if avg not in taken:
            measures.append((avg, f"AVERAGE({col})", "#,0.00", "average"))
    return measures


def headline(metric, measures):
    """The measure that best summarises a metric: an average for rates and prices, a total otherwise."""
    wanted = f"Average {metric['name']}" if AVERAGE_HINT.search(metric["name"]) else f"Total {metric['name']}"
    return wanted


def m_query(src, table, cols, date_col, path):
    steps, last = [], "Source"
    if src.get("embedded"):
        chunks = [src["embedded"][i:i + 3000] for i in range(0, len(src["embedded"]), 3000)]
        # a flat list, not a chain of "&": a long chain nests one level per piece and the M engine stops with "Depth limit exceeded" on large tables
        literal_text = 'Text.Combine({\n\t\t\t\t\t' + ',\n\t\t\t\t\t'.join(m_str(c) for c in chunks) + '})' if len(chunks) > 1 else m_str(chunks[0])
        steps.append(f'Source = Csv.Document(Binary.Decompress(Binary.FromText({literal_text}, BinaryEncoding.Base64), Compression.GZip), '
                     f'[Delimiter=",", Columns={len(cols)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv])')
    elif src["kind"] == "excel":
        steps.append(f'Source = Excel.Workbook(File.Contents({m_str(str(path))}), null, true)')
        steps.append(f'Sheet = Source{{[Item={m_str(src.get("sheet_name") or "Sheet1")},Kind="Sheet"]}}[Data]')
        last = "Sheet"
    else:
        steps.append(f'Source = Csv.Document(File.Contents({m_str(str(path))}), [Delimiter={m_str(src["delimiter"])}, Columns={len(cols)}, '
                     f'Encoding={src["encoding"]}, QuoteStyle=QuoteStyle.Csv])')
    steps.append(f'Promoted = Table.PromoteHeaders({last}, [PromoteAllScalars=true])')
    last = "Promoted"
    plain, comma, textual, dated = [], [], [], []
    for c in cols:
        t = {"int": "Int64.Type", "float": "type number", "bool": "type logical", "text": "type text"}.get(c["kind"])
        if c["kind"] in ("date", "datetime"):
            dated.append(c)
        elif c["kind"] == "float" and c["decimal_comma"]:
            comma.append(f'{{{m_str(c["name"])}, type number}}')
        elif t:
            plain.append(f'{{{m_str(c["name"])}, {t}}}')
    if plain:
        steps.append(f'Typed = Table.TransformColumnTypes({last}, {{{", ".join(plain)}}}, "en-US")')
        last = "Typed"
    if comma:
        steps.append(f'TypedComma = Table.TransformColumnTypes({last}, {{{", ".join(comma)}}}, "pl-PL")')
        last = "TypedComma"
    for i, c in enumerate(dated):
        fn, ty = ("DateTime.FromText", "type datetime") if c["kind"] == "datetime" else ("Date.FromText", "type date")
        fmt = f', Format={m_str(c["date_format"])}' if c["date_format"] else ""
        step = f"Dates{i}"
        if src["kind"] == "excel" or c["date_format"] is None:
            steps.append(f'{step} = Table.TransformColumnTypes({last}, {{{{{m_str(c["name"])}, {ty}}}}}, "en-US")')
        else:
            steps.append(f'{step} = Table.TransformColumns({last}, {{{{{m_str(c["name"])}, each if _ = null or _ = "" then null else '
                         f'{fn}(Text.From(_), [Culture="en-US"{fmt}]), {ty}}}}})')
        last = step
    if date_col:
        steps.append(f'AddMonth = Table.AddColumn({last}, "Month", each Date.StartOfMonth(DateTime.Date(Record.Field(_, {m_str(date_col["name"])}))), type date)')
        steps.append('AddYear = Table.AddColumn(AddMonth, "Year", each Date.Year(Record.Field(_, "Month")), Int64.Type)')
        last = "AddYear"
    body = ",\n\t\t\t\t".join(steps)
    return f"let\n\t\t\t\t{body}\n\t\t\tin\n\t\t\t\t{last}"


def tmdl_table(table, cols, date_col, measures, m, geo=None):
    out = [f"table {tq(table)}", f"\tlineageTag: {gid(table)}", ""]
    for name, dax, fmt, _ in measures:
        out += [f"\tmeasure {tq(name)} = {dax}", f"\t\tformatString: {fmt}", f"\t\tlineageTag: {gid(table, 'm', name)}", ""]
    tmdl_type = {"int": ("int64", "0", "none"), "float": ("double", "#,0.00", "none"), "date": ("dateTime", "Short Date", "none"),
                 "datetime": ("dateTime", "General Date", "none"), "bool": ("boolean", None, "none"), "text": ("string", None, "none")}
    all_cols = [(c["name"], c["kind"]) for c in cols]
    if date_col:
        all_cols += [("Month", "date"), ("Year", "int")]
    for name, kind in all_cols:
        dt, fmt, summ = tmdl_type[kind]
        if date_col and name == "Month":
            fmt = "mmm yyyy"
        out += [f"\tcolumn {tq(name)}", f"\t\tdataType: {dt}"]
        if geo and name in geo:
            out.append(f"\t\tdataCategory: {geo[name]}")
        if fmt:
            out.append(f"\t\tformatString: {fmt}")
        out += [f"\t\tlineageTag: {gid(table, 'c', name)}", f"\t\tsummarizeBy: {summ}", f"\t\tsourceColumn: {tv(name)}", ""]
    out += [f"\tpartition {tq(table)} = m", "\t\tmode: import", "\t\tsource =", "\t\t\t" + m, ""]
    return "\n".join(out)


# ------------------------------------------------------------------ report
def fld_col(table, col):
    return {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": col}}


def fld_meas(table, name):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}


def proj(field, table, name, fmt=None, active=False):
    p = {"field": field, "queryRef": f"{table}.{name}", "nativeQueryRef": name}
    if fmt:
        p["format"] = fmt
    if active:
        p["active"] = True
    return p


# ---------------------------------------------------------------------------------------------------------------------
# Report design: card layout, a three-colour palette, side navigation, the collapsible Filters pane, tooltip page, KPI sparklines
# ---------------------------------------------------------------------------------------------------------------------
#   NAVY = navigation / header band, TEAL = brand colour (active tab, first series), ACCENT = the one colour that points things out,
#   INK / MUTED = text, BG = page, CARD = card fill, EDGE = card border
STYLES = {
    "clean": dict(nav="left", nav_w=170, top=64, bottom=708, NAVY="#1B2A49", TEAL="#0E7C86", ACCENT="#F2994A", INK="#2D3748", MUTED="#718096", BG="#F3F4F6", CARD="#FFFFFF",
                  EDGE="#E2E8F0", nav_text="#CBD5E0", nav_active_text="#FFFFFF", radius=8, border=1, dark=False, title_card=False, top_slicers=False,
                  callout="INK", heat=("#E6F2F3", "#7CC0C6", "#0E7C86"), series=["#0E7C86", "#A0AEC0", "#F2994A", "#1B2A49", "#5BB5BD", "#CBD5E0", "#F6C28B", "#4A5568"]),
    # dark navy, slicers in a strip at the top, tabs under the header (after a health-insurance dashboard)
    "midnight": dict(nav="top", header="strip", top=108, NAVY="#081226", TEAL="#4F86B8", ACCENT="#A9C7EC", INK="#E8F0FB", MUTED="#8FA6C8", BG="#0C1B38", CARD="#142B52",
                     EDGE="#27487F", nav_text="#9DB4D6", nav_active_text="#0C1B38", radius=4, border=1, dark=True, title_card=False, top_slicers=True,
                     callout="INK", heat=("#142B52", "#3F6EA3", "#9DB8E0"), series=["#4F86B8", "#9DB8E0", "#9FD3C7", "#C3A6D8", "#E8C77B", "#6F9FD0", "#7FC4B4", "#D9A5B8"]),
    # dark brown with orange, title and tabs in one bar, thick orange card borders (after a YouTube analytics dashboard)
    "sunset": dict(nav="top", header="bar", top=66, NAVY="#1A0F0A", TEAL="#F26B1D", ACCENT="#FFC27A", INK="#FDEBDD", MUTED="#D9A98A", BG="#2B1A12", CARD="#3A2418",
                   EDGE="#F26B1D", nav_text="#E8C3A5", nav_active_text="#1A0F0A", radius=0, border=2, dark=True, title_card=False, top_slicers=False,
                   callout="TEAL", heat=("#3A2418", "#C2410C", "#FFB347"), series=["#F26B1D", "#FFB347", "#C2410C", "#E9A66B", "#9A5530", "#FFD8A8", "#7A3E1D", "#F7926B"]),
    # purple, left rail, round cards without borders, yellow accent (after an e-commerce sales dashboard)
    "violet": dict(nav="left", nav_w=150, top=64, bottom=708, NAVY="#1E0E3C", TEAL="#8E5CFF", ACCENT="#F5B700", INK="#F6F0FF", MUTED="#CDBBF0", BG="#2E1659", CARD="#432380",
                   EDGE="#6D3FC0", nav_text="#CDBBF0", nav_active_text="#1E0E3C", radius=16, border=0, dark=True, title_card=True, top_slicers=False,
                   callout="ACCENT", heat=("#432380", "#8E5CFF", "#F5B700"), series=["#F5B700", "#35C9B1", "#FF6B9A", "#8EC5FF", "#B388FF", "#FFA45B", "#7BE0AD", "#E0D4FF"]),
    # near-black with cyan and magenta, thin header and the page tabs along the bottom edge
    "neon": dict(nav="bottom", top=54, bottom=668, NAVY="#04050B", TEAL="#00D4F0", ACCENT="#FF2BD6", INK="#E9ECFF", MUTED="#7F89BD", BG="#080A14",
                 CARD="#0E1224", EDGE="#27306A", nav_text="#9AA4D8", nav_active_text="#04050B", radius=6, border=1, dark=True, title_card=False,
                 top_slicers=False, callout="TEAL", heat=("#0E1224", "#6C4DFF", "#19C7E0"),
                 series=["#00D4F0", "#FF2BD6", "#B6FF3B", "#FFC53D", "#7C5CFF", "#FF6B6B", "#35F0A8", "#4DA3FF"]),
    # cream paper, serif headline, tabs as text with an underline, sage green and terracotta
    "paper": dict(nav="top", header="editorial", top=112, font="Georgia", NAVY="#1F2A24", TEAL="#2F6B4F", ACCENT="#C8553D", INK="#1F2A24", MUTED="#6B7468",
                  BG="#EFEBE0", CARD="#FBF9F4", EDGE="#D8D1BF", nav_text="#4B554D", nav_active_text="#2F6B4F", radius=2, border=1, dark=False,
                  title_card=False, top_slicers=False, callout="INK", heat=("#FBF9F4", "#A8C5B4", "#2F6B4F"),
                  series=["#2F6B4F", "#C8553D", "#D9A441", "#5B7B8C", "#8FB39B", "#E3A18F", "#A8B5A2", "#7A6A53"]),
    # light grey with a floating header card, round pills and safety yellow (a factory floor board)
    "factory": dict(nav="top", header="card", top=82, NAVY="#263238", TEAL="#FFC400", ACCENT="#E8590C", INK="#263238", MUTED="#78909C", BG="#E9EDF0", CARD="#FFFFFF",
                    EDGE="#D5DCE1", nav_text="#455A64", nav_active_text="#263238", radius=12, border=1, dark=False, title_card=False, top_slicers=False,
                    callout="INK", heat=("#FFFFFF", "#FFE082", "#F57C00"),
                    series=["#37474F", "#FFC400", "#E8590C", "#78909C", "#90A4AE", "#FFD54F", "#8D6E63", "#26A69A"]),
    # dark green board with chalk yellow and pink, numbered chips for the pages (a classroom story)
    "chalk": dict(nav="top", header="chips", top=72, NAVY="#102521", TEAL="#F2C14E", ACCENT="#F28DA6", INK="#F4F1E8", MUTED="#A9C2B8", BG="#16302B", CARD="#1F403A",
                  EDGE="#2F5A52", nav_text="#C7D8D0", nav_active_text="#102521", radius=10, border=0, dark=True, title_card=False, top_slicers=False,
                  callout="TEAL", heat=("#1F403A", "#7FD1B9", "#F2C14E"),
                  series=["#F2C14E", "#F28DA6", "#7FD1B9", "#8EC5FF", "#E6E1D3", "#F29E6D", "#B8A9FF", "#9BD16B"]),
    # charcoal with an air-quality scale from green to maroon; filters live in a panel on the left
    "ash": dict(nav="split", nav_w=200, top=54, NAVY="#14171C", TEAL="#5CC6B0", ACCENT="#F29B38", INK="#E8ECF1", MUTED="#8C97A7", BG="#1D2128", CARD="#2A2F38",
                EDGE="#3C434F", nav_text="#B5BEC9", nav_active_text="#14171C", radius=6, border=1, dark=True, title_card=False, top_slicers=False,
                callout="ACCENT", heat=("#2A2F38", "#F29B38", "#E5533D"),
                series=["#5CC689", "#F2D14B", "#F29B38", "#E5533D", "#A04FC7", "#7A1F3D", "#6AA9E9", "#9AA5B1"]),
    # slate blue with lightning yellow, a slim numbered rail on the left (a weather map)
    "storm": dict(nav="rail", nav_w=108, top=74, NAVY="#0B1320", TEAL="#FFD60A", ACCENT="#38BDF8", INK="#E6EEF8", MUTED="#8DA2BC", BG="#111B27", CARD="#18283A",
                  EDGE="#2A4058", nav_text="#9FB3CC", nav_active_text="#0B1320", radius=8, border=1, dark=True, title_card=False, top_slicers=False,
                  callout="TEAL", heat=("#18283A", "#2F7DB5", "#FFD60A"),
                  series=["#FFD60A", "#38BDF8", "#F97316", "#A78BFA", "#34D399", "#F43F5E", "#E2E8F0", "#64748B"]),
    # black screen with amber monospace text and function-key tabs (a market terminal)
    "terminal": dict(nav="top", header="terminal", top=40, font="Consolas", NAVY="#000000", TEAL="#FFB000", ACCENT="#00D26A", INK="#FFB000", MUTED="#B07A00", BG="#000000",
                     CARD="#0B0B0B", EDGE="#4A3A00", nav_text="#FFB000", nav_active_text="#000000", radius=0, border=1, dark=True, title_card=False, top_slicers=False,
                     callout="INK", heat=("#0B0B0B", "#7A5200", "#FFB000"),
                     series=["#FFB000", "#00D26A", "#FF4D4D", "#4DA3FF", "#E0E0E0", "#B07A00", "#C792EA", "#00BFA5"]),
    # cream paper, racing red and a floating dock for the pages (a car showroom)
    "garage": dict(nav="dock", top=62, bottom=660, NAVY="#1E1E24", TEAL="#D62828", ACCENT="#F4A100", INK="#1E1E24", MUTED="#7A7468", BG="#F4EFE6", CARD="#FFFFFF",
                   EDGE="#E2D8C6", nav_text="#E8E4DA", nav_active_text="#FFFFFF", radius=18, border=1, dark=False, title_card=False, top_slicers=False,
                   callout="TEAL", heat=("#FFFFFF", "#F6C28B", "#D62828"),
                   series=["#D62828", "#1E1E24", "#F4A100", "#3A7CA5", "#8D99AE", "#2A9D8F", "#E76F51", "#6D597A"]),
    # airy white and ice blue, a centred light title with underlined tabs (a climate record)
    "frost": dict(nav="top", header="center", top=98, NAVY="#12303F", TEAL="#2A9DBF", ACCENT="#E4572E", INK="#17394A", MUTED="#6A8394", BG="#F3F7FA", CARD="#FFFFFF",
                  EDGE="#DCE7EE", nav_text="#6A8394", nav_active_text="#17394A", radius=4, border=1, dark=False, title_card=False, top_slicers=False,
                  callout="INK", heat=("#2B6CB0", "#F2F2F2", "#C0392B"),
                  series=["#2A9DBF", "#E4572E", "#F2B134", "#1B5E7B", "#8ECAE6", "#F28F6B", "#6C8EA4", "#A7C957"]),
    # pink and mint pastels on a floating lavender side card with very round cards (a friendly demography)
    "pastel": dict(nav="float", nav_w=150, top=66, NAVY="#CDB9EF", TEAL="#FF7FA5", ACCENT="#6BCB9D", INK="#3D2C4F", MUTED="#8F7BA3", BG="#FDF4F8", CARD="#FFFFFF",
                   EDGE="#F3DCE8", nav_text="#4B3A63", nav_active_text="#3D2C4F", radius=22, border=1, dark=False, title_card=False, top_slicers=False,
                   callout="TEAL", heat=("#FFF1F5", "#FFB3C7", "#FF5C8A"), heat_text="ink",
                   series=["#7DB9F5", "#FF7FA5", "#FFD166", "#6BCB9D", "#B8A1E3", "#F4A261", "#90E0EF", "#CDB4DB"]),
    # a newspaper front page: serif masthead between double rules, black and red on newsprint, square flat cards
    "newsprint": dict(nav="top", header="masthead", top=122, font="Georgia", NAVY="#111111", TEAL="#B3121D", ACCENT="#111111", INK="#111111", MUTED="#5A5A5A", BG="#F1EEE4",
                      CARD="#F8F5EC", EDGE="#111111", nav_text="#111111", nav_active_text="#B3121D", radius=0, border=1, dark=False, title_card=False, top_slicers=False,
                      callout="TEAL", heat=("#F8F5EC", "#E3A9A9", "#B3121D"),
                      series=["#111111", "#B3121D", "#6B6B6B", "#C69C3C", "#3D5A80", "#9A8F7A", "#333333", "#8D99AE"]),
    # near-black with ivory text and gold, a serif title with the pages on the right under a double gold rule (an honours roll)
    "laurel": dict(nav="top", header="plaque", top=74, font="Georgia", NAVY="#08090C", TEAL="#C9A24B", ACCENT="#8FB8DE", INK="#F3EEDF", MUTED="#A59F8C", BG="#101218", CARD="#181B24",
                   EDGE="#2C2F3C", nav_text="#B9B29B", nav_active_text="#C9A24B", radius=2, border=1, dark=True, title_card=False, top_slicers=False,
                   callout="TEAL", heat=("#181B24", "#4F4326", "#9A7B2E"), heat_text="ink",
                   series=["#C9A24B", "#7FA6C9", "#C97B63", "#8FBF9F", "#B79CD6", "#E3D5A1", "#5E7F9C", "#D9A5A5"]),
    # deep indigo with a glowing orange sun, the pages as dots on an orbit line (a star's activity)
    "solar": dict(nav="top", header="orbit", top=104, NAVY="#06061A", TEAL="#FF9F1C", ACCENT="#FFE066", INK="#FFF3E0", MUTED="#B7ABD6", BG="#0B0A22", CARD="#15143A",
                  EDGE="#2A2860", nav_text="#C5B8E8", nav_active_text="#FFD54A", radius=14, border=1, dark=True, title_card=False, top_slicers=False,
                  callout="ACCENT", heat=("#1A1A4A", "#8A3A12", "#E0701A"), heat_text="ink", orbit="#4A47A3",
                  series=["#FF9F1C", "#8E7DFF", "#FFE066", "#EF476F", "#4CC9F0", "#F7B267", "#B5179E", "#80ED99"]),
    # light grey content beside a slim basalt rail with numbered pages, lava red (a seismic catalogue)
    "basalt": dict(nav="mini", nav_w=64, top=64, NAVY="#1D2023", TEAL="#E4572E", ACCENT="#2F6F73", INK="#23272B", MUTED="#7B848C", BG="#E9EBEC", CARD="#FFFFFF",
                   EDGE="#D3D8DB", nav_text="#C7CDD2", nav_active_text="#FFFFFF", radius=3, border=1, dark=False, title_card=False, top_slicers=False,
                   callout="TEAL", heat=("#FFF1EB", "#F5A27F", "#C2260F"),
                   series=["#E4572E", "#2F6F73", "#F2A541", "#4F5D75", "#9AA5B1", "#B5473A", "#6BA292", "#232A30"]),
    # a navy web app: a dark title bar, a lighter sidebar with the pages and the filters as dropdowns, bright blue (a ticket desk)
    "helpdesk": dict(nav="app", nav_w=176, top=52, NAVY="#10143F", side="#222872", TEAL="#3E9BE9", ACCENT="#7B5CF0", INK="#EEF2FF", MUTED="#9FB0E8", BG="#181D55", CARD="#212769",
                     EDGE="#343C94", nav_text="#C6D0F5", nav_active_text="#FFFFFF", radius=6, border=1, dark=True, title_card=False, top_slicers=False,
                     callout="INK", heat=("#212769", "#2F6FBF", "#5FB0F0"), heat_text="ink",
                     series=["#3E9BE9", "#6A3FDB", "#8FD0FF", "#2E5FB8", "#B197FC", "#4FD1C5", "#F6AD55", "#9AA7E8"]),
    # deep indigo with violet pills in a full-height sidebar, coral and cyan lines (a dark analytics dashboard)
    "orchid": dict(nav="dash", nav_w=170, top=60, NAVY="#100E2E", side="#100E2E", TEAL="#8B5CF6", ACCENT="#FB7185", INK="#F1EEFF", MUTED="#A9A3D9", BG="#15133A", CARD="#1E1B4B",
                   EDGE="#2F2B6B", nav_text="#B9B3E8", nav_active_text="#FFFFFF", radius=12, border=1, dark=True, title_card=False, top_slicers=False,
                   callout="INK", heat=("#1E1B4B", "#5B21B6", "#8B5CF6"), heat_text="ink",
                   series=["#8B5CF6", "#22D3EE", "#FB7185", "#FDBA74", "#A78BFA", "#34D399", "#F472B6", "#60A5FA"]),
    # the same dashboard in a light theme: lavender page, white cards, violet pills (a light analytics dashboard)
    "lilac": dict(nav="dash", nav_w=170, top=60, NAVY="#FFFFFF", side="#FFFFFF", TEAL="#7C3AED", ACCENT="#F97316", INK="#1E1B4B", MUTED="#7C779E", BG="#F1EEFB", CARD="#FFFFFF",
                  EDGE="#E4DEF7", nav_text="#4C4780", nav_active_text="#FFFFFF", radius=12, border=1, dark=False, title_card=False, top_slicers=False,
                  callout="INK", heat=("#F5F3FF", "#C4B5FD", "#7C3AED"),
                  series=["#7C3AED", "#06B6D4", "#F43F5E", "#F59E0B", "#A78BFA", "#10B981", "#EC4899", "#3B82F6"]),
    # a farmers' market: cream page, forest green and tomato red, the title on the left and the pages inside a rounded pill on the right (a pantry)
    "meadow": dict(nav="top", header="pillbar", top=72, NAVY="#2E4A2F", TEAL="#3F7D4E", ACCENT="#E4572E", INK="#25311F", MUTED="#788069", BG="#F7F3E8", CARD="#FFFFFF",
                   EDGE="#E3DCC6", nav_text="#4D5B45", nav_active_text="#FFFFFF", radius=14, border=1, dark=False, title_card=False, top_slicers=False,
                   callout="TEAL", heat=("#F7F3E8", "#B7D6B0", "#3F7D4E"), donut_bottom=True,
                   series=["#3F7D4E", "#E4572E", "#F2B134", "#7FB069", "#D1495B", "#8C6A3F", "#5B8E7D", "#C9A227"]),
    # a radar screen: green-black, phosphor mint and amber, a dark rail on the right with a radar disc at the bottom (a sky survey)
    "radar": dict(nav="right", nav_w=170, NAVY="#050D0A", TEAL="#2EE59D", ACCENT="#FFB020", INK="#DFF7EA", MUTED="#7FB09A", BG="#08130F", CARD="#0E211A",
                  EDGE="#1E4A3B", nav_text="#9CCDB6", nav_active_text="#04110C", radius=6, border=1, dark=True, title_card=False, top_slicers=False,
                  callout="TEAL", heat=("#0E211A", "#0F6B4B", "#16A06E"), heat_text="ink", donut_bottom=True,
                  series=["#2EE59D", "#FFB020", "#4CC9F0", "#FF5D73", "#B5A5FF", "#F2E94E", "#7DF9C6", "#FF9F68"]),
    # transit signage: a black bar with one coloured bullet for every page, like the lines of a rail map, on a light page (a rail system)
    "loop": dict(nav="top", header="bullets", top=68, NAVY="#111111", TEAL="#00A1DE", ACCENT="#C60C30", INK="#1A1A1A", MUTED="#6D6D6D", BG="#F2F1EC", CARD="#FFFFFF",
                 EDGE="#D9D7CF", nav_text="#BDBDBD", nav_active_text="#FFFFFF", radius=4, border=1, dark=False, title_card=False, top_slicers=False,
                 callout="INK", heat=("#FFFFFF", "#9ED8EE", "#00A1DE"), donut_bottom=True,
                 series=["#C60C30", "#00A1DE", "#009B3A", "#F9461C", "#522398", "#62361B", "#E27EA6", "#F9E300"]),
    # an atlas: pale blue-grey page, UN blue and navy, a title with the pages as filled folder tabs hanging on a thick blue rule (a world report)
    "atlas": dict(nav="top", header="ledger", top=88, NAVY="#1B365D", TEAL="#009EDB", ACCENT="#E8743B", INK="#1B2B41", MUTED="#6B7A90", BG="#F3F6FA", CARD="#FFFFFF",
                  EDGE="#D7E0EA", nav_text="#33506F", nav_active_text="#FFFFFF", radius=6, border=1, dark=False, title_card=False, top_slicers=False,
                  callout="INK", heat=("#EAF6FC", "#8FD0EE", "#3FA3D0"), heat_text="ink", donut_bottom=True,
                  series=["#009EDB", "#1B365D", "#F2A541", "#E8743B", "#5BB58F", "#7B6DB5", "#9AA5B1", "#D9534F"]),
    # a seaside holiday: sand page, a deep teal filter panel on the left with the lists, coral tabs on top and turquoise (a tourism report)
    "riviera": dict(nav="split", nav_w=200, top=54, NAVY="#0E5A6B", TEAL="#F26B5B", ACCENT="#0E8FA3", INK="#1F3A44", MUTED="#6D8A93", BG="#FBF5E9", CARD="#FFFFFF",
                    EDGE="#EADFC9", nav_text="#0E5A6B", nav_active_text="#FFFFFF", radius=14, border=1, dark=False, title_card=False, top_slicers=False, panel_dark=True,
                    callout="TEAL", heat=("#FFF7E6", "#F9C98A", "#F26B5B"), heat_text="ink", donut_bottom=True,
                    series=["#0E8FA3", "#F26B5B", "#F2C14E", "#7FC8A9", "#0E5A6B", "#E39A8C", "#B5A272", "#5C7AEA"]),
    # toy bricks: a yellow bar with a row of studs, red and blue and black, thin black card borders (a set catalogue)
    "brick": dict(nav="top", header="studs", top=72, NAVY="#FFD500", TEAL="#D01012", ACCENT="#0055BF", INK="#1B2A34", MUTED="#5F6B73", BG="#F4F4F2", CARD="#FFFFFF",
                  EDGE="#1B2A34", nav_text="#1B2A34", nav_active_text="#FFFFFF", radius=4, border=1, dark=False, title_card=False, top_slicers=False,
                  callout="INK", heat=("#FFFFFF", "#FFE680", "#F58A7C"), heat_text="ink", donut_bottom=True,
                  series=["#D01012", "#0055BF", "#F2C300", "#237841", "#FE8A18", "#1B2A34", "#9BA19D", "#9B1A8E"]),
    # a blueprint: drawing-board blue, white lines, cyan and orange, a dark menu on the left with an orange active page (a satellite catalogue)
    "blueprint": dict(nav="left", nav_w=170, top=64, bottom=708, NAVY="#0A2342", TEAL="#5CC8FF", ACCENT="#FF9F1C", INK="#E8F1FA", MUTED="#8FB0D0", BG="#0F3057", CARD="#143A66",
                      EDGE="#2F6393", nav_text="#9DC1E3", nav_active_text="#06182E", radius=2, border=1, dark=True, title_card=False, top_slicers=False,
                      callout="ACCENT", heat=("#143A66", "#2F7DB8", "#9ADFFF"), donut_bottom=True,
                      series=["#5CC8FF", "#FF9F1C", "#9BE564", "#F25F5C", "#B388EB", "#FFE066", "#70E1D8", "#E8F1FA"]),
    # a road: a tarmac bar with a dashed yellow centre line and the pages as road signs, a light grey page (road safety)
    "tarmac": dict(nav="top", header="lane", top=76, NAVY="#23272B", TEAL="#FFC20E", ACCENT="#0B5FA5", INK="#22262A", MUTED="#6B7077", BG="#ECEDEF", CARD="#FFFFFF",
                   EDGE="#D0D3D8", nav_text="#FFFFFF", nav_active_text="#22262A", radius=4, border=1, dark=False, title_card=False, top_slicers=False,
                   callout="INK", heat=("#FFF8DD", "#FFD24D", "#E8590C"), heat_text="ink", donut_bottom=True,
                   series=["#0B5FA5", "#FFC20E", "#D62828", "#2F9E44", "#6C757D", "#E8590C", "#7B2CBF", "#00A6A6"]),
    # a banknote: pale mint paper, deep green bars at the top and the bottom with gold, the pages as tabs along the bottom (money)
    "bank": dict(nav="bottom", top=54, bottom=668, NAVY="#0F3D2E", TEAL="#C9A227", ACCENT="#2F7D5B", INK="#16332A", MUTED="#6A8077", BG="#EEF3EA", CARD="#FBFDF9",
                 EDGE="#CFDCCB", nav_text="#0F3D2E", nav_active_text="#0F3D2E", radius=8, border=1, dark=False, title_card=False, top_slicers=False,
                 callout="INK", heat=("#F3F7EE", "#B7D6B0", "#2F7D5B"), heat_text="ink", donut_bottom=True,
                 series=["#2F7D5B", "#C9A227", "#1F6F8B", "#B5523B", "#7A9E7E", "#6B4E9B", "#D98E04", "#37474F"]),
    # a capitol: parchment page, a navy bar with a row of stars and a red rule, a serif face, blue and red (a legislature)
    "capitol": dict(nav="top", header="stars", top=84, font="Georgia", NAVY="#16264C", TEAL="#B22234", ACCENT="#C9A227", INK="#16264C", MUTED="#6A6F85", BG="#F4F0E6", CARD="#FFFFFF",
                    EDGE="#DAD3C0", nav_text="#FFFFFF", nav_active_text="#FFFFFF", radius=2, border=1, dark=False, title_card=False, top_slicers=False,
                    callout="INK", heat=("#2F6DB5", "#F4F0E6", "#B22234"), heat_text="ink", donut_bottom=True,
                    series=["#2F6DB5", "#B22234", "#C9A227", "#4FB286", "#8E6BBF", "#7A7A7A", "#E8743B", "#16264C"]),
    # a storm at sea: deep sea blue with a floating dark card for the menu, sea green and amber (a weather record)
    "cyclone": dict(nav="float", nav_w=160, top=66, NAVY="#0D3B4F", TEAL="#2EC4B6", ACCENT="#FFBF69", INK="#E6F4F1", MUTED="#8FB3BD", BG="#06202C", CARD="#0F3347",
                    EDGE="#1E5368", nav_text="#9FC6D0", nav_active_text="#06202C", radius=14, border=1, dark=True, title_card=False, top_slicers=False,
                    callout="ACCENT", heat=("#0F3347", "#17606F", "#1A8C99"), donut_bottom=True,
                    series=["#2EC4B6", "#FFBF69", "#FF6B6B", "#5BC0EB", "#C792EA", "#9BE564", "#F7F052", "#E6F4F1"]),
    # a football pitch: a bar of mown stripes with a white touchline, the pages as white boards and a yellow card for the open one (a league)
    "pitch": dict(nav="top", header="pitch", top=76, NAVY="#0F5B2E", TEAL="#FFD60A", ACCENT="#C8102E", INK="#14281D", MUTED="#6B7F70", BG="#F1F5EF", CARD="#FFFFFF",
                  EDGE="#D5E0D2", nav_text="#14281D", nav_active_text="#14281D", radius=6, border=1, dark=False, title_card=False, top_slicers=False,
                  callout="INK", heat=("#F1F7EE", "#B5DDB0", "#52A96A"), heat_text="ink", donut_bottom=True,
                  series=["#0F5B2E", "#FFD60A", "#C8102E", "#1D70B8", "#7A8B80", "#E87722", "#6F3FA0", "#00A19B"]),
    # an old star atlas: aged paper as the whole page, a hand-lettered title and ink icons as the page buttons, charts straight on the paper, dark tiles for the slicer (a picture style, needs --assets)
    "vintage": dict(nav="art", art=True, flat=True, top=162, bottom=706, font="Georgia", icons={"overview": "atlas"}, NAVY="#2E2E2E", TEAL="#1E90FF", ACCENT="#E8693A", INK="#1B1815", MUTED="#51463A",
                    BG="#EFE9DB", CARD="#F1EBDD", EDGE="#BFB39A", nav_text="#1B1815", nav_active_text="#1B1815", radius=0, border=0, dark=False, title_card=False, top_slicers=False,
                    callout="INK", heat=("#F3EBD6", "#E8B98A", "#C4562B"), heat_text="ink", donut_bottom=True,
                    series=["#1E90FF", "#14258C", "#E8693A", "#6B8E23", "#8B5E3C", "#2E8B8B", "#B8860B", "#555555"]),
    # an encyclopedia: a white page, a pale grey sidebar with the pages as blue links, a serif face and Wikipedia blue (a list of articles)
    "wiki": dict(nav="dash", nav_w=180, top=60, font="Georgia", NAVY="#F8F9FA", side="#F8F9FA", TEAL="#3366CC", ACCENT="#DD3333", INK="#202122", MUTED="#54595D", BG="#FFFFFF", CARD="#FFFFFF",
                 EDGE="#C8CCD1", nav_text="#3366CC", nav_active_text="#FFFFFF", radius=2, border=1, dark=False, title_card=False, top_slicers=False,
                 callout="TEAL", heat=("#EAF3FF", "#8FB4F0", "#3366CC"), heat_text="ink", donut_bottom=True,
                 series=["#3366CC", "#DD3333", "#14866D", "#EAB033", "#7B5EA7", "#E87722", "#54595D", "#00A3A3"]),
    # a sunrise: a cream page, a pale orange header with the filters as dropdowns, warm orange and blue (development figures)
    "sunrise": dict(nav="top", header="strip", top=108, NAVY="#FFE8CC", TEAL="#E4572E", ACCENT="#2E86AB", INK="#3B2A24", MUTED="#8A6F63", BG="#FFF9F0", CARD="#FFFFFF",
                    EDGE="#F0D9BF", nav_text="#7A4A2B", nav_active_text="#FFFFFF", radius=10, border=1, dark=False, title_card=False, top_slicers=True,
                    callout="TEAL", heat=("#FFF3E3", "#F7B267", "#E4572E"), heat_text="ink", donut_bottom=True,
                    series=["#E4572E", "#2E86AB", "#F2A541", "#5B8E7D", "#8E5572", "#F6C85F", "#6F9CEB", "#A0A0A0"]),
    # a till receipt: warm paper, a monospace face, a dashed rule, black ink with a red total, the pages numbered like items (prices)
    "receipt": dict(nav="top", header="receipt", top=84, font="Consolas", NAVY="#FFFDF6", TEAL="#1C1C1C", ACCENT="#D7263D", INK="#1C1C1C", MUTED="#6B6B6B", BG="#EFEBDD", CARD="#FFFDF6",
                    EDGE="#CFC8B4", nav_text="#1C1C1C", nav_active_text="#FFFFFF", radius=0, border=1, dark=False, title_card=False, top_slicers=False,
                    callout="ACCENT", heat=("#CFE0F2", "#FFFDF0", "#E8606E"), heat_text="ink", donut_bottom=True,
                    series=["#1C1C1C", "#D7263D", "#1F6FB5", "#7A8B2E", "#E09F1F", "#8A5A9E", "#2A9D8F", "#8C8C8C"]),
    # a city skyline: a sky-blue header with two rows of buildings along its foot, slate and orange on a warm white page (house prices)
    "skyline": dict(nav="top", header="skyline", top=90, NAVY="#D6E9F5", TEAL="#2F4858", ACCENT="#F26419", INK="#1F2D3A", MUTED="#6B7C8A", BG="#F5F3EE", CARD="#FFFFFF",
                    EDGE="#DDD8CC", nav_text="#2F4858", nav_active_text="#FFFFFF", radius=8, border=1, dark=False, title_card=False, top_slicers=False,
                    callout="ACCENT", heat=("#4F8DB8", "#F5F3EE", "#F26419"), heat_text="ink", donut_bottom=True,
                    series=["#2F4858", "#F26419", "#33A1C9", "#86BBD8", "#F6AE2D", "#758E4F", "#9A348E", "#8D99AE"]),
    # a substation: near-black with a caution-tape strip under the header, hazard yellow and orange (power plants)
    "voltage": dict(nav="top", header="hazard", top=86, NAVY="#15181B", TEAL="#FFD400", ACCENT="#FF7A00", INK="#E9EDF0", MUTED="#8D979F", BG="#0E1114", CARD="#171B1F",
                    EDGE="#2A3138", nav_text="#E9EDF0", nav_active_text="#15181B", radius=4, border=1, dark=True, title_card=False, top_slicers=False,
                    callout="TEAL", heat=("#171B1F", "#4D4000", "#A38600"), donut_bottom=True,
                    series=["#FFD400", "#2EC4B6", "#FF7A00", "#4DA3FF", "#B388FF", "#7BD389", "#FF5C8A", "#C0C6CC"]),
    # a passport: a dark green cover as the page, cream pages as cards, the title in a red-framed stamp box and the pages as small stamps (forced displacement)
    "passport": dict(nav="top", header="stamp", top=84, font="Georgia", NAVY="#1B3331", TEAL="#B3362C", ACCENT="#1F6F78", INK="#23302F", MUTED="#6E7A76", BG="#24423F", CARD="#F6F0DF",
                     EDGE="#C9BC95", nav_text="#23302F", nav_active_text="#FFFFFF", radius=2, border=1, dark=False, title_card=False, top_slicers=False,
                     callout="TEAL", heat=("#F6F0DF", "#E8B7A3", "#B3362C"), heat_text="ink", donut_bottom=True,
                     series=["#B3362C", "#1F6F78", "#D9A441", "#5B7F5A", "#7A5C8E", "#C8693B", "#3E5C7A", "#8A8A7A"]),
    # a food label: white and black with heavy rules, square cards with black frames, a red alert colour (recalls)
    "label": dict(nav="top", header="label", top=104, font="Arial", NAVY="#FFFFFF", TEAL="#111111", ACCENT="#D62828", INK="#111111", MUTED="#555555", BG="#F2F2EE", CARD="#FFFFFF",
                  EDGE="#111111", nav_text="#111111", nav_active_text="#FFFFFF", radius=0, border=2, dark=False, title_card=False, top_slicers=False,
                  callout="ACCENT", heat=("#FFFFFF", "#F6B4AE", "#D62828"), heat_text="ink", donut_bottom=True,
                  series=["#111111", "#D62828", "#F2A900", "#2F6EBA", "#6B8E23", "#7A7A7A", "#B5651D", "#00897B"]),
    # a field: a wheat-coloured header with three furrows of soil under it, crop green and earth brown on a hay page (agriculture)
    "field": dict(nav="top", header="furrows", top=92, NAVY="#F2E3B3", TEAL="#3F7D3A", ACCENT="#B5651D", INK="#24351F", MUTED="#6E7B63", BG="#F6F2E2", CARD="#FFFFFF",
                  EDGE="#DDD8BE", nav_text="#3F5A2E", nav_active_text="#FFFFFF", radius=8, border=1, dark=False, title_card=False, top_slicers=False,
                  callout="TEAL", heat=("#F6F2E2", "#B7D59A", "#3F7D3A"), heat_text="ink", donut_bottom=True,
                  series=["#3F7D3A", "#B5651D", "#2F7F9E", "#C9A227", "#8E4A2F", "#7A9A3B", "#6B5B95", "#9C9C8E"]),
    # a night sky: near-black blue, a sky strip with stars and a comet under the bar, ember orange and gold (meteorites)
    "ember": dict(nav="top", header="impact", top=100, NAVY="#0B0F1A", TEAL="#FF8A3D", ACCENT="#FFD166", INK="#E8EEF9", MUTED="#8EA0BF", BG="#070B14", CARD="#101828",
                  EDGE="#22304A", nav_text="#C9D4EA", nav_active_text="#0B0F1A", radius=8, border=1, dark=True, title_card=False, top_slicers=False,
                  callout="TEAL", heat=("#101828", "#6B3A1A", "#C8541A"), heat_text="ink", donut_bottom=True,
                  series=["#FF8A3D", "#4DA3FF", "#FFD166", "#9B8CFF", "#4FD1C5", "#FF5C7A", "#A3E635", "#94A3B8"]),
    # warming stripes: a dark slate bar with a row of stripes under it, one for every year and coloured from the data (--stripes), blue to red on a warm grey page (temperatures)
    "warming": dict(nav="top", header="stripes", top=100, NAVY="#1B2430", TEAL="#C0392B", ACCENT="#2E6DA4", INK="#1F2933", MUTED="#6B7785", BG="#F3F0EA", CARD="#FFFFFF",
                    EDGE="#DCD6CB", nav_text="#E6EBF2", nav_active_text="#FFFFFF", radius=6, border=1, dark=False, title_card=False, top_slicers=False,
                    callout="TEAL", heat=("#2F6DB5", "#F7F7F7", "#C0392B"), heat_text="ink", donut_bottom=True,
                    series=["#C0392B", "#2E6DA4", "#E67E22", "#16A085", "#8E44AD", "#7F8C8D", "#D4AC0D", "#1F618D"]),
    # scene styles: the header, the tabs and the page are one drawn picture (pbiart_scenes.py), tabs = where the page buttons sit on the 1280 x 720 grid
    # a cinema front: a light box with letters and glowing bulbs, the pages as tickets, gold and red on a dark curtain (films and series)
    "marquee": dict(nav="scene", scene="marquee", tabs=dict(x=682, y=30, w=80, h=36, dx=84.5, dy=0), top=108, NAVY="#0E0507", TEAL="#FFC94D", ACCENT="#E5484D", INK="#FBEDE3", MUTED="#CDA79F", BG="#16080B", CARD="#241014",
                    EDGE="#4A1F26", nav_text="#4A1F26", nav_active_text="#1A0B0D", radius=6, border=1, dark=True, title_card=False, top_slicers=False,
                    callout="TEAL", heat=("#241014", "#6B1A22", "#A8232C"), heat_text="ink", donut_bottom=True,
                    series=["#FFC94D", "#E5484D", "#35B6B0", "#B794F6", "#6CB6FF", "#F08A4B", "#F78FB3", "#B8A6A0"]),
    # a case file: a manila folder on a dark desk, typewriter letters, redacted lines and a red stamp (data breaches)
    "dossier": dict(nav="scene", scene="dossier", tabs=dict(x=24, y=64, w=136, h=30, dx=158, dy=0), top=106, font="Courier New", NAVY="#2A221D", TEAL="#A61B1B", ACCENT="#2B2620", INK="#1D1A16", MUTED="#6B5F4A", BG="#D9C28D",
                    CARD="#FBF7EA", EDGE="#B99F68", nav_text="#241C12", nav_active_text="#A61B1B", radius=0, border=1, dark=False, title_card=False, top_slicers=False,
                    callout="TEAL", heat=("#FBF7EA", "#F0C2B4", "#DB6F62"), heat_text="ink", donut_bottom=True,
                    series=["#A61B1B", "#2B2620", "#B8860B", "#2F5D8A", "#6B7A3A", "#8B5E3C", "#8E8778", "#6E3B5E"]),
    # a chessboard: the pages are the squares of the first file with a piece on each, ivory cards on an ebony page (chess)
    "gambit": dict(nav="scene", scene="gambit", scene_left=100, tabs=dict(x=4, y=0, w=92, h=100, dx=0, dy=103), tab_low=True, top=70, font="Georgia", NAVY="#17161A", TEAL="#7A4A1E", ACCENT="#C0392B", INK="#241A12", MUTED="#75654F", BG="#2B2A2F",
                   CARD="#F7F0E0", EDGE="#D8C6A2", nav_text="#2A1A10", nav_alt_text="#FFF8E8", nav_active_text="#FFFFFF", radius=2, border=1, dark=False, title_card=False, top_slicers=False,
                   callout="TEAL", heat=("#F7F0E0", "#E2C391", "#C08A4C"), heat_text="ink", donut_bottom=True,
                   series=["#7A4A1E", "#2B2A2F", "#C0392B", "#3F7D5A", "#C9982E", "#3B6EA5", "#9A8F7D", "#7B4B8A"]),
    # an aqueduct at dusk: every arch is a page and the open one is lit, cobalt and terracotta on a pale page (world heritage)
    "heritage": dict(nav="scene", scene="heritage", tabs=dict(x=12, y=66, w=158.8, h=40, dx=182.86, dy=0), tab_low=True, top=124, NAVY="#173F73", TEAL="#C4562E", ACCENT="#1F4E8C", INK="#1B2A3A", MUTED="#5F7184", BG="#EAF0F5", CARD="#FFFFFF",
                     EDGE="#CBD8E4", nav_text="#FFFFFF", nav_active_text="#8A3517", radius=10, border=1, dark=False, title_card=False, top_slicers=False,
                     callout="TEAL", heat=("#FFFFFF", "#BDD3EA", "#77A6D9"), heat_text="ink", donut_bottom=True,
                     series=["#C4562E", "#1F4E8C", "#E0A030", "#3E8E7E", "#8C6BB1", "#6C8FB3", "#A0522D", "#8795A3"]),
    # a petrol station: a price totem on the left with lit digits from the data (--board) and the pages under them, an orange canopy (fuel prices)
    "station": dict(nav="scene", scene="station", scene_left=160, tabs=dict(x=10, y=290, w=140, h=36, dx=0, dy=42), top=74, NAVY="#0B2E3F", TEAL="#E86A0C", ACCENT="#0B6E99", INK="#17262F", MUTED="#5E6E78", BG="#E9EDF0", CARD="#FFFFFF",
                    EDGE="#D3DBE0", nav_text="#D7E3EA", nav_active_text="#FFFFFF", radius=8, border=1, dark=False, title_card=False, top_slicers=False,
                    callout="ACCENT", heat=("#F4F8FA", "#FBD2A8", "#F2924A"), heat_text="ink", donut_bottom=True,
                    series=["#E86A0C", "#0B6E99", "#5FAE57", "#8C6BB1", "#D7263D", "#C9A227", "#43B0C6", "#7E8B94"]),
    # an airport: the title on a split-flap board, the pages as yellow gate signs (flights)
    "departures": dict(nav="scene", scene="departures", tabs=dict(x=16, y=66, w=170, h=34, dx=179.6, dy=0), tab_indent="     ", top=118, NAVY="#14181C", TEAL="#0A6EBD", ACCENT="#E8590C", INK="#1B232B", MUTED="#5C6873", BG="#DEE4E9", CARD="#FFFFFF",
                       EDGE="#C6CFD7", nav_text="#F4F6F7", nav_active_text="#14181C", radius=4, border=1, dark=False, title_card=False, top_slicers=False,
                       callout="INK", heat=("#FFFFFF", "#FBD9A6", "#EF8A4A"), heat_text="ink", donut_bottom=True,
                       series=["#0A6EBD", "#E8590C", "#FFC400", "#5B7083", "#2A9D8F", "#9B5DE5", "#D7263D", "#8FB8DE"]),
    # a park: a wooden sign, bones on the lawn as pages (dogs)
    "kennel": dict(nav="scene", scene="kennel", tabs=dict(x=18, y=70, w=160, h=36, dx=180.6, dy=0), top=124, font="Trebuchet MS", NAVY="#2E5A2C", TEAL="#3F7D3B", ACCENT="#E07A1F", INK="#2B2A20", MUTED="#6D6A55", BG="#F3EEDC", CARD="#FFFDF5",
                   EDGE="#DDD3B4", nav_text="#4A3A1E", nav_active_text="#4A2E05", radius=12, border=1, dark=False, title_card=False, top_slicers=False,
                   callout="TEAL", heat=("#FFFDF5", "#D3E6B8", "#8FC07A"), heat_text="ink", donut_bottom=True,
                   series=["#3F7D3B", "#E07A1F", "#2F7FA8", "#A8743F", "#C94F6D", "#8C6BB1", "#E0B030", "#7E8B74"]),
    # the sky over an airfield: a plane, a V of birds and the pages as clouds (wildlife strikes)
    "flock": dict(nav="scene", scene="flock", tabs=dict(x=16, y=62, w=164, h=44, dx=180.6, dy=0), tab_low=True, top=128, NAVY="#12324C", TEAL="#1F78B8", ACCENT="#F0701E", INK="#14283A", MUTED="#587086", BG="#E6F1F8", CARD="#FFFFFF",
                  EDGE="#C9DDEA", nav_text="#1B4A6E", nav_active_text="#FFFFFF", radius=10, border=1, dark=False, title_card=False, top_slicers=False,
                  callout="INK", heat=("#FFFFFF", "#BFDDF0", "#6FB0DA"), heat_text="ink", donut_bottom=True,
                  series=["#1F78B8", "#F0701E", "#8FA3B2", "#2A9D8F", "#E9B72C", "#7E5AA8", "#C8384B", "#66C2E0"]),
    # a staff map: contour lines in the margins, typed strips pinned to the left edge (armed conflicts)
    "briefing": dict(nav="scene", scene="briefing", scene_left=150, tabs=dict(x=12, y=84, w=124, h=36, dx=0, dy=48), top=76, font="Bahnschrift", NAVY="#4B4A3A", TEAL="#8E2F23", ACCENT="#5B6B4A", INK="#24231B", MUTED="#6A6753", BG="#E4E0CF", CARD="#F8F6EC",
                     EDGE="#BDB696", nav_text="#2B2A20", nav_active_text="#F8F6EC", radius=1, border=1, dark=False, title_card=False, top_slicers=False,
                     callout="INK", heat=("#F8F6EC", "#E3BFA9", "#C77A66"), heat_text="ink", donut_bottom=True,
                     series=["#8E2F23", "#5B6B4A", "#C29A3A", "#3F5E73", "#8C825B", "#6B4A5E", "#B8693D", "#2B2A20"]),
    # a fire engine from the side: a ladder with a cat, a chequered line, the pages as lockers (animal rescues)
    "brigade": dict(nav="scene", scene="brigade", tabs=dict(x=16, y=71, w=170, h=36, dx=179.6, dy=0), top=128, NAVY="#1B1D22", TEAL="#C8202B", ACCENT="#1F4E9E", INK="#1B1D22", MUTED="#66707A", BG="#ECEEF1", CARD="#FFFFFF",
                    EDGE="#D2D8DE", nav_text="#1B1D22", nav_active_text="#1B1D22", radius=5, border=1, dark=False, title_card=False, top_slicers=False,
                    callout="TEAL", heat=("#FFFFFF", "#F7C9C4", "#E77F78"), heat_text="ink", donut_bottom=True,
                    series=["#C8202B", "#1F4E9E", "#F0B400", "#5C6B78", "#2A9D8F", "#E8743B", "#8C6BB1", "#A9B4BE"]),
    # the Himalaya before sunrise: snow peaks and prayer flags as pages, a dark page (climbing)
    "summit": dict(nav="scene", scene="summit", tabs=dict(x=20, y=72, w=160, h=36, dx=180, dy=0), nav_text="#0B1530", nav_texts=["#FFFFFF", "#0B1530", "#FFFFFF", "#FFFFFF", "#0B1530", "#FFFFFF", "#0B1530"], nav_active_text="#0B1530", top=130, NAVY="#0A1124", TEAL="#6FB7FF", ACCENT="#FF9F43",
                   INK="#EEF3FF", MUTED="#A9B8DA", BG="#0F1830", CARD="#182443", EDGE="#2D3C66", radius=6, border=1, dark=True, title_card=False, top_slicers=False,
                   callout="TEAL", heat=("#182443", "#2C4A86", "#3F74C4"), heat_text="ink", donut_bottom=True,
                   series=["#6FB7FF", "#FF9F43", "#F25F5C", "#4CC38A", "#F2D04B", "#B79CF2", "#E8EDF8", "#7C8DB5"]),
    # a Paris boulevard: roofs, the tower and a row of trees whose crowns are the pages (street trees)
    "boulevard": dict(nav="scene", scene="boulevard", tabs=dict(x=22, y=58, w=150, h=40, dx=181, dy=0), tab_low=True, top=130, font="Georgia", NAVY="#2C3A2B", TEAL="#4E8A4A", ACCENT="#D9772B", INK="#27301F", MUTED="#6E7160", BG="#F4EDDF", CARD="#FFFCF5",
                      EDGE="#DCCFB5", nav_text="#FFFFFF", nav_active_text="#FFFFFF", radius=8, border=1, dark=False, title_card=False, top_slicers=False,
                      callout="TEAL", heat=("#FFFCF5", "#CFE3BF", "#86B878"), heat_text="ink", donut_bottom=True,
                      series=["#4E8A4A", "#D9772B", "#7C8A97", "#C9A227", "#8C4A3C", "#3E8E9E", "#A9C48F", "#7B5E8C"]),
    # a family tree on old paper: a branch with leaves and the pages on wooden name plates (surnames)
    "lineage": dict(nav="scene", scene="lineage", tabs=dict(x=22, y=70, w=164, h=34, dx=177, dy=0), top=130, font="Georgia", NAVY="#4A3422", TEAL="#7A4E2B", ACCENT="#B5482F", INK="#33261A", MUTED="#7C6A55", BG="#F3E9D6", CARD="#FFFBF1",
                    EDGE="#DCCBAA", nav_text="#4A3422", nav_active_text="#FFF6E0", radius=6, border=1, dark=False, title_card=False, top_slicers=False,
                    callout="TEAL", heat=("#FFFBF1", "#E9CFA0", "#C9985A"), heat_text="ink", donut_bottom=True,
                    series=["#7A4E2B", "#5F7F3F", "#B5482F", "#D3A03C", "#3F6E74", "#8C5A7A", "#A9B77F", "#9A8D7C"]),
    # a scrapyard: stacks of crushed cars and the pages as British rear number plates (cars that disappear)
    "scrapyard": dict(nav="scene", scene="scrapyard", tabs=dict(x=22, y=74, w=160, h=36, dx=177, dy=0), top=130, font="Bahnschrift", NAVY="#23272B", TEAL="#B4531F", ACCENT="#2F6F9F", INK="#22262A", MUTED="#697178", BG="#E4E3DE", CARD="#FBFAF7",
                      EDGE="#C9C7BF", nav_text="#15171A", nav_active_text="#15171A", radius=4, border=1, dark=False, title_card=False, top_slicers=False,
                      callout="TEAL", heat=("#FBFAF7", "#F0C39A", "#DB8A4E"), heat_text="ink", donut_bottom=True,
                      series=["#B4531F", "#2F6F9F", "#E0A526", "#5C7F5A", "#7B8790", "#8E3B46", "#6FA8B8", "#4A4F55"]),
    # a dark gym: a loaded barbell whose plates are the pages (powerlifting)
    "barbell": dict(nav="scene", scene="barbell", tabs=dict(x=60, y=62, w=150, h=46, dx=167, dy=0), top=130, font="Bahnschrift", NAVY="#0E0F12", TEAL="#FFC629", ACCENT="#E5383B", INK="#F3F3F0", MUTED="#A3A6AD", BG="#17191D", CARD="#22252B",
                    EDGE="#3A3E47", nav_text="#FFFFFF", nav_texts=["#FFFFFF", "#FFFFFF", "#15171A", "#FFFFFF", "#15171A", "#FFFFFF", "#FFFFFF"], nav_active_text="#15171A", radius=4, border=1, dark=True, title_card=False, top_slicers=False,
                    callout="TEAL", heat=("#22252B", "#6B5317", "#A87C12"), heat_text="ink", donut_bottom=True,
                    series=["#FFC629", "#4D9DE0", "#E5383B", "#3BB273", "#C9CCD3", "#B07BE0", "#F2894B", "#6F7682"]),
    # a coast at night: a lighthouse whose beam falls on the open page (lighthouses)
    "beacon": dict(nav="scene", scene="beacon", tabs=dict(x=150, y=72, w=148, h=36, dx=158, dy=0), top=130, font="Georgia", NAVY="#0B1A33", TEAL="#F4C95D", ACCENT="#E4572E", INK="#EEF2F8", MUTED="#9FB0C9", BG="#0F2140", CARD="#17305A",
                  EDGE="#2B4A7C", nav_text="#C9D6EA", nav_active_text="#0B1A33", radius=6, border=1, dark=True, title_card=False, top_slicers=False, 
                  callout="TEAL", heat=('#17305A', '#6B6438', '#A8893A'), heat_text="ink", donut_bottom=True,
                  series=['#F4C95D', '#E4572E', '#5BC0BE', '#C9D6EA', '#8E7DBE', '#7FB069', '#3F88C5', '#D9A48F']),
    # a city at dusk: every page is a tower with lit windows (skyscrapers)
    "highrise": dict(nav="scene", scene="highrise", tabs=dict(x=22, y=60, w=150, h=58, dx=178, dy=0), top=130, font="Bahnschrift", NAVY="#1E1B3A", TEAL="#D9572B", ACCENT="#3C6E9F", INK="#25223B", MUTED="#74708C", BG="#F3EFF4", CARD="#FFFFFF",
                  EDGE="#D9D2E0", nav_text="#F6E7C1", nav_active_text="#25223B", radius=6, border=1, dark=False, title_card=False, top_slicers=False, tab_low=True,
                  callout="TEAL", heat=('#FFFFFF', '#F6CDB0', '#E88F5F'), heat_text="ink", donut_bottom=True,
                  series=['#D9572B', '#3C6E9F', '#E3A72F', '#6C5B9E', '#4E9E86', '#B2476B', '#8FA3B8', '#4B4866']),
    # the great wave: the pages ride on its foam (tsunamis and eruptions)
    "tidal": dict(nav="scene", scene="tidal", tabs=dict(x=22, y=68, w=158, h=36, dx=177, dy=0), top=130, font="Georgia", NAVY="#12355B", TEAL="#1B6CA8", ACCENT="#D1495B", INK="#17293D", MUTED="#61748A", BG="#EEF3F2", CARD="#FFFFFF",
                  EDGE="#C8D8DD", nav_text="#12355B", nav_active_text="#FFFFFF", radius=10, border=1, dark=False, title_card=False, top_slicers=False, 
                  callout="TEAL", heat=('#FFFFFF', '#A9CFE3', '#5E9FC6'), heat_text="ink", donut_bottom=True,
                  series=['#1B6CA8', '#D1495B', '#EDAE49', '#2E8B7F', '#7A5C8E', '#8DA9BD', '#C97B4A', '#30496B']),
    # a night sky with fireballs: each page a glowing head with a tail (bolides)
    "bolide": dict(nav="scene", scene="bolide", tabs=dict(x=42, y=66, w=140, h=38, dx=176, dy=0), top=130, font="Bahnschrift", NAVY="#070B1A", TEAL="#FF9A3C", ACCENT="#6EC5FF", INK="#F2F0EA", MUTED="#9AA3BD", BG="#0B1126", CARD="#141C38",
                  EDGE="#2A3560", nav_text="#D7DCEC", nav_active_text="#1A0F05", radius=8, border=1, dark=True, title_card=False, top_slicers=False, 
                  callout="TEAL", heat=('#141C38', '#6A4320', '#A8641F'), heat_text="ink", donut_bottom=True,
                  series=['#FF9A3C', '#6EC5FF', '#FF5D5D', '#B9A7FF', '#7DDBA3', '#FFE08A', '#8C97B8', '#E78AC3']),
    # a film clapper: black slate, striped arm, the pages written in chalk boxes (film locations)
    "clapper": dict(nav="scene", scene="clapper", tabs=dict(x=22, y=72, w=160, h=36, dx=177, dy=0), top=130, font="Bahnschrift", NAVY="#17181B", TEAL="#C8102E", ACCENT="#1F6F78", INK="#1C1D20", MUTED="#6D6E73", BG="#F1F0EC", CARD="#FFFFFF",
                  EDGE="#D5D3CC", nav_text="#F2F2EE", nav_active_text="#17181B", radius=3, border=1, dark=False, title_card=False, top_slicers=False, 
                  callout="TEAL", heat=('#FFFFFF', '#F3C1C8', '#DE7A89'), heat_text="ink", donut_bottom=True,
                  series=['#C8102E', '#1F6F78', '#E0A030', '#4F5D75', '#8A5A83', '#6C9A5B', '#9A9C9F', '#2D3142']),
    # a scramble crossing seen from above: the white stripes are the pages (pedestrians)
    "crossing": dict(nav="scene", scene="crossing", tabs=dict(x=22, y=62, w=160, h=46, dx=177, dy=0), top=130, font="Bahnschrift", NAVY="#33363B", TEAL="#0C7C59", ACCENT="#F26419", INK="#23262A", MUTED="#6B7077", BG="#EDEEEC", CARD="#FFFFFF",
                  EDGE="#CFD2D1", nav_text="#33363B", nav_active_text="#FFFFFF", radius=2, border=1, dark=False, title_card=False, top_slicers=False, 
                  callout="TEAL", heat=('#FFFFFF', '#A8DBC8', '#55B391'), heat_text="ink", donut_bottom=True,
                  series=['#0C7C59', '#F26419', '#2F6690', '#F6AE2D', '#86629C', '#7C8A8F', '#C44536', '#94C595']),
    # a library: the pages are the spines of big books on a shelf (loans)
    "bookcase": dict(nav="scene", scene="bookcase", tabs=dict(x=22, y=58, w=150, h=56, dx=177, dy=0), top=130, font="Georgia", NAVY="#3B2417", TEAL="#8C2F39", ACCENT="#2F6B5E", INK="#2B2019", MUTED="#7A6A5B", BG="#F5EFE6", CARD="#FFFDF8",
                  EDGE="#DDD0BD", nav_text="#FFF6E3", nav_active_text="#3B2417", radius=6, border=1, dark=False, title_card=False, top_slicers=False, tab_low=True,
                  callout="TEAL", heat=('#FFFDF8', '#F0CDB5', '#D9946F'), heat_text="ink", donut_bottom=True,
                  series=['#8C2F39', '#2F6B5E', '#C98A2B', '#355C7D', '#7B5E7B', '#9BAA6B', '#B0603A', '#8D8579']),
    # a shelter: paw prints lead past the pens, which are the pages (animals that wait for a home)
    "shelter": dict(nav="scene", scene="shelter", tabs=dict(x=22, y=68, w=158, h=42, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#23504C", TEAL="#E07A3F", ACCENT="#2C7A73", INK="#22322F", MUTED="#667A76", BG="#F0F5F1", CARD="#FFFFFF",
                  EDGE="#CADAD3", nav_text="#23504C", nav_active_text="#FFFFFF", radius=12, border=1, dark=False, title_card=False, top_slicers=False, 
                  callout="TEAL", heat=('#FFFFFF', '#F8D3BB', '#EBA078'), heat_text="ink", donut_bottom=True,
                  series=['#E07A3F', '#2C7A73', '#E9B44C', '#5D7FA3', '#B25D75', '#8FB08C', '#8A7F78', '#3F5F5B']),
    # a menu board in chalk with a checked tablecloth: the pages are the courses (food hygiene)
    "menuboard": dict(nav="scene", scene="menuboard", tabs=dict(x=22, y=68, w=158, h=36, dx=177, dy=0), top=130, font="Trebuchet MS", NAVY="#1F2A26", TEAL="#8FD694", ACCENT="#FFB84D", INK="#F4F2EA", MUTED="#A8B5AC", BG="#25322D", CARD="#2F3E38",
                  EDGE="#48594F", nav_text="#E9E6DA", nav_active_text="#1F2A26", radius=4, border=1, dark=True, title_card=False, top_slicers=False, 
                  callout="TEAL", heat=('#2F3E38', '#4A7350', '#63965F'), heat_text="ink", donut_bottom=True,
                  series=['#8FD694', '#FFB84D', '#FF7B6B', '#7CC6E8', '#E8E3D0', '#C9A0DC', '#B9C46A', '#93A39A']),
    # warm white with a burgundy rail on the right-hand side
    "bordeaux": dict(nav="right", nav_w=180, NAVY="#4A1424", TEAL="#8C2740", ACCENT="#C9A227", INK="#2B1A1F", MUTED="#7A6168", BG="#F6F1EE", CARD="#FFFFFF",
                     EDGE="#E6D9D4", nav_text="#E8CDD3", nav_active_text="#4A1424", radius=10, border=1, dark=False, title_card=False, top_slicers=False,
                     callout="TEAL", heat=("#FBF3F0", "#D89AA8", "#8C2740"),
                     series=["#8C2740", "#C9A227", "#5E7F6B", "#D98E73", "#4A1424", "#9DB4A4", "#E3C770", "#B86B7E"]),
}
for _n in (f.stem for f in sorted((Path(__file__).resolve().parent / "styles").glob("[a-z]*.py"))):          # one file per style
    try:
        STYLES[_n] = dict(importlib.import_module(f"styles.{_n}").STYLE, nav="scene", scene=_n)
    except Exception as e:
        print(f"WARN style {_n} not loaded: {e}")
STYLE = dict(STYLES["clean"])
NAVY = TEAL = ACCENT = INK = MUTED = BG = CARD = EDGE = ""
STYLE_NAME = "clean"
CUSTOM_THEME = "pbigen_clean.json"


IMAGES = []            # the picture files (in the --assets folder) that the report uses, filled by v_image and the page background
ASSET_DIR = None


def png_size(path):
    """Width and height of a PNG file, read from its header."""
    import struct
    with open(path, "rb") as fh:
        head = fh.read(24)
    return struct.unpack(">II", head[16:24])


def resource(name):
    if name not in IMAGES:
        IMAGES.append(name)
    return {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": name}}}


def apply_style(name):
    """Make `name` the active style: the colours are module globals that the visual builders read."""
    global NAVY, TEAL, ACCENT, INK, MUTED, BG, CARD, EDGE, STYLE, STYLE_NAME, CUSTOM_THEME, NAV_W, CX, CW
    STYLE_NAME, STYLE = name, dict(STYLES[name])
    NAVY, TEAL, ACCENT, INK, MUTED, BG, CARD, EDGE = (STYLE[k] for k in ("NAVY", "TEAL", "ACCENT", "INK", "MUTED", "BG", "CARD", "EDGE"))
    CUSTOM_THEME = f"pbigen_{name}.json"
    NAV_W = STYLE.get("nav_w", 0)
    STYLE.setdefault("top", 64), STYLE.setdefault("bottom", 708), STYLE.setdefault("font", "Segoe UI"), STYLE.setdefault("side", STYLE["NAVY"])
    CX = NAV_W + 28 if STYLE["nav"] == "float" else NAV_W + 16 if STYLE["nav"] in ("left", "split", "rail", "mini", "app", "dash") else 16
    CW = {"left": 1280 - CX - 24, "right": 1280 - NAV_W - 32, "split": 1280 - CX - 16, "rail": 1280 - CX - 16, "float": 1280 - CX - 16, "mini": 1280 - CX - 16, "app": 1280 - CX - 12, "dash": 1280 - CX - 16, "art": 1280 - CX - 150}.get(STYLE["nav"], 1280 - 32)
    if STYLE.get("scene_left"):              # a scene with its tabs in a column on the left
        CX = STYLE["scene_left"] + 14
        CW = 1280 - CX - 14


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def tx(text):
    return lit("'" + text.replace("'", "''") + "'")


def flag(x):
    return lit("true" if x else "false")


def num(x, suffix="D"):
    return lit(f"{x}{suffix}")


def solid(hex_color):
    return {"solid": {"color": lit("'" + hex_color + "'")}}


def container(page, key, x, y, w, h, z, visual, hidden=False, scale=None):
    k = K if scale is None else scale
    c = {"$schema": f"{SCHEMA}/visualContainer/{V_VISUAL}/schema.json", "name": oid(page, key),
         "position": {"x": round(x * k, 1), "y": round(y * k, 1), "z": z, "height": round(h * k, 1), "width": round(w * k, 1), "tabOrder": z},
         "visual": visual}
    if hidden:
        c["isHidden"] = True
    return c


def card_objects(title=None):
    """A white card with a thin border and rounded corners, and a small bold title (or none)."""
    flat = STYLE.get("flat")                 # an art style: charts sit straight on the picture of the page
    o = {"background": [{"properties": {"show": flag(not flat), "color": solid(CARD), "transparency": num(0)}}],
         "border": [{"properties": {"show": flag(STYLE["border"] > 0 and not flat), "color": solid(EDGE), "radius": num(STYLE["radius"]), "width": num(max(STYLE["border"], 1))}}],
         "subTitle": [{"properties": {"show": flag(False)}}]}
    o["title"] = [{"properties": {"show": flag(True), "text": tx(title), "fontColor": solid(INK), "fontSize": num(12), "bold": flag(True)}}] if title \
        else [{"properties": {"show": flag(False)}}]
    return o


def chart_objects(kind):
    """Quiet charts: no gridlines, no value axis when the bars carry labels, no legend unless the chart needs one; text in the style's colours."""
    off, on = flag(False), flag(True)
    txt = {"labelColor": solid(MUTED)}
    cat = {"showAxisTitle": off, "gridlineShow": off, "axisType": tx("Categorical"), **txt}          # numeric categories (hours, ids) stay categories
    lab = {"show": on, "color": solid(INK)}
    if kind in ("clusteredBarChart", "clusteredColumnChart"):
        return {"valueAxis": [{"properties": {"show": off, "gridlineShow": off, **txt}}], "categoryAxis": [{"properties": cat}],
                "labels": [{"properties": lab}], "legend": [{"properties": {"show": off}}]}
    if kind in ("lineChart", "areaChart"):
        return {"valueAxis": [{"properties": {"gridlineShow": off, "showAxisTitle": off, **txt}}], "categoryAxis": [{"properties": cat}],
                "legend": [{"properties": {"show": off}}]}
    if kind == "scatterChart":
        return {"legend": [{"properties": {"show": off}}], "valueAxis": [{"properties": {"gridlineShow": off, **txt}}],
                "categoryAxis": [{"properties": {"gridlineShow": off, **txt}}], "categoryLabels": [{"properties": {"show": on, "color": solid(INK)}}]}
    if kind == "treemap":
        return {"legend": [{"properties": {"show": off}}], "labels": [{"properties": lab}]}
    if kind == "donutChart":
        return {"legend": [{"properties": {"show": on, "labelColor": solid(MUTED)}}], "labels": [{"properties": lab}]}
    return {}


def mix(a, b, t):
    """The colour that is `t` of the way from a to b."""
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02X}" for i in (1, 3, 5))


def card_text():
    """The caption of a card in the muted colour of the style, and no outline of its own (scene styles)."""
    one = {"selector": {"id": "default"}}
    return {"label": [{"properties": {"fontColor": solid(MUTED)}, **one}], "outline": [{"properties": {"show": flag(False)}, **one}]} if STYLE.get("scene") else {}


def fill_widths(table, names, measures, w, size):
    """Column widths that fill a table of width w (grid units): number columns by the length of their heading, the other text columns by a guess, the first column takes what is left."""
    guess = {"Year": 60, "Age": 60, "Kind": 90, "Date": 120, "Breach_date": 125, "Added": 110, "Danger_since": 120, "Federation": 190, "Region": 235, "Source_kind": 235, "Address": 330, "District": 125, "Tree": 110, "Neighbourhood": 230, "Borough": 110}
    px = {m: min(max(len(m) * size * 0.78 + 26, 90), 190) for m in measures}
    px.update({n: guess.get(n, 150) for n in names[1:]})
    room = w * K - 46
    if sum(px.values()) > room - 110:            # too many columns: narrow them all, so that the table does not scroll sideways
        px = {n: v * (room - 110) / sum(px.values()) for n, v in px.items()}
    px[names[0]] = room - sum(px.values())
    return [{"properties": {"value": num(round(v))}, "selector": {"metadata": f"{table}.{n}"}} for n, v in px.items()]


def grid_objects(size=None):
    """Colours for tables and matrices (on a dark card the default white cells would be wrong); `size` is an optional font size in points."""
    scene = STYLE.get("scene") and not STYLE["dark"]
    head = {"fontColor": solid(INK), "backColor": solid(NAVY if STYLE["dark"] else mix(CARD, EDGE, 0.45) if scene else "#EEF2F7"), **({"fontSize": num(size)} if size else {})}
    body = {"fontColor": solid(INK), "backColor": solid(CARD), "fontColorPrimary": solid(INK), "backColorPrimary": solid(CARD),
            "fontColorSecondary": solid(INK), "backColorSecondary": solid(BG if STYLE["dark"] else mix(CARD, EDGE, 0.14) if scene else "#F8FAFC"), **({"fontSize": num(size)} if size else {})}
    return {"columnHeaders": [{"properties": head}], "rowHeaders": [{"properties": {**head, "backColor": solid(CARD)}}], "values": [{"properties": body}],
            "grid": [{"properties": {"gridVertical": flag(False), "gridHorizontalColor": solid(EDGE), "outlineColor": solid(EDGE)}}]}


def tooltip_obj(tip_page):
    return {"visualTooltip": [{"properties": {"show": flag(True), "type": tx("ReportPage"), "section": tx(tip_page)}}]} if tip_page else {}


def v_textbox(page, key, x, y, w, h, z, runs, card=False, scale=None):
    font = {"fontFamily": STYLE["font"]} if STYLE["font"] != "Segoe UI" else {}
    paragraphs = []
    for text, style in runs:
        style = dict(style) if style else None
        align = style.pop("_align", None) if style else None
        para = {"textRuns": [{"value": text, **({"textStyle": {**font, **style}} if style else {})}]}
        if align:
            para["horizontalTextAlignment"] = align
        paragraphs.append(para)
    v = {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": paragraphs}}]}, "drillFilterOtherVisuals": True}
    if card:
        v["visualContainerObjects"] = card_objects()
    return container(page, key, x, y, w, h, z, v, scale=scale)


def v_shape(page, key, x, y, w, h, z, fill, hidden=False, border=False, radius=0, shape="rectangle"):
    if h <= 8 and shape == "rectangle" and not radius and not border:         # a rule: an empty text box with a background colour
        v = {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": ""}]}]}}]},
             "visualContainerObjects": {"background": [{"properties": {"show": flag(True), "color": solid(fill), "transparency": num(0)}}], "border": [{"properties": {"show": flag(False)}}],
                                        "padding": [{"properties": {"top": num(0, "L"), "bottom": num(0, "L"), "left": num(0, "L"), "right": num(0, "L")}}]},
             "drillFilterOtherVisuals": True}
        return container(page, key, x, y, w, h, z, v, hidden=hidden)
    v = {"visualType": "basicShape",
         "objects": {"general": [{"properties": {"shapeType": tx(shape)}}],
                     "fill": [{"properties": {"show": flag(True), "fillColor": solid(fill)}}],
                     "line": [{"properties": {"show": flag(border), "lineColor": solid(EDGE), "weight": num(1)}}],
                     "rotation": [{"properties": {"shapeAngle": num(0)}}]},
         "visualContainerObjects": {"background": [{"properties": {"show": flag(False)}}], "border": [{"properties": {"show": flag(False)}}],
                                    "padding": [{"properties": {"top": num(0, "L"), "bottom": num(0, "L"), "left": num(0, "L"), "right": num(0, "L")}}]},
         "drillFilterOtherVisuals": True}
    if radius:
        v["objects"]["general"][0]["properties"]["roundEdge"] = num(radius, "L")
    return container(page, key, x, y, w, h, z, v, hidden=hidden)


def v_button(page, key, x, y, w, h, z, label, action, fill=None, text_color="#FFFFFF", size=11, bold=False, hidden=False):
    """A text button: a text box (with an optional coloured background) that carries the click action itself.
    action = ('page', page_name) or ('bookmark', bookmark_name)."""
    kind, target = action
    link = {"show": flag(True), "type": tx("PageNavigation" if kind == "page" else "Bookmark")}
    link["navigationSection" if kind == "page" else "bookmark"] = tx(target)
    style = {"fontSize": f"{size}pt", "color": text_color, **({"fontWeight": "bold"} if bold else {}), **({"fontFamily": STYLE["font"]} if STYLE["font"] != "Segoe UI" else {})}
    bg = ({"show": flag(True), "color": solid(fill), "transparency": num(0)} if fill else {"show": flag(False)})
    v = {"visualType": "textbox",
         "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": label, "textStyle": style}], "horizontalTextAlignment": "center"}]}}]},
         "visualContainerObjects": {"background": [{"properties": bg}], "border": [{"properties": {"show": flag(False)}}],
                                    "padding": [{"properties": {"top": num(max(round(h * K / 2 - size * 1.4), 2), "L")}}],
                                    "visualLink": [{"properties": link}]},
         "drillFilterOtherVisuals": True}
    return [container(page, key, x, y, w, h, z, v, hidden=hidden)]


def v_image(page, key, x, y, w, h, z, name, action=None, alt=""):
    """A picture from the assets folder; with action = ('page', page_name) a click on it opens that page."""
    vco = {"title": [{"properties": {"show": flag(False)}}], "subTitle": [{"properties": {"show": flag(False)}}], "background": [{"properties": {"show": flag(False)}}],
           "border": [{"properties": {"show": flag(False)}}], **({"general": [{"properties": {"altText": tx(alt)}}]} if alt else {})}
    if action:
        vco["visualLink"] = [{"properties": {"show": flag(True), "type": tx("PageNavigation"), "navigationSection": tx(action[1])}}]
    v = {"visualType": "image", "objects": {"general": [{"properties": {"imageUrl": resource(name)}}], "imageScaling": [{"properties": {"imageScalingType": tx("Fit")}}]},
         "visualContainerObjects": vco, "drillFilterOtherVisuals": True}
    return container(page, key, x, y, w, h, z, v)


def page_background(name):
    """The picture that fills a page."""
    return {"background": [{"properties": {"image": {"image": {"name": lit(f"'{name}'"), "scaling": lit("'Fill'"), "url": resource(name)}}, "transparency": num(0)}}]}


def v_tiles(page, table, col, x, y, w, h, z, tile="#2E2E2E", text="#FFFFFF", size=13):
    """A slicer as a row of dark tiles with a Select all tile at the front."""
    objects = {"header": [{"properties": {"show": flag(False)}}], "general": [{"properties": {"orientation": num(1), "rows": num(1)}}],
               "selection": [{"properties": {"selectAllCheckboxEnabled": flag(True)}}],
               "items": [{"properties": {"fontColor": solid(text), "background": solid(tile), "outline": solid(tile), "fontSize": num(size), "outlineWeight": num(1)}}]}
    v = {"visualType": "slicer", "query": {"queryState": {"Values": {"projections": [proj(fld_col(table, col), table, col, active=True)]}}}, "objects": objects,
         "visualContainerObjects": {"title": [{"properties": {"show": flag(False)}}], "background": [{"properties": {"show": flag(False)}}], "border": [{"properties": {"show": flag(False)}}]},
         "syncGroup": {"groupName": col, "fieldChanges": True, "filterChanges": True}, "drillFilterOtherVisuals": True}
    return container(page, "tiles-" + col, x, y, w, h, z, v)


def v_card(page, table, measure, fmt, x, y, w, h, z, plain=False, prec=False):
    v = {"visualType": "cardVisual",
         "query": {"queryState": {"Data": {"projections": [proj(fld_meas(table, measure), table, measure, fmt)]}},
                   "sortDefinition": {"sort": [{"field": fld_meas(table, measure), "direction": "Descending"}], "isDefaultSort": True}},
         "visualContainerObjects": card_objects(), "drillFilterOtherVisuals": True}
    if plain or prec:                           # no automatic thousands or millions (10,319 and not 10 tys.), or one decimal (3.3 billion and not 3 billion)
        v["objects"] = {"value": [{"properties": {**({"labelDisplayUnits": num(1)} if plain else {}), **({"labelPrecision": num(1)} if prec else {})}}]}
    if STYLE.get("scene"):
        v.setdefault("objects", {}).update(card_text())
    return container(page, "card-" + measure, x, y, w, h, z, v)


def v_kpi(page, table, measure, fmt, trend_field, trend_name, x, y, w, h, z, plain=False, prec=False):
    """A KPI tile: the card, and a small line chart with no axes laid over its lower half (a sparkline)."""
    off = flag(False)
    number = container(page, "kpi-" + measure, x, y, w, h, z, {
        "visualType": "cardVisual",
        "query": {"queryState": {"Data": {"projections": [proj(fld_meas(table, measure), table, measure, fmt)]}}},
        "visualContainerObjects": card_objects(), "drillFilterOtherVisuals": True,
        **({"objects": {"value": [{"properties": {**({"labelDisplayUnits": num(1)} if plain else {}), **({"labelPrecision": num(1)} if prec else {})}}]}} if plain or prec else {})})
    spark = container(page, "spark-" + measure, x + w * 0.4, y + h * 0.36, w * 0.57, h * 0.6, z + 1, {
        "visualType": "lineChart",
        "query": {"queryState": {"Category": {"projections": [proj(trend_field, table, trend_name, active=True)]},
                                 "Y": {"projections": [proj(fld_meas(table, measure), table, measure, fmt)]}},
                  "sortDefinition": {"sort": [{"field": trend_field, "direction": "Ascending"}], "isDefaultSort": True}},
        "objects": {"valueAxis": [{"properties": {"show": off, "gridlineShow": off}}], "categoryAxis": [{"properties": {"show": off}}],
                    "legend": [{"properties": {"show": off}}], "labels": [{"properties": {"show": off}}]},
        "visualContainerObjects": {"title": [{"properties": {"show": off}}], "subTitle": [{"properties": {"show": off}}],
                                   "background": [{"properties": {"show": off}}], "border": [{"properties": {"show": off}}]},
        "drillFilterOtherVisuals": True})
    return [number, spark]


def v_slicer(page, table, col, label, x, y, w, h, z, dropdown=True, hidden=False, boxed=False):
    objects = {"header": [{"properties": {"show": flag(False)}}]}
    if dropdown:
        objects["data"] = [{"properties": {"mode": tx("Dropdown")}}]
    if not dropdown and (STYLE["dark"] or STYLE.get("panel_dark")):
        objects["items"] = [{"properties": {"fontColor": solid("#FFFFFF" if STYLE.get("panel_dark") else INK)}}]
    if boxed:     # a dropdown in a filled box (dark styles)
        objects["items"] = [{"properties": {"fontColor": solid(INK), "background": solid(CARD), "outline": solid(EDGE)}}]
    v = {"visualType": "slicer",
         "query": {"queryState": {"Values": {"projections": [proj(fld_col(table, col), table, col, active=True)]}}},
         "objects": objects,
         "visualContainerObjects": {"title": [{"properties": {"show": flag(True), "text": tx(label), "fontColor": solid("#CFE6EA" if (STYLE.get("panel_dark") and not dropdown) else MUTED), "fontSize": num(10)}}],
                                    "background": [{"properties": {"show": flag(boxed), "color": solid(CARD), "transparency": num(0)}}],
                                    "border": [{"properties": {"show": flag(boxed), "color": solid(EDGE), "radius": num(STYLE["radius"] // 2), "width": num(1)}}]},
         "syncGroup": {"groupName": col, "fieldChanges": True, "filterChanges": True},
         "drillFilterOtherVisuals": True}
    return container(page, "slicer-" + col, x, y, w, h, z, v, hidden=hidden)


def v_chart(page, kind, table, cat_field, cat_name, measure, fmt, title, x, y, w, h, z, sort_by_measure=True, tip=None):
    q = {"queryState": {"Category": {"projections": [proj(cat_field, table, cat_name, active=True)]},
                        "Y": {"projections": [proj(fld_meas(table, measure), table, measure, fmt)]}}}
    q["sortDefinition"] = {"sort": [{"field": fld_meas(table, measure) if sort_by_measure else cat_field,
                                     "direction": "Descending" if sort_by_measure else "Ascending"}], "isDefaultSort": True}
    vco = card_objects(title)
    vco.update(tooltip_obj(tip))
    v = {"visualType": kind, "query": q, "objects": chart_objects(kind), "visualContainerObjects": vco, "drillFilterOtherVisuals": True}
    if not v["objects"]:
        del v["objects"]
    return container(page, f"{kind}-{cat_name}-{measure}", x, y, w, h, z, v)


def v_treemap(page, table, cat_field, cat_name, measure, fmt, title, x, y, w, h, z, tip=None, units=None):
    vco = card_objects(title)
    vco.update(tooltip_obj(tip))
    v = {"visualType": "treemap",
         "query": {"queryState": {"Group": {"projections": [proj(cat_field, table, cat_name, active=True)]},
                                  "Values": {"projections": [proj(fld_meas(table, measure), table, measure, fmt)]}}},
         "objects": chart_objects("treemap"), "visualContainerObjects": vco, "drillFilterOtherVisuals": True}
    if units:                                      # labels in full (1,234 and not 1 tys.)
        v["objects"].setdefault("labels", [{"properties": {}}])[0]["properties"]["labelDisplayUnits"] = num(units)
    return container(page, f"treemap-{cat_name}-{measure}", x, y, w, h, z, v)


def v_scatter(page, table, cat_field, cat_name, x_meas, y_meas, size_meas, fmts, title, x, y, w, h, z, tip=None):
    vco = card_objects(title)
    vco.update(tooltip_obj(tip))
    v = {"visualType": "scatterChart",
         "query": {"queryState": {"Category": {"projections": [proj(cat_field, table, cat_name, active=True)]},
                                  "X": {"projections": [proj(fld_meas(table, x_meas), table, x_meas, fmts[x_meas], active=True)]},
                                  "Y": {"projections": [proj(fld_meas(table, y_meas), table, y_meas, fmts[y_meas], active=True)]},
                                  "Size": {"projections": [proj(fld_meas(table, size_meas), table, size_meas, fmts[size_meas])]}}},
         "objects": chart_objects("scatterChart"), "visualContainerObjects": vco, "drillFilterOtherVisuals": True}
    return container(page, f"scatter-{cat_name}-{x_meas}-{y_meas}", x, y, w, h, z, v)


def v_matrix(page, table, rows, columns, measures, fmts, title, x, y, w, h, z):
    state = {"Rows": {"projections": [proj(fld_col(table, c), table, c, active=True) for c in rows]},
             "Values": {"projections": [proj(fld_meas(table, m), table, m, fmts[m]) for m in measures]}}
    if columns:
        state["Columns"] = {"projections": [proj(fld_col(table, c), table, c, active=True) for c in columns]}
    v = {"visualType": "pivotTable", "query": {"queryState": state}, "objects": grid_objects(), "visualContainerObjects": card_objects(title), "drillFilterOtherVisuals": True}
    return container(page, f"matrix-{'-'.join(rows)}-{'-'.join(columns)}", x, y, w, h, z, v)


def v_table(page, table, columns, extra_measures, title, x, y, w, h, z):
    projections = [proj(fld_col(table, c), table, c) for c in columns] + [proj(fld_meas(table, m), table, m) for m in extra_measures]
    v = {"visualType": "tableEx", "query": {"queryState": {"Values": {"projections": projections}}}, "objects": grid_objects(),
         "visualContainerObjects": card_objects(title), "drillFilterOtherVisuals": True}
    return container(page, "table-" + title, x, y, w, h, z, v)


def map_ramp():
    """The colour ramp of a filled map: from the middle to the strong end of the style's heat colours."""
    lo, mid, hi = STYLE["heat"]
    return {"linearGradient2": {"min": {"color": {"Literal": {"Value": "'" + mid + "'"}}}, "max": {"color": {"Literal": {"Value": "'" + hi + "'"}}},
                                "nullColoringStrategy": {"strategy": {"Literal": {"Value": "'noColor'"}}}}}


def kind_objects(kind, legend=False, axis=None, units=None, categorical=True):
    """Formatting for the chart types the layouts add (combo, stacked area, ribbon, funnel, waterfall, gauge, 100% stacked, pie, multi-row card)."""
    off, on = flag(False), flag(True)
    txt = {"labelColor": solid(MUTED)}
    lab = {"show": on, "color": solid(INK)}
    leg = [{"properties": {"show": flag(legend), "position": tx("Top"), "labelColor": solid(MUTED)}}]
    cat = {"showAxisTitle": off, "gridlineShow": off, **txt}
    val = {"showAxisTitle": off, "gridlineShow": off, **txt}
    if kind in ("hundredPercentStackedBarChart", "hundredPercentStackedColumnChart", "clusteredColumnChart", "clusteredBarChart", "barChart", "columnChart"):
        return {"categoryAxis": [{"properties": {**cat, "axisType": tx("Categorical")}}], "valueAxis": [{"properties": {**val, "show": off}}],
                "labels": [{"properties": lab}], "legend": leg}
    if kind in ("lineChart", "areaChart", "stackedAreaChart", "hundredPercentStackedAreaChart", "ribbonChart", "lineClusteredColumnComboChart"):
        return {"categoryAxis": [{"properties": {**cat, "axisType": tx("Categorical")} if kind in ("ribbonChart",) or (categorical and kind in ("lineChart", "areaChart", "stackedAreaChart", "hundredPercentStackedAreaChart")) else cat}],
                "valueAxis": [{"properties": val}], "legend": leg}
    on_bar = {"show": on, "color": solid(NAVY if STYLE["dark"] else "#FFFFFF"), **({"labelDisplayUnits": num(units)} if units else {})}      # labels sit on the bars
    if kind == "funnel":
        return {"labels": [{"properties": on_bar}], "legend": leg}
    if kind == "waterfallChart":
        return {"categoryAxis": [{"properties": cat}], "valueAxis": [{"properties": {**val, "show": off}}], "labels": [{"properties": {**lab, **({"labelDisplayUnits": num(units)} if units else {})}}], "legend": leg}
    if kind == "gauge":
        o = {"labels": [{"properties": {"color": solid(INK)}}], "calloutValue": [{"properties": {"color": solid(INK)}}]}
        if axis:
            o["axis"] = [{"properties": {"min": num(axis[0]), "max": num(axis[1])}}]
        return o
    if kind == "filledMap":
        return {"legend": [{"properties": {"show": off}}], "dataPoint": [{"properties": {"fillRule": map_ramp()}}]}
    if kind == "map":
        return {"legend": leg}
    if kind == "pieChart":
        return {"legend": [{"properties": {"show": on, "position": tx("Right"), "labelColor": solid(MUTED)}}], "labels": [{"properties": lab}]}
    if kind == "multiRowCard":
        return {"dataLabels": [{"properties": {"color": solid(INK), "fontSize": num(15)}}], "cardTitle": [{"properties": {"color": solid(MUTED), "fontSize": num(9)}}],
                "card": [{"properties": {"barShow": off, "outline": tx("None")}}]}
    o = chart_objects(kind)
    if kind == "scatterChart" and legend:
        o["legend"] = leg
    return o


def filter_config(table, col, values, page, key):
    """A visual-level filter: the column must be one of the values (text or whole numbers)."""
    lit = lambda x: {"Literal": {"Value": f"{x}L" if isinstance(x, int) else "'" + str(x).replace("'", "''") + "'"}}
    return {"filters": [{"name": oid(page, key, "filter"), "field": fld_col(table, col), "type": "Categorical", "howCreated": "User",
                         "filter": {"Version": 2, "From": [{"Name": "t", "Entity": table, "Type": 0}],
                                    "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": col}}],
                                                                    "Values": [[lit(x)] for x in values]}}}]}}]}


def v_gen(page, key, kind, table, roles, fmts, title, x, y, w, h, z, tip=None, sort=None, legend=False, axis=None, units=None, vfilter=None, ranges=None, no_labels=False,
          objects=None, extra=None, colors=None):
    """Any chart: roles = {role: [("c", column) | ("m", measure)]}; sort = ("c" | "m", name, "Ascending" | "Descending")."""
    state = {}
    for role, items in roles.items():
        projs = []
        for typ, name in items:
            if typ == "c" and kind == "scatterChart" and role in ("X", "Y"):
                projs.append({"field": {"Aggregation": {"Expression": fld_col(table, name), "Function": 1}}, "queryRef": f"Average({table}.{name})",
                              "nativeQueryRef": f"Average of {name}", "active": True})
            elif typ == "c":
                projs.append(proj(fld_col(table, name), table, name, active=True))
            else:
                projs.append(proj(fld_meas(table, name), table, name, fmts[name], active=(kind == "scatterChart" and role in ("X", "Y"))))
        state[role] = {"projections": projs}
    q = {"queryState": state}
    if sort:
        typ, name, direction = sort
        q["sortDefinition"] = {"sort": [{"field": fld_col(table, name) if typ == "c" else fld_meas(table, name), "direction": direction}], "isDefaultSort": True}
    vco = card_objects(title)
    vco.update(tooltip_obj(tip))
    v = {"visualType": kind, "query": q, "objects": kind_objects(kind, legend, axis, units, not any(r == "Category" and typ == "c" and name in ("Month", "Date") for r, items in roles.items() for typ, name in items)), "visualContainerObjects": vco, "drillFilterOtherVisuals": True}
    if not v["objects"]:
        del v["objects"]
    if objects is not None:                        # a complete replacement of the formatting
        v["objects"] = objects
    for name_, props_ in (extra or {}).items():    # or single properties added to it
        if name_ in v.get("objects", {}):
            v["objects"][name_][0]["properties"].update(props_)
        else:
            v.setdefault("objects", {})[name_] = [{"properties": props_}]
    if units and "labels" in v.get("objects", {}):    # labels in full (10,319 and not 10 tys.)
        v["objects"]["labels"][0]["properties"]["labelDisplayUnits"] = num(units)
    if kind == "donutChart" and (STYLE["nav"] in ("app", "dash") or STYLE.get("donut_bottom")):      # a wide legend below the ring and percentages only
        v["objects"]["legend"][0]["properties"]["position"] = tx("Bottom")
        v["objects"]["labels"][0]["properties"]["labelStyle"] = tx("Percent of total")
    if colors:                                     # {series label: colour} for the column named in `colors_col` (the Series role)
        col_name, mapping = colors
        v.setdefault("objects", {})["dataPoint"] = [{"properties": {"fill": solid(col)},
                                                     "selector": {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": fld_col(table, col_name),
                                                                                                        "Right": {"Literal": {"Value": "'" + label.replace("'", "''") + "'"}}}}}]}}
                                                    for label, col in mapping.items()]
    if no_labels and kind == "scatterChart":       # a scatter of many points: no labels, no axis titles
        v["objects"]["categoryLabels"][0]["properties"]["show"] = flag(False)
        for axis_name in ("categoryAxis", "valueAxis"):
            v["objects"][axis_name][0]["properties"]["showAxisTitle"] = flag(False)
    if ranges and kind == "scatterChart":          # ((x min, x max), (y min, y max))
        for axis_name, (lo, hi) in zip(("categoryAxis", "valueAxis"), ranges):
            v["objects"][axis_name][0]["properties"].update({"start": num(lo), "end": num(hi)})
    cont = container(page, f"{kind}-{key}", x, y, w, h, z, v)
    if vfilter:             # a visual-level filter: (column, [allowed values])
        cont["filterConfig"] = filter_config(table, vfilter[0], vfilter[1], page, key)
    return cont


def v_heat(page, table, rows_col, cols_col, measure, fmts, title, x, y, w, h, z, color_measure=None, size=12, totals=True, fill=None):
    """A matrix whose cells are shaded by the measure (a heat map); the three colours come from the style."""
    lo, mid, hi = STYLE["heat"]

    def colour(c):
        return {"color": {"Literal": {"Value": "'" + c + "'"}}}
    cm = color_measure or measure
    rule = {"solid": {"color": {"expr": {"FillRule": {"Input": fld_meas(table, cm),
            "FillRule": {"linearGradient3": {"min": colour(lo), "mid": colour(mid), "max": colour(hi),
                                             "nullColoringStrategy": {"strategy": {"Literal": {"Value": "'asZero'"}}}}}}}}}}
    objects = grid_objects(size)
    text = {"solid": {"color": {"expr": {"FillRule": {"Input": fld_meas(table, cm), "FillRule": {"linearGradient2": {
        "min": colour(INK), "max": colour(NAVY if STYLE["dark"] else "#FFFFFF"), "nullColoringStrategy": {"strategy": {"Literal": {"Value": "'asZero'"}}}}}}}}}}
    objects["values"].append({"properties": {"backColor": rule, "fontColor": solid(INK) if STYLE.get("heat_text") == "ink" else text},
                              "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"{table}.{measure}"}})
    if not totals:
        objects["subTotals"] = [{"properties": {"rowSubtotals": flag(False), "columnSubtotals": flag(False)}}]
    if fill:                                 # (rows, columns, width of the row headings): stretch the cells over the card
        nr, nc, first = fill
        objects["columnWidth"] = [{"properties": {"value": num(first)}, "selector": {"metadata": f"{table}.{rows_col}"}},
                                  {"properties": {"value": num(int((w * K - 44 - first) / nc))}, "selector": {"metadata": f"{table}.{measure}"}}]
        objects["grid"][0]["properties"]["rowPadding"] = num(max(0, min(16, int(((h * K - 100) / (nr + 1) - size * 1.95) / 2))))
    state = {"Rows": {"projections": [{**proj(fld_col(table, rows_col), table, rows_col, active=True), **({"displayName": lab(rows_col).capitalize()} if "_" in rows_col else {})}]},
             "Columns": {"projections": [proj(fld_col(table, cols_col), table, cols_col, active=True)]},
             "Values": {"projections": [proj(fld_meas(table, measure), table, measure, fmts[measure])]}}
    v = {"visualType": "pivotTable", "query": {"queryState": state}, "objects": objects, "visualContainerObjects": card_objects(title), "drillFilterOtherVisuals": True}
    return container(page, f"heat-{rows_col}-{cols_col}-{title}", x, y, w, h, z, v)


def v_tilemap(page, table, row_col, col_col, label_measure, color_measure, fmts, title, x, y, w, h, z, size=26, padding=18):
    """A tile-grid map (one square per region, placed on a grid): a matrix of grid rows by grid columns whose cell text is `label_measure` and whose colour follows
    `color_measure`. No map service is involved, so it works in Publish to web."""
    lo, mid, hi = STYLE["heat"]

    def rule(a, b, c3=None):
        pts = {"min": {"color": {"Literal": {"Value": "'" + a + "'"}}}, "max": {"color": {"Literal": {"Value": "'" + b + "'"}}},
               "nullColoringStrategy": {"strategy": {"Literal": {"Value": "'asZero'"}}}}
        kind = "linearGradient2"
        if c3:
            pts["mid"], kind = {"color": {"Literal": {"Value": "'" + c3 + "'"}}}, "linearGradient3"
        return {"solid": {"color": {"expr": {"FillRule": {"Input": fld_meas(table, color_measure), "FillRule": {kind: pts}}}}}}
    selector = {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"{table}.{label_measure}"}
    objects = grid_objects(size)
    hidden = {"fontColor": solid(CARD), "backColor": solid(CARD), "fontSize": num(8)}          # the grid numbers are hidden by painting them in the card colour
    objects["columnHeaders"] = [{"properties": hidden}]
    objects["rowHeaders"] = [{"properties": hidden}]
    objects["subTotals"] = [{"properties": {"rowSubtotals": flag(False), "columnSubtotals": flag(False)}}]
    objects["grid"] = [{"properties": {"gridVertical": flag(False), "gridHorizontal": flag(False), "rowPadding": num(padding), "outlineColor": solid(CARD)}}]
    objects["values"].append({"properties": {"backColor": rule(mid, hi), "fontColor": solid(INK) if STYLE.get("heat_text") == "ink" else rule(INK, NAVY if STYLE["dark"] else "#FFFFFF")}, "selector": selector})
    state = {"Rows": {"projections": [proj(fld_col(table, row_col), table, row_col, active=True)]},
             "Columns": {"projections": [proj(fld_col(table, col_col), table, col_col, active=True)]},
             "Values": {"projections": [proj(fld_meas(table, label_measure), table, label_measure)]}}
    v = {"visualType": "pivotTable", "query": {"queryState": state}, "objects": objects, "visualContainerObjects": card_objects(title), "drillFilterOtherVisuals": True}
    return container(page, f"tilemap-{label_measure}", x, y, w, h, z, v)


def kpi_row(c, pid, vis, nz, names, y=64, h=110, spark=3, plain=(), prec=()):
    """A row of KPI tiles; the first `spark` of them get a trend line when the data has a date."""
    cw = (CW - c.gap * (len(names) - 1)) / len(names)
    for i, name in enumerate(names):
        pos = c.g(i * (cw + c.gap), y, cw, h)
        if c.date and i < spark:
            z = nz()
            nz(), nz()
            vis += v_kpi(pid, c.table, name, c.fmts[name], c.trend_f, "Month", *pos, z, plain=name in plain, prec=name in prec)
        else:
            vis.append(v_card(pid, c.table, name, c.fmts[name], *pos, nz(), plain=name in plain, prec=name in prec))


def layout_pulse(c):
    """For a time series: dims = hour-like axis, weekday-like columns, a segment (series) and a part-of-day band; measures 1 to 5 are the KPIs.
    Pages: Overview (KPIs, combo, gauge, one line per weekday), Rhythm (heat map, waterfall), Weather (stacked area, scatter, ribbon), Seasons."""
    t, f, g, tip, mw, sw = c.table, c.fmts, c.g, c.tip, c.main_w, c.side_w
    hour, wday, seg, band = c.d(0), c.d(1), c.d(2), c.d(3)
    m1, m2, m3, m4, m5 = (c.m(i) for i in range(5))
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [m1, m3, m5, m4, m2])          # averages and shares carry the trend lines; a total would only show gaps in the records
    vis.append(v_gen(pid, "month", "lineClusteredColumnComboChart", t, {"Category": [("c", "Month")], "Y": [("m", m1)], "Y2": [("m", m3)]}, f,
                     f"{m1} (columns) and {m3} (line) by month", *g(0, 186, mw, 232), nz(), tip=tip, legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "gauge", "gauge", t, {"Y": [("m", m1)], "MaxValue": [("m", m4)]}, f, f"{m1} against the busiest hour", *g(mw + c.gap, 186, sw, 232), nz()))
    vis.append(v_gen(pid, "hours", "lineChart", t, {"Category": [("c", hour)], "Series": [("c", wday)], "Y": [("m", m1)]}, f,
                     f"{m1} by {hour}, one line per {wday}", *g(0, 430, mw, 278), nz(), tip=tip, legend=True, sort=("c", hour, "Ascending")))
    vis.append(v_gen(pid, "band", "clusteredColumnChart", t, {"Category": [("c", band)], "Y": [("m", m1)]}, f, f"{m1} by {band}", *g(mw + c.gap, 430, sw, 278), nz(), tip=tip,
                     sort=("c", band, "Ascending")))

    pid, vis, nz = c.new_page("rhythm", f"The weekly rhythm of {m1.lower()}")
    vis.append(v_heat(pid, t, hour, wday, m1, f, f"{m1}: {hour} by {wday}", *g(0, 64, mw, 644), nz()))
    vis.append(v_gen(pid, "wday", "clusteredBarChart", t, {"Category": [("c", wday)], "Y": [("m", m1)]}, f, f"{m1} by {wday}", *g(mw + c.gap, 64, sw, 296), nz(), tip=tip,
                     sort=("c", wday, "Ascending")))
    vis.append(v_gen(pid, "waterfall", "waterfallChart", t, {"Category": [("c", band)], "Y": [("m", m2)]}, f, f"How {m2.lower()} add up across the day", *g(mw + c.gap, 372, sw, 336), nz(), tip=tip,
                     sort=("c", band, "Ascending")))

    pid, vis, nz = c.new_page("weather", f"{m1} and the weather")
    vis.append(v_gen(pid, "area", "hundredPercentStackedColumnChart", t, {"Category": [("c", "Month")], "Series": [("c", seg)], "Y": [("m", c.rows_name)]}, f,
                     f"Share of hours by {seg}, by month", *g(0, 64, mw, 296), nz(), tip=tip, legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "seg", "clusteredBarChart", t, {"Category": [("c", seg)], "Y": [("m", m1)]}, f, f"{m1} by {seg}", *g(mw + c.gap, 64, sw, 296), nz(), tip=tip,
                     sort=("m", m1, "Descending")))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", seg)], "X": [("m", m3)], "Y": [("m", m1)], "Size": [("m", c.rows_name)]}, f,
                     f"{m1} against {m3} by {seg}", *g(0, 372, sw, 336), nz(), tip=tip))
    vis.append(v_gen(pid, "ribbon", "ribbonChart", t, {"Category": [("c", "Year")], "Series": [("c", seg)], "Y": [("m", m2)]}, f,
                     f"Which {seg.lower()} carries the most: {m2.lower()} by year", *g(sw + c.gap, 372, mw, 336), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending")))

    pid, vis, nz = c.new_page("seasons", "Seasons and years")
    vis.append(v_gen(pid, "line", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", m1)]}, f, f"{m1} by month", *g(0, 64, mw, 296), nz(), tip=tip, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "year", "clusteredColumnChart", t, {"Category": [("c", "Year")], "Y": [("m", m1)]}, f, f"{m1} by year", *g(mw + c.gap, 64, sw, 296), nz(), tip=tip,
                     sort=("c", "Year", "Ascending")))
    vis.append(v_gen(pid, "temp", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", m3)]}, f, f"{m3} by month", *g(0, 372, sw, 336), nz(), tip=tip, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "total", "areaChart", t, {"Category": [("c", "Month")], "Y": [("m", c.rows_name)]}, f, f"{c.rows_name} recorded per month (dips are missing records, not quiet roads)",
                     *g(sw + c.gap, 372, mw, 336), nz(), tip=tip, sort=("c", "Month", "Ascending")))


def layout_flow(c):
    """For categories and outcomes: dims = ordered group (age), entry (type), outcome (stage order), topic, gender, race, stay length, then up to four treatment fields;
    measures: 1 rate, 2 and 3 averages, 4 another average, 5 an additive total. Pages: Overview (funnel, 100% stacked), Patients (ribbon, pie), Stay (waterfall), Treatment."""
    t, f, g, tip, mw, sw, gap = c.table, c.fmts, c.g, c.tip, c.main_w, c.side_w, c.gap
    age, adm, ret, dx, gen, race, stay = (c.d(i) for i in range(7))
    tr = [c.d(i) for i in range(7, 11)]
    m1, m2, m3, m4, m5 = (c.m(i) for i in range(5))
    rows = c.rows_name
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [rows, m1, m2, m3, m4])
    w1, w2 = round(CW * 0.34), round(CW * 0.33)
    w3 = CW - w1 - w2 - 2 * gap
    vis.append(v_gen(pid, "dx", "clusteredBarChart", t, {"Category": [("c", dx)], "Y": [("m", m1)]}, f, f"{m1} by {dx}", *g(0, 186, w1, 232), nz(), tip=tip, sort=("m", m1, "Descending")))
    vis.append(v_gen(pid, "funnel", "funnel", t, {"Category": [("c", ret)], "Y": [("m", rows)]}, f, f"{rows} by {ret}", *g(w1 + gap, 186, w2, 232), nz(), tip=tip, sort=("c", ret, "Ascending")))
    vis.append(v_gen(pid, "adm", "donutChart", t, {"Category": [("c", adm)], "Y": [("m", rows)]}, f, f"{rows} by {adm}", *g(w1 + w2 + 2 * gap, 186, w3, 232), nz(), tip=tip,
                     legend=True))
    vis.append(v_gen(pid, "age100", "hundredPercentStackedBarChart", t, {"Category": [("c", age)], "Series": [("c", ret)], "Y": [("m", rows)]}, f,
                     f"{ret} within each {age} group (share)", *g(0, 430, mw, 278), nz(), tip=tip, legend=True, sort=("c", age, "Ascending")))
    vis.append(v_treemap(pid, t, fld_col(t, dx), dx, rows, f[rows], f"{rows} by {dx}", *g(mw + gap, 430, sw, 278), nz(), tip=tip))

    pid, vis, nz = c.new_page("patients", "Who the patients are")
    vis.append(v_gen(pid, "ribbon", "ribbonChart", t, {"Category": [("c", age)], "Series": [("c", dx)], "Y": [("m", rows)]}, f, f"{dx} ranking by {age}", *g(0, 64, mw, 296), nz(), tip=tip,
                     legend=True, sort=("c", age, "Ascending")))
    vis.append(v_gen(pid, "gender", "pieChart", t, {"Category": [("c", gen)], "Y": [("m", rows)]}, f, f"{rows} by {gen}", *g(mw + gap, 64, sw, 296), nz(), tip=tip))
    vis.append(v_gen(pid, "agecol", "clusteredColumnChart", t, {"Category": [("c", age)], "Y": [("m", m1)]}, f, f"{m1} by {age}", *g(0, 372, sw, 336), nz(), tip=tip, sort=("c", age, "Ascending")))
    vis.append(v_gen(pid, "race", "clusteredBarChart", t, {"Category": [("c", race)], "Y": [("m", m1)]}, f, f"{m1} by {race}", *g(sw + gap, 372, mw, 336), nz(), tip=tip,
                     sort=("m", m1, "Descending")))

    pid, vis, nz = c.new_page("stay", "Length of stay and workload")
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", dx)], "X": [("m", m3)], "Y": [("m", m2)], "Size": [("m", rows)]}, f, f"{m2} against {m3} by {dx}",
                     *g(0, 64, mw, 296), nz(), tip=tip))
    vis.append(v_gen(pid, "waterfall", "waterfallChart", t, {"Category": [("c", dx)], "Y": [("m", m5)]}, f, f"{m5} by {dx}", *g(mw + gap, 64, sw, 296), nz(), tip=tip, sort=("m", m5, "Descending"), units=1000))
    vis.append(v_gen(pid, "stay", "clusteredColumnChart", t, {"Category": [("c", stay)], "Y": [("m", rows)]}, f, f"{rows} by {stay}", *g(0, 372, sw, 336), nz(), tip=tip, sort=("c", stay, "Ascending")))
    vis.append(v_gen(pid, "adm2", "clusteredBarChart", t, {"Category": [("c", adm)], "Y": [("m", m2)]}, f, f"{m2} by {adm}", *g(sw + gap, 372, mw, 336), nz(), tip=tip, sort=("m", m2, "Descending")))

    pid, vis, nz = c.new_page("treatment", f"{m1} and treatment")
    slots = [g(0, 64, mw, 296), g(mw + gap, 64, sw, 296), g(0, 372, sw, 336), g(sw + gap, 372, mw, 336)]
    for slot, dn in zip(slots, tr):
        vis.append(v_gen(pid, "tr-" + dn, "clusteredColumnChart", t, {"Category": [("c", dn)], "Y": [("m", m1)]}, f, f"{m1} by {dn}", *slot, nz(), tip=tip, sort=("m", m1, "Descending")))


def layout_lab(c):
    """For numeric columns measured on items of two or more types: dims = type, an ordered score, three bands; measures: 1 score, 2 to 4 averages, 5 a share, 6 another average.
    Pages: Overview (gauge, multi-row card, columns, scatter by score), Chemistry (small multiples), Compare (100% stacked, matrix), Bands."""
    t, f, g, tip, mw, sw, gap = c.table, c.fmts, c.g, c.tip, c.main_w, c.side_w, c.gap
    typ, score, qband, aband, sband = (c.d(i) for i in range(5))
    m1, m2, m3, m4, m5, m6 = (c.m(i) for i in range(6))
    rows = c.rows_name
    pid, vis, nz = c.new_page("overview", c.title)
    gw, cw_ = round(CW * 0.18), round(CW * 0.42)
    vis.append(v_gen(pid, "gauge", "gauge", t, {"Y": [("m", m1)]}, f, f"{m1} (scale 3 to 9)", *g(0, 64, gw, 232), nz(), axis=(3, 9)))
    vis.append(v_gen(pid, "multi", "multiRowCard", t, {"Values": [("m", x) for x in (rows, m2, m3, m4, m5)]}, f, "At a glance", *g(gw + gap, 64, cw_, 232), nz()))
    vis.append(v_gen(pid, "score", "clusteredColumnChart", t, {"Category": [("c", score)], "Series": [("c", typ)], "Y": [("m", rows)]}, f, f"{rows} by {score}",
                     *g(gw + cw_ + 2 * gap, 64, CW - gw - cw_ - 2 * gap, 232), nz(), tip=tip, legend=True, sort=("c", score, "Ascending")))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", score)], "X": [("m", m2)], "Y": [("m", m3)], "Size": [("m", rows)]}, f,
                     f"Each {score}: {m2.lower()} against {m3.lower()}", *g(0, 308, mw, 200), nz(), tip=tip))
    vis.append(v_treemap(pid, t, fld_col(t, aband), aband, rows, f[rows], f"{rows} by {aband}", *g(mw + gap, 308, sw, 200), nz(), tip=tip))
    vis.append(v_gen(pid, "aband100", "hundredPercentStackedBarChart", t, {"Category": [("c", aband)], "Series": [("c", qband)], "Y": [("m", rows)]}, f,
                     f"{qband} within each {aband} band (share)", *g(0, 520, mw, 188), nz(), tip=tip, legend=True, sort=("c", aband, "Descending")))
    vis.append(v_gen(pid, "type", "donutChart", t, {"Category": [("c", typ)], "Y": [("m", rows)]}, f, f"{rows} by {typ}", *g(mw + gap, 520, sw, 188), nz(), tip=tip, legend=True))

    pid, vis, nz = c.new_page("chemistry", f"How the ingredients change with {score.lower()}")
    slots = [g(0, 64, mw, 296), g(mw + gap, 64, sw, 296), g(0, 372, sw, 336), g(sw + gap, 372, mw, 336)]
    for slot, m in zip(slots, (m2, m3, m6, m4)):
        vis.append(v_gen(pid, "line-" + m, "lineChart", t, {"Category": [("c", score)], "Series": [("c", typ)], "Y": [("m", m)]}, f, f"{m} by {score}", *slot, nz(), tip=tip,
                         legend=True, sort=("c", score, "Ascending")))

    pid, vis, nz = c.new_page("compare", "The types side by side")
    vis.append(v_gen(pid, "share", "hundredPercentStackedColumnChart", t, {"Category": [("c", score)], "Series": [("c", typ)], "Y": [("m", rows)]}, f,
                     f"Share of each {score} by {typ}", *g(0, 64, mw, 296), nz(), tip=tip, legend=True, sort=("c", score, "Ascending")))
    vis.append(v_matrix(pid, t, [typ], [], [rows, m1, m2, m3, m5], f, f"Measures by {typ}", *g(mw + gap, 64, sw, 296), nz()))
    vis.append(v_gen(pid, "good", "clusteredColumnChart", t, {"Category": [("c", aband)], "Series": [("c", typ)], "Y": [("m", m5)]}, f, f"{m5} by {aband} and {typ}",
                     *g(0, 372, sw, 336), nz(), tip=tip, legend=True, sort=("c", aband, "Ascending")))
    vis.append(v_gen(pid, "sugar", "clusteredColumnChart", t, {"Category": [("c", sband)], "Series": [("c", typ)], "Y": [("m", m1)]}, f, f"{m1} by {sband} and {typ}",
                     *g(sw + gap, 372, mw, 336), nz(), tip=tip, legend=True, sort=("c", sband, "Ascending")))

    pid, vis, nz = c.new_page("bands", "Alcohol, sugar and quality bands")
    vis.append(v_gen(pid, "aband", "clusteredColumnChart", t, {"Category": [("c", aband)], "Y": [("m", m1)]}, f, f"{m1} by {aband}", *g(0, 64, mw, 296), nz(), tip=tip, sort=("c", aband, "Ascending")))
    vis.append(v_gen(pid, "sband", "clusteredColumnChart", t, {"Category": [("c", sband)], "Y": [("m", m1)]}, f, f"{m1} by {sband}", *g(mw + gap, 64, sw, 296), nz(), tip=tip,
                     sort=("c", sband, "Ascending")))
    vis.append(v_gen(pid, "qband", "clusteredBarChart", t, {"Category": [("c", qband)], "Series": [("c", typ)], "Y": [("m", rows)]}, f, f"{rows} by {qband} and {typ}",
                     *g(0, 372, sw, 336), nz(), tip=tip, legend=True, sort=("c", qband, "Descending")))
    vis.append(v_treemap(pid, t, fld_col(t, sband), sband, rows, f[rows], f"{rows} by {sband}", *g(sw + gap, 372, mw, 336), nz(), tip=tip))


def v_insight(page, key, big, text, x, y, w, h, z):
    """A card with one big number and a sentence (the story layout's commentary)."""
    colour = {"INK": INK, "TEAL": TEAL, "ACCENT": ACCENT, "NAVY": NAVY}[STYLE["callout"]]
    return v_textbox(page, key, x, y, w, h, z, [(big, {"fontSize": "36pt", "fontWeight": "bold", "color": colour}), (text, {"fontSize": "15pt", "color": INK})], card=True)


def v_rank(page, table, cols, measures, bar, fmts, title, x, y, w, h, z, sort_by, vfilter=None, direction="Descending", size=13, first_width=None):
    """A ranked table: sorted by a measure, with data bars on one measure column."""
    projections = [{**proj(fld_col(table, cc), table, cc), **({"displayName": lab(cc).capitalize()} if "_" in cc else {})} for cc in cols] + [proj(fld_meas(table, m), table, m, fmts[m]) for m in measures]
    objs = grid_objects(size)
    if first_width:                              # a narrower first column, so that the number columns stay in view
        objs["columnWidth"] = [{"properties": {"value": num(first_width)}, "selector": {"metadata": f"{table}.{cols[0]}"}}]
    if STYLE.get("scene"):
        objs["columnWidth"] = fill_widths(table, cols, measures, w, size)
    objs["total"] = [{"properties": {"totals": flag(False)}}]
    lo, mid, hi = STYLE["heat"]
    shade = {"solid": {"color": {"expr": {"FillRule": {"Input": fld_meas(table, bar), "FillRule": {"linearGradient3": {
        "min": {"color": {"Literal": {"Value": "'" + lo + "'"}}}, "mid": {"color": {"Literal": {"Value": "'" + mid + "'"}}}, "max": {"color": {"Literal": {"Value": "'" + hi + "'"}}},
        "nullColoringStrategy": {"strategy": {"Literal": {"Value": "'asZero'"}}}}}}}}}}
    objs["values"].append({"properties": {"backColor": shade}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"{table}.{bar}"}})
    v = {"visualType": "tableEx",
         "query": {"queryState": {"Values": {"projections": projections}}, "sortDefinition": {"sort": [{"field": fld_meas(table, sort_by), "direction": direction}], "isDefaultSort": True}},
         "objects": objs, "visualContainerObjects": card_objects(title), "drillFilterOtherVisuals": True}
    key = "rank-" + bar + "-" + "".join(ch for ch in title if ch.isalnum())[:24]
    cont = container(page, key, x, y, w, h, z, v)
    if vfilter:
        cont["filterConfig"] = filter_config(table, vfilter[0], vfilter[1], page, key)
    return cont


def layout_board(c):
    """A scoreboard (actual against target): dims = department, team, day, week, target outcome, incentive band, overtime band, style changes;
    measures: 1 actual (headline), 2 share on target, 3 target, 4 overtime, 5 incentive. Pages: Overview (ranked table with data bars), Teams, Drivers, Trend."""
    t, f, g, tip, mw, sw, gap = c.table, c.fmts, c.g, c.tip, c.main_w, c.side_w, c.gap
    dept, team, day, week, met, incb, otb, sty = (c.d(i) for i in range(8))
    m1, m2, m3, m4, m5 = (c.m(i) for i in range(5))
    rows, dcol = c.rows_name, c.date["name"] if c.date else None
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [rows, m1, m2, m3, m4, m5], spark=0)
    wt, wm = round(CW * 0.4), round(CW * 0.27)
    wr = CW - wt - wm - 2 * gap
    vis.append(v_rank(pid, t, [team], [rows, m1, m2, m3], m1, f, f"{team}s ranked by {m1.lower()}", *g(0, 186, wt, 522), nz(), m1))
    vis.append(v_gen(pid, "met", "barChart", t, {"Category": [("c", team)], "Series": [("c", met)], "Y": [("m", rows)]}, f, f"{rows} on and off target by {team.lower()}",
                     *g(wt + gap, 186, wm, 522), nz(), tip=tip, legend=True, sort=("c", team, "Descending")))
    vis.append(v_gen(pid, "dept", "clusteredBarChart", t, {"Category": [("c", dept)], "Y": [("m", m2)]}, f, f"{m2} by {dept}", *g(wt + wm + 2 * gap, 186, wr, 232), nz(), tip=tip,
                     sort=("m", m2, "Descending")))
    vis.append(v_gen(pid, "day", "clusteredColumnChart", t, {"Category": [("c", day)], "Y": [("m", m1)]}, f, f"{m1} by {day}", *g(wt + wm + 2 * gap, 430, wr, 278), nz(), tip=tip,
                     sort=("c", day, "Ascending")))

    pid, vis, nz = c.new_page("teams", "Team by team")
    vis.append(v_gen(pid, "team", "clusteredBarChart", t, {"Category": [("c", team)], "Y": [("m", m1)]}, f, f"{m1} by {team}", *g(0, 64, mw, 296), nz(), tip=tip, sort=("m", m1, "Descending")))
    vis.append(v_gen(pid, "inc", "scatterChart", t, {"Category": [("c", team)], "X": [("m", m5)], "Y": [("m", m1)], "Size": [("m", rows)]}, f, f"{m1} against {m5.lower()} by {team.lower()}",
                     *g(mw + gap, 64, sw, 296), nz(), tip=tip))
    vis.append(v_gen(pid, "met", "clusteredBarChart", t, {"Category": [("c", team)], "Y": [("m", m2)]}, f, f"{m2} by {team.lower()}", *g(0, 372, sw, 336), nz(), tip=tip,
                     sort=("m", m2, "Descending")))
    vis.append(v_gen(pid, "week", "clusteredColumnChart", t, {"Category": [("c", week)], "Y": [("m", m1), ("m", m3)]}, f, f"{m1} and {m3.lower()} by {week.lower()}",
                     *g(sw + gap, 372, mw, 336), nz(), tip=tip, legend=True, sort=("c", week, "Ascending")))

    pid, vis, nz = c.new_page("drivers", "What goes with higher output")
    vis.append(v_gen(pid, "inc", "clusteredColumnChart", t, {"Category": [("c", incb)], "Y": [("m", m1)]}, f, f"{m1} by {incb}", *g(0, 64, mw, 296), nz(), tip=tip, sort=("c", incb, "Ascending")))
    vis.append(v_gen(pid, "ot", "clusteredColumnChart", t, {"Category": [("c", otb)], "Y": [("m", m1)]}, f, f"{m1} by {otb}", *g(mw + gap, 64, sw, 296), nz(), tip=tip,
                     sort=("c", otb, "Ascending")))
    vis.append(v_gen(pid, "sty", "clusteredColumnChart", t, {"Category": [("c", sty)], "Y": [("m", m1)]}, f, f"{m1} by {sty}", *g(0, 372, sw, 336), nz(), tip=tip, sort=("c", sty, "Ascending")))
    vis.append(v_gen(pid, "ot2", "scatterChart", t, {"Category": [("c", team)], "X": [("m", m4)], "Y": [("m", m1)], "Size": [("m", rows)]}, f, f"{m1} against {m4.lower()} by {team.lower()}",
                     *g(sw + gap, 372, mw, 336), nz(), tip=tip))

    pid, vis, nz = c.new_page("trend", "Day by day")
    if dcol:
        vis.append(v_gen(pid, "line", "lineChart", t, {"Category": [("c", dcol)], "Y": [("m", m1), ("m", m3)]}, f, f"{m1} against {m3.lower()}, day by day", *g(0, 64, CW, 296), nz(), tip=tip,
                         legend=True, sort=("c", dcol, "Ascending")))
        vis.append(v_gen(pid, "inc", "areaChart", t, {"Category": [("c", dcol)], "Y": [("m", m5)]}, f, f"{m5} by day", *g(sw + gap, 372, mw, 336), nz(), tip=tip, sort=("c", dcol, "Ascending")))
    vis.append(v_gen(pid, "met", "clusteredColumnChart", t, {"Category": [("c", week)], "Y": [("m", m2)]}, f, f"{m2} by {week.lower()}", *g(0, 372, sw, 336), nz(), tip=tip, sort=("c", week, "Ascending")))


def layout_story(c):
    """Insight cards beside the charts: dims = subject, sex, study time, mother's education, past failures, weekend alcohol, going out, result, absence band, wants higher
    education, mother's job, internet; measures: 1 final grade, 2 pass rate, 3 absences, 4 first-period grade, 5 a share; six --insight cards. Pages: Overview, Study, Home, Habits."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    sub, sex, study, medu, fail, alc, out, res, absb, higher, mjob, net = (c.d(i) for i in range(12))
    m1, m2, m3, m4, m5 = (c.m(i) for i in range(5))
    rows = c.rows_name
    ins = list(c.insights) + [("", "")] * 6
    w1 = round(CW * 0.3)
    rw = CW - w1 - gap

    pid, vis, nz = c.new_page("overview", c.title)
    for i in range(3):
        vis.append(v_insight(pid, f"insight{i}", ins[i][0], ins[i][1], *g(0, 64 + i * 216, w1, 204), nz()))
    vis.append(v_gen(pid, "study", "clusteredColumnChart", t, {"Category": [("c", study)], "Y": [("m", m4), ("m", m1)]}, f, f"{m4} and {m1.lower()} by {study.lower()}", *g(w1 + gap, 64, rw, 316), nz(),
                     tip=tip, legend=True, sort=("c", study, "Ascending")))
    vis.append(v_gen(pid, "medu", "hundredPercentStackedBarChart", t, {"Category": [("c", medu)], "Series": [("c", res)], "Y": [("m", rows)]}, f, f"{res} within each {medu.lower()} group (share)",
                     *g(w1 + gap, 392, rw, 316), nz(), tip=tip, legend=True, sort=("c", medu, "Descending")))

    def chapter(key, heading, k, top_left, top_right, bottom):
        pid, vis, nz = c.new_page(key, heading)
        vis.append(v_insight(pid, "insight", ins[k][0], ins[k][1], *g(0, 64, w1, 250), nz()))
        vis.append(v_card(pid, t, m1, f[m1], *g(0, 326, w1, 186), nz()))
        vis.append(v_card(pid, t, m2, f[m2], *g(0, 522, w1, 186), nz()))
        lw = round(rw * 0.55)
        for (kind, name, roles, ttl, srt), pos in zip((top_left, top_right, bottom), (g(w1 + gap, 64, lw, 316), g(w1 + gap + lw + gap, 64, rw - lw - gap, 316), g(w1 + gap, 392, rw, 316))):
            vis.append(v_gen(pid, name, kind, t, roles, f, ttl, *pos, nz(), tip=tip, legend=kind in ("columnChart", "hundredPercentStackedColumnChart"), sort=srt))

    chapter("study", "Hours at the desk", 3,
            ("clusteredColumnChart", "study", {"Category": [("c", study)], "Y": [("m", m1)]}, f"{m1} by {study.lower()}", ("c", study, "Ascending")),
            ("clusteredBarChart", "fail", {"Category": [("c", fail)], "Y": [("m", m2)]}, f"{m2} by {fail.lower()}", ("c", fail, "Ascending")),
            ("scatterChart", "abs", {"Category": [("c", study)], "X": [("m", m3)], "Y": [("m", m1)], "Size": [("m", rows)]}, f"{m1} against {m3.lower()} by {study.lower()}", None))
    chapter("home", "Where students come from", 4,
            ("clusteredColumnChart", "medu", {"Category": [("c", medu)], "Y": [("m", m1)]}, f"{m1} by {medu.lower()}", ("c", medu, "Ascending")),
            ("clusteredBarChart", "net", {"Category": [("c", net)], "Y": [("m", m1)]}, f"{m1} by {net.lower()}", ("m", m1, "Descending")),
            ("hundredPercentStackedColumnChart", "higher", {"Category": [("c", medu)], "Series": [("c", higher)], "Y": [("m", rows)]}, f"{higher.replace('_', ' ')} within each {medu.lower()} group", ("c", medu, "Ascending")))
    chapter("habits", "Weekends, friends and absences", 5,
            ("clusteredColumnChart", "alc", {"Category": [("c", alc)], "Y": [("m", m1)]}, f"{m1} by {alc.lower()}", ("c", alc, "Ascending")),
            ("clusteredColumnChart", "out", {"Category": [("c", out)], "Y": [("m", m1)]}, f"{m1} by {out.lower()}", ("c", out, "Ascending")),
            ("columnChart", "absb", {"Category": [("c", alc)], "Series": [("c", absb)], "Y": [("m", rows)]}, f"{rows} by {alc.lower()} and {absb.lower()}", ("c", alc, "Ascending")))


def layout_mix(c):
    """Stacked columns and bars over bands: dims = season, wind, a concentration band (in order), heating season, hour; measures: 1 average (headline), 2 a share, 3 temperature,
    4 maximum, 5 wind speed. Needs a date. Filters sit in the left panel when the style has one. Pages: Overview, Bands, Seasons, Wind."""
    t, f, g, tip, mw, sw, gap = c.table, c.fmts, c.g, c.tip, c.main_w, c.side_w, c.gap
    season, wind, band, heat, hour = (c.d(i) for i in range(5))
    m1, m2, m3, m4, m5 = (c.m(i) for i in range(5))
    rows = c.rows_name
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [m1, m2, m3, m4, m5])
    vis.append(v_gen(pid, "area", "areaChart", t, {"Category": [("c", "Month")], "Y": [("m", m1)]}, f, f"{m1} by month", *g(0, 186, mw, 232), nz(), tip=tip, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "band", "donutChart", t, {"Category": [("c", band)], "Y": [("m", rows)]}, f, f"{rows} by {band}", *g(mw + gap, 186, sw, 232), nz(), tip=tip, legend=True))
    vis.append(v_gen(pid, "year", "columnChart", t, {"Category": [("c", "Year")], "Series": [("c", band)], "Y": [("m", rows)]}, f, f"{rows} by year and {band}", *g(0, 430, mw, 278), nz(),
                     tip=tip, legend=True, sort=("c", "Year", "Ascending")))
    vis.append(v_gen(pid, "season", "barChart", t, {"Category": [("c", season)], "Series": [("c", band)], "Y": [("m", rows)]}, f, f"{rows} by {season} and {band}", *g(mw + gap, 430, sw, 278), nz(),
                     tip=tip, sort=("c", season, "Descending")))

    pid, vis, nz = c.new_page("bands", "How often the air is good or bad")
    vis.append(v_gen(pid, "month", "columnChart", t, {"Category": [("c", "Month")], "Series": [("c", band)], "Y": [("m", rows)]}, f, f"{rows} by month and {band}", *g(0, 64, CW, 296), nz(),
                     tip=tip, legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "wind", "barChart", t, {"Category": [("c", wind)], "Series": [("c", band)], "Y": [("m", rows)]}, f, f"{rows} by {wind} and {band}", *g(0, 372, sw, 336), nz(),
                     tip=tip, sort=("c", wind, "Descending")))
    vis.append(v_gen(pid, "hour", "clusteredColumnChart", t, {"Category": [("c", hour)], "Series": [("c", heat)], "Y": [("m", m1)]}, f, f"{m1} by {hour}, heating season and the rest of the year",
                     *g(sw + gap, 372, mw, 336), nz(), tip=tip, legend=True, sort=("c", hour, "Ascending")))

    pid, vis, nz = c.new_page("seasons", "Seasons and heating")
    vis.append(v_gen(pid, "line", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", m1)]}, f, f"{m1} by month", *g(0, 64, mw, 296), nz(), tip=tip, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "season", "clusteredColumnChart", t, {"Category": [("c", season)], "Y": [("m", m1)]}, f, f"{m1} by {season}", *g(mw + gap, 64, sw, 296), nz(), tip=tip,
                     sort=("c", season, "Ascending")))
    vis.append(v_gen(pid, "heat", "clusteredColumnChart", t, {"Category": [("c", heat)], "Y": [("m", m1)]}, f, f"{m1} by {heat.lower()}", *g(0, 372, sw, 336), nz(), tip=tip, sort=("m", m1, "Descending")))
    vis.append(v_gen(pid, "hours", "lineChart", t, {"Category": [("c", hour)], "Series": [("c", season)], "Y": [("m", m1)]}, f, f"{m1} by {hour}, one line per {season.lower()}", *g(sw + gap, 372, mw, 336),
                     nz(), tip=tip, legend=True, sort=("c", hour, "Ascending")))

    pid, vis, nz = c.new_page("wind", "Which way the wind blows")
    vis.append(v_gen(pid, "bar", "clusteredBarChart", t, {"Category": [("c", wind)], "Y": [("m", m1)]}, f, f"{m1} by {wind}", *g(0, 64, mw, 296), nz(), tip=tip, sort=("m", m1, "Descending")))
    vis.append(v_treemap(pid, t, fld_col(t, wind), wind, rows, f[rows], f"{rows} by {wind}", *g(mw + gap, 64, sw, 296), nz(), tip=tip))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", wind)], "X": [("m", m5)], "Y": [("m", m1)], "Size": [("m", rows)]}, f, f"{m1} against {m5.lower()} by {wind.lower()}",
                     *g(0, 372, sw, 336), nz(), tip=tip))
    vis.append(v_gen(pid, "share", "hundredPercentStackedColumnChart", t, {"Category": [("c", wind)], "Series": [("c", band)], "Y": [("m", rows)]}, f, f"Share of hours by {wind.lower()} and {band}",
                     *g(sw + gap, 372, mw, 336), nz(), tip=tip, legend=True, sort=("c", wind, "Ascending")))


def layout_atlas(c):
    """Maps first: dims = state, strength group, month, decade, rating, hour; measures: 1 deaths, 2 injuries, 3 average length, 4 violent count, 5 deadly share, 6 average width;
    measure 7 is the tile label (the state code); needs columns Grid_row, Grid_col, Tornado_id, Start_lat and Start_lon. Pages: Map (tile grid), States, Strength, Seasons, Dots."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    state, strength, month, decade, ef, hour = (c.d(i) for i in range(6))
    m1, m2, m3, m4, m5, m6, tile = (c.m(i) for i in range(7))
    rows = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    w1 = round(CW * 0.6)
    rw = CW - w1 - gap
    pid, vis, nz = c.new_page("overview", c.title)
    vis.append(v_tilemap(pid, t, "Grid_row", "Grid_col", tile, rows, f, f"{rows} by {state.lower()} (one square a state; the more tornadoes, the yellower)", *g(0, 64, w1, 644), nz()))
    cw3 = (rw - 2 * gap) / 3
    for i, name in enumerate([rows, m1, m4]):
        vis.append(v_card(pid, t, name, f[name], *g(w1 + gap + i * (cw3 + gap), 64, cw3, 100), nz()))
    vis.append(v_gen(pid, "decade", "columnChart", t, {"Category": [("c", decade)], "Y": [("m", rows)]}, f, f"{rows} by {decade.lower()}", *g(w1 + gap, 176, rw, 250), nz(), tip=tip,
                     sort=("c", decade, "Ascending")))
    vis.append(v_gen(pid, "strength", "donutChart", t, {"Category": [("c", strength)], "Y": [("m", rows)]}, f, f"{rows} by {strength.lower()}", *g(w1 + gap, 438, rw, 270), nz(), tip=tip,
                     legend=True))

    pid, vis, nz = c.new_page("states", "State by state")
    lw = round(CW * 0.38)
    vis.append(v_gen(pid, "deaths", "clusteredBarChart", t, {"Category": [("c", state)], "Y": [("m", m1)]}, f, f"{m1} by {state.lower()}", *g(0, 64, lw, 644), nz(), tip=tip,
                     sort=("m", m1, "Descending")))
    vis.append(v_treemap(pid, t, fld_col(t, state), state, rows, f[rows], f"{rows} by {state.lower()}", *g(lw + gap, 64, CW - lw - gap, 296), nz(), tip=tip))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", state)], "X": [("m", rows)], "Y": [("m", m1)], "Size": [("m", m2)]}, f,
                     f"{m1} against {rows.lower()} by {state.lower()}", *g(lw + gap, 372, CW - lw - gap, 336), nz(), tip=tip))

    pid, vis, nz = c.new_page("strength", "From weak to violent")
    vis.append(v_gen(pid, "funnel", "funnel", t, {"Category": [("c", ef)], "Y": [("m", rows)]}, f, f"{rows} by rating", *g(0, 64, mw, 296), nz(), tip=tip, sort=("c", ef, "Ascending")))
    vis.append(v_gen(pid, "deaths", "clusteredColumnChart", t, {"Category": [("c", ef)], "Y": [("m", m1)]}, f, f"{m1} by rating", *g(mw + gap, 64, sw, 296), nz(), tip=tip,
                     sort=("c", ef, "Ascending")))
    vis.append(v_gen(pid, "share", "hundredPercentStackedColumnChart", t, {"Category": [("c", decade)], "Series": [("c", strength)], "Y": [("m", rows)]}, f,
                     f"Share of {strength.lower()} by {decade.lower()}", *g(0, 372, mw, 336), nz(), tip=tip, legend=True, sort=("c", decade, "Ascending")))
    vis.append(v_gen(pid, "size", "scatterChart", t, {"Category": [("c", ef)], "X": [("m", m3)], "Y": [("m", m6)], "Size": [("m", rows)]}, f, f"{m6} against {m3.lower()} by rating",
                     *g(mw + gap, 372, sw, 336), nz(), tip=tip))

    pid, vis, nz = c.new_page("seasons", "When tornadoes strike")
    vis.append(v_gen(pid, "month", "columnChart", t, {"Category": [("c", month)], "Series": [("c", strength)], "Y": [("m", rows)]}, f, f"{rows} by month and {strength.lower()}", *g(0, 64, mw, 296),
                     nz(), tip=tip, legend=True, sort=("c", month, "Ascending")))
    vis.append(v_gen(pid, "hour", "lineChart", t, {"Category": [("c", hour)], "Y": [("m", rows)]}, f, f"{rows} by {hour.lower()} of the day", *g(mw + gap, 64, sw, 296), nz(), tip=tip,
                     sort=("c", hour, "Ascending")))
    vis.append(v_heat(pid, t, decade, month, rows, f, f"{rows}: {decade.lower()} by month", *g(0, 372, CW, 336), nz()))

    pid, vis, nz = c.new_page("paths", "Where the violent ones started")
    vis.append(v_gen(pid, "dots", "scatterChart", t, {"Category": [("c", "Tornado_id")], "Series": [("c", ef)], "X": [("c", "Start_lon")], "Y": [("c", "Start_lat")], "Size": [("m", m1)]}, f,
                     "Violent tornadoes (EF4 and EF5) where they touched down (longitude against latitude), sized by deaths", *g(0, 64, w1, 644), nz(), tip=tip, legend=True,
                     vfilter=(ef, ["EF4", "EF5"]), ranges=((-112, -70), (26, 50)), no_labels=True))
    vis.append(v_card(pid, t, m4, f[m4], *g(w1 + gap, 64, (rw - gap) / 2, 100), nz()))
    vis.append(v_card(pid, t, m5, f[m5], *g(w1 + gap + (rw - gap) / 2 + gap, 64, (rw - gap) / 2, 100), nz()))
    vis.append(v_gen(pid, "dec", "columnChart", t, {"Category": [("c", decade)], "Y": [("m", m4)]}, f, f"{m4} by {decade.lower()}", *g(w1 + gap, 176, rw, 250), nz(), tip=tip,
                     sort=("c", decade, "Ascending")))
    vis.append(v_gen(pid, "st", "clusteredBarChart", t, {"Category": [("c", state)], "Y": [("m", m4)]}, f, f"{m4} by {state.lower()}", *g(w1 + gap, 438, rw, 270), nz(), tip=tip,
                     sort=("m", m4, "Descending")))


def layout_macro(c):
    """Latest values and what changed: dims = recession flag, decade, inflation band, Fed stance; needs a date; measures 1 to 6 are latest values, 7 to 12 their change against a
    year earlier, 13 to 19 averages (unemployment, inflation, Fed funds, 10-year, 2-year, mortgage, 10y-2y spread, payroll growth). Pages: Overview, Rates, Inflation, Cycles."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    rec, dec, infb, stance = (c.d(i) for i in range(4))
    latest = [c.m(i) for i in range(6)]
    change = [c.m(i) for i in range(6, 12)]
    unemp, infl, fed, y10, y2, mort, spread, payroll = (c.m(i) for i in range(12, 20))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    pid, vis, nz = c.new_page("overview", c.title)
    cw6 = (CW - 5 * gap) / 6
    for i in range(6):
        vis.append(v_card(pid, t, latest[i], f[latest[i]], *g(i * (cw6 + gap), 64, cw6, 84), nz()))
    for i in range(6):
        vis.append(v_card(pid, t, change[i], f[change[i]], *g(i * (cw6 + gap), 156, cw6, 64), nz()))
    vis.append(v_gen(pid, "combo", "lineClusteredColumnComboChart", t, {"Category": [("c", "Month")], "Y": [("m", unemp)], "Y2": [("m", infl)]}, f, f"{unemp} (columns) and {infl.lower()} (line)",
                     *g(0, 232, mw, 240), nz(), tip=tip, legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "rates", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", fed), ("m", y10), ("m", mort)]}, f, "Fed funds, 10-year yield and mortgage rate", *g(mw + gap, 232, sw, 240), nz(),
                     tip=tip, legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "spread", "areaChart", t, {"Category": [("c", "Month")], "Y": [("m", spread)]}, f, f"{spread} (below zero the yield curve is inverted)", *g(0, 484, mw, 224), nz(), tip=tip,
                     sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "phillips", "scatterChart", t, {"Category": [("c", "Year")], "Series": [("c", dec)], "X": [("m", unemp)], "Y": [("m", infl)]}, f, f"{infl} against {unemp.lower()}, one point a year",
                     *g(mw + gap, 484, sw, 224), nz(), tip=tip, legend=True))

    pid, vis, nz = c.new_page("rates", "Rates and the yield curve")
    vis.append(v_gen(pid, "lines", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", y10), ("m", y2), ("m", fed)]}, f, "10-year yield, 2-year yield and Fed funds rate", *g(0, 64, CW, 296), nz(), tip=tip,
                     legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "spread", "areaChart", t, {"Category": [("c", "Month")], "Y": [("m", spread)]}, f, spread, *g(0, 372, mw, 336), nz(), tip=tip, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "mort", "clusteredColumnChart", t, {"Category": [("c", dec)], "Y": [("m", mort)]}, f, f"{mort} by {dec.lower()}", *g(mw + gap, 372, sw, 336), nz(), tip=tip,
                     sort=("c", dec, "Ascending")))

    pid, vis, nz = c.new_page("jobs", "Prices and jobs")
    vis.append(v_gen(pid, "infl", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", infl)]}, f, infl, *g(0, 64, mw, 296), nz(), tip=tip, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "dec", "clusteredColumnChart", t, {"Category": [("c", dec)], "Y": [("m", infl)]}, f, f"{infl} by {dec.lower()}", *g(mw + gap, 64, sw, 296), nz(), tip=tip,
                     sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "band", "clusteredBarChart", t, {"Category": [("c", infb)], "Y": [("m", unemp)]}, f, f"{unemp} by {infb.lower()}", *g(0, 372, sw, 336), nz(), tip=tip,
                     sort=("c", infb, "Descending")))
    vis.append(v_gen(pid, "pay", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", payroll)]}, f, payroll, *g(sw + gap, 372, mw, 336), nz(), tip=tip, sort=("c", "Month", "Ascending")))

    pid, vis, nz = c.new_page("cycles", "Recessions, decades and the Fed")
    vis.append(v_gen(pid, "rec", "clusteredBarChart", t, {"Category": [("c", rec)], "Y": [("m", unemp), ("m", infl), ("m", fed), ("m", y10)]}, f, f"Averages in recessions and expansions", *g(0, 64, mw, 296),
                     nz(), tip=tip, legend=True))
    vis.append(v_matrix(pid, t, [dec], [], [unemp, infl, fed, y10, mort], f, f"Averages by {dec.lower()}", *g(mw + gap, 64, sw, 296), nz()))
    vis.append(v_gen(pid, "stance", "clusteredColumnChart", t, {"Category": [("c", stance)], "Y": [("m", unemp), ("m", infl)]}, f, f"{unemp} and {infl.lower()} by {stance.lower()}", *g(0, 372, sw, 336),
                     nz(), tip=tip, legend=True, sort=("c", stance, "Ascending")))
    vis.append(v_heat(pid, t, dec, rec, unemp, f, f"{unemp}: {dec.lower()} by phase of the cycle", *g(sw + gap, 372, mw, 336), nz()))


def layout_catalog(c):
    """A vehicle catalogue: dims = class, fuel type, make, transmission, drive, decade, cylinders, engine-size band; needs a Year column; measures: 1 average MPG, 2 CO2, 3 fuel cost,
    4 EV range, 5 electric share, 6 hybrid and electric share, 7 electric models. Pages: Overview, Brands, Engines, Electric."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    cls, fuel, make, trans, drive, decade, cyl, band = (c.d(i) for i in range(8))
    mpg, co2, cost, ev_range, ev_share, mix_share, ev_models = (c.m(i) for i in range(7))
    rows = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [rows, mpg, co2, cost, ev_range, ev_share], spark=0)
    vis.append(v_gen(pid, "mpg", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", cls)], "Y": [("m", mpg)]}, f, f"{mpg} by model year and {cls.lower()}", *g(0, 186, mw, 232), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending")))
    vis.append(v_gen(pid, "fuel", "donutChart", t, {"Category": [("c", fuel)], "Y": [("m", rows)]}, f, f"{rows} by {fuel.lower()}", *g(mw + gap, 186, sw, 232), nz(), tip=tip, legend=True))
    vis.append(v_gen(pid, "share", "hundredPercentStackedColumnChart", t, {"Category": [("c", "Year")], "Series": [("c", fuel)], "Y": [("m", rows)]}, f, f"Share of models by model year and {fuel.lower()}",
                     *g(0, 430, mw, 278), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending")))
    vis.append(v_gen(pid, "cls", "clusteredBarChart", t, {"Category": [("c", cls)], "Y": [("m", mpg)]}, f, f"{mpg} by {cls.lower()}", *g(mw + gap, 430, sw, 278), nz(), tip=tip,
                     sort=("c", cls, "Descending")))

    pid, vis, nz = c.new_page("brands", "Brand by brand")
    vis.append(v_rank(pid, t, [make], [rows, mpg, co2, cost], mpg, f, f"{make}s ranked by number of models", *g(0, 64, mw, 644), nz(), rows))
    vis.append(v_treemap(pid, t, fld_col(t, make), make, rows, f[rows], f"{rows} by {make.lower()}", *g(mw + gap, 64, sw, 296), nz(), tip=tip))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", cls)], "X": [("m", co2)], "Y": [("m", mpg)], "Size": [("m", rows)]}, f, f"{mpg} against {co2.lower()} by {cls.lower()}",
                     *g(mw + gap, 372, sw, 336), nz(), tip=tip))

    pid, vis, nz = c.new_page("engines", "Under the bonnet")
    vis.append(v_gen(pid, "cyl", "columnChart", t, {"Category": [("c", cyl)], "Series": [("c", fuel)], "Y": [("m", rows)]}, f, f"{rows} by {cyl.lower()} and {fuel.lower()}", *g(0, 64, mw, 296), nz(), tip=tip,
                     legend=True, sort=("c", cyl, "Ascending")))
    vis.append(v_gen(pid, "mpgcyl", "lineChart", t, {"Category": [("c", cyl)], "Y": [("m", mpg)]}, f, f"{mpg} by {cyl.lower()}", *g(mw + gap, 64, sw, 296), nz(), tip=tip, sort=("c", cyl, "Ascending")))
    vis.append(v_gen(pid, "band", "scatterChart", t, {"Category": [("c", band)], "X": [("m", co2)], "Y": [("m", mpg)], "Size": [("m", rows)]}, f, f"{mpg} against {co2.lower()} by {band.lower()}",
                     *g(0, 372, sw, 336), nz(), tip=tip))
    vis.append(v_gen(pid, "bandcol", "clusteredColumnChart", t, {"Category": [("c", band)], "Y": [("m", mpg)]}, f, f"{mpg} by {band.lower()}", *g(sw + gap, 372, mw, 336), nz(), tip=tip,
                     sort=("c", band, "Ascending")))

    pid, vis, nz = c.new_page("electric", "The electric turn")
    vis.append(v_gen(pid, "range", "areaChart", t, {"Category": [("c", "Year")], "Y": [("m", ev_range)]}, f, f"{ev_range} by model year", *g(0, 64, mw, 296), nz(), tip=tip, sort=("c", "Year", "Ascending")))
    vis.append(v_gen(pid, "models", "clusteredColumnChart", t, {"Category": [("c", "Year")], "Y": [("m", ev_models)]}, f, f"{ev_models} by model year", *g(mw + gap, 64, sw, 296), nz(), tip=tip,
                     sort=("c", "Year", "Ascending")))
    vis.append(v_gen(pid, "gauge", "gauge", t, {"Y": [("m", ev_range)]}, f, f"{ev_range} (scale 0 to 500)", *g(0, 372, sw, 336), nz(), axis=(0, 500)))
    vis.append(v_gen(pid, "make", "clusteredBarChart", t, {"Category": [("c", make)], "Y": [("m", ev_range)]}, f, f"{ev_range} by {make.lower()}", *g(sw + gap, 372, mw, 336), nz(), tip=tip,
                     sort=("m", ev_range, "Descending")))


def lab(name):
    """A column or measure name as it reads in a title: no underscores, lower case."""
    return name.replace("_", " ").lower()


STRIPE_BANDS = ["1 Below -1.0", "2 -1.0 to -0.5", "3 -0.5 to 0", "4 0 to +0.5", "5 +0.5 to +1.0", "6 +1.0 to +2.0", "7 Above +2.0"]


def stripe_objects(table, band_col):
    """Formatting of a warming-stripes chart: full-height columns without gaps or axes, one colour for each anomaly band, from the cool end to the warm end of the style's heat colours."""
    lo, mid, hi = STYLE["heat"]
    off = flag(False)

    def mix(a, b, t):
        pa, pb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
        return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))
    n = len(STRIPE_BANDS)
    colours = [mix(lo, mid, i / ((n - 1) / 2)) if i <= (n - 1) / 2 else mix(mid, hi, (i - (n - 1) / 2) / ((n - 1) / 2)) for i in range(n)]
    points = [{"properties": {"fill": solid(col)},
               "selector": {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": fld_col(table, band_col), "Right": {"Literal": {"Value": "'" + label.replace("'", "''") + "'"}}}}}]}}
              for label, col in zip(STRIPE_BANDS, colours)]
    return {"dataPoint": points, "categoryAxis": [{"properties": {"show": off, "innerPadding": num(0)}}],
            "valueAxis": [{"properties": {"show": off, "gridlineShow": off}}], "labels": [{"properties": {"show": off}}],
            "legend": [{"properties": {"show": flag(True), "position": tx("Bottom"), "labelColor": solid(MUTED)}}]}


YEAR_AXIS = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1869), "end": num(2025)}}      # one continuous axis for 157 years


def layout_climate(c):
    """A long daily record: dims = decade, period, month, season, day of month, weekday, temperature band, weather type, year band (colour of the year's stripe, see STRIPE_BANDS); needs a date (and so Year); measures: 1 average temperature,
    2 anomaly against the first period, 3 average high, 4 average low, 5 precipitation, 6 snowfall, 7 hot days, 8 days that never thawed, 9 record high, 10 record low, 11 a constant 1
    for the stripes, 12 wet days. Pages: Overview, Stripes, Calendar, Extremes, Rain and snow."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    decade, period, month, season, dom, wday, band, wtype, ybnd = (c.d(i) for i in range(9))
    avg, anom, hi, lo, prcp, snow, hot, frz, rec_hi, rec_lo, stripe, wet = (c.m(i) for i in range(12))
    rows = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [rows, avg, anom, rec_hi, rec_lo], h=100, spark=0)
    vis.append(v_gen(pid, "stripes", "columnChart", t, {"Category": [("c", "Year")], "Series": [("c", ybnd)], "Y": [("m", stripe)]}, f, "Warming stripes: one column a year, blue cooler and red warmer than the first period",
                     *g(0, 176, CW, 170), nz(), tip=tip, sort=("c", "Year", "Ascending"), objects=stripe_objects(t, ybnd)))
    vis.append(v_gen(pid, "line", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", avg)]}, f, f"{avg} by year", *g(0, 358, mw, 350), nz(), tip=tip, sort=("c", "Year", "Ascending"),
                     extra=YEAR_AXIS))
    vis.append(v_gen(pid, "frz", "clusteredColumnChart", t, {"Category": [("c", decade)], "Y": [("m", frz)]}, f, f"{frz} by {lab(decade)}", *g(mw + gap, 358, sw, 350), nz(), tip=tip,
                     sort=("c", decade, "Ascending")))

    pid, vis, nz = c.new_page("stripes", "Every year against the first decades")
    vis.append(v_gen(pid, "stripes", "columnChart", t, {"Category": [("c", "Year")], "Series": [("c", ybnd)], "Y": [("m", stripe)]}, f, "Warming stripes", *g(0, 64, CW, 280), nz(), tip=tip, sort=("c", "Year", "Ascending"),
                     objects=stripe_objects(t, ybnd)))
    vis.append(v_heat(pid, t, decade, month, anom, f, f"{anom}: {lab(decade)} by month", *g(0, 356, mw, 352), nz(), totals=False))
    vis.append(v_gen(pid, "anom", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", anom)]}, f, anom, *g(mw + gap, 356, sw, 352), nz(), tip=tip, sort=("c", "Year", "Ascending"), extra=YEAR_AXIS))

    pid, vis, nz = c.new_page("calendar", "A year in the life of the weather")
    vis.append(v_heat(pid, t, month, dom, avg, f, f"{avg}: month by day of the month (all years)", *g(0, 64, CW, 330), nz(), size=11, totals=False))
    vis.append(v_gen(pid, "months", "lineChart", t, {"Category": [("c", month)], "Series": [("c", period)], "Y": [("m", avg)]}, f, f"{avg} by month, one line per period", *g(0, 406, mw, 302), nz(),
                     tip=tip, legend=True, sort=("c", month, "Ascending")))
    vis.append(v_gen(pid, "season", "clusteredColumnChart", t, {"Category": [("c", season)], "Y": [("m", hi), ("m", lo)]}, f, f"{hi} and {lab(lo)} by {lab(season)}", *g(mw + gap, 406, sw, 302), nz(),
                     tip=tip, legend=True, sort=("c", season, "Ascending")))

    pid, vis, nz = c.new_page("extremes", "Hot days, frozen days and records")
    vis.append(v_gen(pid, "hot", "clusteredColumnChart", t, {"Category": [("c", decade)], "Y": [("m", hot)]}, f, f"{hot} by {lab(decade)}", *g(0, 64, mw, 296), nz(), tip=tip,
                     sort=("c", decade, "Ascending")))
    vis.append(v_gen(pid, "frz", "clusteredColumnChart", t, {"Category": [("c", decade)], "Y": [("m", frz)]}, f, f"{frz} by {lab(decade)}", *g(mw + gap, 64, sw, 296), nz(), tip=tip,
                     sort=("c", decade, "Ascending")))
    vis.append(v_matrix(pid, t, [decade], [], [rec_hi, rec_lo, hi, lo, hot, frz], f, f"Records and averages by {lab(decade)}", *g(0, 372, mw, 336), nz()))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", "Year")], "X": [("m", avg)], "Y": [("m", prcp)]}, f, f"{prcp} against {lab(avg)}, one point a year", *g(mw + gap, 372, sw, 336),
                     nz(), tip=tip, no_labels=True))

    pid, vis, nz = c.new_page("wet", "Rain and snow")
    vis.append(v_gen(pid, "prcp", "clusteredColumnChart", t, {"Category": [("c", "Year")], "Y": [("m", prcp)]}, f, f"{prcp} by year", *g(0, 64, mw, 296), nz(), tip=tip, sort=("c", "Year", "Ascending")))
    vis.append(v_gen(pid, "types", "hundredPercentStackedColumnChart", t, {"Category": [("c", decade)], "Series": [("c", wtype)], "Y": [("m", rows)]}, f, f"Share of days by {lab(wtype)} and {lab(decade)}",
                     *g(mw + gap, 64, sw, 296), nz(), tip=tip, legend=True, sort=("c", decade, "Ascending")))
    vis.append(v_gen(pid, "snow", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", snow)]}, f, f"{snow} by year", *g(0, 372, mw, 336), nz(), tip=tip, sort=("c", "Year", "Ascending"), extra=YEAR_AXIS))
    vis.append(v_gen(pid, "wet", "clusteredColumnChart", t, {"Category": [("c", decade)], "Y": [("m", wet)]}, f, f"{wet} by {lab(decade)}", *g(mw + gap, 372, sw, 336), nz(), tip=tip,
                     sort=("c", decade, "Ascending")))


def layout_pyramid(c):
    """Age and sex: dims = year, region, state, sex, age group, life stage, generation; needs columns Age, Grid_row and Grid_col; measures: 1 population, 2 women, 3 men, 4 men mirrored
    (negative, shown without a sign), 5 average age, 6 share 65 and over, 7 share under 15, 8 women per 100 men, 9 dependants per 100 of working age, 10 the state tile label,
    11 change between the first and the last year. Pages: Pyramid, Years, States, Regions, Generations."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    yr, reg, st, sex, ageg, life, gen = (c.d(i) for i in range(7))
    pop, women, men, men_neg, avg_age, p65, p15, wpm, dep, tile, change = (c.m(i) for i in range(11))
    mw = round(CW * 0.61)
    sw = CW - mw - gap

    def pyramid(pid, key, title, pos, z, filt=None, legend=True):
        return v_gen(pid, key, "barChart", t, {"Category": [("c", ageg)], "Y": [("m", men_neg), ("m", women)]}, f, title, *pos, z, tip=tip, legend=legend, sort=("c", ageg, "Ascending"), vfilter=filt)
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [pop, avg_age, p65, p15, wpm], h=100, spark=0)
    vis.append(pyramid(pid, "pyramid", f"Population by {lab(ageg)}: men to the left, women to the right", g(0, 176, mw, 532), nz()))
    vis.append(v_gen(pid, "ages", "areaChart", t, {"Category": [("c", "Age")], "Y": [("m", pop)]}, f, f"{pop} by single year of age", *g(mw + gap, 176, sw, 250), nz(), tip=tip, sort=("c", "Age", "Ascending")))
    vis.append(v_gen(pid, "life", "donutChart", t, {"Category": [("c", life)], "Y": [("m", pop)]}, f, f"{pop} by {lab(life)}", *g(mw + gap, 438, sw, 270), nz(), tip=tip, legend=True))

    pid, vis, nz = c.new_page("years", "The first year and the last")
    half = (CW - gap) / 2
    vis.append(pyramid(pid, "pyr-first", "2020", g(0, 64, half, 400), nz(), filt=(yr, [2020])))
    vis.append(pyramid(pid, "pyr-last", "2024", g(half + gap, 64, half, 400), nz(), filt=(yr, [2024])))
    vis.append(v_gen(pid, "change", "clusteredColumnChart", t, {"Category": [("c", ageg)], "Y": [("m", change)]}, f, f"{change} by {lab(ageg)}", *g(0, 476, CW, 232), nz(), tip=tip,
                     sort=("c", ageg, "Ascending")))

    pid, vis, nz = c.new_page("states", "State by state")
    w1 = round(CW * 0.46)
    vis.append(v_tilemap(pid, t, "Grid_row", "Grid_col", tile, p65, f, f"{p65} by state (one square a state; the older, the stronger)", *g(0, 64, w1, 644), nz(), size=20, padding=12))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", st)], "X": [("m", p15)], "Y": [("m", p65)], "Size": [("m", pop)]}, f, f"{p65} against {lab(p15)} by {lab(st)}",
                     *g(w1 + gap, 64, CW - w1 - gap, 296), nz(), tip=tip))
    vis.append(v_gen(pid, "age", "clusteredBarChart", t, {"Category": [("c", st)], "Y": [("m", avg_age)]}, f, f"{avg_age} by {lab(st)}", *g(w1 + gap, 372, CW - w1 - gap, 336), nz(), tip=tip,
                     sort=("m", avg_age, "Descending")))

    pid, vis, nz = c.new_page("regions", "Four regions, four shapes")
    half = (CW - gap) / 2
    for i, rname in enumerate(["Northeast", "Midwest", "South", "West"]):
        vis.append(pyramid(pid, "pyr-" + rname, rname, g((i % 2) * (half + gap), 64 + (i // 2) * 328, half, 316), nz(), filt=(reg, [rname]), legend=i == 0))

    pid, vis, nz = c.new_page("generations", "Who is in each age group")
    vis.append(v_gen(pid, "gen", "barChart", t, {"Category": [("c", ageg)], "Series": [("c", gen)], "Y": [("m", pop)]}, f, f"{pop} by {lab(ageg)} and {lab(gen)}", *g(0, 64, mw, 644), nz(), tip=tip,
                     legend=True, sort=("c", ageg, "Ascending")))
    vis.append(v_gen(pid, "years", "columnChart", t, {"Category": [("c", yr)], "Series": [("c", gen)], "Y": [("m", pop)]}, f, f"{pop} by year and {lab(gen)}", *g(mw + gap, 64, sw, 296), nz(), tip=tip,
                     sort=("c", yr, "Ascending")))
    vis.append(v_treemap(pid, t, fld_col(t, reg), reg, pop, f[pop], f"{pop} by {lab(reg)}", *g(mw + gap, 372, sw, 336), nz(), tip=tip))


def layout_bump(c):
    """A ranking over time: dims = city, region, decade (text), group (regular or short stay), entry type, state; needs a Census_year-like column named in the measures; measures: 1 rank
    shown negative without a sign (so that 1 is at the top), 2 population, 3 average rank, 4 best rank, 5 decades in the top 10, 6 rank change, 7 growth, 8 cities, 9 rank score
    (11 minus rank, for the colours), 10 largest population, 11 rank as text for the table cells. Pages: Bump, Flows, Rank table, Staying power, Size."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    city, reg, dec, grp, entry, state = (c.d(i) for i in range(6))
    rank_axis, pop, avg_rank, best, decades, change, growth, cities, score, maxpop, rank_pos = (c.m(i) for i in range(11))
    rows = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    regular = ["1 Regular (6+ decades)"]
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [cities, rows, growth, maxpop], h=90, spark=0)
    vis.append(v_gen(pid, "bump", "lineChart", t, {"Category": [("c", dec)], "Series": [("c", city)], "Y": [("m", rank_axis)]}, f, "Rank by census: 1 is the largest city (cities that stayed in the top 10 for six decades or more)",
                     *g(0, 166, CW, 342), nz(), tip=tip, legend=True, sort=("c", dec, "Ascending"), vfilter=(grp, regular),
                     extra={"lineStyles": {"strokeWidth": num(4), "showMarker": flag(True), "markerSize": num(9)}}))
    vis.append(v_gen(pid, "region", "columnChart", t, {"Category": [("c", dec)], "Series": [("c", reg)], "Y": [("m", rows)]}, f, f"Places in the top 10 by {lab(reg)}", *g(0, 520, mw, 188), nz(), tip=tip,
                     legend=True, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "stay", "clusteredBarChart", t, {"Category": [("c", city)], "Y": [("m", decades)]}, f, f"{decades} by {lab(city)}", *g(mw + gap, 520, sw, 188), nz(), tip=tip,
                     sort=("m", decades, "Descending")))

    pid, vis, nz = c.new_page("flows", "How the order changed")
    vis.append(v_gen(pid, "ribbon", "ribbonChart", t, {"Category": [("c", dec)], "Series": [("c", city)], "Y": [("m", pop)]}, f, "Population by census: the ribbons show who overtook whom", *g(0, 64, CW, 400),
                     nz(), tip=tip, legend=True, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "entry", "hundredPercentStackedColumnChart", t, {"Category": [("c", dec)], "Series": [("c", entry)], "Y": [("m", rows)]}, f, "New faces in the top 10 each census", *g(0, 476, mw, 232),
                     nz(), tip=tip, legend=True, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "growth", "clusteredColumnChart", t, {"Category": [("c", dec)], "Y": [("m", growth)]}, f, growth, *g(mw + gap, 476, sw, 232), nz(), tip=tip, sort=("c", dec, "Ascending")))

    pid, vis, nz = c.new_page("table", "Rank by census")
    vis.append(v_heat(pid, t, city, dec, rank_pos, f, "Rank in each census (blank: not in the top 10; the stronger the colour, the nearer the top)", *g(0, 64, CW, 644), nz(), color_measure=score, size=10, totals=False))

    pid, vis, nz = c.new_page("staying", "Who stays, who falls")
    vis.append(v_gen(pid, "change", "clusteredBarChart", t, {"Category": [("c", city)], "Y": [("m", change)]}, f, f"{change}, summed over all censuses", *g(0, 64, sw, 644), nz(), tip=tip,
                     sort=("m", change, "Descending")))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", city)], "X": [("m", decades)], "Y": [("m", avg_rank)], "Size": [("m", maxpop)]}, f, f"{avg_rank} against {lab(decades)}",
                     *g(sw + gap, 64, mw, 296), nz(), tip=tip))
    vis.append(v_gen(pid, "best", "clusteredColumnChart", t, {"Category": [("c", reg)], "Y": [("m", cities)]}, f, f"{cities} by {lab(reg)}", *g(sw + gap, 372, mw, 336), nz(), tip=tip,
                     sort=("m", cities, "Descending")))

    pid, vis, nz = c.new_page("size", "How big they got")
    vis.append(v_gen(pid, "pop", "lineChart", t, {"Category": [("c", dec)], "Series": [("c", city)], "Y": [("m", pop)]}, f, "Population by census (regular top-10 cities)", *g(0, 64, mw, 400), nz(), tip=tip,
                     legend=True, sort=("c", dec, "Ascending"), vfilter=(grp, regular)))
    vis.append(v_treemap(pid, t, fld_col(t, city), city, pop, f[pop], "The top 10 of the latest census", *g(mw + gap, 64, sw, 400), nz(), tip=tip))
    vis.append(v_rank(pid, t, [city, state], [pop, rank_pos, growth], pop, f, "The top 10 of the latest census", *g(0, 476, CW, 232), nz(), pop, vfilter=(dec, [2020])))


def layout_people(c):
    """Laureates (one row a person and prize): dims = category, decade, gender, continent, country group (top countries and Other), age band, prize sharing, era, birth country;
    needs columns Award_year, Age_at_award and Laureate_prize (unique) and Laureate; measures: 1 prizes (distinct), 2 share of women, 3 women, 4 average age, 5 median age,
    6 countries, 7 laureates per prize, 8 youngest, 9 oldest, 10 award year (average, for the dot plot). Pages: Overview, Age, Women, Places, Shared."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    cat, dec, gen, cont, cg, ageb, shared, era, country = (c.d(i) for i in range(9))
    prizes, wshare, women, avg_age, med_age, countries, per_prize, youngest, oldest, yr = (c.m(i) for i in range(10))
    rows = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [rows, prizes, wshare, avg_age, countries], h=100, spark=0, plain=[rows])
    vis.append(v_gen(pid, "decades", "columnChart", t, {"Category": [("c", dec)], "Series": [("c", cat)], "Y": [("m", rows)]}, f, f"{rows} by {lab(dec)} and {lab(cat)}", *g(0, 176, mw, 260), nz(), tip=tip,
                     legend=True, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "cont", "hundredPercentStackedAreaChart", t, {"Category": [("c", dec)], "Series": [("c", cont)], "Y": [("m", rows)]}, f, f"Share of {rows.lower()} by {lab(cont)}",
                     *g(mw + gap, 176, sw, 260), nz(), tip=tip, legend=True, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "country", "clusteredBarChart", t, {"Category": [("c", cg)], "Y": [("m", rows)]}, f, f"{rows} by country of birth", *g(0, 448, sw, 260), nz(), tip=tip,
                     sort=("m", rows, "Descending")))
    vis.append(v_gen(pid, "dots", "scatterChart", t, {"Category": [("c", "Laureate_prize")], "X": [("m", yr)], "Y": [("m", avg_age)], "Series": [("c", cat)]}, f, f"{avg_age} at the award: one dot a laureate",
                     *g(sw + gap, 448, mw, 260), nz(), tip=tip, legend=True, no_labels=True, ranges=((1895, 2030), (10, 100))))

    pid, vis, nz = c.new_page("age", "How old they were")
    half = (mw - gap) / 2
    vis.append(v_gen(pid, "dots", "scatterChart", t, {"Category": [("c", "Laureate_prize")], "X": [("m", yr)], "Y": [("m", avg_age)], "Series": [("c", cat)]}, f, f"{avg_age} at the award, by year of the award",
                     *g(0, 64, mw, 330), nz(), tip=tip, legend=True, no_labels=True, ranges=((1895, 2030), (10, 100))))
    vis.append(v_gen(pid, "line", "lineChart", t, {"Category": [("c", dec)], "Series": [("c", cat)], "Y": [("m", avg_age)]}, f, f"{avg_age} by {lab(dec)} and {lab(cat)}", *g(mw + gap, 64, sw, 330), nz(),
                     tip=tip, legend=True, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "bands", "clusteredColumnChart", t, {"Category": [("c", ageb)], "Y": [("m", rows)]}, f, f"{rows} by {lab(ageb)}", *g(0, 406, sw, 302), nz(), tip=tip, sort=("c", ageb, "Ascending")))
    vis.append(v_rank(pid, t, ["Laureate", cat], [yr, avg_age], avg_age, f, "The oldest (80 and over)", *g(sw + gap, 406, half, 302), nz(), avg_age, vfilter=(ageb, ["6 80 and over"])))
    vis.append(v_rank(pid, t, ["Laureate", cat], [yr, avg_age], avg_age, f, "The youngest (under 40)", *g(sw + gap + half + gap, 406, half, 302), nz(), avg_age, vfilter=(ageb, ["1 Under 40"]),
                      direction="Ascending"))

    pid, vis, nz = c.new_page("women", "Women among the laureates")
    vis.append(v_gen(pid, "share", "clusteredColumnChart", t, {"Category": [("c", dec)], "Y": [("m", wshare)]}, f, f"{wshare} by {lab(dec)}", *g(0, 64, mw, 296), nz(), tip=tip, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "bycat", "clusteredBarChart", t, {"Category": [("c", cat)], "Y": [("m", women)]}, f, f"{women} by {lab(cat)}", *g(mw + gap, 64, sw, 296), nz(), tip=tip,
                     sort=("m", women, "Descending")))
    vis.append(v_gen(pid, "mix", "hundredPercentStackedColumnChart", t, {"Category": [("c", dec)], "Series": [("c", gen)], "Y": [("m", rows)]}, f, f"Share of {rows.lower()} by {lab(gen)} and {lab(dec)}",
                     *g(0, 372, mw, 336), nz(), tip=tip, legend=True, sort=("c", dec, "Ascending")))
    vis.append(v_rank(pid, t, ["Laureate", cat], [yr, avg_age], avg_age, f, "Every woman laureate, latest first", *g(mw + gap, 372, sw, 336), nz(), yr, vfilter=(gen, ["Woman"])))

    pid, vis, nz = c.new_page("places", "Where they were born")
    vis.append(v_heat(pid, t, cg, cat, rows, f, f"{rows}: {lab(cg)} by {lab(cat)} (the stronger the colour, the more)", *g(0, 64, mw, 400), nz(), size=12, totals=False))
    vis.append(v_treemap(pid, t, fld_col(t, country), country, rows, f[rows], f"{rows} by {lab(country)}", *g(mw + gap, 64, sw, 400), nz(), tip=tip))
    vis.append(v_gen(pid, "cont", "clusteredColumnChart", t, {"Category": [("c", cont)], "Y": [("m", rows)]}, f, f"{rows} by {lab(cont)}", *g(0, 476, sw, 232), nz(), tip=tip, sort=("m", rows, "Descending")))
    vis.append(v_gen(pid, "era", "hundredPercentStackedColumnChart", t, {"Category": [("c", era)], "Series": [("c", cg)], "Y": [("m", rows)]}, f, f"Share of {rows.lower()} by {lab(cg)} and {lab(era)}",
                     *g(sw + gap, 476, mw, 232), nz(), tip=tip, legend=True, sort=("c", era, "Ascending")))

    pid, vis, nz = c.new_page("shared", "Sole winners and shared prizes")
    vis.append(v_gen(pid, "shared", "hundredPercentStackedColumnChart", t, {"Category": [("c", dec)], "Series": [("c", shared)], "Y": [("m", rows)]}, f, f"Share of {rows.lower()} by {lab(shared)} and {lab(dec)}",
                     *g(0, 64, mw, 296), nz(), tip=tip, legend=True, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "per", "clusteredColumnChart", t, {"Category": [("c", dec)], "Y": [("m", per_prize)]}, f, f"{per_prize} by {lab(dec)}", *g(mw + gap, 64, sw, 296), nz(), tip=tip,
                     sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "bycat", "barChart", t, {"Category": [("c", cat)], "Series": [("c", shared)], "Y": [("m", rows)]}, f, f"{rows} by {lab(cat)} and {lab(shared)}", *g(0, 372, mw, 336), nz(), tip=tip,
                     legend=True, sort=("c", cat, "Ascending")))
    vis.append(v_gen(pid, "percat", "clusteredBarChart", t, {"Category": [("c", cat)], "Y": [("m", per_prize)]}, f, f"{per_prize} by {lab(cat)}", *g(mw + gap, 372, sw, 336), nz(), tip=tip,
                     sort=("m", per_prize, "Descending")))


CYCLES = [f"Cycle {i:02d}" for i in range(1, 26)]


def layout_cycle(c):
    """A long monthly series with cycles: dims = cycle (text like Cycle 07), decade, century, calendar month, year in the cycle, activity band, data quality; needs a date (so Year and
    Month) and a column Months_since_minimum; measures: 1 average monthly number, 2 smoothed average, 3 highest month, 4 peak of the smoothed number, 5 cycles, 6 cycle length in years,
    7 share of quiet months, 8 quiet months. Pages: Overview, Cycles, Heat map, Strength, Quiet times."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    cyc, dec, cen, mon, cyr, act, qual = (c.d(i) for i in range(7))
    avg, smooth, top, peak, cycles, length, qshare, qcount = (c.m(i) for i in range(8))
    rows = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    half = (CW - gap) / 2
    scalar = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(0), "end": num(160)}}
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [rows, avg, top, cycles, qshare], h=100, spark=0, plain=[rows])
    vis.append(v_gen(pid, "months", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", avg), ("m", smooth)]}, f, f"{avg} and {lab(smooth)}, month by month", *g(0, 176, CW, 270), nz(), tip=tip,
                     legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "peaks", "clusteredColumnChart", t, {"Category": [("c", cyc)], "Y": [("m", peak)]}, f, f"{peak} in each cycle", *g(0, 458, mw, 250), nz(), tip=tip, sort=("c", cyc, "Ascending"),
                     vfilter=(cyc, CYCLES)))
    vis.append(v_gen(pid, "levels", "donutChart", t, {"Category": [("c", act)], "Y": [("m", rows)]}, f, f"{rows} by {lab(act)}", *g(mw + gap, 458, sw, 250), nz(), tip=tip, legend=True, units=1))

    pid, vis, nz = c.new_page("cycles", "Every cycle from its minimum")
    vis.append(v_gen(pid, "early", "lineChart", t, {"Category": [("c", "Months_since_minimum")], "Series": [("c", cyc)], "Y": [("m", smooth)]}, f, f"Cycles 1 to 12: {lab(smooth)}, months since the minimum",
                     *g(0, 64, half, 330), nz(), tip=tip, legend=True, sort=("c", "Months_since_minimum", "Ascending"), vfilter=(cyc, CYCLES[:12]), extra=scalar))
    vis.append(v_gen(pid, "late", "lineChart", t, {"Category": [("c", "Months_since_minimum")], "Series": [("c", cyc)], "Y": [("m", smooth)]}, f, f"Cycles 13 to 25: {lab(smooth)}, months since the minimum",
                     *g(half + gap, 64, half, 330), nz(), tip=tip, legend=True, sort=("c", "Months_since_minimum", "Ascending"), vfilter=(cyc, CYCLES[12:]), extra=scalar))
    vis.append(v_gen(pid, "profile", "areaChart", t, {"Category": [("c", cyr)], "Y": [("m", smooth)]}, f, f"The typical cycle: {lab(smooth)} by year of the cycle", *g(0, 406, mw, 302), nz(), tip=tip,
                     sort=("c", cyr, "Ascending"), vfilter=(cyr, list(range(1, 14)))))
    vis.append(v_gen(pid, "length", "clusteredColumnChart", t, {"Category": [("c", cyc)], "Y": [("m", length)]}, f, f"{length} of each completed cycle", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("c", cyc, "Ascending"), vfilter=(cyc, CYCLES[:24])))

    pid, vis, nz = c.new_page("heat", "Cycle by cycle, year by year")
    vis.append(v_heat(pid, t, cyc, cyr, avg, f, f"{avg} by cycle and year of the cycle (the stronger the colour, the more spots)", *g(0, 64, CW, 644), nz(), size=12, totals=False))

    pid, vis, nz = c.new_page("strength", "Strong cycles and weak ones")
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", cyc)], "X": [("m", length)], "Y": [("m", peak)], "Size": [("m", rows)]}, f, f"{peak} against {lab(length)}, a dot a cycle",
                     *g(0, 64, mw, 330), nz(), tip=tip, vfilter=(cyc, CYCLES[:24])))
    vis.append(v_rank(pid, t, [cyc], [peak, length, avg, qshare], peak, f, "The cycles by peak", *g(mw + gap, 64, sw, 330), nz(), peak, vfilter=(cyc, CYCLES)))
    vis.append(v_gen(pid, "top", "clusteredBarChart", t, {"Category": [("c", cyc)], "Y": [("m", top)]}, f, f"{top} in each cycle", *g(0, 406, mw, 302), nz(), tip=tip, sort=("c", cyc, "Ascending"),
                     vfilter=(cyc, CYCLES)))
    vis.append(v_gen(pid, "cent", "clusteredColumnChart", t, {"Category": [("c", cen)], "Y": [("m", avg)]}, f, f"{avg} by {lab(cen)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", cen, "Ascending")))

    pid, vis, nz = c.new_page("quiet", "Quiet times and busy times")
    vis.append(v_gen(pid, "bands", "hundredPercentStackedColumnChart", t, {"Category": [("c", dec)], "Series": [("c", act)], "Y": [("m", rows)]}, f, f"Share of months by {lab(act)} and {lab(dec)}",
                     *g(0, 64, CW, 300), nz(), tip=tip, legend=True, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "quiet", "clusteredColumnChart", t, {"Category": [("c", dec)], "Y": [("m", qcount)]}, f, f"{qcount} by {lab(dec)}", *g(0, 376, mw, 332), nz(), tip=tip, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "month", "clusteredColumnChart", t, {"Category": [("c", mon)], "Y": [("m", avg)]}, f, f"{avg} by calendar month (the sun has no seasons)", *g(mw + gap, 376, sw, 332), nz(), tip=tip,
                     sort=("c", mon, "Ascending")))


def layout_quake(c):
    """Earthquakes (one row a quake): dims = magnitude band, magnitude step (text, 6.0 to 9.5), depth class, depth band, region group, region, decade, hemisphere, magnitude type; needs a date
    (so Year) and columns Cell (a 5-degree cell), Cell_lat and Cell_lon; measures: 1 average magnitude, 2 largest magnitude, 3 average depth, 4 quakes of magnitude 7 and over,
    5 of 8 and over, 6 share deeper than 300 km, 7 share shallower than 70 km, 8 cell longitude, 9 cell latitude, 10 regions, 11 base-10 logarithm of the number of quakes. Pages: Map, Magnitude, Depth, Regions, Time."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    magb, mags, depc, depb, regg, reg, dec, hemi, mtype = (c.d(i) for i in range(9))
    avg_mag, max_mag, avg_depth, m7, m8, deep, shallow, cell_lon, cell_lat, regions, log_count = (c.m(i) for i in range(11))
    rows = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    year_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1950), "end": num(2025)}, "valueAxis": {"start": num(0)}}
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [rows, m7, max_mag, avg_depth, regions], h=90, spark=0, plain=[rows, m7])
    vis.append(v_gen(pid, "map", "scatterChart", t, {"Category": [("c", "Cell")], "X": [("m", cell_lon)], "Y": [("m", cell_lat)], "Size": [("m", rows)], "Series": [("c", depc)]}, f,
                     f"Where they happen: a dot for every 5-degree cell (size: {rows.lower()}; colour: {lab(depc)})", *g(0, 166, CW, 542), nz(), tip=tip, legend=True, no_labels=True,
                     ranges=((-180, 180), (-90, 90)),
                     colors=(depc, {"1 Shallow (under 70 km)": STYLE["series"][1], "2 Intermediate (70-300 km)": STYLE["series"][2], "3 Deep (over 300 km)": STYLE["series"][0]})))

    pid, vis, nz = c.new_page("magnitude", "Big ones are rare")
    vis.append(v_gen(pid, "funnel", "funnel", t, {"Category": [("c", magb)], "Y": [("m", rows)]}, f, f"{rows} by {lab(magb)}", *g(0, 64, sw, 330), nz(), tip=tip, sort=("c", magb, "Ascending"), units=1))
    vis.append(v_gen(pid, "log", "lineChart", t, {"Category": [("c", mags)], "Y": [("m", log_count)]}, f, f"{log_count} by {lab(mags)}: a straight line, about 10 times fewer for every whole point", *g(sw + gap, 64, mw, 330),
                     nz(), tip=tip, sort=("c", mags, "Ascending"), extra={"lineStyles": {"strokeWidth": num(4), "showMarker": flag(True), "markerSize": num(8)}, "valueAxis": {"show": flag(True)}}))
    vis.append(v_gen(pid, "m7", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", m7)]}, f, f"{m7} by year", *g(0, 406, mw, 302), nz(), tip=tip, sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "dec", "clusteredColumnChart", t, {"Category": [("c", dec)], "Y": [("m", rows)]}, f, f"{rows} by {lab(dec)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", dec, "Ascending"), units=1))

    pid, vis, nz = c.new_page("depth", "Shallow, deep and in between")
    vis.append(v_gen(pid, "band", "clusteredColumnChart", t, {"Category": [("c", depb)], "Y": [("m", rows)]}, f, f"{rows} by {lab(depb)}", *g(0, 64, mw, 330), nz(), tip=tip, sort=("c", depb, "Ascending"), units=1))
    vis.append(v_gen(pid, "class", "donutChart", t, {"Category": [("c", depc)], "Y": [("m", rows)]}, f, f"{rows} by {lab(depc)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, units=1))
    vis.append(v_gen(pid, "regdepth", "hundredPercentStackedBarChart", t, {"Category": [("c", regg)], "Series": [("c", depc)], "Y": [("m", rows)]}, f, f"Share of {rows.lower()} by {lab(regg)} and {lab(depc)}",
                     *g(0, 406, mw, 302), nz(), tip=tip, legend=True, sort=("c", regg, "Ascending")))
    vis.append(v_gen(pid, "avgdepth", "clusteredBarChart", t, {"Category": [("c", regg)], "Y": [("m", avg_depth)]}, f, f"{avg_depth} by {lab(regg)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", avg_depth, "Descending")))

    pid, vis, nz = c.new_page("regions", "The usual places")
    vis.append(v_gen(pid, "regions", "clusteredBarChart", t, {"Category": [("c", regg)], "Y": [("m", rows)]}, f, f"{rows} by {lab(regg)}", *g(0, 64, sw, 644), nz(), tip=tip, sort=("m", rows, "Descending"), units=1))
    vis.append(v_treemap(pid, t, fld_col(t, reg), reg, rows, f[rows], f"{rows} by {lab(reg)}", *g(sw + gap, 64, mw, 330), nz(), tip=tip))
    vis.append(v_rank(pid, t, [regg], [rows, max_mag, avg_depth, m7], rows, f, "Regions compared", *g(sw + gap, 406, mw, 302), nz(), rows))

    pid, vis, nz = c.new_page("time", "Decade by decade")
    vis.append(v_heat(pid, t, dec, magb, rows, f, f"{rows}: {lab(dec)} by {lab(magb)}", *g(0, 64, sw, 330), nz(), size=12, totals=False))
    vis.append(v_gen(pid, "years", "areaChart", t, {"Category": [("c", "Year")], "Y": [("m", rows)]}, f, f"{rows} by year", *g(sw + gap, 64, mw, 330), nz(), tip=tip, sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_rank(pid, t, ["Date", "Place", regg], [max_mag, avg_depth], max_mag, f, "The great earthquakes (magnitude 8 and over), strongest first", *g(0, 406, CW, 302), nz(), max_mag,
                      vfilter=(magb, ["5 8.0 and over"])))


def layout_desk(c):
    """A service desk (one row a ticket): dims = resolution band, complaint group, borough, agency (group), channel, weekday, status, month name, location type; needs a date (so Month and Year) and
    columns Hour, Days_to_close, Agency_code and Agency_name; measures: 1 closed, 2 closure rate, 3 closed within 3 days, 4 share closed within 3 days, 5 median days to close,
    6 average days to close, 7 not closed, 8 agencies, 9 complaint types. Pages: Overview, Agencies, Time, Complaints, Boroughs."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    res, grp, bor, agy, chan, wday, stat, mon, loc = (c.d(i) for i in range(9))
    closed, crate, in3, in3s, med, avgd, notcl, agencies, ctypes = (c.m(i) for i in range(9))
    rows = c.rows_name
    ww1, ww2, ww3 = round(CW * 0.25), round(CW * 0.29), round(CW * 0.22)
    ww4 = CW - ww1 - ww2 - ww3 - 3 * gap
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [rows, closed, crate, in3s], h=100, spark=4, plain=[rows, closed])
    vis.append(v_gen(pid, "res", "donutChart", t, {"Category": [("c", res)], "Y": [("m", rows)]}, f, f"{rows} by {lab(res)}", *g(0, 176, ww1, 262), nz(), tip=tip, legend=True, units=1))
    vis.append(v_gen(pid, "grp", "clusteredBarChart", t, {"Category": [("c", grp)], "Y": [("m", rows)]}, f, f"{rows} by {lab(grp)}", *g(ww1 + gap, 176, ww2, 262), nz(), tip=tip, sort=("m", rows, "Descending"), units=1))
    vis.append(v_gen(pid, "bor", "clusteredBarChart", t, {"Category": [("c", bor)], "Y": [("m", rows)]}, f, f"{rows} by {lab(bor)}", *g(ww1 + ww2 + 2 * gap, 176, ww3, 262), nz(), tip=tip, sort=("m", rows, "Descending"), units=1))
    vis.append(v_gen(pid, "agy", "clusteredBarChart", t, {"Category": [("c", agy)], "Y": [("m", rows)]}, f, f"Top agencies: {rows.lower()}", *g(ww1 + ww2 + ww3 + 3 * gap, 176, ww4, 262), nz(), tip=tip,
                     sort=("m", rows, "Descending"), units=1))
    vis.append(v_gen(pid, "chan", "donutChart", t, {"Category": [("c", chan)], "Y": [("m", rows)]}, f, f"{rows} by {lab(chan)}", *g(0, 450, ww1, 258), nz(), tip=tip, legend=True, units=1))
    vis.append(v_gen(pid, "time", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", rows), ("m", closed)]}, f, f"{rows} and {lab(closed)} by month", *g(ww1 + gap, 450, ww2 + ww3 + gap, 258), nz(),
                     tip=tip, legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "speed", "clusteredBarChart", t, {"Category": [("c", chan)], "Y": [("m", in3s)]}, f, f"{in3s} by {lab(chan)}", *g(ww1 + ww2 + ww3 + 3 * gap, 450, ww4, 258), nz(), tip=tip,
                     sort=("m", in3s, "Descending")))

    pid, vis, nz = c.new_page("agencies", "Which agencies close fastest")
    vis.append(v_rank(pid, t, ["Agency_code", "Agency_name"], [rows, crate, in3s, med], rows, f, "Agencies compared (every agency in the sample)", *g(0, 64, mw, 644), nz(), rows))
    vis.append(v_gen(pid, "median", "clusteredBarChart", t, {"Category": [("c", agy)], "Y": [("m", med)]}, f, f"{med} by {lab(agy)}", *g(mw + gap, 64, sw, 296), nz(), tip=tip, sort=("m", med, "Descending")))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", "Agency_code")], "X": [("m", med)], "Y": [("m", rows)], "Size": [("m", agencies)]}, f, f"{rows} against {lab(med)}, a dot an agency",
                     *g(mw + gap, 372, sw, 336), nz(), tip=tip))

    pid, vis, nz = c.new_page("time", "When requests come in")
    vis.append(v_heat(pid, t, wday, "Hour", rows, f, f"{rows}: {lab(wday)} by hour of the day (the stronger the colour, the more)", *g(0, 64, CW, 300), nz(), size=14, totals=False))
    vis.append(v_gen(pid, "hours", "areaChart", t, {"Category": [("c", "Hour")], "Y": [("m", rows)]}, f, f"{rows} by hour of the day", *g(0, 376, mw, 332), nz(), tip=tip, sort=("c", "Hour", "Ascending")))
    vis.append(v_gen(pid, "weekday", "clusteredColumnChart", t, {"Category": [("c", wday)], "Y": [("m", rows)]}, f, f"{rows} by {lab(wday)}", *g(mw + gap, 376, sw, 332), nz(), tip=tip, sort=("c", wday, "Ascending"), units=1))

    pid, vis, nz = c.new_page("complaints", "What people report")
    vis.append(v_treemap(pid, t, fld_col(t, grp), grp, rows, f[rows], f"{rows} by {lab(grp)}", *g(0, 64, mw, 330), nz(), tip=tip))
    vis.append(v_gen(pid, "median", "clusteredBarChart", t, {"Category": [("c", grp)], "Y": [("m", med)]}, f, f"{med} by {lab(grp)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", med, "Descending")))
    vis.append(v_rank(pid, t, [grp], [rows, crate, in3s, med], in3s, f, "Complaint groups compared", *g(0, 406, mw, 302), nz(), rows))
    vis.append(v_gen(pid, "bands", "hundredPercentStackedBarChart", t, {"Category": [("c", grp)], "Series": [("c", res)], "Y": [("m", rows)]}, f, f"Share of {rows.lower()} by {lab(res)}",
                     *g(mw + gap, 406, sw, 302), nz(), tip=tip, legend=True, sort=("c", grp, "Ascending")))

    pid, vis, nz = c.new_page("boroughs", "Borough by borough")
    vis.append(v_gen(pid, "bor", "clusteredColumnChart", t, {"Category": [("c", bor)], "Y": [("m", rows)]}, f, f"{rows} by {lab(bor)}", *g(0, 64, sw, 330), nz(), tip=tip, sort=("m", rows, "Descending"), units=1))
    vis.append(v_gen(pid, "chan", "hundredPercentStackedColumnChart", t, {"Category": [("c", bor)], "Series": [("c", chan)], "Y": [("m", rows)]}, f, f"Share of {rows.lower()} by {lab(chan)} in each {lab(bor)}",
                     *g(sw + gap, 64, mw, 330), nz(), tip=tip, legend=True, sort=("c", bor, "Ascending")))
    vis.append(v_matrix(pid, t, [bor], [res], [rows], f, f"{rows} by {lab(bor)} and {lab(res)}", *g(0, 406, mw, 302), nz()))
    vis.append(v_gen(pid, "speed", "clusteredBarChart", t, {"Category": [("c", bor)], "Y": [("m", in3s)]}, f, f"{in3s} by {lab(bor)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("m", in3s, "Descending")))


def layout_market(c):
    """A rental market (one row a listing): dims = district, neighbourhood, room type, property type, price band, rating band, availability band, host type, licence, group size, superhost, activity;
    needs columns Price, Cell, Listing_id, First_review_year, Host_name; measures: 1 average price, 2 median price, 3 average rating, 4 share of superhosts, 5 share of entire homes,
    6 share of professional hosts, 7 average availability, 8 reviews in the last 12 months, 9 hosts, 10 neighbourhoods, 11 cell longitude, 12 cell latitude, 13 average price per guest.
    Pages: Dashboard, Map, Prices, Hosts, Stays."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    dist, nb, room, prop, pband, rband, aband, htype, lic, gsize, sup, act = (c.d(i) for i in range(12))
    avgp, medp, rating, supshare, entshare, proshare, avail, rev12, hosts, nbs, cell_lon, cell_lat, ppg = (c.m(i) for i in range(13))
    rows = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    third = round((CW - 2 * gap) / 3)
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [rows, avgp, rating, supshare, hosts], h=100, spark=0, plain=[rows, hosts])
    vis.append(v_gen(pid, "cohort", "areaChart", t, {"Category": [("c", "First_review_year")], "Y": [("m", rows)]}, f, f"{rows} by year of the first review (when they started to get guests)", *g(0, 176, mw, 262),
                     nz(), tip=tip, sort=("c", "First_review_year", "Ascending"), units=1, vfilter=("First_review_year", list(range(2010, 2027)))))
    vis.append(v_gen(pid, "room", "donutChart", t, {"Category": [("c", room)], "Y": [("m", rows)]}, f, f"{rows} by {lab(room)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip, legend=True, units=1))
    vis.append(v_gen(pid, "price", "clusteredColumnChart", t, {"Category": [("c", pband)], "Y": [("m", rows)]}, f, f"{rows} by {lab(pband)}", *g(0, 450, third, 258), nz(), tip=tip, sort=("c", pband, "Ascending"), units=1))
    vis.append(v_gen(pid, "dist", "clusteredBarChart", t, {"Category": [("c", dist)], "Y": [("m", avgp)]}, f, f"{avgp} by {lab(dist)}", *g(third + gap, 450, third, 258), nz(), tip=tip, sort=("m", avgp, "Descending")))
    vis.append(v_gen(pid, "host", "donutChart", t, {"Category": [("c", htype)], "Y": [("m", rows)]}, f, f"{rows} by {lab(htype)}", *g(2 * (third + gap), 450, third, 258), nz(), tip=tip, legend=True, units=1))

    pid, vis, nz = c.new_page("map", "Where the listings are")
    vis.append(v_gen(pid, "map", "scatterChart", t, {"Category": [("c", "Cell")], "X": [("m", cell_lon)], "Y": [("m", cell_lat)], "Size": [("m", rows)]}, f,
                     f"A dot for every 0.01-degree cell (size: {rows.lower()})", *g(0, 64, mw, 644), nz(), tip=tip, no_labels=True, ranges=((2.07, 2.24), (41.34, 41.47))))
    vis.append(v_gen(pid, "dist", "clusteredBarChart", t, {"Category": [("c", dist)], "Y": [("m", rows)]}, f, f"{rows} by {lab(dist)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", rows, "Descending"), units=1))
    vis.append(v_rank(pid, t, [nb], [rows, avgp, rating], rows, f, "Neighbourhoods compared", *g(mw + gap, 406, sw, 302), nz(), rows))

    pid, vis, nz = c.new_page("prices", "What a night costs")
    vis.append(v_heat(pid, t, dist, room, avgp, f, f"{avgp}: {lab(dist)} by {lab(room)} (the stronger the colour, the dearer)", *g(0, 64, mw, 330), nz(), size=11, totals=False))
    vis.append(v_gen(pid, "band", "hundredPercentStackedBarChart", t, {"Category": [("c", dist)], "Series": [("c", pband)], "Y": [("m", rows)]}, f, f"Share of {rows.lower()} by {lab(pband)}", *g(mw + gap, 64, sw, 330),
                     nz(), tip=tip, legend=True, sort=("c", dist, "Ascending")))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", nb)], "X": [("m", rating)], "Y": [("m", avgp)], "Size": [("m", rows)]}, f, f"{avgp} against {lab(rating)}, a dot a neighbourhood", *g(0, 406, mw, 302),
                     nz(), tip=tip))
    vis.append(v_gen(pid, "ppg", "clusteredBarChart", t, {"Category": [("c", gsize)], "Y": [("m", ppg)]}, f, f"{ppg} by {lab(gsize)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", gsize, "Ascending")))

    pid, vis, nz = c.new_page("hosts", "Who is behind the listings")
    vis.append(v_gen(pid, "type", "donutChart", t, {"Category": [("c", htype)], "Y": [("m", rows)]}, f, f"{rows} by {lab(htype)}", *g(0, 64, sw, 330), nz(), tip=tip, legend=True, units=1))
    vis.append(v_gen(pid, "typedist", "hundredPercentStackedBarChart", t, {"Category": [("c", dist)], "Series": [("c", htype)], "Y": [("m", rows)]}, f, f"Share of {rows.lower()} by {lab(htype)} in each {lab(dist)}",
                     *g(sw + gap, 64, mw, 330), nz(), tip=tip, legend=True, sort=("c", dist, "Ascending")))
    vis.append(v_rank(pid, t, ["Host_name"], [rows, avgp, rating], rows, f, "The hosts with the most listings", *g(0, 406, mw, 302), nz(), rows))
    vis.append(v_gen(pid, "super", "clusteredColumnChart", t, {"Category": [("c", sup)], "Y": [("m", rating)]}, f, f"{rating} by {lab(sup)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("m", rating, "Descending")))

    pid, vis, nz = c.new_page("stays", "Reviews, availability and licences")
    vis.append(v_gen(pid, "avail", "clusteredColumnChart", t, {"Category": [("c", aband)], "Y": [("m", rows)]}, f, f"{rows} by {lab(aband)}", *g(0, 64, third, 330), nz(), tip=tip, sort=("c", aband, "Ascending"), units=1))
    vis.append(v_gen(pid, "rating", "clusteredColumnChart", t, {"Category": [("c", rband)], "Y": [("m", rows)]}, f, f"{rows} by {lab(rband)}", *g(third + gap, 64, third, 330), nz(), tip=tip, sort=("c", rband, "Ascending"), units=1))
    vis.append(v_gen(pid, "act", "donutChart", t, {"Category": [("c", act)], "Y": [("m", rows)]}, f, f"{rows} by {lab(act)}", *g(2 * (third + gap), 64, third, 330), nz(), tip=tip, legend=True, units=1))
    vis.append(v_gen(pid, "rev", "clusteredBarChart", t, {"Category": [("c", dist)], "Y": [("m", rev12)]}, f, f"{rev12} by {lab(dist)}", *g(0, 406, sw, 302), nz(), tip=tip, sort=("m", rev12, "Descending"), units=1))
    vis.append(v_gen(pid, "lic", "hundredPercentStackedBarChart", t, {"Category": [("c", dist)], "Series": [("c", lic)], "Y": [("m", rows)]}, f, f"Share of {rows.lower()} by {lab(lic)} in each {lab(dist)}",
                     *g(sw + gap, 406, mw, 302), nz(), tip=tip, legend=True, sort=("c", dist, "Ascending")))


def layout_grid(c):
    """A power grid (one row a half-hour and a fuel): dims = fuel, source type, month name, season, hour, part of day, weekday, weekend, carbon intensity index; needs a date (so Month and Year) and the
    columns Slot and Share_pct; measures: 1 half-hours, 2 average carbon intensity, 3 renewable share, 4 low-carbon share, 5 gas share, 6 wind share, 7 solar share, 8 imports share, 9 nuclear share,
    10 cleanest half-hour, 11 dirtiest half-hour, 12 average share of generation, 13 share of clean half-hours. Pages: Overview, Mix, Rhythm, Extremes."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    fuel, src, mon, season, hour, dpart, wday, wend, idx = (c.d(i) for i in range(9))
    slots, inten, renew, lowc, gas, wind, solar, imports, nuc, cleanest, dirtiest, avgshare, cleanshare = (c.m(i) for i in range(13))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [inten, lowc, wind, gas, cleanshare], h=100, spark=4)
    vis.append(v_gen(pid, "line", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", inten)]}, f, f"{inten} by month", *g(0, 176, mw, 262), nz(), tip=tip, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "mix", "donutChart", t, {"Category": [("c", fuel)], "Y": [("m", avgshare)]}, f, f"{avgshare} by {lab(fuel)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip, legend=True))
    vis.append(v_gen(pid, "area", "stackedAreaChart", t, {"Category": [("c", "Month")], "Series": [("c", fuel)], "Y": [("m", avgshare)]}, f, f"{avgshare} by month and {lab(fuel)}", *g(0, 450, mw, 258), nz(),
                     tip=tip, legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "hour", "clusteredColumnChart", t, {"Category": [("c", hour)], "Y": [("m", inten)]}, f, f"{inten} by hour of the day", *g(mw + gap, 450, sw, 258), nz(), tip=tip, sort=("c", hour, "Ascending")))

    pid, vis, nz = c.new_page("mix", "Who generates the power")
    vis.append(v_gen(pid, "share", "hundredPercentStackedAreaChart", t, {"Category": [("c", "Month")], "Series": [("c", fuel)], "Y": [("m", avgshare)]}, f, f"Share of generation by month and {lab(fuel)}", *g(0, 64, mw, 330),
                     nz(), tip=tip, legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "src", "clusteredBarChart", t, {"Category": [("c", src)], "Y": [("m", avgshare)]}, f, f"{avgshare} by {lab(src)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", avgshare, "Descending")))
    vis.append(v_heat(pid, t, mon, hour, inten, f, f"{inten}: month by hour of the day (the stronger the colour, the dirtier)", *g(0, 406, CW, 302), nz(), size=10, totals=False))

    pid, vis, nz = c.new_page("rhythm", "A day on the grid")
    vis.append(v_gen(pid, "season", "lineChart", t, {"Category": [("c", hour)], "Series": [("c", season)], "Y": [("m", inten)]}, f, f"{inten} by hour of the day, one line a season", *g(0, 64, mw, 330), nz(), tip=tip,
                     legend=True, sort=("c", hour, "Ascending")))
    vis.append(v_gen(pid, "solar", "areaChart", t, {"Category": [("c", hour)], "Y": [("m", solar), ("m", wind)]}, f, f"{solar} and {lab(wind)} by hour of the day", *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True,
                     sort=("c", hour, "Ascending")))
    vis.append(v_gen(pid, "wend", "clusteredColumnChart", t, {"Category": [("c", wday)], "Y": [("m", inten)]}, f, f"{inten} by {lab(wday)}", *g(0, 406, sw, 302), nz(), tip=tip, sort=("c", wday, "Ascending")))
    vis.append(v_gen(pid, "part", "hundredPercentStackedColumnChart", t, {"Category": [("c", dpart)], "Series": [("c", fuel)], "Y": [("m", avgshare)]}, f, f"Share of generation by {lab(dpart)} and {lab(fuel)}",
                     *g(sw + gap, 406, mw, 302), nz(), tip=tip, legend=True, sort=("c", dpart, "Ascending")))

    pid, vis, nz = c.new_page("extremes", "Cleanest and dirtiest")
    vis.append(v_gen(pid, "index", "clusteredColumnChart", t, {"Category": [("c", idx)], "Y": [("m", slots)]}, f, f"{slots} by {lab(idx)}", *g(0, 64, sw, 330), nz(), tip=tip, sort=("c", idx, "Ascending"), units=1))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", "Date")], "X": [("m", wind)], "Y": [("m", inten)]}, f, f"{inten} against {lab(wind)}, a dot a day", *g(sw + gap, 64, mw, 330), nz(),
                     tip=tip, no_labels=True))
    vis.append(v_rank(pid, t, ["Date"], [inten, wind, gas, solar], inten, f, "Days from the dirtiest to the cleanest", *g(0, 406, mw, 302), nz(), inten))
    vis.append(v_gen(pid, "range", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", cleanest), ("m", dirtiest)]}, f, f"{cleanest} and {dirtiest} by month", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     legend=True, sort=("c", "Month", "Ascending")))


LINE_COLOURS = {"Red": "#C60C30", "Blue": "#00A1DE", "Green": "#009B3A", "Brown": "#62361B", "Orange": "#F9461C", "Purple": "#522398", "Pink": "#E27EA6", "Yellow": "#F9E300",
                "Multiple lines": "#7A7A7A", "Closed station": "#B8B8B8"}


def layout_nutri(c):
    """A food composition table (one row a food): dims = food group, energy band, main energy source, protein band, sugar band, fibre band, sodium band; measures: 1 average energy, 2 average protein,
    3 average fat, 4 average carbohydrate, 5 average fibre, 6 average sugars, 7 average sodium, 8 protein energy, 9 fat energy, 10 carbohydrate energy (sums, for 100% stacked bars), 11 average calcium,
    12 average iron, 13 average vitamin C, 14 average saturated fat, 15 average cholesterol. Pages: Overview, Macros, Rankings, Minerals, Bands."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    grp, eband, src, pband, sband, fband, nband = (c.d(i) for i in range(7))
    energy, protein, fat, carbs, fibre, sugars, sodium, e_pro, e_fat, e_carb, calcium, iron, vitc, satfat, chol = (c.m(i) for i in range(15))
    foods = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    third = round((CW - 2 * gap) / 3)
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [foods, energy, protein, fat, carbs], h=100, spark=0, plain=[foods])
    vis.append(v_treemap(pid, t, fld_col(t, grp), grp, foods, f[foods], f"{foods} by {lab(grp)}", *g(0, 176, mw, 262), nz(), tip=tip))
    vis.append(v_gen(pid, "energy", "clusteredBarChart", t, {"Category": [("c", grp)], "Y": [("m", energy)]}, f, f"{energy} by {lab(grp)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip, sort=("m", energy, "Descending")))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", grp)], "X": [("m", energy)], "Y": [("m", protein)], "Size": [("m", foods)]}, f, f"{protein} against {lab(energy)}, a dot a {lab(grp)}",
                     *g(0, 450, mw, 258), nz(), tip=tip))
    vis.append(v_gen(pid, "src", "donutChart", t, {"Category": [("c", src)], "Y": [("m", foods)]}, f, f"{foods} by {lab(src)}", *g(mw + gap, 450, sw, 258), nz(), tip=tip, legend=True))

    pid, vis, nz = c.new_page("macros", "Where the energy comes from")
    vis.append(v_gen(pid, "macros", "hundredPercentStackedBarChart", t, {"Category": [("c", grp)], "Y": [("m", e_pro), ("m", e_fat), ("m", e_carb)]}, f, f"Energy from protein, fat and carbohydrate in each {lab(grp)}",
                     *g(0, 64, mw, 644), nz(), tip=tip, legend=True, sort=("c", grp, "Ascending")))
    vis.append(v_gen(pid, "mix", "hundredPercentStackedColumnChart", t, {"Category": [("c", eband)], "Series": [("c", src)], "Y": [("m", foods)]}, f, f"{foods} by {lab(eband)} and {lab(src)}", *g(mw + gap, 64, sw, 330),
                     nz(), tip=tip, legend=True, sort=("c", eband, "Ascending")))
    vis.append(v_gen(pid, "band", "clusteredColumnChart", t, {"Category": [("c", eband)], "Y": [("m", foods)]}, f, f"{foods} by {lab(eband)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", eband, "Ascending"), units=1))

    pid, vis, nz = c.new_page("foods", "The extremes: protein, fibre and salt")
    vis.append(v_rank(pid, t, ["Food"], [protein], protein, f, "Most protein (per 100 g)", *g(0, 64, third, 644), nz(), protein, size=11, first_width=230))
    vis.append(v_rank(pid, t, ["Food"], [fibre], fibre, f, "Most fibre (per 100 g)", *g(third + gap, 64, third, 644), nz(), fibre, size=11, first_width=230))
    vis.append(v_rank(pid, t, ["Food"], [sodium], sodium, f, "Most sodium (per 100 g)", *g(2 * (third + gap), 64, third, 644), nz(), sodium, size=11, first_width=230))

    pid, vis, nz = c.new_page("minerals", "Vitamins and minerals")
    vis.append(v_gen(pid, "vitc", "clusteredBarChart", t, {"Category": [("c", grp)], "Y": [("m", vitc)]}, f, f"{vitc} by {lab(grp)}", *g(0, 64, third, 330), nz(), tip=tip, sort=("m", vitc, "Descending")))
    vis.append(v_gen(pid, "iron", "clusteredBarChart", t, {"Category": [("c", grp)], "Y": [("m", iron)]}, f, f"{iron} by {lab(grp)}", *g(third + gap, 64, third, 330), nz(), tip=tip, sort=("m", iron, "Descending")))
    vis.append(v_gen(pid, "calcium", "clusteredBarChart", t, {"Category": [("c", grp)], "Y": [("m", calcium)]}, f, f"{calcium} by {lab(grp)}", *g(2 * (third + gap), 64, third, 330), nz(), tip=tip,
                     sort=("m", calcium, "Descending")))
    vis.append(v_matrix(pid, t, [grp], [], [fibre, sodium, calcium, iron, vitc, satfat, chol], f, f"Average per 100 g by {lab(grp)}", *g(0, 406, CW, 302), nz()))

    pid, vis, nz = c.new_page("bands", "How much sugar, fibre and salt")
    vis.append(v_gen(pid, "sugar", "hundredPercentStackedBarChart", t, {"Category": [("c", grp)], "Series": [("c", sband)], "Y": [("m", foods)]}, f, f"Share of {foods.lower()} by {lab(sband)}", *g(0, 64, mw, 330),
                     nz(), tip=tip, legend=True, sort=("c", grp, "Ascending")))
    vis.append(v_gen(pid, "sodium", "clusteredColumnChart", t, {"Category": [("c", nband)], "Y": [("m", foods)]}, f, f"{foods} by {lab(nband)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", nband, "Ascending"), units=1))
    vis.append(v_gen(pid, "fibre", "hundredPercentStackedBarChart", t, {"Category": [("c", grp)], "Series": [("c", fband)], "Y": [("m", foods)]}, f, f"Share of {foods.lower()} by {lab(fband)}", *g(0, 406, mw, 302),
                     nz(), tip=tip, legend=True, sort=("c", grp, "Ascending")))
    vis.append(v_gen(pid, "protein", "donutChart", t, {"Category": [("c", pband)], "Y": [("m", foods)]}, f, f"{foods} by {lab(pband)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, legend=True, units=1))


def layout_orbits(c):
    """Near-Earth objects (one row an object): dims = orbit class, hazard flag, size band, discovery decade, orbit gap band, orbit shape, tilt, orbit certainty, size source; needs columns Discovery_year,
    Cell, H_class, Name, Earth_moid_ld; measures: 1 potentially hazardous, 2 share hazardous, 3 larger than 1 km, 4 median size, 5 average eccentricity, 6 average inclination, 7 average semi-major axis,
    8 cell semi-major axis, 9 cell eccentricity, 10 closest orbit gap, 11 first seen. Pages: Sky, Orbits, Size, Hazards, Discovery."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    cls, haz, sband, dec, ogap, shape, tilt, known, ssrc = (c.d(i) for i in range(9))
    haz_n, haz_share, big, med_size, ecc, incl, sma, cell_a, cell_e, closest, first = (c.m(i) for i in range(11))
    objs = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    third = round((CW - 2 * gap) / 3)
    years = list(range(1990, 2027))
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [objs, haz_n, big, med_size, haz_share], h=100, spark=0, plain=[objs, haz_n])
    vis.append(v_gen(pid, "years", "columnChart", t, {"Category": [("c", "Discovery_year")], "Series": [("c", sband)], "Y": [("m", objs)]}, f, f"{objs} by year of the first observation and {lab(sband)}", *g(0, 176, CW, 262),
                     nz(), tip=tip, legend=True, sort=("c", "Discovery_year", "Ascending"), vfilter=("Discovery_year", years)))
    vis.append(v_gen(pid, "class", "donutChart", t, {"Category": [("c", cls)], "Y": [("m", objs)]}, f, f"{objs} by {lab(cls)}", *g(0, 450, third, 258), nz(), tip=tip, legend=True, units=1))
    vis.append(v_gen(pid, "size", "clusteredColumnChart", t, {"Category": [("c", sband)], "Y": [("m", objs)]}, f, f"{objs} by {lab(sband)}", *g(third + gap, 450, third, 258), nz(), tip=tip, sort=("c", sband, "Ascending"), units=1))
    vis.append(v_gen(pid, "haz", "donutChart", t, {"Category": [("c", haz)], "Y": [("m", objs)]}, f, f"{objs} by {lab(haz)}", *g(2 * (third + gap), 450, third, 258), nz(), tip=tip, legend=True, units=1))

    pid, vis, nz = c.new_page("orbits", "The shape of the orbits")
    vis.append(v_gen(pid, "map", "scatterChart", t, {"Category": [("c", "Cell")], "X": [("m", cell_a)], "Y": [("m", cell_e)], "Size": [("m", objs)], "Series": [("c", cls)]}, f,
                     f"Orbit space: semi-major axis (AU) against eccentricity, a dot for every cell (size: {objs.lower()})", *g(0, 64, mw, 644), nz(), tip=tip, legend=True, no_labels=True, ranges=((0.4, 3.6), (0, 1))))
    vis.append(v_gen(pid, "tilt", "clusteredBarChart", t, {"Category": [("c", tilt)], "Y": [("m", objs)]}, f, f"{objs} by {lab(tilt)}", *g(mw + gap, 64, sw, 296), nz(), tip=tip, sort=("c", tilt, "Ascending"), units=1))
    vis.append(v_gen(pid, "shape", "clusteredColumnChart", t, {"Category": [("c", shape)], "Y": [("m", objs)]}, f, f"{objs} by {lab(shape)}", *g(mw + gap, 372, sw, 336), nz(), tip=tip, sort=("c", shape, "Ascending"), units=1))

    pid, vis, nz = c.new_page("size", "Big rocks are rare, small ones are many")
    vis.append(v_gen(pid, "decade", "hundredPercentStackedColumnChart", t, {"Category": [("c", dec)], "Series": [("c", sband)], "Y": [("m", objs)]}, f, f"Share of {objs.lower()} by {lab(sband)} and {lab(dec)}",
                     *g(0, 64, mw, 330), nz(), tip=tip, legend=True, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "source", "donutChart", t, {"Category": [("c", ssrc)], "Y": [("m", objs)]}, f, f"{objs} by {lab(ssrc)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, units=1))
    vis.append(v_gen(pid, "hclass", "clusteredColumnChart", t, {"Category": [("c", "H_class")], "Y": [("m", objs)]}, f, f"{objs} by absolute magnitude (the fainter, the smaller)", *g(0, 406, mw, 302), nz(), tip=tip,
                     sort=("c", "H_class", "Ascending"), units=1))
    vis.append(v_gen(pid, "median", "lineChart", t, {"Category": [("c", dec)], "Y": [("m", med_size)]}, f, f"{med_size} by {lab(dec)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", dec, "Ascending")))

    pid, vis, nz = c.new_page("hazards", "Potentially hazardous objects")
    vis.append(v_rank(pid, t, ["Name"], [med_size, closest, first], med_size, f, "The potentially hazardous objects, largest first", *g(0, 64, mw, 644), nz(), med_size, vfilter=(haz, ["Potentially hazardous"])))
    vis.append(v_gen(pid, "bycls", "clusteredBarChart", t, {"Category": [("c", cls)], "Y": [("m", haz_n)]}, f, f"{haz_n} by {lab(cls)}", *g(mw + gap, 64, sw, 296), nz(), tip=tip, sort=("m", haz_n, "Descending"), units=1))
    vis.append(v_gen(pid, "gap", "clusteredColumnChart", t, {"Category": [("c", ogap)], "Y": [("m", objs)]}, f, f"{objs} by {lab(ogap)}", *g(mw + gap, 372, sw, 336), nz(), tip=tip, sort=("c", ogap, "Ascending"), units=1))

    pid, vis, nz = c.new_page("discovery", "How the sky survey took off")
    vis.append(v_gen(pid, "area", "areaChart", t, {"Category": [("c", "Discovery_year")], "Y": [("m", objs)]}, f, f"{objs} by year of the first observation", *g(0, 64, CW, 330), nz(), tip=tip,
                     sort=("c", "Discovery_year", "Ascending"), vfilter=("Discovery_year", list(range(1980, 2027))), units=1))
    vis.append(v_gen(pid, "mix", "hundredPercentStackedColumnChart", t, {"Category": [("c", dec)], "Series": [("c", cls)], "Y": [("m", objs)]}, f, f"Share of {objs.lower()} by {lab(cls)} and {lab(dec)}", *g(0, 406, mw, 302),
                     nz(), tip=tip, legend=True, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "known", "clusteredBarChart", t, {"Category": [("c", known)], "Y": [("m", objs)]}, f, f"{objs} by {lab(known)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", known, "Ascending"), units=1))


def layout_transit(c):
    """A rail system (one row a station and a month): dims = line group, station, era, calendar month, accessibility, status in the last year, lines; needs a date (so Month and Year) and columns
    Station_id, Rides_total, Days_total, Rides_weekday, Rides_saturday, Rides_sunday, Rides_comparable, Rides_2019_same_month, Latitude, Longitude; measures: 1 rides, 2 average daily boardings per station,
    3 stations, 4 weekday share, 5 share of the 2019 level, 6 station latitude, 7 station longitude, 8 weekday rides, 9 Saturday rides, 10 Sunday and holiday rides. Pages: Overview, Recovery, Stations, Lines, Rhythm."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    line, station, era, mon, access, status, lines = (c.d(i) for i in range(7))
    rides, daily, stations, wkshare, share19, lat, lon, wk_rides, sat_rides, sun_rides = (c.m(i) for i in range(10))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    colours = (line, LINE_COLOURS)
    recovery = ["3 2022 to 2025 (recovery)"]
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [rides, daily, stations, share19], h=100, spark=4, plain=[daily, stations], prec=[rides])
    vis.append(v_gen(pid, "month", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", rides)]}, f, f"{rides} by month", *g(0, 176, mw, 262), nz(), tip=tip, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "share", "donutChart", t, {"Category": [("c", line)], "Y": [("m", rides)]}, f, f"{rides} by {lab(line)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip, legend=True, colors=colours))
    vis.append(v_gen(pid, "year", "columnChart", t, {"Category": [("c", "Year")], "Series": [("c", era)], "Y": [("m", rides)]}, f, f"{rides} by year", *g(0, 450, mw, 258), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending")))
    vis.append(v_gen(pid, "daily", "clusteredBarChart", t, {"Category": [("c", line)], "Y": [("m", daily)]}, f, f"{daily} by {lab(line)}", *g(mw + gap, 450, sw, 258), nz(), tip=tip, sort=("m", daily, "Descending"), colors=colours))

    pid, vis, nz = c.new_page("recovery", "Down in 2020, up again, not all the way")
    vis.append(v_gen(pid, "rec", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", share19)]}, f, f"{share19} by month (every month against the same month of 2019)", *g(0, 64, mw, 330), nz(), tip=tip,
                     sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "bar", "clusteredBarChart", t, {"Category": [("c", line)], "Y": [("m", share19)]}, f, f"{share19} by {lab(line)}, 2022 to 2025", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     sort=("m", share19, "Descending"), vfilter=(era, recovery), colors=colours))
    vis.append(v_rank(pid, t, [station, line], [rides, daily, share19], share19, f, "Stations compared, 2022 to 2025", *g(0, 406, CW, 302), nz(), rides, vfilter=(era, recovery)))

    pid, vis, nz = c.new_page("stations", "Where the riders board")
    vis.append(v_gen(pid, "map", "scatterChart", t, {"Category": [("c", station)], "X": [("m", lon)], "Y": [("m", lat)], "Size": [("m", rides)], "Series": [("c", line)]}, f,
                     "The stations, 2022 to 2025 (size: rides; colour: line)", *g(0, 64, mw, 644), nz(), tip=tip, legend=True, no_labels=True, vfilter=(era, recovery), colors=colours,
                     ranges=((-87.93, -87.58), (41.7, 42.08))))
    vis.append(v_rank(pid, t, [station, line], [rides, daily], rides, f, "The busiest stations, 2022 to 2025", *g(mw + gap, 64, sw, 644), nz(), rides, vfilter=(era, recovery)))

    pid, vis, nz = c.new_page("lines", "Line by line")
    vis.append(v_gen(pid, "lines", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", line)], "Y": [("m", rides)]}, f, f"{rides} by year and {lab(line)}", *g(0, 64, mw, 330), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), colors=colours))
    vis.append(v_gen(pid, "access", "clusteredBarChart", t, {"Category": [("c", access)], "Y": [("m", daily)]}, f, f"{daily} by {lab(access)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", daily, "Descending")))
    vis.append(v_gen(pid, "mix", "hundredPercentStackedColumnChart", t, {"Category": [("c", "Year")], "Series": [("c", line)], "Y": [("m", rides)]}, f, f"Share of {rides.lower()} by year and {lab(line)}", *g(0, 406, mw, 302),
                     nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), colors=colours))
    vis.append(v_gen(pid, "status", "donutChart", t, {"Category": [("c", status)], "Y": [("m", rides)]}, f, f"{rides} by {lab(status)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, legend=True))

    pid, vis, nz = c.new_page("rhythm", "Weekdays, weekends and seasons")
    vis.append(v_gen(pid, "days", "hundredPercentStackedColumnChart", t, {"Category": [("c", "Year")], "Y": [("m", wk_rides), ("m", sat_rides), ("m", sun_rides)]}, f, "Share of rides on weekdays, Saturdays and Sundays or holidays, by year",
                     *g(0, 64, mw, 330), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending")))
    vis.append(v_heat(pid, t, era, mon, daily, f, f"{daily}: {lab(era)} by month (the stronger the colour, the more)", *g(0, 406, CW, 130), nz(), size=11, totals=False))
    vis.append(v_gen(pid, "season", "lineChart", t, {"Category": [("c", mon)], "Series": [("c", era)], "Y": [("m", daily)]}, f, f"{daily} by calendar month, one line an era", *g(0, 548, CW, 160), nz(), tip=tip, legend=True,
                     sort=("c", mon, "Ascending")))
    vis.append(v_gen(pid, "wk", "clusteredBarChart", t, {"Category": [("c", line)], "Y": [("m", wkshare)]}, f, f"{wkshare} by {lab(line)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", wkshare, "Descending"), colors=colours))


def layout_world(c):
    """The world's demography (one row a country and a year, 1950-2100): dims = region, subregion, period (estimate or projection), decade, fertility band, life expectancy band, median age band,
    population size band, country; needs a date (so Year and Month), columns Country, Year, Population_thousands and the UN's own World_, Region_ and Subregion_ columns for fertility, life expectancy,
    median age and infant mortality; measures: 1 population (millions), 2 population 2023, 3 population 2100, 4 change 2023 to 2100, 5 world fertility, 6 world life expectancy, 7 world median age,
    8 region fertility, 9 region life expectancy, 10 region median age, 11 subregion median age, 12 country fertility, 13 country life expectancy, 14 births, 15 deaths, 16 world infant mortality,
    17 region infant mortality, 18 countries, 19 life expectancy 2023, 20 fertility 2023, 21 median age 2023, 22 median age 2100. Pages: World, Countries, Ageing, Growth, Lives."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    region, sub, period, decade, fband, lband, aband, sband, country = (c.d(i) for i in range(9))
    (pop, pop23, pop100, change, wfert, wlife, wage, rfert, rlife, rage, srage, cfert, clife, births, deaths, wimr, rimr, countries, life23, fert23, age23, age100) = (c.m(i) for i in range(22))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    half = round((CW - gap) / 2)
    third = round((CW - 2 * gap) / 3)
    wyear = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1950), "end": num(2100)}}      # one continuous axis for 151 years
    wpop = {**wyear, "valueAxis": {"labelDisplayUnits": num(1)}}
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [pop23, pop100, life23, fert23, age23], h=100, spark=0, plain=[pop23, pop100])
    vis.append(v_gen(pid, "area", "stackedAreaChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", pop)]}, f, f"{pop} by year and {lab(region)} (the UN's medium projection from 2024)", *g(0, 176, mw, 262),
                     nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), extra=wpop))
    vis.append(v_gen(pid, "regions", "clusteredBarChart", t, {"Category": [("c", region)], "Y": [("m", pop23), ("m", pop100)]}, f, f"{pop23} and {lab(pop100)} by {lab(region)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip,
                     legend=True, sort=("m", pop23, "Descending"), units=1))
    vis.append(v_gen(pid, "fert", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", rfert)]}, f, f"{rfert} by year", *g(0, 450, mw, 258), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), extra=wyear))
    vis.append(v_gen(pid, "life", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", rlife)]}, f, f"{rlife} by year", *g(mw + gap, 450, sw, 258), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), extra=wyear))

    pid, vis, nz = c.new_page("countries", "Every country, year by year")
    vis.append(v_gen(pid, "bubbles", "scatterChart", t, {"Category": [("c", country)], "X": [("m", clife)], "Y": [("m", cfert)], "Size": [("m", pop)], "Series": [("c", region)], "Play": [("c", "Year")]}, f,
                     f"{cfert} against {lab(clife)}, a bubble a country (press play to move through the years)", *g(0, 64, CW, 644), nz(), tip=tip, legend=True, no_labels=True, ranges=((25, 90), (0, 8.5))))

    pid, vis, nz = c.new_page("ageing", "A younger world and an older one")
    vis.append(v_heat(pid, t, sub, decade, srage, f, f"{srage}: {lab(sub)} by {lab(decade)} (the stronger the colour, the older)", *g(0, 64, mw, 330), nz(), size=10, totals=False))
    vis.append(v_gen(pid, "age", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", rage)]}, f, f"{rage} by year", *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), extra=wyear))
    vis.append(v_gen(pid, "bands", "hundredPercentStackedColumnChart", t, {"Category": [("c", decade)], "Series": [("c", aband)], "Y": [("m", countries)]}, f, f"Share of countries by {lab(aband)} and {lab(decade)}",
                     *g(0, 406, mw, 302), nz(), tip=tip, legend=True, sort=("c", decade, "Ascending")))
    vis.append(v_gen(pid, "world", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", wage)]}, f, f"{wage} of the world by year", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", "Year", "Ascending"), extra=wyear))

    pid, vis, nz = c.new_page("growth", "Who grows and who shrinks by 2100")
    vis.append(v_rank(pid, t, [country, region], [pop23, pop100, change], change, f, "The countries that grow most between 2023 and 2100", *g(0, 64, half, 644), nz(), change, size=11, first_width=150))
    vis.append(v_rank(pid, t, [country, region], [pop23, pop100, change], change, f, "The countries that shrink most between 2023 and 2100", *g(half + gap, 64, half, 644), nz(), change, size=11, first_width=150,
                      direction="Ascending"))

    pid, vis, nz = c.new_page("lives", "Longer lives, fewer children")
    vis.append(v_gen(pid, "imr", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", rimr)]}, f, f"{rimr} by year", *g(0, 64, mw, 330), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), extra=wyear))
    vis.append(v_gen(pid, "life", "donutChart", t, {"Category": [("c", lband)], "Y": [("m", countries)]}, f, f"{countries} by {lab(lband)}, 2023", *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True,
                     vfilter=("Year", [2023])))
    vis.append(v_gen(pid, "f23", "donutChart", t, {"Category": [("c", fband)], "Y": [("m", countries)]}, f, f"{countries} by {lab(fband)}, 2023", *g(0, 406, third, 302), nz(), tip=tip, legend=True, vfilter=("Year", [2023])))
    vis.append(v_gen(pid, "f2100", "donutChart", t, {"Category": [("c", fband)], "Y": [("m", countries)]}, f, f"{countries} by {lab(fband)}, 2100", *g(third + gap, 406, third, 302), nz(), tip=tip, legend=True,
                     vfilter=("Year", [2100])))
    vis.append(v_gen(pid, "l2100", "donutChart", t, {"Category": [("c", lband)], "Y": [("m", countries)]}, f, f"{countries} by {lab(lband)}, 2100", *g(2 * (third + gap), 406, third, 302), nz(), tip=tip, legend=True,
                     vfilter=("Year", [2100])))


def layout_holiday(c):
    """Tourism (one row a country, month, type of guest and accommodation): dims = country, guests, accommodation, region group, season, calendar month, era; needs a date (so Month and Year) and columns
    Nights, Nights_comparable, Nights_2019_same_month, Country_code; measures: 1 nights a year (millions), 2 foreign share, 3 summer share, 4 share of the 2019 level, 5 countries, 6 domestic nights,
    7 foreign nights, 8 hotels share, 9 share of the year's nights. Pages: Overview, Seasons, COVID, Mix, Countries."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    country, guests, accom, rgroup, season, mon, era = (c.d(i) for i in range(7))
    nights, foreign, summer, share19, countries, dom_n, for_n, hotels, yshare = (c.m(i) for i in range(9))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    recovery = ["3 2022 onwards"]
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [nights, foreign, summer, share19], h=100, spark=4, plain=[nights])
    vis.append(v_gen(pid, "month", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", nights)]}, f, f"{nights}, month by month", *g(0, 176, mw, 262), nz(), tip=tip, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "accom", "donutChart", t, {"Category": [("c", accom)], "Y": [("m", nights)]}, f, f"{nights} by {lab(accom)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip, legend=True, units=1))
    vis.append(v_gen(pid, "year", "columnChart", t, {"Category": [("c", "Year")], "Series": [("c", guests)], "Y": [("m", nights)]}, f, f"{nights} by year and {lab(guests)}", *g(0, 450, mw, 258), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), units=1))
    vis.append(v_gen(pid, "country", "clusteredBarChart", t, {"Category": [("c", country)], "Y": [("m", nights)]}, f, f"{nights} by {lab(country)}", *g(mw + gap, 450, sw, 258), nz(), tip=tip, sort=("m", nights, "Descending")))

    pid, vis, nz = c.new_page("seasons", "When Europe goes on holiday")
    vis.append(v_heat(pid, t, country, mon, yshare, f, f"{yshare}: {lab(country)} by month (the stronger the colour, the busier)", *g(0, 64, mw, 644), nz(), size=9, totals=False))
    vis.append(v_gen(pid, "regions", "lineChart", t, {"Category": [("c", mon)], "Series": [("c", rgroup)], "Y": [("m", yshare)]}, f, f"{yshare} by month and {lab(rgroup)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     legend=True, sort=("c", mon, "Ascending")))
    vis.append(v_gen(pid, "summer", "clusteredBarChart", t, {"Category": [("c", country)], "Y": [("m", summer)]}, f, f"{summer} by {lab(country)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", summer, "Descending")))

    pid, vis, nz = c.new_page("covid", "The year the hotels emptied")
    vis.append(v_gen(pid, "rec", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", share19)]}, f, f"{share19} by month (every month against the same month of 2019)", *g(0, 64, mw, 330), nz(), tip=tip,
                     sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "c2020", "clusteredBarChart", t, {"Category": [("c", country)], "Y": [("m", share19)]}, f, f"{share19} by {lab(country)}, 2020 and 2021", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     sort=("m", share19, "Ascending"), vfilter=(era, ["2 2020 to 2021 (COVID)"])))
    vis.append(v_gen(pid, "year", "clusteredColumnChart", t, {"Category": [("c", "Year")], "Y": [("m", nights)]}, f, f"{nights} by year", *g(0, 406, mw, 302), nz(), tip=tip, sort=("c", "Year", "Ascending"), units=1))
    vis.append(v_rank(pid, t, [country, rgroup], [nights, share19], share19, f, "Back to 2019? 2022 onwards", *g(mw + gap, 406, sw, 302), nz(), nights, vfilter=(era, recovery), size=11, first_width=130))

    pid, vis, nz = c.new_page("mix", "Home or away, hotel or tent")
    vis.append(v_gen(pid, "guests", "hundredPercentStackedBarChart", t, {"Category": [("c", country)], "Series": [("c", guests)], "Y": [("m", nights)]}, f, f"Share of {nights.lower()} by {lab(guests)} in each {lab(country)}",
                     *g(0, 64, mw, 644), nz(), tip=tip, legend=True, sort=("c", country, "Ascending")))
    vis.append(v_gen(pid, "accom", "hundredPercentStackedColumnChart", t, {"Category": [("c", rgroup)], "Series": [("c", accom)], "Y": [("m", nights)]}, f, f"Share of {nights.lower()} by {lab(accom)} and {lab(rgroup)}",
                     *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, sort=("c", rgroup, "Ascending")))
    vis.append(v_gen(pid, "foreign", "clusteredBarChart", t, {"Category": [("c", rgroup)], "Y": [("m", foreign)]}, f, f"{foreign} by {lab(rgroup)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", foreign, "Descending")))

    pid, vis, nz = c.new_page("countries", "Country by country")
    vis.append(v_rank(pid, t, [country, rgroup], [nights, foreign, summer, share19], nights, f, "Countries compared", *g(0, 64, mw, 644), nz(), nights, size=11, first_width=150))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", country)], "X": [("m", foreign)], "Y": [("m", summer)], "Size": [("m", nights)], "Series": [("c", rgroup)]}, f,
                     f"{summer} against {lab(foreign)}, a dot a country", *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, no_labels=True))
    vis.append(v_gen(pid, "hotels", "clusteredBarChart", t, {"Category": [("c", country)], "Y": [("m", hotels)]}, f, f"{hotels} by {lab(country)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", hotels, "Descending")))


def layout_bricks(c):
    """A set catalogue (one row a set): dims = root theme, decade, size band, theme; needs columns Year and Parts (blank when the set has no parts), Set_name; measures: 1 total parts (millions),
    2 average parts, 3 median parts, 4 largest set, 5 themes, 6 sets of 1,000 parts or more, 7 share of 1,000-part sets, 8 sets with parts, 9 first year. Pages: Bricks, Themes, Growth, Giants."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    root, decade, sband, theme = (c.d(i) for i in range(4))
    total, avg, med, largest, themes, big, bigshare, with_parts, first = (c.m(i) for i in range(9))
    sets = c.rows_name
    byear = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1958), "end": num(2025)}}
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [sets, total, avg, largest, themes], h=100, spark=0, plain=[sets, largest])
    vis.append(v_gen(pid, "years", "columnChart", t, {"Category": [("c", "Year")], "Y": [("m", sets)]}, f, f"{sets} by year of release", *g(0, 176, mw, 262), nz(), tip=tip, sort=("c", "Year", "Ascending"), units=1,
                     vfilter=("Year", list(range(1958, 2026))), extra=byear))
    vis.append(v_gen(pid, "avg", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", avg)]}, f, f"{avg} by year of release", *g(mw + gap, 176, sw, 262), nz(), tip=tip, sort=("c", "Year", "Ascending"),
                     vfilter=("Year", list(range(1958, 2026))), extra=byear))
    vis.append(v_treemap(pid, t, fld_col(t, root), root, sets, f[sets], f"{sets} by {lab(root)}", *g(0, 450, mw, 258), nz(), tip=tip, units=1))
    vis.append(v_gen(pid, "size", "donutChart", t, {"Category": [("c", sband)], "Y": [("m", sets)]}, f, f"{sets} by {lab(sband)}", *g(mw + gap, 450, sw, 258), nz(), tip=tip, legend=True, units=1))

    pid, vis, nz = c.new_page("themes", "Themes, big and small")
    vis.append(v_gen(pid, "bar", "clusteredBarChart", t, {"Category": [("c", root)], "Y": [("m", sets)]}, f, f"{sets} by {lab(root)}", *g(0, 64, sw, 644), nz(), tip=tip, sort=("m", sets, "Descending"), units=1))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", root)], "X": [("m", sets)], "Y": [("m", avg)], "Size": [("m", total)]}, f, f"{avg} against the number of {sets.lower()}, a dot a {lab(root)}",
                     *g(sw + gap, 64, mw, 330), nz(), tip=tip, no_labels=True,
                     extra={"categoryAxis": {"labelDisplayUnits": num(1)}, "valueAxis": {"labelDisplayUnits": num(1)}}))
    vis.append(v_rank(pid, t, [root], [sets, avg, total], total, f, "Themes by total parts", *g(sw + gap, 406, mw, 302), nz(), total, size=11, first_width=170))

    pid, vis, nz = c.new_page("growth", "Sets get bigger")
    vis.append(v_gen(pid, "decade", "hundredPercentStackedColumnChart", t, {"Category": [("c", decade)], "Series": [("c", sband)], "Y": [("m", sets)]}, f, f"Share of {sets.lower()} by {lab(sband)} and {lab(decade)}",
                     *g(0, 64, mw, 330), nz(), tip=tip, legend=True, sort=("c", decade, "Ascending")))
    vis.append(v_gen(pid, "median", "lineChart", t, {"Category": [("c", decade)], "Y": [("m", med)]}, f, f"{med} by {lab(decade)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", decade, "Ascending")))
    vis.append(v_gen(pid, "stack", "columnChart", t, {"Category": [("c", "Year")], "Series": [("c", sband)], "Y": [("m", sets)]}, f, f"{sets} by year and {lab(sband)}", *g(0, 406, CW, 302), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), vfilter=("Year", list(range(1958, 2026))), extra=byear))

    pid, vis, nz = c.new_page("giants", "The biggest sets")
    vis.append(v_rank(pid, t, ["Set_name", root], [largest, first], largest, f, "The sets with the most parts", *g(0, 64, mw, 644), nz(), largest, size=11, first_width=240))
    vis.append(v_gen(pid, "largest", "clusteredColumnChart", t, {"Category": [("c", decade)], "Y": [("m", largest)]}, f, f"{largest} by {lab(decade)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", decade, "Ascending"), units=1))
    vis.append(v_gen(pid, "big", "clusteredColumnChart", t, {"Category": [("c", decade)], "Y": [("m", big)]}, f, f"{big} by {lab(decade)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", decade, "Ascending")))


COUNTRY_COLOURS = {"United States": "#5CC8FF", "Soviet Union": "#F25F5C", "Russia": "#FF9F1C", "China": "#FFE066", "United Kingdom": "#B388EB", "Japan": "#9BE564", "France": "#70E1D8",
                   "Germany": "#E8F1FA", "India": "#FF70A6", "Italy": "#8FA8FF", "Other countries": "#6F87A3"}
ORBIT_COLOURS = {"1 Low Earth orbit (under 2,000 km)": "#5CC8FF", "2 Medium Earth orbit": "#9BE564", "3 Elliptical and transfer orbits": "#FF9F1C", "4 Geostationary and geosynchronous": "#FFE066",
                 "5 Beyond Earth orbit": "#B388EB", "6 Orbit not listed": "#6F87A3"}
STARS = ["Starlink", "OneWeb", "Kuiper", "Flock (Planet)", "Lemur (Spire)", "SpaceBEE", "Qianfan", "Yaogan", "Kosmos series", "Iridium", "Globalstar", "Orbcomm", "GPS", "BeiDou", "ICEYE", "Jilin"]
ROCKETS = ["Falcon", "Soyuz", "Long March", "Kosmos", "Atlas", "Proton", "Ariane", "Tsiklon", "PSLV", "Delta", "Thor", "Molniya", "Voskhod", "Titan", "Space Shuttle", "Electron"]


def layout_sats(c):
    """Satellites (one row a payload launched 1957-2025): dims = country group, constellation, orbit, altitude band, inclination band, mass band, fate, decade, rocket group, country; needs a date (so Year
    and Month) and columns Launch_id, Name, Mass_kg, Altitude_km, Inclination; measures: 1 launches, 2 payloads still up, 3 share still up, 4 mass launched (tonnes), 5 average mass, 6 median mass,
    7 countries, 8 average altitude, 9 average inclination, 10 Starlink payloads, 11 Starlink share, 12 heaviest payload, 13 payloads per launch, 14 first year. Pages: Launches, Constellations, Orbits,
    Countries, Rockets."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    cgroup, star, orbit, aband, iband, mband, fate, dec, rocket, country = (c.d(i) for i in range(10))
    launches, up, up_share, mass_t, avg_mass, med_mass, countries, alt, inc, sl_n, sl_share, heavy, per_launch, first = (c.m(i) for i in range(14))
    pay = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    year_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1957), "end": num(2025)}}
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [pay, launches, up_share, mass_t, countries], h=100, spark=3, plain=[pay, launches, countries, mass_t])
    vis.append(v_gen(pid, "years", "columnChart", t, {"Category": [("c", "Year")], "Series": [("c", orbit)], "Y": [("m", pay)]}, f, f"{pay} by year of launch and {lab(orbit)}", *g(0, 176, mw, 262), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), units=1, colors=(orbit, ORBIT_COLOURS), extra=year_axis))
    vis.append(v_gen(pid, "country", "donutChart", t, {"Category": [("c", cgroup)], "Y": [("m", pay)]}, f, f"{pay} by {lab(cgroup)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip, legend=True, units=1,
                     colors=(cgroup, COUNTRY_COLOURS)))
    vis.append(v_gen(pid, "star", "clusteredBarChart", t, {"Category": [("c", star)], "Y": [("m", pay)]}, f, f"{pay} by {lab(star)}", *g(0, 450, mw, 258), nz(), tip=tip, sort=("m", pay, "Descending"), units=1))
    vis.append(v_gen(pid, "fate", "donutChart", t, {"Category": [("c", fate)], "Y": [("m", pay)]}, f, f"{pay} by {lab(fate)}", *g(mw + gap, 450, sw, 258), nz(), tip=tip, legend=True, units=1))

    pid, vis, nz = c.new_page("constellations", "The constellations took over")
    vis.append(v_gen(pid, "area", "stackedAreaChart", t, {"Category": [("c", "Year")], "Series": [("c", star)], "Y": [("m", pay)]}, f, f"{pay} by year and {lab(star)} (the others left out)", *g(0, 64, mw, 330),
                     nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), vfilter=(star, STARS), units=1, extra={"categoryAxis": {"axisType": tx("Scalar"), "start": num(1995), "end": num(2025)}, "valueAxis": {"labelDisplayUnits": num(1)}}))
    vis.append(v_gen(pid, "per", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", per_launch)]}, f, f"{per_launch} by year", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", "Year", "Ascending"),
                     extra=year_axis))
    vis.append(v_gen(pid, "ribbon", "ribbonChart", t, {"Category": [("c", dec)], "Series": [("c", rocket)], "Y": [("m", pay)]}, f, f"{pay} by {lab(dec)} and {lab(rocket)} (who carried the payloads)", *g(0, 406, mw, 302),
                     nz(), tip=tip, legend=True, sort=("c", dec, "Ascending"), vfilter=(rocket, ROCKETS), extra={"valueAxis": {"show": flag(False)}}))
    vis.append(v_rank(pid, t, [star], [pay, launches, mass_t, up_share], pay, f, "The constellations compared", *g(mw + gap, 406, sw, 302), nz(), pay, size=10, first_width=110))

    pid, vis, nz = c.new_page("orbits", "Where the satellites live")
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", star)], "X": [("m", alt)], "Y": [("m", inc)], "Size": [("m", pay)]}, f,
                     f"Low Earth orbit: {lab(alt)} against {lab(inc)}, a dot for every {lab(star)}", *g(0, 64, mw, 330), nz(), tip=tip, vfilter=(orbit, ["1 Low Earth orbit (under 2,000 km)"])))
    vis.append(v_gen(pid, "orbit", "donutChart", t, {"Category": [("c", orbit)], "Y": [("m", pay)]}, f, f"{pay} by {lab(orbit)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, units=1,
                     colors=(orbit, ORBIT_COLOURS)))
    vis.append(v_heat(pid, t, aband, iband, pay, f, f"{pay}: {lab(aband)} by {lab(iband)} (the stronger the colour, the more)", *g(0, 406, mw, 302), nz(), size=10, totals=False))
    vis.append(v_gen(pid, "inc", "hundredPercentStackedColumnChart", t, {"Category": [("c", dec)], "Series": [("c", iband)], "Y": [("m", pay)]}, f, f"Share of {pay.lower()} by {lab(iband)} and {lab(dec)}", *g(mw + gap, 406, sw, 302),
                     nz(), tip=tip, legend=True, sort=("c", dec, "Ascending")))

    pid, vis, nz = c.new_page("countries", "Who goes to space")
    vis.append(v_gen(pid, "share", "hundredPercentStackedAreaChart", t, {"Category": [("c", "Year")], "Series": [("c", cgroup)], "Y": [("m", pay)]}, f, f"Share of {pay.lower()} by year and {lab(cgroup)}",
                     *g(0, 64, mw, 330), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), colors=(cgroup, COUNTRY_COLOURS), extra=year_axis))
    vis.append(v_rank(pid, t, [country], [pay, mass_t, up_share, first], pay, f, "The countries and agencies compared", *g(mw + gap, 64, sw, 644), nz(), pay, size=10, first_width=120))
    vis.append(v_gen(pid, "mass", "columnChart", t, {"Category": [("c", dec)], "Series": [("c", cgroup)], "Y": [("m", mass_t)]}, f, f"{mass_t} by {lab(dec)} and {lab(cgroup)}", *g(0, 406, mw, 302), nz(), tip=tip,
                     legend=True, sort=("c", dec, "Ascending"), units=1, colors=(cgroup, COUNTRY_COLOURS)))

    pid, vis, nz = c.new_page("rockets", "Rockets and the heavy end")
    vis.append(v_gen(pid, "rocket", "clusteredBarChart", t, {"Category": [("c", rocket)], "Y": [("m", pay)]}, f, f"{pay} by {lab(rocket)}", *g(0, 64, sw, 330), nz(), tip=tip, sort=("m", pay, "Descending"), units=1))
    vis.append(v_gen(pid, "pl", "clusteredColumnChart", t, {"Category": [("c", rocket)], "Y": [("m", per_launch)]}, f, f"{per_launch} by {lab(rocket)}", *g(sw + gap, 64, mw, 330), nz(), tip=tip,
                     sort=("m", per_launch, "Descending")))
    vis.append(v_gen(pid, "mband", "funnel", t, {"Category": [("c", mband)], "Y": [("m", pay)]}, f, f"{pay} by {lab(mband)}", *g(0, 406, sw, 302), nz(), tip=tip, sort=("c", mband, "Ascending"), units=1))
    vis.append(v_rank(pid, t, ["Name", cgroup], [heavy, first], heavy, f, "The heaviest payloads", *g(sw + gap, 406, mw, 302), nz(), heavy, size=10, first_width=200))


def layout_roads(c):
    """Road collisions (one row a month, weekday, hour, police force, severity, road and conditions, with the counts): dims = police force, nation, severity, road class, road type, speed limit, light,
    weather, surface, area, weekday, hour, time of day, calendar month; needs a date (so Year and Month) and columns Force_lat, Force_lon; measures: 1 collisions, 2 casualties, 3 fatal collisions,
    4 serious collisions, 5 fatal or serious share, 6 casualties per collision, 7 vehicles per collision, 8 dark share, 9 wet or icy share, 10 fatal collisions per 1,000, 11 force latitude,
    12 force longitude, 13 collisions a month, 14 rural share. Pages: Roads, Time, Conditions, Speed, Places."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    force, nation, sev, rclass, rtype, speed, light, weather, surface, area, wday, hour, tod, cmonth = (c.d(i) for i in range(14))
    coll, cas, fatal, serious, ksi, per_col, veh, dark, wet, fat1000, flat, flon, per_month, rural = (c.m(i) for i in range(14))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    third = round((CW - 2 * gap) / 3)
    sev_colours = (sev, {"1 Fatal": "#D62828", "2 Serious": "#F4A100", "3 Slight": "#0B5FA5"})
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [coll, cas, fatal, ksi, per_col], h=100, spark=3, plain=[coll, cas, fatal])
    vis.append(v_gen(pid, "month", "lineClusteredColumnComboChart", t, {"Category": [("c", "Month")], "Y": [("m", coll)], "Y2": [("m", ksi)]}, f, f"{coll} (columns) and {lab(ksi)} (line) by month",
                     *g(0, 176, mw, 262), nz(), tip=tip, legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "sev", "donutChart", t, {"Category": [("c", sev)], "Y": [("m", coll)]}, f, f"{coll} by {lab(sev)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip, legend=True, units=1, colors=sev_colours))
    vis.append(v_gen(pid, "season", "lineChart", t, {"Category": [("c", cmonth)], "Series": [("c", "Year")], "Y": [("m", coll)]}, f, f"{coll} by calendar month, one line a year", *g(0, 450, mw, 258), nz(), tip=tip,
                     legend=True, sort=("c", cmonth, "Ascending")))
    vis.append(v_gen(pid, "nation", "clusteredBarChart", t, {"Category": [("c", nation)], "Y": [("m", fat1000)]}, f, f"{fat1000} by {lab(nation)}", *g(mw + gap, 450, sw, 258), nz(), tip=tip, sort=("m", fat1000, "Descending")))

    pid, vis, nz = c.new_page("time", "When it happens")
    vis.append(v_heat(pid, t, wday, hour, coll, f, f"{coll}: {lab(wday)} by {lab(hour)} (the stronger the colour, the more)", *g(0, 64, CW, 200), nz(), size=10, totals=False))
    vis.append(v_gen(pid, "hours", "columnChart", t, {"Category": [("c", hour)], "Series": [("c", sev)], "Y": [("m", coll)]}, f, f"{coll} by {lab(hour)} and {lab(sev)}", *g(0, 276, mw, 432), nz(), tip=tip, legend=True,
                     sort=("c", hour, "Ascending"), units=1, colors=sev_colours))
    vis.append(v_gen(pid, "ksi", "lineChart", t, {"Category": [("c", hour)], "Y": [("m", ksi)]}, f, f"{ksi} by {lab(hour)}", *g(mw + gap, 276, sw, 210), nz(), tip=tip, sort=("c", hour, "Ascending")))
    vis.append(v_gen(pid, "tod", "clusteredColumnChart", t, {"Category": [("c", tod)], "Y": [("m", fat1000)]}, f, f"{fat1000} by {lab(tod)}", *g(mw + gap, 498, sw, 210), nz(), tip=tip, sort=("c", tod, "Ascending")))

    pid, vis, nz = c.new_page("conditions", "Light, weather and the road surface")
    vis.append(v_gen(pid, "light", "clusteredBarChart", t, {"Category": [("c", light)], "Y": [("m", ksi)]}, f, f"{ksi} by {lab(light)}", *g(0, 64, third, 330), nz(), tip=tip, sort=("m", ksi, "Descending")))
    vis.append(v_gen(pid, "weather", "clusteredBarChart", t, {"Category": [("c", weather)], "Y": [("m", ksi)]}, f, f"{ksi} by {lab(weather)}", *g(third + gap, 64, third, 330), nz(), tip=tip, sort=("m", ksi, "Descending")))
    vis.append(v_gen(pid, "surface", "clusteredBarChart", t, {"Category": [("c", surface)], "Y": [("m", ksi)]}, f, f"{ksi} by {lab(surface)}", *g(2 * (third + gap), 64, third, 330), nz(), tip=tip,
                     sort=("m", ksi, "Descending")))
    vis.append(v_gen(pid, "funnel", "funnel", t, {"Category": [("c", weather)], "Y": [("m", coll)]}, f, f"{coll} by {lab(weather)}", *g(0, 406, third, 302), nz(), tip=tip, sort=("m", coll, "Descending"), units=1))
    vis.append(v_gen(pid, "mix", "hundredPercentStackedBarChart", t, {"Category": [("c", light)], "Series": [("c", sev)], "Y": [("m", coll)]}, f, f"Share of {coll.lower()} by {lab(light)} and {lab(sev)}",
                     *g(third + gap, 406, 2 * third + gap, 302), nz(), tip=tip, legend=True, sort=("c", light, "Ascending"), colors=sev_colours))

    pid, vis, nz = c.new_page("speed", "Speed limits and kinds of road")
    vis.append(v_gen(pid, "limit", "clusteredColumnChart", t, {"Category": [("c", speed)], "Y": [("m", coll)]}, f, f"{coll} by {lab(speed)}", *g(0, 64, third, 330), nz(), tip=tip, sort=("c", speed, "Ascending"), units=1))
    vis.append(v_gen(pid, "fat", "clusteredColumnChart", t, {"Category": [("c", speed)], "Y": [("m", fat1000)]}, f, f"{fat1000} by {lab(speed)}", *g(third + gap, 64, third, 330), nz(), tip=tip, sort=("c", speed, "Ascending")))
    vis.append(v_gen(pid, "cas", "clusteredColumnChart", t, {"Category": [("c", speed)], "Y": [("m", per_col)]}, f, f"{per_col} by {lab(speed)}", *g(2 * (third + gap), 64, third, 330), nz(), tip=tip,
                     sort=("c", speed, "Ascending")))
    vis.append(v_heat(pid, t, rclass, speed, fat1000, f, f"{fat1000}: {lab(rclass)} by {lab(speed)} (the stronger the colour, the deadlier)", *g(0, 406, mw, 302), nz(), size=14, totals=False))
    vis.append(v_treemap(pid, t, fld_col(t, rtype), rtype, coll, f[coll], f"{coll} by {lab(rtype)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, units=1))

    pid, vis, nz = c.new_page("places", "Police force by police force")
    vis.append(v_gen(pid, "map", "scatterChart", t, {"Category": [("c", force)], "X": [("m", flon)], "Y": [("m", flat)], "Size": [("m", coll)], "Series": [("c", nation)]}, f,
                     f"The police forces of Great Britain (size: {coll.lower()}; colour: {lab(nation)})", *g(0, 64, mw, 644), nz(), tip=tip, legend=True, no_labels=True, ranges=((-6.0, 2.2), (50.0, 57.2))))
    vis.append(v_rank(pid, t, [force], [coll, ksi, fat1000, per_col], coll, f, "The police forces compared", *g(mw + gap, 64, sw, 644), nz(), coll, size=10, first_width=130))


FX_MAJORS = ["US dollar (USD)", "Pound sterling (GBP)", "Japanese yen (JPY)", "Swiss franc (CHF)", "Chinese yuan (CNY)", "Canadian dollar (CAD)", "Australian dollar (AUD)", "Swedish krona (SEK)"]


def layout_fx(c):
    """Exchange rates against the euro (one row a currency and a day): dims = currency, region group, status, era; needs a date (so Year and Month) and columns Currency_code, Rate, Daily_change, Year_change,
    Strength_index, Is_latest; measures: 1 average rate, 2 strength index, 3 volatility, 4 euro change over the year, 5 biggest one-day rise, 6 biggest one-day fall, 7 currencies, 8 first fixing, 9 last fixing,
    10 US dollar, 11 pound, 12 yen, 13 franc, 14 euro change capped for the colours of the heat table. Pages: Rates, Years, Shocks, Ranks, Lives."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    cur, rgroup, status, era = (c.d(i) for i in range(4))
    rate, strength, vol, ychg, up1, down1, ncur, first, last, usd, gbp, jpy, chf, capped = (c.m(i) for i in range(14))
    fixings = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    half = round((CW - gap) / 2)
    year_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1999), "end": num(2026)}}
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [usd, gbp, jpy, chf, ncur], h=100, spark=4, plain=[ncur])
    vis.append(v_gen(pid, "lines", "lineChart", t, {"Category": [("c", "Month")], "Series": [("c", cur)], "Y": [("m", strength)]}, f, f"{strength} by month: how the big currencies moved against the euro",
                     *g(0, 176, mw, 262), nz(), tip=tip, legend=True, sort=("c", "Month", "Ascending"), vfilter=(cur, FX_MAJORS)))
    vis.append(v_gen(pid, "group", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", rgroup)], "Y": [("m", strength)]}, f, f"{strength} by year and {lab(rgroup)}", *g(mw + gap, 176, sw, 262), nz(),
                     tip=tip, legend=True, sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "usd", "areaChart", t, {"Category": [("c", "Month")], "Y": [("m", usd)]}, f, f"{usd} by month", *g(0, 450, mw, 258), nz(), tip=tip, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "era", "clusteredColumnChart", t, {"Category": [("c", era)], "Y": [("m", vol)]}, f, f"{vol} by {lab(era)}", *g(mw + gap, 450, sw, 258), nz(), tip=tip, sort=("c", era, "Ascending")))

    pid, vis, nz = c.new_page("years", "Year by year, currency by currency")
    vis.append(v_heat(pid, t, cur, "Year", ychg, f, f"{ychg}: {lab(cur)} by year (the stronger the colour, the more the euro gained)", *g(0, 64, CW, 644), nz(), color_measure=capped, size=8, totals=False))

    pid, vis, nz = c.new_page("shocks", "Calm and stormy currencies")
    vis.append(v_rank(pid, t, [cur, rgroup], [vol, up1, down1, rate], vol, f, "Currencies by volatility", *g(0, 64, mw, 644), nz(), vol, size=10, first_width=200))
    vis.append(v_gen(pid, "moves", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", up1), ("m", down1)]}, f, f"{up1} and {lab(down1)} by year", *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "vol", "clusteredBarChart", t, {"Category": [("c", rgroup)], "Y": [("m", vol)]}, f, f"{vol} by {lab(rgroup)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("m", vol, "Descending")))

    pid, vis, nz = c.new_page("ranks", "Who was strongest, year after year")
    vis.append(v_gen(pid, "ribbon", "ribbonChart", t, {"Category": [("c", "Year")], "Series": [("c", cur)], "Y": [("m", strength)]}, f, f"{strength} by year: the rank of the big currencies against the euro",
                     *g(0, 64, CW, 400), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), vfilter=(cur, FX_MAJORS), extra={"valueAxis": {"show": flag(False)}}))
    vis.append(v_gen(pid, "usdyear", "clusteredColumnChart", t, {"Category": [("c", "Year")], "Y": [("m", ychg)]}, f, f"{ychg} against the US dollar, by year", *g(0, 476, half, 232), nz(), tip=tip,
                     sort=("c", "Year", "Ascending"), vfilter=(cur, ["US dollar (USD)"])))
    vis.append(v_gen(pid, "gbpyear", "clusteredColumnChart", t, {"Category": [("c", "Year")], "Y": [("m", ychg)]}, f, f"{ychg} against the pound, by year", *g(half + gap, 476, half, 232), nz(), tip=tip,
                     sort=("c", "Year", "Ascending"), vfilter=(cur, ["Pound sterling (GBP)"])))

    pid, vis, nz = c.new_page("lives", "Currencies that came and went")
    vis.append(v_rank(pid, t, [cur, status], [first, last, fixings], fixings, f, "Every currency, first and last fixing", *g(0, 64, mw, 644), nz(), fixings, size=10, first_width=190))
    vis.append(v_gen(pid, "status", "donutChart", t, {"Category": [("c", status)], "Y": [("m", ncur)]}, f, f"{ncur} by {lab(status)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, units=1))
    vis.append(v_gen(pid, "rg", "clusteredBarChart", t, {"Category": [("c", rgroup)], "Y": [("m", ncur)]}, f, f"{ncur} by {lab(rgroup)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("m", ncur, "Descending"), units=1))


PARTY_COLOURS = {"Democratic": "#2F6DB5", "Republican": "#B22234", "Democratic-Republican": "#4FB286", "Federalist": "#E8A317", "Whig": "#8E6BBF", "Independent": "#7A7A7A",
                 "Other parties and factions": "#C9B79C"}


def layout_congress(c):
    """The US Congress (one row a member in each Congress, 1789-2025): dims = party, chamber, region, era, experience, age band, state; needs a date (so Year and Month) and columns Congress, Member, Member_id,
    Age, Term_no, Dim1, Dim2; measures: 1 members, 2 average age, 3 average ideology, 4 share in the first Congress, 5 average Congresses served, 6 Democratic share, 7 Republican share, 8 party gap,
    9 oldest member, 10 youngest member, 11 ideological spread, 12 Democratic ideology, 13 Republican ideology, 14 Congresses, 15 first year. Pages: Seats, Divide, Ages, States, Careers."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    party, chamber, region, era, exp, ageb, state = (c.d(i) for i in range(7))
    members, avg_age, ideo, fresh, served, dem, rep, pgap, oldest, youngest, spread, dem_i, rep_i, ncong, first = (c.m(i) for i in range(15))
    holders = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    third = round((CW - 2 * gap) / 3)
    year_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1789), "end": num(2025)}}
    colours = (party, PARTY_COLOURS)
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [holders, members, avg_age, fresh, ideo], h=100, spark=3, plain=[holders, members])
    vis.append(v_gen(pid, "area", "stackedAreaChart", t, {"Category": [("c", "Year")], "Series": [("c", party)], "Y": [("m", holders)]}, f, f"{holders} by Congress and {lab(party)}", *g(0, 176, mw, 262), nz(),
                     tip=tip, legend=True, sort=("c", "Year", "Ascending"), colors=colours, extra=year_axis))
    vis.append(v_gen(pid, "party", "donutChart", t, {"Category": [("c", party)], "Y": [("m", holders)]}, f, f"{holders} by {lab(party)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip, legend=True, units=1, colors=colours))
    vis.append(v_gen(pid, "region", "hundredPercentStackedColumnChart", t, {"Category": [("c", era)], "Series": [("c", region)], "Y": [("m", holders)]}, f, f"Share of {holders.lower()} by {lab(era)} and {lab(region)}",
                     *g(0, 450, mw, 258), nz(), tip=tip, legend=True, sort=("c", era, "Ascending")))
    vis.append(v_gen(pid, "chamber", "clusteredColumnChart", t, {"Category": [("c", era)], "Series": [("c", chamber)], "Y": [("m", members)]}, f, f"{members} by {lab(era)} and {lab(chamber)}", *g(mw + gap, 450, sw, 258), nz(),
                     tip=tip, legend=True, sort=("c", era, "Ascending"), units=1))

    pid, vis, nz = c.new_page("divide", "Left, right and the widening gap")
    vis.append(v_gen(pid, "play", "scatterChart", t, {"Category": [("c", "Member")], "X": [("c", "Dim1")], "Y": [("c", "Dim2")], "Series": [("c", party)], "Play": [("c", "Congress")]}, f,
                     "Every member of Congress by ideology: liberal to conservative (left to right) and the second dimension (press play to move through the Congresses)", *g(0, 64, mw, 644), nz(), tip=tip,
                     legend=True, no_labels=True, colors=colours, ranges=((-1.05, 1.05), (-1.05, 1.05))))
    vis.append(v_gen(pid, "lines", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", dem_i), ("m", rep_i)]}, f, f"{dem_i} and {rep_i} by Congress", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), extra={"categoryAxis": {"axisType": tx("Scalar"), "start": num(1837), "end": num(2025)}}))
    vis.append(v_gen(pid, "gap", "areaChart", t, {"Category": [("c", "Year")], "Y": [("m", pgap)]}, f, f"{pgap} (Republican minus Democratic ideology)", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("c", "Year", "Ascending"), extra={"categoryAxis": {"axisType": tx("Scalar"), "start": num(1857), "end": num(2025)}}))

    pid, vis, nz = c.new_page("ages", "An older Congress")
    vis.append(v_gen(pid, "age", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", chamber)], "Y": [("m", avg_age)]}, f, f"{avg_age} by Congress and {lab(chamber)}", *g(0, 64, mw, 330), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "band", "hundredPercentStackedColumnChart", t, {"Category": [("c", era)], "Series": [("c", ageb)], "Y": [("m", holders)]}, f, f"Share of {holders.lower()} by {lab(ageb)} and {lab(era)}",
                     *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, sort=("c", era, "Ascending")))
    vis.append(v_gen(pid, "party", "clusteredColumnChart", t, {"Category": [("c", era)], "Series": [("c", party)], "Y": [("m", avg_age)]}, f, f"{avg_age} by {lab(era)} and {lab(party)}", *g(0, 406, mw, 302), nz(),
                     tip=tip, legend=True, sort=("c", era, "Ascending"), colors=colours))
    vis.append(v_rank(pid, t, ["Member", party], [oldest, youngest], oldest, f, "The oldest members", *g(mw + gap, 406, sw, 302), nz(), oldest, size=10, first_width=170))

    pid, vis, nz = c.new_page("states", "State by state")
    vis.append(v_heat(pid, t, state, era, ideo, f, f"{ideo}: {lab(state)} by {lab(era)} (blue is to the left, red to the right)", *g(0, 64, mw, 644), nz(), size=9, totals=False))
    vis.append(v_gen(pid, "region", "clusteredBarChart", t, {"Category": [("c", region)], "Y": [("m", ideo)]}, f, f"{ideo} by {lab(region)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", ideo, "Descending")))
    vis.append(v_gen(pid, "reglines", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", ideo)]}, f, f"{ideo} by Congress and {lab(region)}", *g(mw + gap, 406, sw, 302), nz(),
                     tip=tip, legend=True, sort=("c", "Year", "Ascending"), extra={"categoryAxis": {"axisType": tx("Scalar"), "start": num(1837), "end": num(2025)}}))

    pid, vis, nz = c.new_page("careers", "How long members stay")
    vis.append(v_gen(pid, "exp", "hundredPercentStackedColumnChart", t, {"Category": [("c", era)], "Series": [("c", exp)], "Y": [("m", holders)]}, f, f"Share of {holders.lower()} by {lab(exp)} and {lab(era)}",
                     *g(0, 64, mw, 330), nz(), tip=tip, legend=True, sort=("c", era, "Ascending")))
    vis.append(v_gen(pid, "fresh", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", chamber)], "Y": [("m", fresh)]}, f, f"{fresh} by Congress and {lab(chamber)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "served", "areaChart", t, {"Category": [("c", "Year")], "Y": [("m", served)]}, f, f"{served} by Congress", *g(0, 406, third, 302), nz(), tip=tip, sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "funnel", "funnel", t, {"Category": [("c", exp)], "Y": [("m", holders)]}, f, f"{holders} by {lab(exp)}", *g(third + gap, 406, third, 302), nz(), tip=tip, sort=("c", exp, "Ascending"), units=1))
    vis.append(v_rank(pid, t, ["Member", party], [ncong, first], ncong, f, "The longest careers", *g(2 * (third + gap), 406, third, 302), nz(), ncong, size=10, first_width=150))


CAT_COLOURS = {"1 Depression (under 34 kt)": "#8FB3BD", "2 Tropical storm (34 to 63 kt)": "#2EC4B6", "3 Category 1 (64 to 82 kt)": "#F7F052", "4 Category 2 (83 to 95 kt)": "#FFBF69",
               "5 Category 3 (96 to 112 kt)": "#FF8A5B", "6 Category 4 (113 to 136 kt)": "#FF4D4D", "7 Category 5 (137 kt and over)": "#E040FB", "0 Wind not listed": "#6F8791"}
GROUP_COLOURS = {"1 Depression": "#8FB3BD", "2 Tropical storm": "#2EC4B6", "3 Hurricane (category 1 or 2)": "#FFBF69", "4 Major hurricane (category 3 to 5)": "#FF4D4D"}
HURR_CATS = ["3 Category 1 (64 to 82 kt)", "4 Category 2 (83 to 95 kt)", "5 Category 3 (96 to 112 kt)", "6 Category 4 (113 to 136 kt)", "7 Category 5 (137 kt and over)"]
TOP_STORMS = ["Wilma 2005", "Gilbert 1988", "Unnamed 3/1935", "Rita 2005", "Milton 2024", "Allen 1980", "Camille 1969", "Katrina 2005", "Mitch 1998", "Dean 2007", "Maria 2017", "Unnamed 10/1924"]


def layout_storms(c):
    """Atlantic tropical cyclones (one row a position of a storm, 1851-2024): dims = peak group, category, status, zone, era, decade, calendar month, peak category, storm, name; needs a date (so Year and
    Month) and columns Storm_id, Position, Lat, Lon, Cell, Cell_lat, Cell_lon, Wind_kt, Pressure_mb, Peak_wind_kt, Landfall, ACE_term; measures: 1 storms, 2 hurricanes, 3 major hurricanes, 4 strongest wind,
    5 lowest pressure, 6 accumulated cyclone energy, 7 landfalls, 8 average wind, 9 share that became hurricanes, 10 storm-days, 11 storms a year, 12 share of the positions in the month. Pages: Seasons, Tracks, Intensity, Calendar, Records."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    group, cat, status, zone, era, dec, cmonth, peakcat, storm, name = (c.d(i) for i in range(10))
    storms, hurr, major, wind, pres, ace, landfalls, avg_wind, hshare, sdays, per_year, mshare = (c.m(i) for i in range(12))
    pos = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    year_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1851), "end": num(2024)}}
    gcol = (group, GROUP_COLOURS)
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [storms, hurr, major, wind, ace], h=100, spark=3, plain=[storms, hurr, major, wind, ace])
    vis.append(v_gen(pid, "years", "columnChart", t, {"Category": [("c", "Year")], "Series": [("c", group)], "Y": [("m", storms)]}, f, f"{storms} by year and {lab(group)}", *g(0, 176, mw, 262), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), units=1, colors=gcol, extra=year_axis))
    vis.append(v_gen(pid, "donut", "donutChart", t, {"Category": [("c", group)], "Y": [("m", storms)]}, f, f"{storms} by {lab(group)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip, legend=True, units=1, colors=gcol))
    vis.append(v_gen(pid, "ace", "areaChart", t, {"Category": [("c", "Year")], "Y": [("m", ace)]}, f, f"{ace} by year", *g(0, 450, mw, 258), nz(), tip=tip, sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "decade", "clusteredColumnChart", t, {"Category": [("c", dec)], "Y": [("m", hshare)]}, f, f"{hshare} by {lab(dec)}", *g(mw + gap, 450, sw, 258), nz(), tip=tip, sort=("c", dec, "Ascending")))

    pid, vis, nz = c.new_page("tracks", "Where the storms go")
    vis.append(v_gen(pid, "tracks", "scatterChart", t, {"Category": [("c", "Position")], "X": [("c", "Lon")], "Y": [("c", "Lat")], "Series": [("c", storm)]}, f,
                     "The twelve most intense storms (lowest pressure): every six-hourly position", *g(0, 64, mw, 644), nz(), tip=tip, legend=True, no_labels=True, vfilter=(storm, TOP_STORMS), ranges=((-100, 0), (8, 50))))
    vis.append(v_gen(pid, "density", "scatterChart", t, {"Category": [("c", "Cell")], "X": [("c", "Cell_lon")], "Y": [("c", "Cell_lat")], "Size": [("m", pos)]}, f,
                     f"Where hurricane-force winds have been: a dot for every 4 degree cell (size: {pos.lower()})", *g(mw + gap, 64, sw, 330), nz(), tip=tip, no_labels=True, vfilter=(cat, HURR_CATS),
                     ranges=((-100, 0), (8, 55))))
    vis.append(v_gen(pid, "zone", "clusteredBarChart", t, {"Category": [("c", zone)], "Y": [("m", ace)]}, f, f"{ace} by {lab(zone)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("m", ace, "Descending"), units=1))

    pid, vis, nz = c.new_page("intensity", "How strong they get")
    vis.append(v_gen(pid, "cat", "clusteredColumnChart", t, {"Category": [("c", cat)], "Y": [("m", pos)]}, f, f"{pos} by {lab(cat)}", *g(0, 64, mw, 330), nz(), tip=tip, sort=("c", cat, "Ascending"), units=1))
    vis.append(v_gen(pid, "peak", "hundredPercentStackedColumnChart", t, {"Category": [("c", dec)], "Series": [("c", group)], "Y": [("m", storms)]}, f, f"Share of {storms.lower()} by {lab(group)} and {lab(dec)}",
                     *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, sort=("c", dec, "Ascending"), colors=gcol))
    vis.append(v_gen(pid, "wind", "lineChart", t, {"Category": [("c", dec)], "Y": [("m", wind)]}, f, f"{wind} by {lab(dec)}", *g(0, 406, third_(mw), 302), nz(), tip=tip, sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "pres", "lineChart", t, {"Category": [("c", dec)], "Y": [("m", pres)]}, f, f"{pres} by {lab(dec)} (the lowest one on record)", *g(third_(mw) + gap, 406, mw - third_(mw) - gap, 302), nz(), tip=tip,
                     sort=("c", dec, "Ascending")))
    vis.append(v_gen(pid, "status", "donutChart", t, {"Category": [("c", status)], "Y": [("m", pos)]}, f, f"{pos} by {lab(status)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, legend=True, units=1))

    pid, vis, nz = c.new_page("calendar", "The hurricane season")
    vis.append(v_heat(pid, t, cmonth, dec, storms, f, f"{storms}: {lab(cmonth)} by {lab(dec)} (the stronger the colour, the more)", *g(0, 64, mw, 330), nz(), size=10, totals=False))
    vis.append(v_gen(pid, "season", "lineChart", t, {"Category": [("c", cmonth)], "Series": [("c", era)], "Y": [("m", mshare)]}, f, f"{mshare} by {lab(era)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     legend=True, sort=("c", cmonth, "Ascending")))
    vis.append(v_gen(pid, "ace", "areaChart", t, {"Category": [("c", cmonth)], "Y": [("m", ace)]}, f, f"{ace} by {lab(cmonth)}", *g(0, 406, mw, 302), nz(), tip=tip, sort=("c", cmonth, "Ascending")))
    vis.append(v_gen(pid, "land", "clusteredColumnChart", t, {"Category": [("c", dec)], "Y": [("m", landfalls)]}, f, f"{landfalls} by {lab(dec)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", dec, "Ascending")))

    pid, vis, nz = c.new_page("records", "The storms of record")
    half = round((CW - gap) / 2)
    vis.append(v_rank(pid, t, [storm, group], [ace, wind, pres, landfalls], ace, f, "The storms with the most energy (ACE)", *g(0, 64, half, 644), nz(), ace, size=10, first_width=150))
    vis.append(v_rank(pid, t, [storm, group], [wind, pres, ace, landfalls], wind, f, "The storms with the strongest winds", *g(half + gap, 64, half, 644), nz(), wind, size=10, first_width=150))


def third_(w):
    return round((w - 12) / 2)


LEAGUE_TOP = ["Man United", "Arsenal", "Chelsea", "Liverpool", "Man City", "Tottenham", "Everton", "Newcastle"]


def layout_league(c):
    """A football league (one row a team in a match, 1993/94-2025/26): dims = team, season, venue, result, era, weekday, half-time position, referee, opponent; needs a date (so Year and Month) and columns
    Match_id, Points, Goals_for, Goals_against, Shots, Shots_on_target, Corners, Fouls, Yellow_cards, Red_cards; measures: 1 matches played, 2 clubs, 3 goals per match, 4 home win share, 5 draw share,
    6 away win share, 7 points per match, 8 win rate, 9 goals scored per match, 10 goals conceded per match, 11 goal difference, 12 points, 13 rank score, 14 league position, 15 league position (axis),
    16 seasons as champions, 17 seasons in the league, 18 best finish, 19 shots per match, 20 shot accuracy, 21 conversion rate, 22 yellow cards, 23 red cards, 24 fouls, 25 clean sheet share,
    26 comeback wins, 27 corners, 28 shots on target, 29 home advantage. Pages: Seasons, Table, Points, Style, Referees."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    team, season, venue, result, era, wday, htp, ref, opp = (c.d(i) for i in range(9))
    (matches, clubs, gpm, homew, draws, awayw, ppm, winr, gfpm, gapm, gd, points, rscore, pos, pos_axis, champs, nseasons, best, shots, acc, conv, yellow, red, fouls, clean, comeback, corners, sot,
     homeadv) = (c.m(i) for i in range(29))
    tm = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    half = round((CW - gap) / 2)
    modern = ["2 2000/01 to 2009/10", "3 2010/11 to 2019/20", "4 2020/21 onwards"]
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [matches, gpm, homew, draws, clubs], h=100, spark=3, plain=[matches, clubs])
    vis.append(v_gen(pid, "goals", "clusteredColumnChart", t, {"Category": [("c", season)], "Y": [("m", gpm)]}, f, f"{gpm} by {lab(season)}", *g(0, 176, mw, 262), nz(), tip=tip, sort=("c", season, "Ascending")))
    vis.append(v_gen(pid, "results", "lineChart", t, {"Category": [("c", season)], "Y": [("m", homew), ("m", draws), ("m", awayw)]}, f, f"{homew}, {lab(draws)} and {lab(awayw)} by {lab(season)}", *g(mw + gap, 176, sw, 262),
                     nz(), tip=tip, legend=True, sort=("c", season, "Ascending")))
    vis.append(v_gen(pid, "adv", "areaChart", t, {"Category": [("c", season)], "Y": [("m", homeadv)]}, f, f"{homeadv} by {lab(season)}", *g(0, 450, mw, 258), nz(), tip=tip, sort=("c", season, "Ascending")))
    vis.append(v_gen(pid, "home", "donutChart", t, {"Category": [("c", result)], "Y": [("m", tm)]}, f, "How home matches end", *g(mw + gap, 450, sw, 258), nz(), tip=tip, legend=True, units=1, vfilter=(venue, ["Home"])))

    pid, vis, nz = c.new_page("table", "Who finishes where")
    vis.append(v_gen(pid, "bump", "lineChart", t, {"Category": [("c", season)], "Series": [("c", team)], "Y": [("m", pos_axis)]}, f, f"{pos} by season for eight big clubs (1 is the champion, at the top)", *g(0, 64, CW, 330),
                     nz(), tip=tip, legend=True, sort=("c", season, "Ascending"), vfilter=(team, LEAGUE_TOP), extra={"lineStyles": {"strokeWidth": num(3), "showMarker": flag(True), "markerSize": num(6)}}))
    vis.append(v_rank(pid, t, [team], [nseasons, tm, ppm, winr, gd, champs, best], ppm, f, "The clubs compared", *g(0, 406, CW, 302), nz(), ppm, size=10, first_width=150))

    pid, vis, nz = c.new_page("points", "Every club, every season")
    vis.append(v_heat(pid, t, team, season, points, f, f"{points}: {lab(team)} by {lab(season)} (the stronger the colour, the more points)", *g(0, 64, CW, 644), nz(), size=8, totals=False))

    pid, vis, nz = c.new_page("style", "Shots, cards and fouls")
    vis.append(v_gen(pid, "shots", "lineClusteredColumnComboChart", t, {"Category": [("c", season)], "Y": [("m", shots)], "Y2": [("m", conv)]}, f, f"{shots} (columns) and {lab(conv)} (line), from 2000/01", *g(0, 64, mw, 330),
                     nz(), tip=tip, legend=True, sort=("c", season, "Ascending"), vfilter=(era, modern)))
    vis.append(v_gen(pid, "yellow", "clusteredColumnChart", t, {"Category": [("c", season)], "Y": [("m", yellow)]}, f, f"{yellow} by {lab(season)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", season, "Ascending"),
                     vfilter=(era, modern)))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", team)], "X": [("m", gfpm)], "Y": [("m", gapm)], "Size": [("m", tm)]}, f, f"{gapm} against {lab(gfpm)}, a dot for every club", *g(0, 406, mw, 302),
                     nz(), tip=tip))
    vis.append(v_gen(pid, "red", "lineChart", t, {"Category": [("c", season)], "Y": [("m", red)]}, f, f"{red} by {lab(season)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", season, "Ascending"),
                     vfilter=(era, modern)))

    pid, vis, nz = c.new_page("referees", "Referees, weekdays and comebacks")
    vis.append(v_rank(pid, t, [ref], [tm, yellow, red, fouls, homew], tm, f, "The referees compared (from 2000/01)", *g(0, 64, mw, 644), nz(), tm, size=10, first_width=140, vfilter=(era, modern)))
    vis.append(v_gen(pid, "weekday", "clusteredColumnChart", t, {"Category": [("c", wday)], "Y": [("m", gpm)]}, f, f"{gpm} by {lab(wday)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", wday, "Ascending")))
    vis.append(v_gen(pid, "comeback", "clusteredColumnChart", t, {"Category": [("c", season)], "Y": [("m", comeback)]}, f, f"{comeback} by {lab(season)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("c", season, "Ascending"), vfilter=(era, modern)))


METHOD_COLOURS = {"Transit": "#1E90FF", "Radial Velocity": "#14258C", "Other methods": "#E8693A"}
METHOD_FULL_COLOURS = {"Transit": "#1E90FF", "Radial Velocity": "#14258C", "Microlensing": "#E8693A", "Imaging": "#6B8E23", "Transit Timing Variations": "#8B5E3C", "Eclipse Timing Variations": "#2E8B8B",
                       "Orbital Brightness Modulation": "#B8860B", "Pulsar Timing": "#7B3F99", "Astrometry": "#C0392B", "Pulsation Timing Variations": "#555555", "Disk Kinematics": "#999999"}


def layout_planets(c):
    """Exoplanets (one row a planet, a picture style with --assets): dims = method group, method, size class, temperature band, distance band, star type, orbit band, facility group, system size,
    decade; needs columns Planet, Host_star, Discovery_year, Radius_earth, Mass_earth, Period_days, Distance_ly, Temp_k, System_planets; measures: 1 stars with planets, 2 Earth-size planets,
    3 median radius, 4 median mass, 5 median distance, 6 nearest planet, 7 median temperature, 8 temperate planets, 9 multi-planet share, 10 transit share, 11 first discovery, 12 shortest orbit,
    13 largest radius. Pages: Atlas, Methods, Worlds, Neighbours."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    mgroup, method, size, temp, dband, star, oband, facility, ssize, decade = (c.d(i) for i in range(10))
    stars, earths, med_r, med_m, med_d, nearest, med_t, temperate, multi, transit, first, shortest, largest = (c.m(i) for i in range(13))
    planets = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    year_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1992), "end": num(2026)}, "labels": {"show": flag(False)}}
    pid, vis, nz = c.new_page("overview", c.title)
    for i, name in enumerate([planets, stars, earths, nearest, med_d]):
        vis.append(v_card(pid, t, name, f[name], 24, 8 + i * 58, 330, 56, nz(), plain=name in (planets, stars, earths, med_d)))
    vis.append(v_gen(pid, "years", "columnChart", t, {"Category": [("c", "Discovery_year")], "Series": [("c", mgroup)], "Y": [("m", planets)]}, f, f"{planets} found each year, by method", 176, 322, 938, 282, nz(),
                     tip=tip, legend=True, sort=("c", "Discovery_year", "Ascending"), units=1, colors=(mgroup, METHOD_COLOURS), extra=year_axis))
    vis.append(v_tiles(pid, t, decade, 24, 616, 1090, 78, nz()))

    pid, vis, nz = c.new_page("methods", "How the worlds were found")
    vis.append(v_gen(pid, "years", "columnChart", t, {"Category": [("c", "Discovery_year")], "Series": [("c", method)], "Y": [("m", planets)]}, f, f"{planets} by year and {lab(method)}", *g(0, 64, mw, 330), nz(), tip=tip,
                     legend=True, sort=("c", "Discovery_year", "Ascending"), units=1, colors=(method, METHOD_FULL_COLOURS), extra=year_axis))
    vis.append(v_gen(pid, "method", "clusteredBarChart", t, {"Category": [("c", method)], "Y": [("m", planets)]}, f, f"{planets} by {lab(method)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     sort=("m", planets, "Descending"), units=1))
    vis.append(v_gen(pid, "ribbon", "ribbonChart", t, {"Category": [("c", decade)], "Series": [("c", facility)], "Y": [("m", planets)]}, f, f"{planets} by {lab(decade)} and {lab(facility)}", *g(0, 406, mw, 302), nz(),
                     tip=tip, legend=True, sort=("c", decade, "Ascending"), extra={"valueAxis": {"show": flag(False)}}))
    vis.append(v_rank(pid, t, [method], [planets, first, med_r, med_d], planets, f, "The methods compared", *g(mw + gap, 406, sw, 302), nz(), planets, size=10, first_width=120))

    pid, vis, nz = c.new_page("worlds", "What the worlds are like")
    vis.append(v_gen(pid, "size", "clusteredColumnChart", t, {"Category": [("c", size)], "Y": [("m", planets)]}, f, f"{planets} by {lab(size)}", *g(0, 64, mw, 330), nz(), tip=tip, sort=("c", size, "Ascending"), units=1))
    vis.append(v_gen(pid, "temp", "clusteredColumnChart", t, {"Category": [("c", temp)], "Y": [("m", planets)]}, f, f"{planets} by {lab(temp)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", temp, "Ascending"), units=1))
    vis.append(v_heat(pid, t, size, oband, planets, f, f"{planets}: {lab(size)} by {lab(oband)} (the stronger the colour, the more)", *g(0, 406, mw, 302), nz(), size=10, totals=False))
    vis.append(v_gen(pid, "star", "donutChart", t, {"Category": [("c", star)], "Y": [("m", planets)]}, f, f"{planets} by {lab(star)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, legend=True, units=1))

    pid, vis, nz = c.new_page("neighbours", "Our neighbours")
    vis.append(v_rank(pid, t, ["Planet", "Host_star"], [nearest, med_r, med_t], nearest, f, "The nearest planets (within 500 light years)", *g(0, 64, mw, 644), nz(), nearest, size=10, first_width=150,
                      direction="Ascending", vfilter=(dband, ["1 Under 100 light years", "2 100 to 500 light years"])))
    vis.append(v_gen(pid, "dist", "clusteredColumnChart", t, {"Category": [("c", dband)], "Y": [("m", planets)]}, f, f"{planets} by {lab(dband)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", dband, "Ascending"), units=1))
    vis.append(v_gen(pid, "system", "clusteredColumnChart", t, {"Category": [("c", ssize)], "Y": [("m", planets)]}, f, f"{planets} by {lab(ssize)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", ssize, "Ascending"), units=1))


EVERGREENS = ["Donald Trump", "YouTube", "Elizabeth II", "Elon Musk", "United States", "Wikipedia", "Cristiano Ronaldo", "Facebook", "India", "Lionel Messi"]


def layout_wikitop(c):
    """The most viewed pages of an encyclopedia (one row an article in a month): dims = title type, rank band, appearance band, calendar month; needs a date (so Year and Month) and columns Article, Rank, Views,
    Months_listed; measures: 1 views (millions), 2 articles, 3 months, 4 average views per listing, 5 top-10 share, 6 best rank, 7 average rank, 8 months at number one, 9 one-month share, 10 busiest article
    views. Pages: Traffic, Stars, Evergreens, Calendar, Types."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    ttype, rband, aband, cmonth = (c.d(i) for i in range(4))
    views, articles, months, avg_views, top10, best, avg_rank, no1, one_share, busiest = (c.m(i) for i in range(10))
    lst = c.rows_name
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [views, articles, months, top10, avg_views], h=100, spark=3, plain=[views, articles, months, avg_views])
    vis.append(v_gen(pid, "month", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", views)]}, f, f"{views} by month", *g(0, 176, mw, 262), nz(), tip=tip, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "type", "donutChart", t, {"Category": [("c", ttype)], "Y": [("m", views)]}, f, f"{views} by {lab(ttype)} (read from the title)", *g(mw + gap, 176, sw, 262), nz(), tip=tip, legend=True, units=1))
    vis.append(v_gen(pid, "year", "clusteredColumnChart", t, {"Category": [("c", "Year")], "Y": [("m", views)]}, f, f"{views} by year (2015 starts in July)", *g(0, 450, mw, 258), nz(), tip=tip, sort=("c", "Year", "Ascending"), units=1))
    vis.append(v_gen(pid, "share", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", top10)]}, f, f"{top10} by year", *g(mw + gap, 450, sw, 258), nz(), tip=tip, sort=("c", "Year", "Ascending")))

    pid, vis, nz = c.new_page("stars", "The most viewed articles")
    vis.append(v_gen(pid, "ribbon", "ribbonChart", t, {"Category": [("c", "Year")], "Series": [("c", "Article")], "Y": [("m", views)]}, f, f"{views} by year: the ten evergreens with the most views", *g(0, 64, mw, 330), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), vfilter=("Article", EVERGREENS), extra={"valueAxis": {"show": flag(False)}}))
    vis.append(v_rank(pid, t, ["Article"], [views, months, best, no1], views, f, "The most viewed articles of all", *g(mw + gap, 64, sw, 644), nz(), views, size=10, first_width=150))
    vis.append(v_rank(pid, t, ["Article"], [no1, views, months], no1, f, "Number one the most months", *g(0, 406, mw, 302), nz(), no1, size=10, first_width=200))

    pid, vis, nz = c.new_page("evergreens", "Evergreens and flashes")
    vis.append(v_gen(pid, "band", "clusteredColumnChart", t, {"Category": [("c", aband)], "Y": [("m", articles)]}, f, f"{articles} by {lab(aband)}", *g(0, 64, mw, 330), nz(), tip=tip, sort=("c", aband, "Ascending"), units=1))
    vis.append(v_gen(pid, "mix", "hundredPercentStackedColumnChart", t, {"Category": [("c", "Year")], "Series": [("c", aband)], "Y": [("m", views)]}, f, f"Share of {views.lower()} by year and {lab(aband)}", *g(mw + gap, 64, sw, 330), nz(),
                     tip=tip, legend=True, sort=("c", "Year", "Ascending")))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", "Article")], "X": [("m", avg_rank)], "Y": [("m", views)]}, f, f"The evergreens (more than 60 months in the list): {lab(views)} against {lab(avg_rank)}",
                     *g(0, 406, mw, 302), nz(), tip=tip, no_labels=True, vfilter=(aband, ["5 More than 60 months"])))
    vis.append(v_rank(pid, t, ["Article"], [views, best], views, f, "The biggest one-month flashes", *g(mw + gap, 406, sw, 302), nz(), views, size=10, first_width=150, vfilter=(aband, ["1 One month only"])))

    pid, vis, nz = c.new_page("calendar", "The year in clicks")
    vis.append(v_heat(pid, t, cmonth, "Year", views, f, f"{views}: {lab(cmonth)} by year (the stronger the colour, the more)", *g(0, 64, mw, 330), nz(), size=10, totals=False))
    vis.append(v_gen(pid, "lines", "lineChart", t, {"Category": [("c", cmonth)], "Series": [("c", "Year")], "Y": [("m", views)]}, f, f"{views} by {lab(cmonth)}, one line a year", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     legend=True, sort=("c", cmonth, "Ascending")))
    vis.append(v_gen(pid, "top10", "clusteredColumnChart", t, {"Category": [("c", cmonth)], "Y": [("m", top10)]}, f, f"{top10} by {lab(cmonth)}", *g(0, 406, mw, 302), nz(), tip=tip, sort=("c", cmonth, "Ascending")))
    vis.append(v_gen(pid, "no1", "clusteredBarChart", t, {"Category": [("c", cmonth)], "Y": [("m", no1)]}, f, f"{no1} by {lab(cmonth)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", cmonth, "Ascending")))

    pid, vis, nz = c.new_page("types", "Lists, years, films and the rest")
    vis.append(v_gen(pid, "mix", "hundredPercentStackedColumnChart", t, {"Category": [("c", "Year")], "Series": [("c", ttype)], "Y": [("m", views)]}, f, f"Share of {views.lower()} by year and {lab(ttype)}", *g(0, 64, mw, 330), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending")))
    vis.append(v_gen(pid, "count", "clusteredBarChart", t, {"Category": [("c", ttype)], "Y": [("m", articles)]}, f, f"{articles} by {lab(ttype)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", articles, "Descending"), units=1))
    vis.append(v_rank(pid, t, ["Article"], [views, months], views, f, "Lists and deaths", *g(0, 406, mw, 302), nz(), views, size=10, first_width=200, vfilter=(ttype, ["Lists and deaths"])))
    vis.append(v_rank(pid, t, ["Article"], [views, months], views, f, "Film, TV, music and games", *g(mw + gap, 406, sw, 302), nz(), views, size=10, first_width=150, vfilter=(ttype, ["Film, TV, music and games"])))


INCOME5 = ["1 Under $1,000", "2 $1,000 to $4,999", "3 $5,000 to $14,999", "4 $15,000 to $39,999", "5 $40,000 and over"]


def layout_nations(c):
    """The countries of the world (one row a country and a year, World Bank 1960-2024): dims = region, income band, decade, subregion, country; needs a date (so Year and Month) and columns Population, GDP_pc,
    GDP_growth, Unemployment, Internet_users, Electricity_access, Life_expectancy, CO2_pc; measures: 1 countries, 2 population (millions), 3 GDP per person, 4 life expectancy, 5 internet users, 6 electricity
    access, 7 CO2 per person, 8 unemployment, 9 GDP growth, 10 people online, 11 people without electricity, 12 richest country, 13 poorest country, 14 population in 2024, 15 GDP per person in 2023, 16 life expectancy in 2023, 17 internet users in 2023. Pages: Wealth, Rich and poor, Connected, Power, Climate."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    region, income, decade, subregion, country = (c.d(i) for i in range(5))
    ncountries, pop, gdp, life, net, elec, co2, unemp, growth, online, nopower, richest, poorest, pop24, gdp23, life23, net23 = (c.m(i) for i in range(17))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    year_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1960), "end": num(2024)}}
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [ncountries, pop24, gdp23, life23, net23], h=100, spark=0, plain=[ncountries, pop24, gdp23])
    vis.append(v_gen(pid, "gdp", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", gdp)]}, f, f"{gdp} by year and {lab(region)}", *g(0, 176, mw, 262), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "pop", "stackedAreaChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", pop)]}, f, f"{pop} by year and {lab(region)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), units=1, extra={**year_axis, "valueAxis": {"labelDisplayUnits": num(1)}}))
    vis.append(v_gen(pid, "life", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", income)], "Y": [("m", life)]}, f, f"{life} by year and {lab(income)}", *g(0, 450, mw, 258), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), vfilter=(income, INCOME5), extra=year_axis))
    vis.append(v_gen(pid, "growth", "clusteredColumnChart", t, {"Category": [("c", decade)], "Y": [("m", growth)]}, f, f"{growth} by {lab(decade)}", *g(mw + gap, 450, sw, 258), nz(), tip=tip, sort=("c", decade, "Ascending")))

    pid, vis, nz = c.new_page("rich", "Rich and poor, long and short lives")
    vis.append(v_gen(pid, "play", "scatterChart", t, {"Category": [("c", country)], "X": [("m", gdp)], "Y": [("m", life)], "Size": [("m", pop)], "Series": [("c", region)], "Play": [("c", "Year")]}, f,
                     f"{life} against {lab(gdp)}, a bubble for every country (press play to move through the years)", *g(0, 64, mw, 644), nz(), tip=tip, legend=True, no_labels=True, ranges=((0, 90000), (25, 90))))
    vis.append(v_gen(pid, "inc", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", income)], "Y": [("m", ncountries)]}, f, f"{ncountries} by year and {lab(income)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), vfilter=(income, INCOME5), extra=year_axis))
    vis.append(v_rank(pid, t, [country, region], [gdp, life, net], gdp, f, "Countries by GDP per person, 2023", *g(mw + gap, 406, sw, 302), nz(), gdp, size=10, first_width=120, vfilter=("Year", [2023])))

    pid, vis, nz = c.new_page("connected", "Getting online")
    vis.append(v_gen(pid, "net", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", net)]}, f, f"{net} by year and {lab(region)}", *g(0, 64, mw, 330), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), extra={"categoryAxis": {"axisType": tx("Scalar"), "start": num(1990), "end": num(2024)}}))
    vis.append(v_gen(pid, "online", "stackedAreaChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", online)]}, f, f"{online} by year and {lab(region)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), units=1, extra={"categoryAxis": {"axisType": tx("Scalar"), "start": num(1990), "end": num(2024)}, "valueAxis": {"labelDisplayUnits": num(1)}}))
    vis.append(v_gen(pid, "band", "clusteredColumnChart", t, {"Category": [("c", income)], "Y": [("m", net23)]}, f, f"{net23} by {lab(income)}", *g(0, 406, mw, 302), nz(), tip=tip, sort=("c", income, "Ascending"), vfilter=(income, INCOME5)))
    vis.append(v_rank(pid, t, [country], [online, net, gdp], online, f, "The countries with the most people online, 2023", *g(mw + gap, 406, sw, 302), nz(), online, size=10, first_width=120, vfilter=("Year", [2023])))

    pid, vis, nz = c.new_page("power", "Electricity for all?")
    vis.append(v_gen(pid, "elec", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", income)], "Y": [("m", elec)]}, f, f"{elec} by year and {lab(income)}", *g(0, 64, mw, 330), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), vfilter=(income, INCOME5), extra={"categoryAxis": {"axisType": tx("Scalar"), "start": num(2000), "end": num(2024)}}))
    vis.append(v_gen(pid, "dark", "stackedAreaChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", nopower)]}, f, f"{nopower} by year and {lab(region)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), units=1, extra={"categoryAxis": {"axisType": tx("Scalar"), "start": num(2000), "end": num(2024)}, "valueAxis": {"labelDisplayUnits": num(1)}}))
    vis.append(v_rank(pid, t, [country, region], [nopower, elec, gdp], nopower, f, "The countries with the most people without electricity, 2022", *g(0, 406, mw, 302), nz(), nopower, size=10, first_width=150,
                      vfilter=("Year", [2022])))
    vis.append(v_gen(pid, "reg", "clusteredBarChart", t, {"Category": [("c", region)], "Y": [("m", nopower)]}, f, f"{nopower} by {lab(region)}, 2022", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", nopower, "Descending"), vfilter=("Year", [2022]), units=1))

    pid, vis, nz = c.new_page("climate", "Carbon and jobs")
    vis.append(v_gen(pid, "co2", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", co2)]}, f, f"{co2} by year and {lab(region)}", *g(0, 64, mw, 330), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", country)], "X": [("m", gdp)], "Y": [("m", co2)], "Size": [("m", pop)], "Series": [("c", region)]}, f,
                     f"{co2} against {lab(gdp)}, 2022, a bubble for every country", *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, no_labels=True, vfilter=("Year", [2022]), ranges=((0, 90000), (0, 40))))
    vis.append(v_gen(pid, "jobs", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", unemp)]}, f, f"{unemp} by year and {lab(region)}", *g(0, 406, mw, 302), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), extra={"categoryAxis": {"axisType": tx("Scalar"), "start": num(1991), "end": num(2024)}}))
    vis.append(v_gen(pid, "rich", "clusteredColumnChart", t, {"Category": [("c", decade)], "Y": [("m", richest), ("m", poorest)]}, f, f"{richest} and {lab(poorest)} by {lab(decade)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     legend=True, sort=("c", decade, "Ascending"), units=1))


def extra_filter(cont, table, col, values, page, key):
    """One more visual-level filter on a container (v_heat and v_gen take only one)."""
    cfg = filter_config(table, col, values, page, key + "-" + col)["filters"][0]
    cont.setdefault("filterConfig", {"filters": []})["filters"].append(cfg)
    return cont


EU27 = "European Union (27 countries)"
PRICE_GROUPS = ["1 Euro area members of 2025", "2 Other EU members", "3 Other countries"]
SIX_PLACES = [EU27, "Germany", "France", "Poland", "Hungary", "Spain"]
SPECIAL_GROUPS = ["All items", "Energy", "Food, alcohol and tobacco", "Services", "Core (no energy or food)"]
PRICE_COUNTRIES = ["Albania", "Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary", "Iceland", "Ireland", "Italy",
                   "Kosovo", "Latvia", "Lithuania", "Luxembourg", "Malta", "Montenegro", "Netherlands", "North Macedonia", "Norway", "Poland", "Portugal", "Romania", "Serbia", "Slovakia", "Slovenia", "Spain",
                   "Sweden", "Switzerland", "United Kingdom", "United States"]          # without Turkiye (72% in 2022) and the EU totals, which would stretch a scale


def layout_prices(c):
    """Consumer prices (one row a country, a category and a month; the annual rate of change, Eurostat HICP): dims = group of countries, category type, category, country, period; needs a date (so Year and
    Month) and a column Rate; measures: 1 inflation rate (all rows selected), 2 overall inflation (the All items category), 3 highest overall rate, 4 countries, 5 overall inflation in 2025, 6 overall
    inflation in 2022, 7 share of months above 2%, 8 EU inflation (any category), 9 food inflation in 2022, 10 energy inflation in 2022, 11 median overall inflation, 12 lowest overall rate, 13 overall
    inflation capped for the colours, 14 EU inflation capped for the colours, 15 EU inflation in 2025, 16 EU inflation in 2022, 17 highest rate in 2022. Pages: Prices, Countries, Basket, Shock, Gaps."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    group, ctype, category, country, period = (c.d(i) for i in range(5))
    rate, overall, highest, ncountries, o25, o22, above2, eu, food22, energy22, median, lowest, overall_col, eu_col, eu25, eu22, high22 = (c.m(i) for i in range(17))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [ncountries, eu25, high22, above2, eu22], h=100, spark=0, plain=[ncountries], prec=[eu25, eu22, high22])
    vis.append(v_gen(pid, "six", "lineChart", t, {"Category": [("c", "Month")], "Series": [("c", country)], "Y": [("m", overall)]}, f, f"{overall} by month: the EU and five countries", *g(0, 176, mw, 262), nz(), tip=tip,
                     legend=True, sort=("c", "Month", "Ascending"), vfilter=(country, SIX_PLACES)))
    vis.append(v_gen(pid, "eu", "clusteredColumnChart", t, {"Category": [("c", "Year")], "Y": [("m", overall)]}, f, f"{overall} by year, European Union", *g(mw + gap, 176, sw, 262), nz(), tip=tip,
                     sort=("c", "Year", "Ascending"), vfilter=(country, [EU27])))
    vis.append(v_gen(pid, "groups", "lineChart", t, {"Category": [("c", "Month")], "Series": [("c", group)], "Y": [("m", median)]}, f, f"{median} by month and {lab(group)}", *g(0, 450, mw, 258), nz(), tip=tip,
                     legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "period", "clusteredColumnChart", t, {"Category": [("c", period)], "Y": [("m", median)]}, f, f"{median} by {lab(period)}", *g(mw + gap, 450, sw, 258), nz(), tip=tip,
                     sort=("c", period, "Ascending")))

    pid, vis, nz = c.new_page("countries", "Country by year")
    heat = v_heat(pid, t, country, "Year", overall, f, f"{overall}: every country, every year (red: prices rising fast, blue: falling)", *g(0, 64, mw, 644), nz(), color_measure=overall_col, size=8, totals=False)
    heat["filterConfig"] = filter_config(t, group, PRICE_GROUPS, pid, "heat")
    vis.append(heat)
    vis.append(v_rank(pid, t, [country], [o25, o22, highest], o22, f, "Countries compared", *g(mw + gap, 64, sw, 644), nz(), o22, size=9, first_width=100, vfilter=(group, PRICE_GROUPS)))

    pid, vis, nz = c.new_page("basket", "What the basket cost")
    vis.append(v_gen(pid, "lines", "lineChart", t, {"Category": [("c", "Month")], "Series": [("c", category)], "Y": [("m", eu)]}, f, f"{eu} by month: all items, energy, food, services and the core", *g(0, 64, mw, 330), nz(),
                     tip=tip, legend=True, sort=("c", "Month", "Ascending"), vfilter=(category, SPECIAL_GROUPS)))
    vis.append(v_gen(pid, "bars", "clusteredBarChart", t, {"Category": [("c", category)], "Y": [("m", eu)]}, f, f"{eu} on average since 2000, by group of goods and services", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     sort=("m", eu, "Descending"), vfilter=(ctype, ["Main group"])))
    heat = v_heat(pid, t, category, "Year", eu, f, f"{eu} by group and year", *g(0, 406, mw, 302), nz(), color_measure=eu_col, size=8, totals=False)
    heat["filterConfig"] = filter_config(t, ctype, ["Main group"], pid, "heat")
    extra_filter(heat, t, "Year", list(range(2001, 2026)), pid, "heat")
    vis.append(heat)
    vis.append(v_gen(pid, "period", "clusteredColumnChart", t, {"Category": [("c", period)], "Series": [("c", category)], "Y": [("m", eu)]}, f, f"{eu} by {lab(period)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     legend=True, sort=("c", period, "Ascending"), vfilter=(category, ["Energy", "Services", "Food, alcohol and tobacco"])))

    pid, vis, nz = c.new_page("shock", "The 2022 shock")
    vis.append(v_gen(pid, "bars", "clusteredColumnChart", t, {"Category": [("c", country)], "Y": [("m", o22)]}, f, f"{o22} by country", *g(0, 64, mw, 330), nz(), tip=tip, sort=("m", o22, "Descending"),
                     vfilter=(group, PRICE_GROUPS)))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", country)], "X": [("m", o22)], "Y": [("m", o25)], "Series": [("c", group)]}, f,
                     f"{o25} against {lab(o22)} (Turkiye, 72% and 35%, is left off the chart)", *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, vfilter=(country, PRICE_COUNTRIES)))
    vis.append(v_gen(pid, "peaks", "lineChart", t, {"Category": [("c", "Month")], "Series": [("c", country)], "Y": [("m", overall)]}, f, f"{overall}: the peak of 2022 in six countries", *g(0, 406, mw, 302), nz(), tip=tip,
                     legend=True, sort=("c", "Month", "Ascending"), vfilter=(country, ["Estonia", "Lithuania", "Hungary", "Czechia", "Netherlands", "Spain"])))
    vis.append(v_rank(pid, t, [country], [highest, o22, o25], highest, f, "The highest rates in the data (1997 hyperinflation included)", *g(mw + gap, 406, sw, 302), nz(), highest, size=9, first_width=100,
                      vfilter=(group, PRICE_GROUPS)))

    pid, vis, nz = c.new_page("gaps", "Food, energy and the rest")
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", country)], "X": [("m", food22)], "Y": [("m", energy22)], "Series": [("c", group)]}, f,
                     f"{energy22} against {lab(food22)} (Turkiye, 85% and 127%, is left off the chart)", *g(0, 64, mw, 330), nz(), tip=tip, legend=True, vfilter=(country, PRICE_COUNTRIES)))
    vis.append(v_gen(pid, "above", "clusteredBarChart", t, {"Category": [("c", country)], "Y": [("m", above2)]}, f, f"{above2} by country", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", above2, "Descending"),
                     vfilter=(group, PRICE_GROUPS)))
    vis.append(v_gen(pid, "now", "clusteredBarChart", t, {"Category": [("c", country)], "Y": [("m", o25)]}, f, f"{o25} by country", *g(0, 406, mw, 302), nz(), tip=tip, sort=("m", o25, "Descending"),
                     vfilter=(group, PRICE_GROUPS)))
    vis.append(v_gen(pid, "low", "clusteredBarChart", t, {"Category": [("c", country)], "Y": [("m", lowest)]}, f, f"{lowest} by country: falling prices", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", lowest, "Ascending"), vfilter=(group, PRICE_GROUPS)))


NATIONS_AND_REGIONS = ["1 Nation", "2 English region"]


def layout_estate(c):
    """House prices (one row an area and a month; HM Land Registry UK HPI): dims = level (nation, English region, local authority), nation, decade, price band, area; needs a date (so Year and Month) and
    columns Average_price, Price_index, Change_12m, Sales_count, Detached_price, Semi_price, Terraced_price, Flat_price, FTB_price, FOO_price, New_price, Old_price, Cash_sales, Mortgage_sales; measures:
    1 average price, 2 price index, 3 sales, 4 change in 12 months, 5 UK price in August 2026, 6 UK price in 2000, 7 growth since 2000, 8 price in August 2026, 9 price in August 2016, 10 growth in ten
    years, 11-14 detached, semi-detached, terraced and flat price, 15 first-time buyer price, 16 former owner-occupier price, 17 new-build price, 18 existing-home price, 19 new-build premium, 20 cash share
    of sales, 21 areas, 22 UK change in 12 months in August 2026, 23 UK sales in 2025, 24 change in 12 months capped for the colours, 25 lowest 12-month change, 26 highest 12-month change, 27 detached price
    in August 2026, 28 flat price in August 2026. Pages: Prices, Regions, Homes, Buyers, Local, Shocks."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    level, nation, decade, band, area = (c.d(i) for i in range(5))
    (price, index, sales, chg, uk_now, uk_2000, growth0, now, then, growth10, detached, semi, terraced, flat, ftb, foo, new, old, premium, cash, areas, uk_chg, uk_sales, chg_col, low12, high12,
     det_now, flat_now) = (c.m(i) for i in range(28))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    UK = ["United Kingdom"]
    full = {"valueAxis": {"labelDisplayUnits": num(1)}}                    # prices in full (300,000 and not 0.3 mln)
    full_x = {"categoryAxis": {"labelDisplayUnits": num(1)}, "valueAxis": {"labelDisplayUnits": num(1)}}
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [uk_now, growth0, uk_chg, uk_sales, areas], h=100, spark=0, plain=[uk_now, uk_sales, areas], prec=[uk_chg])
    vis.append(v_gen(pid, "nations", "lineChart", t, {"Category": [("c", "Month")], "Series": [("c", area)], "Y": [("m", price)]}, f, f"{price} by month: the UK and its four nations", *g(0, 176, mw, 262), nz(), tip=tip,
                     legend=True, sort=("c", "Month", "Ascending"), vfilter=(level, ["1 Nation"]), extra=full))
    vis.append(v_gen(pid, "decade", "clusteredColumnChart", t, {"Category": [("c", decade)], "Y": [("m", price)]}, f, f"{price} by {lab(decade)}, United Kingdom", *g(mw + gap, 176, sw, 262), nz(), tip=tip,
                     sort=("c", decade, "Ascending"), vfilter=(area, UK), units=1))
    vis.append(v_gen(pid, "chg", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", chg)]}, f, f"{chg} by month, United Kingdom", *g(0, 450, mw, 258), nz(), tip=tip, sort=("c", "Month", "Ascending"),
                     vfilter=(area, UK)))
    vis.append(v_gen(pid, "sales", "clusteredColumnChart", t, {"Category": [("c", "Year")], "Y": [("m", sales)]}, f, f"{sales} by year, United Kingdom (2026 is part of a year)", *g(mw + gap, 450, sw, 258), nz(), tip=tip,
                     sort=("c", "Year", "Ascending"), vfilter=(area, UK), units=1))

    pid, vis, nz = c.new_page("regions", "Regions")
    vis.append(v_gen(pid, "lines", "lineChart", t, {"Category": [("c", "Month")], "Series": [("c", area)], "Y": [("m", price)]}, f, f"{price} by month and English region", *g(0, 64, mw, 330), nz(), tip=tip, legend=True,
                     sort=("c", "Month", "Ascending"), vfilter=(level, ["2 English region"]), extra=full))
    vis.append(v_gen(pid, "now", "clusteredBarChart", t, {"Category": [("c", area)], "Y": [("m", now)]}, f, f"{now} by English region and nation", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", now, "Descending"),
                     vfilter=(level, NATIONS_AND_REGIONS), units=1))
    vis.append(v_gen(pid, "index", "lineChart", t, {"Category": [("c", "Month")], "Series": [("c", area)], "Y": [("m", index)]}, f, f"{index} (January 2023 = 100) for the four nations", *g(0, 406, mw, 302), nz(), tip=tip,
                     legend=True, sort=("c", "Month", "Ascending"), vfilter=(area, ["England", "Scotland", "Wales", "Northern Ireland"])))
    vis.append(v_rank(pid, t, [area], [now, then, growth10], growth10, f, "Regions and nations: ten years of price growth", *g(mw + gap, 406, sw, 302), nz(), growth10, size=10, first_width=130,
                      vfilter=(level, NATIONS_AND_REGIONS)))

    pid, vis, nz = c.new_page("homes", "Detached, terraced, flat")
    vis.append(v_gen(pid, "types", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", detached), ("m", semi), ("m", terraced), ("m", flat)]}, f, "Average price by type of home, United Kingdom", *g(0, 64, mw, 330), nz(),
                     tip=tip, legend=True, sort=("c", "Month", "Ascending"), vfilter=(area, UK), extra=full))
    vis.append(v_gen(pid, "premium", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", premium)]}, f, f"{premium} (new homes against existing ones), United Kingdom", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     sort=("c", "Month", "Ascending"), vfilter=(area, UK)))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", area)], "X": [("m", flat_now)], "Y": [("m", det_now)], "Series": [("c", nation)]}, f,
                     f"{det_now} against {lab(flat_now)}, a dot for every local authority", *g(0, 406, mw, 302), nz(), tip=tip, legend=True, no_labels=True, vfilter=(level, ["3 Local authority"]), extra=full_x))
    vis.append(v_rank(pid, t, [area], [flat_now, det_now], flat_now, f, "Where a flat costs the most", *g(mw + gap, 406, sw, 302), nz(), flat_now, size=10, first_width=140, vfilter=(level, ["3 Local authority"])))

    pid, vis, nz = c.new_page("buyers", "Who is buying")
    vis.append(v_gen(pid, "ftb", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", ftb), ("m", foo)]}, f, "First-time buyers and former owner-occupiers: average price, England", *g(0, 64, mw, 330), nz(),
                     tip=tip, legend=True, sort=("c", "Month", "Ascending"), vfilter=(area, ["England"]), extra=full))
    vis.append(v_gen(pid, "newold", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", new), ("m", old)]}, f, "New-build and existing homes: average price, United Kingdom", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     legend=True, sort=("c", "Month", "Ascending"), vfilter=(area, UK), extra=full))
    vis.append(v_gen(pid, "cash", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", area)], "Y": [("m", cash)]}, f, f"{cash} by year: England, Scotland and Wales (no figures for Northern Ireland)", *g(0, 406, mw, 302), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), vfilter=(level, ["1 Nation"])))
    vis.append(v_gen(pid, "pcol", "clusteredColumnChart", t, {"Category": [("c", "Year")], "Y": [("m", premium)]}, f, f"{premium} by year, United Kingdom", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("c", "Year", "Ascending"), vfilter=(area, UK)))

    pid, vis, nz = c.new_page("local", "Local authorities")
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", area)], "X": [("m", then)], "Y": [("m", growth10)], "Series": [("c", nation)]}, f,
                     f"{growth10} against {lab(then)}, a dot for every local authority", *g(0, 64, mw, 330), nz(), tip=tip, legend=True, no_labels=True, vfilter=(level, ["3 Local authority"]), extra=full_x))
    tree = v_treemap(pid, t, fld_col(t, area), area, sales, f[sales], f"{sales} by local authority, all months", *g(mw + gap, 64, sw, 330), nz(), tip=tip, units=1)
    tree["filterConfig"] = filter_config(t, level, ["3 Local authority"], pid, "tree")
    vis.append(tree)
    vis.append(v_rank(pid, t, [area, nation], [now, growth10], now, f, "The dearest local authorities", *g(0, 406, mw, 302), nz(), now, size=10, first_width=170, vfilter=(level, ["3 Local authority"])))
    vis.append(v_rank(pid, t, [area, nation], [now, growth10], now, f, "The cheapest local authorities", *g(mw + gap, 406, sw, 302), nz(), now, size=10, first_width=130, direction="Ascending",
                      vfilter=(level, ["3 Local authority"])))

    pid, vis, nz = c.new_page("shocks", "Booms and busts")
    heat = v_heat(pid, t, area, "Year", chg, f, f"{chg}: nations and regions by year (orange: prices rising, blue: falling)", *g(0, 64, CW, 330), nz(), color_measure=chg_col, size=10, totals=False)
    heat["filterConfig"] = filter_config(t, level, NATIONS_AND_REGIONS, pid, "heat")
    extra_filter(heat, t, "Year", list(range(1996, 2027)), pid, "heat")
    vis.append(heat)
    vis.append(v_gen(pid, "lines", "lineChart", t, {"Category": [("c", "Month")], "Series": [("c", area)], "Y": [("m", chg)]}, f, f"{chg} by month and nation", *g(0, 406, mw, 302), nz(), tip=tip, legend=True,
                     sort=("c", "Month", "Ascending"), vfilter=(level, ["1 Nation"])))
    vis.append(v_gen(pid, "low", "clusteredBarChart", t, {"Category": [("c", area)], "Y": [("m", low12)]}, f, f"{low12} by region and nation: the worst year", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", low12, "Ascending"), vfilter=(level, NATIONS_AND_REGIONS)))


FUEL_COLOURS = {"Coal": "#8D949B", "Gas": "#FF7A00", "Oil": "#B5651D", "Nuclear": "#B388FF", "Hydro": "#4DA3FF", "Wind": "#2EC4B6", "Solar": "#FFD400", "Biomass": "#7BD389", "Other": "#C0C6CC"}


def layout_plants(c):
    """Power plants (one row a plant; WRI Global Power Plant Database): dims = region, fuel, fuel type, size band, era, subregion, country; columns Capacity_mw, Commissioning_year, Generation_gwh_2019 and a
    3-degree Cell; measures: 1 plants, 2 capacity (GW), 3 countries, 4 average plant (MW), 5 largest plant (MW), 6 renewable share of capacity, 7 fossil share of capacity, 8 cell longitude, 9 cell latitude,
    10 capacity factor in 2019 (plants with reported generation), 11 reported generation in 2019 (TWh), 12 nuclear share of capacity, 13 plants of 1,000 MW and over. Pages: Map, Fuels, Countries, Age, Giants."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    region, fuel, ftype, size, era, subregion, country = (c.d(i) for i in range(7))
    plants, cap, ncountries, avg, largest, renew, fossil, lon, lat, cf, gen, nuclear, giants = (c.m(i) for i in range(13))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    year_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1950), "end": num(2020)}}
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [plants, cap, ncountries, renew, giants], h=90, spark=0, plain=[plants, ncountries, giants, cap], prec=[renew])
    vis.append(v_gen(pid, "map", "scatterChart", t, {"Category": [("c", "Cell")], "X": [("m", lon)], "Y": [("m", lat)], "Size": [("m", cap)], "Series": [("c", fuel)]}, f,
                     f"Where the plants are: a dot for every 3-degree cell and fuel (size: {lab(cap)}; colour: {lab(fuel)})", *g(0, 166, CW, 542), nz(), tip=tip, legend=True, no_labels=True,
                     ranges=((-180, 180), (-60, 85)), colors=(fuel, FUEL_COLOURS)))

    pid, vis, nz = c.new_page("fuels", "Fuels")
    vis.append(v_gen(pid, "cap", "clusteredBarChart", t, {"Category": [("c", fuel)], "Y": [("m", cap)]}, f, f"{cap} by {lab(fuel)}", *g(0, 64, mw, 330), nz(), tip=tip, sort=("m", cap, "Descending"), units=1,
                     colors=(fuel, FUEL_COLOURS)))
    vis.append(v_gen(pid, "type", "clusteredBarChart", t, {"Category": [("c", ftype)], "Y": [("m", cap)]}, f, f"{cap} by {lab(ftype)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", cap, "Descending"), units=1))
    vis.append(v_gen(pid, "cf", "clusteredColumnChart", t, {"Category": [("c", fuel)], "Y": [("m", cf)]}, f, f"{cf} by {lab(fuel)} (plants with reported generation)", *g(0, 406, mw, 302), nz(), tip=tip,
                     sort=("m", cf, "Descending"), colors=(fuel, FUEL_COLOURS)))
    vis.append(v_gen(pid, "mix", "hundredPercentStackedBarChart", t, {"Category": [("c", region)], "Series": [("c", fuel)], "Y": [("m", cap)]}, f, f"Share of {lab(cap)} by {lab(region)} and {lab(fuel)}",
                     *g(mw + gap, 406, sw, 302), nz(), tip=tip, legend=True, sort=("c", region, "Ascending"), colors=(fuel, FUEL_COLOURS)))

    pid, vis, nz = c.new_page("countries", "Countries")
    vis.append(v_treemap(pid, t, fld_col(t, country), country, cap, f[cap], f"{cap} by {lab(country)}", *g(0, 64, mw, 330), nz(), tip=tip, units=1))
    vis.append(v_rank(pid, t, [country], [cap, plants, renew, fossil], cap, f, "Countries compared", *g(mw + gap, 64, sw, 330), nz(), cap, size=10, first_width=120))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", country)], "X": [("m", fossil)], "Y": [("m", renew)], "Size": [("m", cap)], "Series": [("c", region)]}, f,
                     f"{renew} against {lab(fossil)}, a bubble for every country", *g(0, 406, mw, 302), nz(), tip=tip, legend=True, no_labels=True, ranges=((0, 1), (0, 1))))
    vis.append(v_gen(pid, "sub", "clusteredBarChart", t, {"Category": [("c", subregion)], "Y": [("m", cap)]}, f, f"{cap} by {lab(subregion)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("m", cap, "Descending"),
                     units=1))

    pid, vis, nz = c.new_page("age", "Built when")
    vis.append(v_gen(pid, "years", "columnChart", t, {"Category": [("c", "Commissioning_year")], "Series": [("c", fuel)], "Y": [("m", cap)]}, f, f"{cap} by year of commissioning and {lab(fuel)} (plants with a stated year)",
                     *g(0, 64, mw, 330), nz(), tip=tip, legend=True, sort=("c", "Commissioning_year", "Ascending"), units=1, colors=(fuel, FUEL_COLOURS), extra=year_axis))
    vis.append(v_gen(pid, "era", "hundredPercentStackedColumnChart", t, {"Category": [("c", era)], "Series": [("c", fuel)], "Y": [("m", cap)]}, f, f"Share of {lab(cap)} by {lab(era)} and {lab(fuel)}", *g(mw + gap, 64, sw, 330),
                     nz(), tip=tip, legend=True, sort=("c", era, "Ascending"), colors=(fuel, FUEL_COLOURS), vfilter=(era, [e for e in ERAS if not e.startswith("8")])))
    vis.append(v_gen(pid, "size", "lineChart", t, {"Category": [("c", "Commissioning_year")], "Y": [("m", avg)]}, f, f"{avg} by year of commissioning", *g(0, 406, mw, 302), nz(), tip=tip,
                     sort=("c", "Commissioning_year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "eras", "clusteredColumnChart", t, {"Category": [("c", era)], "Y": [("m", plants)]}, f, f"{plants} by {lab(era)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", era, "Ascending"), units=1))

    pid, vis, nz = c.new_page("giants", "The giants")
    vis.append(v_rank(pid, t, ["Plant", country, fuel], [largest], largest, f, "The biggest plants of all", *g(0, 64, mw, 330), nz(), largest, size=10, first_width=170))
    vis.append(v_gen(pid, "size", "clusteredColumnChart", t, {"Category": [("c", size)], "Y": [("m", plants)]}, f, f"{plants} by {lab(size)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", size, "Ascending"), units=1))
    vis.append(v_gen(pid, "gfuel", "clusteredBarChart", t, {"Category": [("c", fuel)], "Y": [("m", giants)]}, f, f"{giants} by {lab(fuel)}", *g(0, 406, mw, 302), nz(), tip=tip, sort=("m", giants, "Descending"),
                     colors=(fuel, FUEL_COLOURS)))
    vis.append(v_gen(pid, "gcountry", "clusteredBarChart", t, {"Category": [("c", country)], "Y": [("m", giants)]}, f, f"{giants} by {lab(country)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", giants, "Descending")))


ERAS = ["1 Before 1960", "2 1960 to 1979", "3 1980 to 1999", "4 2000 to 2009", "5 2010 to 2020", "8 Year not stated"]


BIG_ORIGINS = ["Sudan", "Syrian Arab Rep.", "Ukraine", "Venezuela (Bolivarian Republic of)", "Colombia", "Afghanistan", "Dem. Rep. of the Congo", "Myanmar", "Yemen", "Somalia"]


def layout_refugees(c):
    """Forced displacement (one row a country of origin, a country of asylum and a year; UNHCR 1951-2025): dims = origin region, asylum region, decade, route, origin, asylum; needs a date (so Year and
    Month) and columns Refugees, Asylum_seekers, Returned_refugees, IDPs, Returned_IDPs, Stateless, Other_protection, Displaced; measures: 1 people displaced, 2 refugees abroad, 3 asylum seekers, 4 internally
    displaced, 5 other people in need of protection, 6 stateless people, 7 returns, 8 people abroad, 9 origin countries, 10 asylum countries, 11 people displaced in 2025, 12 refugees in 2025, 13 internally
    displaced in 2025, 14 asylum seekers in 2025, 15 returns in 2025, 16 people displaced in 2015, 17 change since 2015, 18 people abroad in 2025. Pages: Overview, Origins, Hosts, Flows, Inside and back."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    oreg, areg, decade, route, origin, asylum = (c.d(i) for i in range(6))
    (displaced, refugees, seekers, idps, other, stateless, returns, abroad, ncoo, ncoa, d25, r25, i25, s25, ret25, d15, change, abroad25) = (c.m(i) for i in range(18))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    year_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1951), "end": num(2025)}, "valueAxis": {"labelDisplayUnits": num(1000000), "start": num(0)}}
    x_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1951), "end": num(2025)}}
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [d25, r25, i25, s25, ret25], h=100, spark=0, plain=[d25, r25, i25, s25, ret25])
    vis.append(v_gen(pid, "types", "stackedAreaChart", t, {"Category": [("c", "Year")], "Y": [("m", refugees), ("m", seekers), ("m", idps), ("m", other)]}, f, "People displaced by year: refugees, asylum seekers, internally displaced and others",
                     *g(0, 176, mw, 262), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "region", "clusteredBarChart", t, {"Category": [("c", oreg)], "Y": [("m", d25)]}, f, f"{d25} by {lab(oreg)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip, sort=("m", d25, "Descending"), units=1))
    vis.append(v_gen(pid, "regions", "stackedAreaChart", t, {"Category": [("c", "Year")], "Series": [("c", oreg)], "Y": [("m", displaced)]}, f, f"{displaced} by year and {lab(oreg)}", *g(0, 450, mw, 258), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_rank(pid, t, [origin], [d25, r25, i25], d25, f, "The countries people flee from, 2025", *g(mw + gap, 450, sw, 258), nz(), d25, size=9, first_width=110))

    pid, vis, nz = c.new_page("origins", "Where people flee from")
    vis.append(v_rank(pid, t, [origin, oreg], [d25, r25, i25, d15, change], d25, f, "Countries of origin: 2025 against 2015", *g(0, 64, mw, 644), nz(), d25, size=9, first_width=130))
    vis.append(v_gen(pid, "top", "stackedAreaChart", t, {"Category": [("c", "Year")], "Series": [("c", origin)], "Y": [("m", displaced)]}, f, f"{displaced} by year: the ten countries with the most people displaced in 2025",
                     *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), vfilter=(origin, BIG_ORIGINS), extra=year_axis))
    vis.append(v_treemap(pid, t, fld_col(t, origin), origin, d25, f[d25], f"{d25} by {lab(origin)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, units=1))

    pid, vis, nz = c.new_page("hosts", "Who takes them in")
    vis.append(v_rank(pid, t, [asylum, areg], [r25, s25, abroad25], r25, f, "Countries of asylum: refugees and asylum seekers in 2025", *g(0, 64, mw, 644), nz(), r25, size=9, first_width=130,
                      vfilter=("Route", ["Across a border"])))
    vis.append(v_gen(pid, "mix", "hundredPercentStackedAreaChart", t, {"Category": [("c", "Year")], "Series": [("c", areg)], "Y": [("m", abroad)]}, f, f"Share of {lab(abroad)} by year and {lab(areg)}",
                     *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), vfilter=("Route", ["Across a border"]), extra=x_axis))
    vis.append(v_gen(pid, "hosts", "clusteredBarChart", t, {"Category": [("c", asylum)], "Y": [("m", abroad25)]}, f, f"{abroad25} by {lab(asylum)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", abroad25, "Descending"), vfilter=("Route", ["Across a border"]), units=1))

    pid, vis, nz = c.new_page("flows", "From where to where")
    heat = v_heat(pid, t, oreg, areg, abroad25, f, f"{abroad25}: region of origin (rows) by region of asylum (columns)", *g(0, 64, CW, 250), nz(), size=11, totals=True)
    vis.append(heat)
    vis.append(v_rank(pid, t, [origin, asylum], [abroad, refugees, seekers], abroad, f, "The biggest journeys in 2025: from one country to another", *g(0, 326, mw, 382), nz(), abroad, size=9, first_width=150,
                      vfilter=("Year", [2025])))
    vis.append(v_gen(pid, "years", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", abroad)]}, f, f"{abroad} by year", *g(mw + gap, 326, sw, 382), nz(), tip=tip, sort=("c", "Year", "Ascending"), extra=year_axis))

    pid, vis, nz = c.new_page("inside", "At home and coming back")
    vis.append(v_gen(pid, "idp", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", idps)]}, f, f"{idps} by year (counted since 1993)", *g(0, 64, mw, 330), nz(), tip=tip, sort=("c", "Year", "Ascending"),
                     extra={**year_axis, "categoryAxis": {"axisType": tx("Scalar"), "start": num(1993), "end": num(2025)}}))
    vis.append(v_gen(pid, "back", "clusteredColumnChart", t, {"Category": [("c", "Year")], "Y": [("m", returns)]}, f, f"{returns} by year", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", "Year", "Ascending"), units=1,
                     extra={**x_axis, "valueAxis": {"show": flag(False)}}))
    vis.append(v_gen(pid, "stateless", "clusteredBarChart", t, {"Category": [("c", asylum)], "Y": [("m", stateless)]}, f, f"{stateless} in 2025 by country of residence", *g(0, 406, mw, 302), nz(), tip=tip,
                     sort=("m", stateless, "Descending"), vfilter=("Year", [2025]), units=1))
    vis.append(v_gen(pid, "idps", "clusteredBarChart", t, {"Category": [("c", origin)], "Y": [("m", idps)]}, f, f"{idps} in 2025 by country", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("m", idps, "Descending"),
                     vfilter=("Year", [2025]), units=1))


def layout_recalls(c):
    """Food recalls (one row a recalled product; openFDA enforcement reports 2012-2026): dims = class, reason group, product group, US region, state, firm; needs a date (so Year and Month) and columns
    Class, Reason_group, Reach, Event_id, Days_to_classify, Grid_row, Grid_col; measures: 1 recalled products, 2 recall events, 3 firms, 4 Class I share, 5 nationwide share, 6 median days to classify,
    7 products per event, 8 Class I products, 9 allergen recalls, 10 Listeria recalls, 11 Salmonella recalls, 12 recalled products in 2025, 13 recall events in 2025, 14 state tile label. Pages: Recalls,
    Reasons, Foods, Places, Response."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    cls, reason, product, uregion, state, firm = (c.d(i) for i in range(6))
    products, events, firms, class1, nation, days, per_event, c1n, allergen, listeria, salmonella, p25, e25, tile = (c.m(i) for i in range(14))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [products, events, firms, class1, nation], h=100, spark=3, plain=[products, events, firms], prec=[class1, nation])
    vis.append(v_gen(pid, "year", "columnChart", t, {"Category": [("c", "Year")], "Series": [("c", cls)], "Y": [("m", products)]}, f, f"{products} by year and {lab(cls)} (2012 starts in June, 2026 ends in November)",
                     *g(0, 176, mw, 262), nz(), tip=tip, legend=True, sort=("c", "Year", "Ascending"), units=1))
    vis.append(v_gen(pid, "reason", "clusteredBarChart", t, {"Category": [("c", reason)], "Y": [("m", products)]}, f, f"{products} by {lab(reason)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip,
                     sort=("m", products, "Descending"), units=1))
    vis.append(v_gen(pid, "events", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", events)]}, f, f"{events} by year", *g(0, 450, mw, 258), nz(), tip=tip, sort=("c", "Year", "Ascending")))
    vis.append(v_gen(pid, "food", "clusteredBarChart", t, {"Category": [("c", product)], "Y": [("m", products)]}, f, f"{products} by {lab(product)}", *g(mw + gap, 450, sw, 258), nz(), tip=tip,
                     sort=("m", products, "Descending"), units=1))

    pid, vis, nz = c.new_page("reasons", "Why food is recalled")
    vis.append(v_heat(pid, t, reason, "Year", products, f, f"{products}: {lab(reason)} by year", *g(0, 64, mw, 330), nz(), size=10, totals=False))
    vis.append(v_gen(pid, "ribbon", "ribbonChart", t, {"Category": [("c", "Year")], "Series": [("c", reason)], "Y": [("m", products)]}, f, f"{products} by year and {lab(reason)}", *g(mw + gap, 64, sw, 330), nz(),
                     tip=tip, legend=True, sort=("c", "Year", "Ascending"), extra={"valueAxis": {"show": flag(False)}}))
    vis.append(v_gen(pid, "lines", "lineChart", t, {"Category": [("c", "Month")], "Y": [("m", allergen), ("m", listeria), ("m", salmonella)]}, f, "Allergen, Listeria and Salmonella recalls by month", *g(0, 406, mw, 302), nz(), tip=tip,
                     legend=True, sort=("c", "Month", "Ascending")))
    vis.append(v_gen(pid, "class", "hundredPercentStackedBarChart", t, {"Category": [("c", reason)], "Series": [("c", cls)], "Y": [("m", products)]}, f, f"Share of {lab(cls)} by {lab(reason)}", *g(mw + gap, 406, sw, 302), nz(),
                     tip=tip, legend=True, sort=("c", reason, "Ascending")))

    pid, vis, nz = c.new_page("foods", "Which foods")
    vis.append(v_treemap(pid, t, fld_col(t, product), product, products, f[products], f"{products} by {lab(product)}", *g(0, 64, mw, 330), nz(), tip=tip, units=1))
    vis.append(v_rank(pid, t, [product], [products, events, class1], products, f, "Foods compared", *g(mw + gap, 64, sw, 330), nz(), products, size=10, first_width=140))
    vis.append(v_heat(pid, t, product, reason, products, f, f"{products}: {lab(product)} by {lab(reason)}", *g(0, 406, mw, 302), nz(), size=9, totals=False))
    vis.append(v_gen(pid, "mix", "hundredPercentStackedBarChart", t, {"Category": [("c", product)], "Series": [("c", cls)], "Y": [("m", products)]}, f, f"Share of {lab(cls)} by {lab(product)}", *g(mw + gap, 406, sw, 302), nz(),
                     tip=tip, legend=True, sort=("c", product, "Ascending")))

    pid, vis, nz = c.new_page("places", "Where the recalling firms are")
    tiles = v_tilemap(pid, t, "Grid_row", "Grid_col", tile, products, f, f"{products} by state of the recalling firm (one square a state; the more, the darker)", *g(0, 64, mw, 440), nz(), size=16, padding=10)
    tiles["filterConfig"] = filter_config(t, uregion, ["Northeast", "Midwest", "South", "West"], pid, "tiles")
    vis.append(tiles)
    vis.append(v_gen(pid, "region", "clusteredColumnChart", t, {"Category": [("c", uregion)], "Y": [("m", products)]}, f, f"{products} by {lab(uregion)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     sort=("m", products, "Descending"), units=1))
    vis.append(v_rank(pid, t, [firm], [products, events, class1], products, f, "The firms with the most recalled products", *g(mw + gap, 406, sw, 302), nz(), products, size=9, first_width=150))
    vis.append(v_gen(pid, "states", "clusteredBarChart", t, {"Category": [("c", state)], "Y": [("m", events)]}, f, f"{events} by {lab(state)}", *g(0, 516, mw, 192), nz(), tip=tip, sort=("m", events, "Descending")))

    pid, vis, nz = c.new_page("response", "How fast, how far")
    vis.append(v_gen(pid, "days", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", days)]}, f, f"{days} by year", *g(0, 64, mw, 330), nz(), tip=tip, sort=("c", "Year", "Ascending")))
    vis.append(v_gen(pid, "daysclass", "clusteredColumnChart", t, {"Category": [("c", cls)], "Y": [("m", days)]}, f, f"{days} by {lab(cls)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", cls, "Ascending")))
    vis.append(v_gen(pid, "reach", "hundredPercentStackedColumnChart", t, {"Category": [("c", cls)], "Series": [("c", "Reach")], "Y": [("m", products)]}, f, f"Share of products by {lab(cls)} and how far they went", *g(0, 406, mw, 302), nz(),
                     tip=tip, legend=True, sort=("c", cls, "Ascending")))
    vis.append(v_gen(pid, "perevent", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", per_event)]}, f, f"{per_event} by year", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", "Year", "Ascending")))


def layout_harvest(c):
    """Crops and livestock products (one row a country, an item and a year; FAOSTAT 1961-2024): dims = region, group, item, decade, subregion, country; needs a date (so Year and Month) and columns
    Production_t and Area_ha; measures: 1 production (million t), 2 area harvested (million ha), 3 yield (t per ha), 4 countries, 5 items, 6 production in 2024, 7 production in 1961, 8 growth since 1961,
    9 yield in 2024, 10 yield in 1961, 11 yield growth since 1961, 12 share of world production, 13 area harvested in 2024. Pages: Harvest, Staples, Producers, Regions, Growth."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    region, group, item, decade, subregion, country = (c.d(i) for i in range(6))
    prod, area, yld, ncountries, nitems, p24, p61, growth, y24, y61, ygrowth, share, a24 = (c.m(i) for i in range(13))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    x_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1961), "end": num(2024)}}
    year_axis = {**x_axis, "valueAxis": {"labelDisplayUnits": num(1)}}          # full numbers on the value axis (6,000 and not 6 tys.)
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [p24, growth, a24, ncountries, nitems], h=100, spark=0, plain=[p24, a24, ncountries, nitems], prec=[growth])
    vis.append(v_gen(pid, "groups", "stackedAreaChart", t, {"Category": [("c", "Year")], "Series": [("c", group)], "Y": [("m", prod)]}, f, f"{prod} by year and {lab(group)}", *g(0, 176, mw, 262), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "g24", "clusteredBarChart", t, {"Category": [("c", group)], "Y": [("m", p24)]}, f, f"{p24} by {lab(group)}", *g(mw + gap, 176, sw, 262), nz(), tip=tip, sort=("m", p24, "Descending"), units=1))
    vis.append(v_gen(pid, "regions", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", prod)]}, f, f"{prod} by year and {lab(region)}", *g(0, 450, mw, 258), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "items", "clusteredBarChart", t, {"Category": [("c", item)], "Y": [("m", p24)]}, f, f"{p24} by {lab(item)}", *g(mw + gap, 450, sw, 258), nz(), tip=tip, sort=("m", p24, "Descending"), units=1))

    pid, vis, nz = c.new_page("staples", "The staples")
    vis.append(v_gen(pid, "yield", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", item)], "Y": [("m", yld)]}, f, f"{yld} by year: wheat, rice, maize, soya beans, barley and sorghum", *g(0, 64, mw, 330), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), vfilter=(item, YIELD_ITEMS), extra=year_axis))
    vis.append(v_gen(pid, "output", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", item)], "Y": [("m", prod)]}, f, f"{prod} by year: wheat, rice, maize, soya beans, potatoes and barley", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), vfilter=(item, STAPLES), extra=year_axis))
    heat = v_heat(pid, t, item, decade, yld, f, f"{yld}: crop by decade (the stronger the colour, the higher the yield)", *g(0, 406, mw, 302), nz(), size=9, totals=False)
    heat["filterConfig"] = filter_config(t, group, ["Cereals", "Roots and tubers", "Oil crops", "Sugar crops", "Pulses"], pid, "heat")
    vis.append(heat)
    vis.append(v_gen(pid, "area", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", item)], "Y": [("m", area)]}, f, f"{area} by year: wheat, rice, maize, soya beans, potatoes and barley", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     legend=True, sort=("c", "Year", "Ascending"), vfilter=(item, STAPLES), extra=year_axis))

    pid, vis, nz = c.new_page("producers", "The big producers")
    vis.append(v_treemap(pid, t, fld_col(t, country), country, p24, f[p24], f"{p24} by {lab(country)}", *g(0, 64, mw, 330), nz(), tip=tip, units=1))
    vis.append(v_rank(pid, t, [country, region], [p24, share, growth], p24, f, "Producers: 2024 and growth since 1961", *g(mw + gap, 64, sw, 330), nz(), p24, size=9, first_width=120))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", country)], "X": [("m", a24)], "Y": [("m", y24)], "Size": [("m", p24)], "Series": [("c", region)]}, f,
                     "Wheat in 2024: yield (t per ha) against area harvested (million ha), a bubble for every country", *g(0, 406, mw, 302), nz(), tip=tip, legend=True, no_labels=True, vfilter=(item, ["Wheat"])))
    vis.append(v_gen(pid, "share", "clusteredBarChart", t, {"Category": [("c", country)], "Y": [("m", share)]}, f, f"{share}: the top countries for wheat", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", share, "Descending"), vfilter=(item, ["Wheat"])))

    pid, vis, nz = c.new_page("regions", "Regions")
    vis.append(v_gen(pid, "mix", "hundredPercentStackedAreaChart", t, {"Category": [("c", "Year")], "Series": [("c", region)], "Y": [("m", prod)]}, f, f"Share of {lab(prod)} by year and {lab(region)}", *g(0, 64, mw, 330), nz(),
                     tip=tip, legend=True, sort=("c", "Year", "Ascending"), extra=x_axis))
    vis.append(v_gen(pid, "sub", "clusteredBarChart", t, {"Category": [("c", subregion)], "Y": [("m", p24)]}, f, f"{p24} by {lab(subregion)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", p24, "Descending"), units=1))
    vis.append(v_heat(pid, t, region, group, p24, f, f"{p24}: {lab(region)} by {lab(group)}", *g(0, 406, mw, 302), nz(), size=10, totals=False))
    vis.append(v_gen(pid, "yreg", "clusteredColumnChart", t, {"Category": [("c", region)], "Y": [("m", y24)]}, f, f"Cereal {lab(y24)} by {lab(region)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", y24, "Descending"), vfilter=(group, ["Cereals"])))

    pid, vis, nz = c.new_page("growth", "What grew")
    vis.append(v_gen(pid, "growth", "clusteredBarChart", t, {"Category": [("c", item)], "Y": [("m", growth)]}, f, f"{growth} by {lab(item)}", *g(0, 64, mw, 644), nz(), tip=tip, sort=("m", growth, "Descending")))
    vis.append(v_gen(pid, "ygrowth", "clusteredBarChart", t, {"Category": [("c", item)], "Y": [("m", ygrowth)]}, f, f"{ygrowth} by {lab(item)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip,
                     sort=("m", ygrowth, "Descending"), vfilter=(group, ["Cereals", "Roots and tubers", "Oil crops", "Pulses"])))
    vis.append(v_gen(pid, "decade", "columnChart", t, {"Category": [("c", decade)], "Series": [("c", group)], "Y": [("m", prod)]}, f, f"{prod} by {lab(decade)} and {lab(group)}", *g(mw + gap, 406, sw, 302), nz(),
                     tip=tip, legend=True, sort=("c", decade, "Ascending"), extra={"labels": {"show": flag(False)}}))


STAPLES = ["Wheat", "Rice", "Maize (corn)", "Soya beans", "Potatoes", "Barley"]
YIELD_ITEMS = ["Wheat", "Rice", "Maize (corn)", "Soya beans", "Barley", "Sorghum"]


def v_stripes(page, table, rows_col, cols_col, measure, fmts, title, x, y, w, h, z, size=3, padding=3):
    """Warming stripes: a matrix of rows by years whose cells are painted by a diverging colour scale of `measure` (three colours of the style) and carry no readable text."""
    lo, mid, hi = STYLE["heat"]

    def colour(c):
        return {"color": {"Literal": {"Value": "'" + c + "'"}}}
    rule = {"solid": {"color": {"expr": {"FillRule": {"Input": fld_meas(table, measure), "FillRule": {"linearGradient3": {
        "min": colour(lo), "mid": colour(mid), "max": colour(hi), "nullColoringStrategy": {"strategy": {"Literal": {"Value": "'asZero'"}}}}}}}}}}
    objects = grid_objects(size)
    objects["columnHeaders"] = [{"properties": {"fontColor": solid(CARD), "backColor": solid(CARD), "fontSize": num(1)}}]
    objects["rowHeaders"] = [{"properties": {"fontColor": solid(INK), "backColor": solid(CARD), "fontSize": num(9)}}]
    objects["values"].append({"properties": {"backColor": rule, "fontColor": rule, "fontSize": num(size)}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"{table}.{measure}"}})
    objects["subTotals"] = [{"properties": {"rowSubtotals": flag(False), "columnSubtotals": flag(False)}}]
    objects["grid"] = [{"properties": {"gridVertical": flag(False), "gridHorizontal": flag(False), "rowPadding": num(padding), "outlineColor": solid(CARD)}}]
    state = {"Rows": {"projections": [proj(fld_col(table, rows_col), table, rows_col, active=True)]},
             "Columns": {"projections": [proj(fld_col(table, cols_col), table, cols_col, active=True)]},
             "Values": {"projections": [proj(fld_meas(table, measure), table, measure, fmts[measure])]}}
    v = {"visualType": "pivotTable", "query": {"queryState": state}, "objects": objects, "visualContainerObjects": card_objects(title), "drillFilterOtherVisuals": True}
    return container(page, f"stripes-{rows_col}-{cols_col}", x, y, w, h, z, v)


TYPE_COLOURS = {"Ordinary chondrite": "#FF8A3D", "Achondrite (asteroids)": "#4DA3FF", "Carbonaceous chondrite": "#9B8CFF", "Iron": "#E8EEF9", "Enstatite chondrite": "#4FD1C5",
                "From the Moon or Mars": "#FF5C7A", "Stony-iron": "#FFD166", "Other chondrite": "#A3E635", "Other or ungrouped": "#94A3B8"}
LOCATED_AREAS = ["Antarctica", "Arabian Peninsula (Oman, Saudi Arabia, Yemen)", "Sahara and North Africa", "Australia", "Europe", "Africa south of the Sahara", "Asia", "North America", "South America", "Elsewhere"]
TOP_AREAS = ["Antarctica", "Arabian Peninsula (Oman, Saudi Arabia, Yemen)", "Sahara and North Africa", "North America", "Australia"]


def layout_meteorites(c):
    """Meteorites (one row a meteorite; NASA Meteorite Landings, 860-2013): dims = type group, fall, area, mass class, decade, class; needs a date (so Year and Month; rows without a year have no date) and columns Mass_g, Lat,
    Lon and Cell; measures: 1 meteorites, 2 total mass (tonnes), 3 heaviest (kg), 4 median mass (g), 5 seen to fall, 6 found on the ground, 7 share seen to fall, 8 iron share, 9 cell longitude, 10 cell latitude,
    11 mass in kg (log10), 12 oldest record (year), 13 heaviest (tonnes), 14 Antarctic share. Pages: Map, Timeline, Types, Places, Giants."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    tgroup, fall, area, mclass, decade, cls = (c.d(i) for i in range(6))
    n, tmass, heavy, median, fell, found, fshare, iron, lon, lat, logm, oldest, heavy_t, antarctic = (c.m(i) for i in range(14))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    year_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1800), "end": num(2013)}}
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [n, tmass, heavy_t, fshare, antarctic], h=90, spark=0, plain=[n], prec=[tmass, heavy_t, fshare, antarctic])
    vis.append(v_gen(pid, "map", "scatterChart", t, {"Category": [("c", "Cell")], "X": [("m", lon)], "Y": [("m", lat)], "Size": [("m", n)], "Series": [("c", tgroup)]}, f,
                    "Where they were found: a dot for every 2-degree cell and type (size: number of meteorites; colour: type)", *g(0, 166, CW, 542), nz(), tip=tip, legend=True,
                    no_labels=True, ranges=((-180, 180), (-90, 90)), colors=(tgroup, TYPE_COLOURS), vfilter=(area, LOCATED_AREAS)))

    pid, vis, nz = c.new_page("timeline", "Found over time")
    vis.append(v_gen(pid, "years", "columnChart", t, {"Category": [("c", "Year")], "Series": [("c", fall)], "Y": [("m", n)]}, f, f"{n} by year ({lab(fall)})", *g(0, 64, mw, 330), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "decades", "clusteredColumnChart", t, {"Category": [("c", decade)], "Y": [("m", n)]}, f, f"{n} by {lab(decade)} (from 1800)", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", decade, "Ascending"), units=1,
                     vfilter=(decade, [f"{d}s" for d in range(1800, 2020, 10)])))
    vis.append(v_gen(pid, "areas", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", area)], "Y": [("m", n)]}, f, f"{n} by year and {lab(area)}", *g(0, 406, mw, 302), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), vfilter=(area, TOP_AREAS), extra={"categoryAxis": {"axisType": tx("Scalar"), "start": num(1960), "end": num(2013)}, "valueAxis": {"labelDisplayUnits": num(1)}}))
    vis.append(v_gen(pid, "fell", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", fell)]}, f, f"{fell} by year", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", "Year", "Ascending"), extra=year_axis))

    pid, vis, nz = c.new_page("types", "What they are made of")
    vis.append(v_treemap(pid, t, fld_col(t, tgroup), tgroup, n, f[n], f"{n} by {lab(tgroup)}", *g(0, 64, mw, 330), nz(), tip=tip, units=1))
    vis.append(v_gen(pid, "share", "clusteredBarChart", t, {"Category": [("c", tgroup)], "Y": [("m", fshare)]}, f, f"{fshare} by {lab(tgroup)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", fshare, "Descending")))
    vis.append(v_rank(pid, t, [cls], [n, tmass, heavy], n, f, "The classes: the most common first", *g(0, 406, mw, 302), nz(), n, size=10, first_width=140))
    vis.append(v_gen(pid, "mass", "clusteredColumnChart", t, {"Category": [("c", mclass)], "Y": [("m", n)]}, f, f"{n} by {lab(mclass)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("c", mclass, "Ascending"), units=1))

    pid, vis, nz = c.new_page("places", "Where they are picked up")
    vis.append(v_gen(pid, "area", "clusteredBarChart", t, {"Category": [("c", area)], "Y": [("m", n)]}, f, f"{n} by {lab(area)}", *g(0, 64, mw, 330), nz(), tip=tip, sort=("m", n, "Descending"), units=1))
    vis.append(v_gen(pid, "mass", "clusteredBarChart", t, {"Category": [("c", area)], "Y": [("m", tmass)]}, f, f"{tmass} by {lab(area)}", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("m", tmass, "Descending")))
    heat = v_heat(pid, t, area, decade, n, f, f"{n}: {lab(area)} by {lab(decade)}", *g(0, 406, mw, 302), nz(), size=9, totals=False)
    heat["filterConfig"] = filter_config(t, decade, ["1950s", "1960s", "1970s", "1980s", "1990s", "2000s", "2010s"], pid, "heat")
    vis.append(heat)
    vis.append(v_rank(pid, t, [area], [n, tmass, heavy, fshare], n, f, "Areas compared", *g(mw + gap, 406, sw, 302), nz(), n, size=9, first_width=150))

    pid, vis, nz = c.new_page("giants", "The heaviest")
    vis.append(v_rank(pid, t, ["Name", fall, tgroup], [heavy], heavy, f, "The heaviest meteorites (kg)", *g(0, 64, mw, 330), nz(), heavy, size=10, first_width=120))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", "Name")], "X": [("c", "Year")], "Y": [("m", logm)], "Series": [("c", tgroup)]}, f,
                    f"The 100 kg and over: year (across) against {lab(logm)} (up), a dot for each", *g(mw + gap, 64, sw, 330), nz(), tip=tip, legend=True, no_labels=True, vfilter=(mclass, ["5 100 kg and over"]), colors=(tgroup, TYPE_COLOURS)))
    vis.append(v_gen(pid, "tmass", "clusteredBarChart", t, {"Category": [("c", tgroup)], "Y": [("m", tmass)]}, f, f"{tmass} by {lab(tgroup)}", *g(0, 406, mw, 302), nz(), tip=tip, sort=("m", tmass, "Descending"),
                     colors=(tgroup, TYPE_COLOURS)))
    vis.append(v_gen(pid, "median", "clusteredColumnChart", t, {"Category": [("c", tgroup)], "Y": [("m", median)]}, f, f"{median} by {lab(tgroup)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", median, "Descending"), colors=(tgroup, TYPE_COLOURS), units=1))


def layout_cities(c):
    """Warming of big cities (one row a city and a month; NOAA GHCN-M v4, 1850-2026): dims = continent, country, city, climate zone, season, period; needs a date (so Year and Month) and columns Temp, Anomaly,
    Latitude and Decade; measures: 1 average temperature, 2 anomaly, 3 cities, 4 anomaly 2001-2025, 5 anomaly 1951-1980, 6 warming since 1951-1980, 7 anomaly in 2025, 8 anomaly capped for the colours,
    9 share of warm months, 10 years of record, 11 latitude (average), 12 anomaly 1901-1930, 13 warming since 1901-1930, 14 warmest year, 15 coldest year, 16 share of warm months since 2001. Pages: Stripes, Cities, Decades, Seasons, Records."""
    t, f, g, tip, gap = c.table, c.fmts, c.g, c.tip, c.gap
    continent, country, city, zone, season, period = (c.d(i) for i in range(6))
    temp, anom, ncity, a2001, a1951, warm51, a25, anom_col, warm_share, nyears, lat, a1901, warm01, hottest, coldest, warm_now = (c.m(i) for i in range(16))
    mw = round(CW * 0.61)
    sw = CW - mw - gap
    year_axis = {"categoryAxis": {"axisType": tx("Scalar"), "start": num(1850), "end": num(2026)}}
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [ncity, a25, warm51, hottest, warm_now], h=90, spark=0, plain=[ncity], prec=[a25, warm51, hottest, warm_now])
    stripes = v_stripes(pid, t, continent, "Year", anom_col, f, f"The warming stripes of every continent, 1926 to 2025 (blue: colder than 1961-1990, red: warmer)", *g(0, 164, CW, 150), nz())
    extra_filter(stripes, t, "Year", list(range(1926, 2026)), pid, "stripes")
    vis.append(stripes)
    vis.append(v_gen(pid, "line", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", anom)]}, f, f"{anom} by year, average of all cities", *g(0, 326, mw, 186), nz(), tip=tip, sort=("c", "Year", "Ascending"), extra=year_axis))
    vis.append(v_gen(pid, "decade", "clusteredColumnChart", t, {"Category": [("c", "Decade")], "Y": [("m", anom)]}, f, f"{anom} by decade", *g(mw + gap, 326, sw, 186), nz(), tip=tip, sort=("c", "Decade", "Ascending")))
    vis.append(v_gen(pid, "cont", "clusteredBarChart", t, {"Category": [("c", continent)], "Y": [("m", warm51)]}, f, f"{warm51} by {lab(continent)}", *g(0, 524, mw, 184), nz(), tip=tip, sort=("m", warm51, "Descending")))
    vis.append(v_gen(pid, "zone", "clusteredColumnChart", t, {"Category": [("c", zone)], "Y": [("m", warm51)]}, f, f"{warm51} by {lab(zone)}", *g(mw + gap, 524, sw, 184), nz(), tip=tip, sort=("c", zone, "Ascending")))

    pid, vis, nz = c.new_page("cities", "City by city")
    vis.append(v_rank(pid, t, [city, country], [a1951, a2001, warm51, nyears], warm51, f, "Cities: how much warmer 2001-2025 is than 1951-1980", *g(0, 64, mw, 644), nz(), warm51, size=9, first_width=130))
    vis.append(v_gen(pid, "scatter", "scatterChart", t, {"Category": [("c", city)], "X": [("m", lat)], "Y": [("m", warm51)], "Series": [("c", continent)]}, f, f"{warm51} against {lab(lat)}", *g(mw + gap, 64, sw, 330), nz(),
                     tip=tip, legend=True))
    vis.append(v_gen(pid, "years", "clusteredBarChart", t, {"Category": [("c", city)], "Y": [("m", nyears)]}, f, f"{nyears} by {lab(city)} (how long each record is)", *g(mw + gap, 406, sw, 302), nz(), tip=tip,
                     sort=("m", nyears, "Descending")))

    pid, vis, nz = c.new_page("decades", "Every city, every decade")
    vis.append(v_heat(pid, t, city, "Decade", anom, f, f"{anom}: city by decade (blue: colder than 1961-1990, red: warmer)", *g(0, 64, mw, 644), nz(), color_measure=anom_col, size=8, totals=False))
    vis.append(v_gen(pid, "share", "clusteredColumnChart", t, {"Category": [("c", "Decade")], "Y": [("m", warm_share)]}, f, f"{warm_share} by decade", *g(mw + gap, 64, sw, 330), nz(), tip=tip, sort=("c", "Decade", "Ascending")))
    vis.append(v_gen(pid, "since01", "clusteredBarChart", t, {"Category": [("c", continent)], "Y": [("m", warm01)]}, f, f"{warm01} by {lab(continent)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("m", warm01, "Descending")))

    pid, vis, nz = c.new_page("seasons", "Winters and summers")
    vis.append(v_gen(pid, "lines", "lineChart", t, {"Category": [("c", "Year")], "Series": [("c", season)], "Y": [("m", anom)]}, f, f"{anom} by year and {lab(season)}", *g(0, 64, mw, 330), nz(), tip=tip, legend=True,
                     sort=("c", "Year", "Ascending"), extra={"categoryAxis": {"axisType": tx("Scalar"), "start": num(1900), "end": num(2026)}}))
    vis.append(v_gen(pid, "period", "clusteredColumnChart", t, {"Category": [("c", season)], "Series": [("c", period)], "Y": [("m", anom)]}, f, f"{anom} by {lab(season)} and {lab(period)}", *g(mw + gap, 64, sw, 330), nz(),
                     tip=tip, legend=True, sort=("c", season, "Ascending")))
    vis.append(v_heat(pid, t, season, "Decade", anom, f, f"{anom}: {lab(season)} by decade", *g(0, 406, mw, 302), nz(), color_measure=anom_col, size=9, totals=False))
    vis.append(v_gen(pid, "warm", "clusteredBarChart", t, {"Category": [("c", season)], "Y": [("m", warm51)]}, f, f"{warm51} by {lab(season)}", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("m", warm51, "Descending")))

    pid, vis, nz = c.new_page("records", "The warmest and coldest years")
    vis.append(v_rank(pid, t, ["Year"], [anom, ncity], anom, f, "The warmest years (the average of the cities that have the year; 2026 is January to November)", *g(0, 64, mw, 330), nz(), anom, size=10, first_width=80, vfilter=("Year", list(range(1900, 2027)))))
    vis.append(v_rank(pid, t, ["Year"], [anom, ncity], anom, f, "The coldest years", *g(mw + gap, 64, sw, 330), nz(), anom, size=10, first_width=70, direction="Ascending", vfilter=("Year", list(range(1900, 2027)))))
    vis.append(v_gen(pid, "share", "lineChart", t, {"Category": [("c", "Year")], "Y": [("m", warm_share)]}, f, f"{warm_share} by year", *g(0, 406, mw, 302), nz(), tip=tip, sort=("c", "Year", "Ascending"),
                     extra={"categoryAxis": {"axisType": tx("Scalar"), "start": num(1900), "end": num(2026)}}))
    vis.append(v_gen(pid, "temp", "clusteredColumnChart", t, {"Category": [("c", city)], "Y": [("m", temp)]}, f, f"{temp} by {lab(city)}, all years", *g(mw + gap, 406, sw, 302), nz(), tip=tip, sort=("m", temp, "Descending")))


# ---- round 16: the layouts of the scene styles
def adder(c, pid, vis, nz):
    """A short way to add a chart: add(kind, (x, y, w, h), category, measure or list, title, series=, sort=, ...); bars are sorted by the measure, the rest by the category."""
    def add(kind, pos, cat, meas, title, series=None, sort=None, y2=None, **kw):
        ms = [meas] if isinstance(meas, str) else list(meas)
        roles = {"Category": [("c", cat)], "Y": [("m", m) for m in ms]}
        if series:
            roles["Series"] = [("c", series)]
        if y2:
            roles["Y2"] = [("m", y2)]
        kw.setdefault("legend", bool(series) or len(ms) > 1 or bool(y2))
        sort = sort or (("m", ms[0], "Descending") if "Bar" in kind or kind in ("barChart", "donutChart") else ("c", cat, "Ascending"))
        vis.append(v_gen(pid, f"{len(vis)}-{cat}", kind, c.table, roles, c.fmts, title, *c.g(*pos), nz(), tip=c.tip, sort=sort, **kw))
        return vis[-1]
    return add


def year_axis(a, b):
    return {"categoryAxis": {"axisType": tx("Scalar"), "start": num(a), "end": num(b)}}


def layout_top10(c):
    """Weekly top 10 lists of a streaming service (country lists and a global list with hours). Dims: kind, country, region, language, reach band. Pages: Now showing, Big hits, Countries, Languages, Poland."""
    t, f, g, gap = c.table, c.fmts, c.g, c.gap
    kind, country, region, lang, reach = (c.d(i) for i in range(5))
    hours, titles, countries, entries, no1, nonen, views, onec, gweeks, hours_m, perweek = (c.m(i) for i in range(11))
    mw = round(CW * 0.6)
    sw = CW - mw - gap
    lists = ("Scope", ["Country lists"])
    pid, vis, nz = c.new_page("overview", c.title)
    add = adder(c, pid, vis, nz)
    kpi_row(c, pid, vis, nz, [hours, titles, countries, perweek, nonen], h=92, spark=0, plain=[titles, countries, perweek], prec=[hours, nonen])
    add("stackedAreaChart", (0, 168, CW, 236), "Month", hours_m, "Hours viewed on the global top 10 lists, million a month", series=kind, extra={"valueAxis": {"labelDisplayUnits": num(1)}})
    vis.append(v_rank(pid, t, ["Title"], [hours_m, gweeks, countries, no1], hours_m, f, "The most watched titles, all seasons together", *g(0, 416, mw, 292), nz(), hours_m, size=11, first_width=230))
    add("clusteredBarChart", (mw + gap, 416, sw, 292), region, titles, "Different titles in the top 10, by region", vfilter=lists, units=1)

    pid, vis, nz = c.new_page("hits", "Big hits")
    half = (CW - gap) / 2
    vis.append(v_rank(pid, t, ["Title"], [views, hours_m, gweeks], views, f, "Films by views (counted since June 2023)", *g(0, 64, half, 330), nz(), views, vfilter=(kind, ["Films"]), size=11, first_width=250))
    vis.append(v_rank(pid, t, ["Title"], [hours_m, views, gweeks], hours_m, f, "Series by hours viewed", *g(half + gap, 64, half, 330), nz(), hours_m, vfilter=(kind, ["Series"]), size=11, first_width=250))
    vis.append(v_gen(pid, "reach", "scatterChart", t, {"Category": [("c", "Title")], "X": [("m", entries)], "Y": [("m", hours_m)], "Series": [("c", kind)]}, f, "Titles that charted in over 60 countries: country-weeks against hours",
                     *g(0, 406, mw, 302), nz(), tip=c.tip, legend=True, vfilter=(reach, ["5 61 to 94 countries"]), extra={"valueAxis": {"labelDisplayUnits": num(1)}, "categoryAxis": {"labelDisplayUnits": num(1)}, "categoryLabels": {"show": flag(False)}}))
    vis.append(v_rank(pid, t, ["Title", kind], [no1, countries], no1, f, "Most country-weeks at number 1", *g(mw + gap, 406, sw, 302), nz(), no1, size=11, first_width=190))

    pid, vis, nz = c.new_page("world", "Countries")
    add = adder(c, pid, vis, nz)
    third = (CW - 2 * gap) / 3
    add("clusteredBarChart", (0, 64, third, 644), country, titles, "Different titles in the top 10", vfilter=lists, units=1)
    add("clusteredBarChart", (third + gap, 64, third, 644), country, onec, "Share of titles that charted nowhere else", vfilter=lists)
    add("clusteredColumnChart", (2 * (third + gap), 64, third, 316), reach, titles, "Titles by how many countries they reached", vfilter=lists, units=1)
    add("lineChart", (2 * (third + gap), 392, third, 316), "Year", onec, "Share of one-country titles, by year and region", series=region, vfilter=lists)

    pid, vis, nz = c.new_page("language", "Languages")
    add = adder(c, pid, vis, nz)
    glob = ("Scope", ["Global list"])
    add("lineChart", (0, 64, mw, 310), "Month", nonen, "Share of hours that went to titles not in English", series=kind, vfilter=glob)
    add("clusteredColumnChart", (mw + gap, 64, sw, 310), "Year", nonen, "The same share by year")
    vis.append(v_rank(pid, t, ["Title", kind], [hours_m, gweeks], hours_m, f, "The biggest titles not in English", *g(0, 386, mw, 322), nz(), hours_m, vfilter=(lang, ["Not in English"]), size=11, first_width=230))
    add("hundredPercentStackedBarChart", (mw + gap, 386, sw, 322), kind, hours_m, "Hours by language", series=lang, vfilter=glob)

    pid, vis, nz = c.new_page("poland", "Poland")
    add = adder(c, pid, vis, nz)
    pl = (country, ["Poland"])
    vis.append(v_rank(pid, t, ["Title"], [entries, no1], entries, f, "Series with the most weeks in Poland's top 10", *g(0, 64, half, 330), nz(), entries, vfilter=pl, size=11, first_width=300))
    extra_filter(vis[-1], t, kind, ["Series"], pid, "pls")
    vis.append(v_rank(pid, t, ["Title"], [entries, no1], entries, f, "Films with the most weeks in Poland's top 10", *g(half + gap, 64, half, 330), nz(), entries, vfilter=pl, size=11, first_width=300))
    extra_filter(vis[-1], t, kind, ["Films"], pid, "plf")
    vis.append(v_rank(pid, t, ["Title", kind], [entries], entries, f, "Only in Poland: titles that charted in no other country", *g(0, 406, half, 302), nz(), entries, vfilter=pl, size=11, first_width=300))
    extra_filter(vis[-1], t, reach, ["1 One country"], pid, "plo")
    add("clusteredColumnChart", (half + gap, 406, half, 302), "Year", titles, "Different titles in Poland's top 10 (2021 from July)", series=kind, vfilter=pl)


def layout_breaches(c):
    """Data breaches (one row a breach and a kind of data). Dims: class group, data class, source kind, size band, delay band, passwords leaked, year added; the date is the date of the breach. Pages: Case file, What leaks, Delay, Passwords."""
    t, f, g, gap = c.table, c.fmts, c.g, c.gap
    group, cls, source, size_, delay, pw, added = (c.d(i) for i in range(7))
    n, acc, largest, pwshare, mdelay, accm, share, kinds = (c.m(i) for i in range(8))
    mw = round(CW * 0.58)
    sw = CW - mw - gap
    pid, vis, nz = c.new_page("overview", c.title)
    add = adder(c, pid, vis, nz)
    kpi_row(c, pid, vis, nz, [n, acc, pwshare, mdelay, kinds], h=88, spark=0, plain=[n, mdelay], prec=[acc, kinds])
    vis.append(v_rank(pid, t, ["Breach", source, "Year"], [accm], accm, f, "The largest files", *g(0, 164, mw, 544), nz(), accm, size=11, first_width=290))
    add("clusteredColumnChart", (mw + gap, 164, sw, 266), "Year", n, "Breaches by the year they happened")
    add("clusteredColumnChart", (mw + gap, 442, sw, 266), "Year", acc, "Accounts by the year they leaked, billion")

    pid, vis, nz = c.new_page("leaks", "What leaks")
    add = adder(c, pid, vis, nz)
    add("clusteredBarChart", (0, 64, sw, 644), cls, share, "How often each kind of data is in a breach")
    vis.append(v_treemap(pid, t, fld_col(t, group), group, n, f[n], "Breaches that hold each group of data", *g(sw + gap, 64, mw, 290), nz(), tip=c.tip, units=1))
    vis.append(v_heat(pid, t, group, added, share, f, "Share of the breaches added that year that hold the group", *g(sw + gap, 366, mw, 342), nz(), size=9, totals=False, fill=(9, 14, 190)))

    pid, vis, nz = c.new_page("delay", "Delay")
    add = adder(c, pid, vis, nz)
    add("clusteredColumnChart", (0, 64, mw, 310), delay, n, "Time from the breach to its entry in the database")
    add("clusteredColumnChart", (mw + gap, 64, sw, 310), added, mdelay, "Median days, by the year the breach was added")
    vis.append(v_rank(pid, t, ["Breach", "Added"], [mdelay], mdelay, f, "The longest hidden", *g(mw + gap, 386, sw, 322), nz(), mdelay, size=10, first_width=230))
    vis.append(v_heat(pid, t, size_, delay, n, f, "Breaches by size and delay", *g(0, 386, mw, 322), nz(), size=10, totals=False, fill=(5, 6, 260)))

    pid, vis, nz = c.new_page("passwords", "Passwords")
    add = adder(c, pid, vis, nz)
    add("lineChart", (0, 64, mw, 310), added, pwshare, "Share of breaches with passwords, by the year added")
    add("clusteredBarChart", (mw + gap, 64, sw, 310), size_, pwshare, "The same share by the size of the breach", sort=("c", size_, "Ascending"))
    vis.append(v_rank(pid, t, ["Breach", source], [accm], accm, f, "The largest breaches with passwords", *g(0, 386, mw, 322), nz(), accm, vfilter=(pw, ["Yes"]), size=11, first_width=290))
    add("clusteredBarChart", (mw + gap, 386, sw, 322), source, n, "Breaches by source", units=1)


def layout_chess(c):
    """Rated chess players (named rows for the strongest, grouped rows for the rest). Dims: continent, federation, sex, title, age band, rating band, status. Pages: Board, Nations, Women, Ages, Masters."""
    t, f, g, gap = c.table, c.fmts, c.g, c.gap
    cont, fed, sex, title, age, band, status = (c.d(i) for i in range(7))
    n, avg, gms, women, active, top, top10, titled, avgage, under20 = (c.m(i) for i in range(10))
    mw = round(CW * 0.6)
    sw = CW - mw - gap
    sexes = (sex, {"Men and boys": TEAL, "Women and girls": ACCENT})
    pid, vis, nz = c.new_page("overview", c.title)
    add = adder(c, pid, vis, nz)
    kpi_row(c, pid, vis, nz, [n, avg, gms, women, under20], h=92, spark=0, plain=[n, avg, gms], prec=[women, under20])
    add("columnChart", (0, 168, mw, 300), band, n, "Players by rating (every column is 100 points)", series=sex, colors=sexes, extra={"labels": {"show": flag(False)}})
    add("clusteredBarChart", (mw + gap, 168, sw, 540), fed, n, "Players by federation", units=1)
    vis.append(v_treemap(pid, t, fld_col(t, cont), cont, n, f[n], "Players by continent", *g(0, 480, mw / 2 - gap / 2, 228), nz(), tip=c.tip, units=1))
    add("clusteredColumnChart", (mw / 2 + gap / 2, 480, mw / 2 - gap / 2, 228), status, n, "Active and inactive players", units=1)

    pid, vis, nz = c.new_page("nations", "Nations")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [fed], [n, avg, gms, top10, under20], top10, f, "Federations by the average of their ten best active players", *g(0, 64, mw, 644), nz(), top10, size=11, first_width=130))
    vis.append(v_gen(pid, "sc", "scatterChart", t, {"Category": [("c", fed)], "X": [("m", n)], "Y": [("m", top10)], "Series": [("c", cont)]}, f, "Many players or strong players?", *g(mw + gap, 64, sw, 330), nz(), tip=c.tip, legend=True,
                     extra={"categoryAxis": {"labelDisplayUnits": num(1)}, "valueAxis": {"labelDisplayUnits": num(1)}, "categoryLabels": {"show": flag(False)}}))
    add("clusteredBarChart", (mw + gap, 406, sw, 302), fed, gms, "Grandmasters by federation")

    pid, vis, nz = c.new_page("women", "Women")
    add = adder(c, pid, vis, nz)
    add("clusteredColumnChart", (0, 64, mw, 316), age, women, "Share of women and girls, by age")
    add("clusteredBarChart", (mw + gap, 64, sw, 316), title, women, "Share of women among the open titles", sort=("c", title, "Ascending"),
        vfilter=(title, ["1 Grandmaster (GM)", "2 International master (IM)", "3 FIDE master (FM)", "4 Candidate master (CM)"]))
    vis.append(v_rank(pid, t, [fed], [n, women], women, f, "The largest federations and their share of women", *g(0, 392, sw, 316), nz(), n, size=11, first_width=190))
    add("lineChart", (sw + gap, 392, mw, 316), "Age", avg, "Average rating by age", series=sex, colors=sexes, extra={**year_axis(6, 90), "valueAxis": {"labelDisplayUnits": num(1)}})

    pid, vis, nz = c.new_page("ages", "Ages")
    add = adder(c, pid, vis, nz)
    add("areaChart", (0, 64, mw, 310), "Age", n, "Players by age", extra={**year_axis(4, 95), "valueAxis": {"labelDisplayUnits": num(1)}})
    add("clusteredColumnChart", (mw + gap, 64, sw, 310), cont, under20, "Share of players under 20", sort=("m", under20, "Descending"))
    vis.append(v_heat(pid, t, age, band, n, f, "Players by age and rating", *g(0, 386, CW, 322), nz(), size=10, totals=False, fill=(10, 15, 150)))

    pid, vis, nz = c.new_page("masters", "Masters")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, ["Player", fed, "Age"], [top], top, f, "The strongest active players", *g(0, 64, mw, 644), nz(), top, vfilter=(status, ["Active"]), size=12, first_width=240))
    add("clusteredBarChart", (mw + gap, 64, sw, 316), title, n, "Players with a title", sort=("c", title, "Ascending"), units=1, vfilter=(title, ["1 Grandmaster (GM)", "2 International master (IM)", "3 FIDE master (FM)", "4 Candidate master (CM)",
        "5 Woman grandmaster (WGM)", "6 Woman international master (WIM)", "7 Woman FIDE master (WFM)", "8 Woman candidate master (WCM)"]))
    add("clusteredColumnChart", (mw + gap, 392, sw, 316), age, gms, "Grandmasters by age")


def layout_unesco(c):
    """World Heritage sites (one row a site, country and criterion). Dims: region, country, kind, criterion, danger, shared, decade; the date is the year of inscription. Pages: Map, Countries, Timeline, Criteria, In danger."""
    t, f, g, gap = c.table, c.fmts, c.g, c.gap
    region, country, kind, crit, danger, shared, decade = (c.d(i) for i in range(7))
    n, ncountry, indanger, natural, nshared, area, perSite, lat, lon, sofar, dshare, dyears = (c.m(i) for i in range(12))
    mw = round(CW * 0.6)
    sw = CW - mw - gap
    kinds = (kind, {"Cultural": "#C4562E", "Natural": "#3E8E7E", "Mixed": "#E0A030"})
    pid, vis, nz = c.new_page("overview", c.title)
    kpi_row(c, pid, vis, nz, [n, ncountry, natural, nshared, indanger], h=88, spark=0, plain=[n, ncountry, nshared, indanger])
    vis.append(v_gen(pid, "map", "scatterChart", t, {"Category": [("c", "Site")], "X": [("m", lon)], "Y": [("m", lat)], "Series": [("c", kind)]}, f, "Every site as a dot: longitude and latitude", *g(0, 164, CW, 544), nz(), tip=c.tip, legend=True,
                     no_labels=True, ranges=((-180, 180), (-60, 85)), colors=kinds))

    pid, vis, nz = c.new_page("countries", "Countries")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [country, region], [n, natural, nshared, indanger], n, f, "Countries by number of sites", *g(0, 64, mw, 644), nz(), n, size=11, first_width=150))
    add("clusteredBarChart", (mw + gap, 64, sw, 250), region, n, "Sites by region")
    vis.append(v_treemap(pid, t, fld_col(t, country), country, area, f[area], "Protected area, thousand km\u00b2", *g(mw + gap, 326, sw, 382), nz(), tip=c.tip, units=1))

    pid, vis, nz = c.new_page("timeline", "Timeline")
    add = adder(c, pid, vis, nz)
    add("columnChart", (0, 64, CW, 310), "Year", n, "New sites by year", series=kind, colors=kinds, extra={"labels": {"show": flag(False)}, **year_axis(1978, 2026)})
    add("areaChart", (0, 386, sw, 322), "Year", sofar, "Sites on the list so far", extra={**year_axis(1978, 2026), "valueAxis": {"labelDisplayUnits": num(1)}})
    vis.append(v_heat(pid, t, region, decade, n, f, "New sites by region and decade", *g(sw + gap, 386, mw, 322), nz(), size=12, totals=False, fill=(5, 6, 290)))

    pid, vis, nz = c.new_page("criteria", "Criteria")
    add = adder(c, pid, vis, nz)
    add("clusteredBarChart", (0, 64, CW / 2 - gap / 2, 644), crit, n, "Why they are on the list: sites by criterion", sort=("c", crit, "Ascending"))
    vis.append(v_heat(pid, t, crit, region, n, f, "Criterion by region", *g(CW / 2 + gap / 2, 64, CW / 2 - gap / 2, 400), nz(), size=9, totals=False, fill=(10, 5, 270)))
    add("clusteredColumnChart", (CW / 2 + gap / 2, 476, CW / 2 - gap / 2, 232), decade, perSite, "Criteria met per site, by decade of inscription")

    pid, vis, nz = c.new_page("danger", "In danger")
    add = adder(c, pid, vis, nz)
    now = (danger, ["In danger now"])
    vis.append(v_rank(pid, t, ["Site", "Danger_since"], [dyears], dyears, f, "Sites in danger now and the year they went on the danger list", *g(0, 64, mw, 644), nz(), dyears, vfilter=now, size=10, first_width=430))
    add("clusteredBarChart", (mw + gap, 64, sw, 316), country, indanger, "Sites in danger now, by country", vfilter=now)
    add("clusteredBarChart", (mw + gap, 392, sw, 316), region, dshare, "Share of the region's sites that are in danger")


def layout_pump(c):
    """Weekly pump prices by country and fuel, with and without tax. Dims: fuel, country, group; needs a date. Pages: Prices, Taxes, Poland, Shocks, Fuels."""
    t, f, g, gap = c.table, c.fmts, c.g, c.gap
    fuel, country, group = (c.d(i) for i in range(3))
    eup, eud, plp, pld, tank, price, net, tax, now, change, high, netnow, taxnow, sharenow, plgap, share = (c.m(i) for i in range(16))
    mw = round(CW * 0.6)
    sw = CW - mw - gap
    petrol, diesel, lpg, oil = "Petrol 95", "Diesel", "LPG (autogas)", "Heating oil"
    eu, members = (country, ["EU average"]), (group, ["EU member"])
    cents = {"valueAxis": {"labelDisplayUnits": num(1)}}

    def only(value, key):
        extra_filter(vis[-1], t, fuel, value if isinstance(value, list) else [value], pid, key)

    pid, vis, nz = c.new_page("overview", c.title)
    add = adder(c, pid, vis, nz)
    kpi_row(c, pid, vis, nz, [eup, eud, plp, pld, tank], h=88, spark=0)
    add("lineChart", (0, 164, mw, 544), "Month", price, "Average EU price at the pump, \u20ac a litre", series=fuel, vfilter=eu, extra=cents)
    add("clusteredBarChart", (mw + gap, 164, sw, 544), country, now, "Petrol 95 now, \u20ac a litre", vfilter=members)
    only(petrol, "p")

    pid, vis, nz = c.new_page("taxes", "Taxes")
    add = adder(c, pid, vis, nz)
    add("barChart", (0, 64, mw, 644), country, [netnow, taxnow], "Petrol 95 now: what is fuel and what is tax, \u20ac a litre", vfilter=members, sort=("m", taxnow, "Descending"))
    only(petrol, "p")
    add("clusteredColumnChart", (mw + gap, 64, sw, 300), fuel, sharenow, "Share of tax in the EU average price now", vfilter=eu)
    add("lineChart", (mw + gap, 376, sw, 332), "Year", share, "Share of tax in the EU average price, by year", series=fuel, vfilter=eu, extra=year_axis(2005, 2026))

    pid, vis, nz = c.new_page("poland", "Poland")
    add = adder(c, pid, vis, nz)
    near = (country, ["Poland", "Germany", "Czechia", "Slovakia", "Lithuania"])
    add("lineChart", (0, 64, CW, 310), "Month", price, "Petrol 95 in Poland and its neighbours in the EU, \u20ac a litre", series=country, vfilter=near, extra=cents,
        colors=(country, {"Poland": "#D7263D", "Germany": "#17262F", "Czechia": "#0B6E99", "Slovakia": "#5FAE57", "Lithuania": "#C9A227"}))
    only(petrol, "p")
    add("clusteredColumnChart", (0, 386, mw, 322), "Year", plgap, "Poland minus the EU average, \u20ac a litre", series=fuel, vfilter=(fuel, [petrol, diesel]), extra={"labels": {"show": flag(False)}, "valueAxis": {"show": flag(True)}})
    vis.append(v_rank(pid, t, [country], [now, taxnow, sharenow, change], now, f, "Diesel now: Poland and its neighbours", *g(mw + gap, 386, sw, 322), nz(), now, vfilter=near, size=10, first_width=90))
    only(diesel, "d")

    pid, vis, nz = c.new_page("shocks", "Shocks")
    add = adder(c, pid, vis, nz)
    add("stackedAreaChart", (0, 64, mw, 300), "Month", [net, tax], "Diesel, EU average: fuel and tax, \u20ac a litre", vfilter=eu, extra=cents)
    only(diesel, "d")
    add("clusteredBarChart", (mw + gap, 64, sw, 300), country, change, "Diesel: change in a year", vfilter=members)
    only(diesel, "d")
    vis.append(v_heat(pid, t, country, "Year", price, f, "Diesel by country and year, \u20ac a litre", *g(0, 376, CW, 332), nz(), size=9, totals=False, fill=(30, 22, 140)))
    vis[-1]["filterConfig"] = filter_config(t, fuel, [diesel], pid, "heat")

    pid, vis, nz = c.new_page("fuels", "Fuels")
    add = adder(c, pid, vis, nz)
    third = (CW - 2 * gap) / 3
    for i, (x, name) in enumerate(((diesel, "Diesel now"), (lpg, "LPG now"), (oil, "Heating oil now"))):
        add("clusteredBarChart", (i * (third + gap), 64, third, 370), country, now, name + ", \u20ac a litre", vfilter=members)
        only(x, "f")
    add("lineChart", (0, 446, CW, 262), "Month", net, "EU average before tax, \u20ac a litre", series=fuel, vfilter=eu, extra=cents)


def layout_flights(c):
    """Flights grouped by day, block of departure hours, airline and airport. Dims: airline, airport, hour block, weekday; needs a date. Pages: Board, Hours, Airlines, Airports, Causes."""
    t, f, g, gap = c.table, c.fmts, c.g, c.gap
    airline, airport, hour, weekday = (c.d(i) for i in range(4))
    n, late, canc, avg, late2, lost, own, knock, space, weather, cancelled, wcanc = (c.m(i) for i in range(12))
    mw = round(CW * 0.6)
    sw = CW - mw - gap
    causes = [knock, own, space, weather]
    pid, vis, nz = c.new_page("overview", c.title)
    add = adder(c, pid, vis, nz)
    kpi_row(c, pid, vis, nz, [n, late, canc, avg, late2], h=88, spark=0, plain=[n])
    add("lineChart", (0, 164, CW, 236), "Date", late, "Share of flights that arrived 15 minutes late or more, day by day")
    add("clusteredColumnChart", (0, 412, sw, 296), hour, late, "Late flights by the hour of departure")
    add("clusteredBarChart", (sw + gap, 412, mw / 2 - gap / 2, 296), airline, late, "Late flights by airline")
    add("clusteredBarChart", (sw + gap + mw / 2 + gap / 2, 412, mw / 2 - gap / 2, 296), airport, late, "Late flights by airport")

    pid, vis, nz = c.new_page("hours", "Hours")
    add = adder(c, pid, vis, nz)
    vis.append(v_heat(pid, t, weekday, hour, late, f, "Share of late flights: day of the week by hour of departure", *g(0, 64, mw, 340), nz(), size=14, totals=False, fill=(7, 6, 170)))
    add("clusteredColumnChart", (mw + gap, 64, sw, 340), weekday, late, "Late flights by day of the week")
    add("clusteredColumnChart", (0, 416, sw, 292), hour, avg, "Average delay by hour of departure, minutes")
    add("lineClusteredColumnComboChart", (sw + gap, 416, mw, 292), "Month", n, "Flights and the share cancelled, by month", y2=canc, extra={"valueAxis": {"labelDisplayUnits": num(1)}})

    pid, vis, nz = c.new_page("airlines", "Airlines")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [airline], [n, late, late2, canc, avg], late, f, "Airlines compared", *g(0, 64, mw, 400), nz(), late, size=12, first_width=120))
    vis.append(v_gen(pid, "sc", "scatterChart", t, {"Category": [("c", airline)], "X": [("m", canc)], "Y": [("m", late)], "Size": [("m", n)]}, f, "Late or cancelled?", *g(mw + gap, 64, sw, 400), nz(), tip=c.tip))
    add("hundredPercentStackedBarChart", (0, 476, CW, 232), airline, causes, "Why they were late: share of the delay minutes", extra={"labels": {"show": flag(False)}})

    pid, vis, nz = c.new_page("airports", "Airports")
    vis.append(v_rank(pid, t, [airport], [n, late, canc, avg], late, f, "The 30 busiest airports", *g(0, 64, CW / 2 - gap / 2, 644), nz(), late, size=11, first_width=170))
    vis.append(v_heat(pid, t, airport, hour, late, f, "Share of late flights by hour of departure", *g(CW / 2 + gap / 2, 64, CW / 2 - gap / 2, 644), nz(), size=10, totals=False, fill=(31, 6, 180)))

    pid, vis, nz = c.new_page("causes", "Causes")
    add = adder(c, pid, vis, nz)
    add("columnChart", (0, 64, mw, 316), "Month", causes, "Delay minutes by cause, million", extra={"labels": {"show": flag(False)}})
    vis.append(v_gen(pid, "mix", "donutChart", t, {"Y": [("m", m) for m in causes]}, f, "Where the minutes come from", *g(mw + gap, 64, sw, 316), nz(), tip=c.tip, legend=True))
    vis[-1]["visual"]["visualType"] = "pieChart"      # a ring would show the first cause alone in its middle
    vis.append(v_rank(pid, t, ["Date"], [n, late, canc, cancelled], canc, f, "The worst days of the year", *g(0, 392, mw, 316), nz(), canc, size=11, first_width=120))
    add("columnChart", (mw + gap, 392, sw, 316), "Month", wcanc, "Flights cancelled because of the weather", units=1)


def only(cont, table, col, values, pid):
    """Keep a heat map to the listed values of a column."""
    cont["filterConfig"] = filter_config(table, col, values, pid, "only-" + cont["name"])
    return cont


NO_LABELS = {"labels": {"show": flag(False)}}
FULL_AXIS = {"valueAxis": {"labelDisplayUnits": num(1)}}


def layout_dogs(c):
    """Licensed dogs (grouped rows with a count). Dims: borough, neighbourhood, breed, kind, sex, birth band, list. Pages: Park, Names, Breeds, Neighbourhoods, Ages."""
    t, f, g, gap = c.table, c.fmts, c.g, c.gap
    boro, hood, breed, kind, sex, band, listed = (c.d(i) for i in range(7))
    n, names, breeds, cross, newest, named, sname, sbreed, known = (c.m(i) for i in range(9))
    mw = round(CW * 0.6)
    sw = CW - mw - gap
    half = CW / 2 - gap / 2
    born = lambda a, b: {**year_axis(a, b), **NO_LABELS}
    pid, vis, nz = c.new_page("overview", c.title)
    add = adder(c, pid, vis, nz)
    kpi_row(c, pid, vis, nz, [n, newest, names, breeds, cross], h=88, spark=0, plain=[n, newest, names, breeds])
    add("clusteredBarChart", (0, 164, sw, 544), "Name", named, "The most popular names", units=1)
    add("clusteredBarChart", (sw + gap, 164, sw, 544), breed, known, "The most common breeds, crosses included", units=1)
    add("clusteredBarChart", (2 * (sw + gap), 164, CW - 2 * (sw + gap), 300), boro, n, "Dogs by borough", units=1)
    add("clusteredBarChart", (2 * (sw + gap), 476, CW - 2 * (sw + gap), 232), kind, n, "Pure or cross?", units=1)

    pid, vis, nz = c.new_page("names", "Names")
    add = adder(c, pid, vis, nz)
    third = (CW - 2 * gap) / 3
    vis.append(v_rank(pid, t, ["Name"], [named], named, f, "Females", *g(0, 64, third, 316), nz(), named, vfilter=(sex, ["Female"]), size=11))
    vis.append(v_rank(pid, t, ["Name"], [named], named, f, "Males", *g(third + gap, 64, third, 316), nz(), named, vfilter=(sex, ["Male"]), size=11))
    vis.append(only(v_heat(pid, t, "Name", boro, sname, f, "Share of the borough's dogs with the name", *g(2 * (third + gap), 64, third, 316), nz(), size=8, totals=False, fill=(10, 6, 62)), t, "Name",
                    ["Bella", "Luna", "Max", "Charlie", "Coco", "Rocky", "Princess", "Milo", "Teddy", "Lucy"], pid))
    add("lineChart", (0, 392, CW, 316), "Birth_year", sname, "Fashions: share of the dogs born that year with the name", series="Name", vfilter=("Name", ["Bella", "Luna", "Max", "Milo", "Princess", "Teddy", "Rocky"]), extra={**born(2004, 2024), "valueAxis": {"start": num(0), "end": num(0.016)}})

    pid, vis, nz = c.new_page("breeds", "Breeds")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [breed], [known, sbreed, cross], known, f, "Breeds, crosses included", *g(0, 64, sw, 644), nz(), known, size=11))
    fashion = ["French Bulldog", "Yorkshire Terrier", "Shih Tzu", "Goldendoodle", "Pit Bull", "Chihuahua", "Labrador Retriever"]
    add("lineChart", (sw + gap, 64, mw, 330), "Birth_year", sbreed, "Fashions: share of the dogs born that year", series=breed, vfilter=(breed, fashion), extra={**born(2004, 2024), "valueAxis": {"start": num(0), "end": num(0.1)}})
    vis.append(only(v_heat(pid, t, breed, boro, sbreed, f, "Share of the borough's dogs", *g(sw + gap, 406, mw, 302), nz(), size=10, totals=False, fill=(7, 6, 200)), t, breed, fashion, pid))

    pid, vis, nz = c.new_page("places", "Neighbourhoods")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [hood, boro], [n, cross], n, f, "Dogs by neighbourhood", *g(0, 64, half, 644), nz(), n, size=11))
    vis.append(only(v_heat(pid, t, hood, breed, sbreed, f, "Which breeds live where: share of the neighbourhood's dogs", *g(half + gap, 64, half, 644), nz(), size=10, totals=False, fill=(43, 5, 230)), t, breed,
                    ["French Bulldog", "Yorkshire Terrier", "Shih Tzu", "Pit Bull", "Labrador Retriever"], pid))

    pid, vis, nz = c.new_page("ages", "Ages")
    add = adder(c, pid, vis, nz)
    add("columnChart", (0, 64, mw, 316), "Birth_year", n, "Dogs by year of birth", series=sex, extra={**born(1998, 2025), **FULL_AXIS})
    add("clusteredColumnChart", (mw + gap, 64, sw, 316), "First_year", n, "Year of the first licence in the data", units=1)
    add("lineChart", (0, 392, half, 316), "Birth_year", cross, "Share of crossbreeds by year of birth", extra=year_axis(2000, 2024))
    vis.append(v_heat(pid, t, band, boro, n, f, "Birth years by borough", *g(half + gap, 392, half, 316), nz(), size=10, totals=False, fill=(7, 6, 130)))


def layout_strikes(c):
    """Aircraft strikes with wildlife. Dims: airport, state, species, kind, size, phase, time of day, height, damage, calendar month; needs a date. Pages: Overview, Species, Airports, In flight, Damage."""
    t, f, g, gap = c.table, c.fmts, c.g, c.gap
    port, state, species, kind, size_, phase, tod, height, dam, cal = (c.d(i) for i in range(10))
    n, dshare, cost, killed, nspecies, ident, damn, atport, inphase, inheight, intime, big = (c.m(i) for i in range(12))
    mw = round(CW * 0.6)
    sw = CW - mw - gap
    half = CW / 2 - gap / 2
    pid, vis, nz = c.new_page("overview", c.title)
    add = adder(c, pid, vis, nz)
    kpi_row(c, pid, vis, nz, [n, nspecies, dshare, cost, killed], h=88, spark=0, plain=[n, nspecies, cost, killed], prec=[dshare])
    add("columnChart", (0, 164, mw, 290), "Year", n, "Reported strikes by year", series=kind, extra={**NO_LABELS, **FULL_AXIS, **year_axis(1990, 2026)})
    add("clusteredBarChart", (mw + gap, 164, sw, 544), species, ident, "The animals hit most often", units=1)
    add("clusteredColumnChart", (0, 466, 440, 242), cal, n, "Strikes by calendar month", units=1)
    add("clusteredBarChart", (440 + gap, 466, mw - 440 - gap, 242), tod, intime, "Time of day, if known", sort=("c", tod, "Ascending"), units=1)

    pid, vis, nz = c.new_page("species", "Species")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [species], [ident, damn, dshare, cost], dshare, f, "Species: how many, and how much harm", *g(0, 64, mw, 644), nz(), ident, size=11))
    add("clusteredColumnChart", (mw + gap, 64, sw, 316), size_, dshare, "Share of strikes with damage, by the size of the animal")
    add("clusteredBarChart", (mw + gap, 392, sw, 316), species, cost, "The most expensive species, million $", vfilter=(kind, ["Bird", "Mammal or other"]))

    pid, vis, nz = c.new_page("airports", "Airports")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [port], [atport, dshare, cost], atport, f, "Airports by reported strikes", *g(0, 64, half, 644), nz(), atport, size=11))
    vis.append(only(v_heat(pid, t, port, cal, atport, f, "When: strikes by calendar month", *g(half + gap, 64, half, 420), nz(), size=8, totals=False, fill=(10, 12, 190)), t, port, TOP_PORTS, pid))
    add("clusteredBarChart", (half + gap, 496, half, 212), state, atport, "States with the most strikes at the named airports", units=1)

    pid, vis, nz = c.new_page("flight", "In flight")
    add = adder(c, pid, vis, nz)
    add("clusteredBarChart", (0, 64, half, 316), phase, inphase, "Phase of the flight, if known", sort=("c", phase, "Ascending"), units=1)
    add("clusteredBarChart", (half + gap, 64, half, 316), height, inheight, "Height above the ground, if known", sort=("c", height, "Ascending"), units=1)
    add("clusteredColumnChart", (0, 392, half, 316), height, dshare, "Share of strikes with damage, by height")
    vis.append(v_heat(pid, t, phase, tod, dshare, f, "Share with damage: phase by time of day", *g(half + gap, 392, half, 316), nz(), size=10, totals=False, fill=(8, 5, 200)))

    pid, vis, nz = c.new_page("damage", "Damage")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, ["Costly_strike", species], [big, killed], big, f, "The most expensive strikes, million $ (adjusted for inflation)", *g(0, 64, mw, 644), nz(), big, size=10))
    add("lineChart", (mw + gap, 64, sw, 316), "Year", dshare, "Share of strikes with damage, by year", extra=year_axis(1990, 2026))
    add("clusteredColumnChart", (mw + gap, 392, sw, 316), "Year", cost, "Reported cost by year, million $", extra={**NO_LABELS, **year_axis(1990, 2026)})


TOP_PORTS = ["Denver International", "Dallas/Fort Worth International", "Chicago O'Hare International", "John F Kennedy International", "Memphis International", "Sacramento International", "Salt Lake City International", "Orlando International", "La Guardia", "Kansas City International"]


def layout_wars(c):
    """Deaths in organised violence (events grouped by month, place and conflict). Dims: region, country, violence, conflict, decade, cell band; needs a date. Pages: Briefing, Map, Countries, Conflicts, Civilians."""
    t, f, g, gap = c.table, c.fmts, c.g, c.gap
    region, country, violence, conflict, decade, cell = (c.d(i) for i in range(6))
    n, last, civ, countries, nconf, events, low, high, lat, lon, civshare, lastc = (c.m(i) for i in range(12))
    mw = round(CW * 0.6)
    sw = CW - mw - gap
    half = CW / 2 - gap / 2
    kinds = (violence, {"War with a state": "#8E2F23", "Attacks on civilians": "#C29A3A", "Between armed groups": "#5B6B4A"})
    years = {**NO_LABELS, **FULL_AXIS, **year_axis(1989, 2025)}
    pid, vis, nz = c.new_page("overview", c.title)
    add = adder(c, pid, vis, nz)
    kpi_row(c, pid, vis, nz, [n, last, events, countries, nconf], h=88, spark=0, plain=[n, last, events, countries, nconf])
    add("columnChart", (0, 164, CW, 300), "Year", n, "Deaths by year and kind of violence", series=violence, colors=kinds, extra=years)
    add("clusteredBarChart", (0, 476, sw, 232), region, n, "Deaths by region, 1989 to 2025", units=1)
    add("lineChart", (sw + gap, 476, mw, 232), "Year", [low, n, high], "How sure is it? Low, best and high estimate", extra=years)

    pid, vis, nz = c.new_page("map", "Map")
    vis.append(v_gen(pid, "map", "scatterChart", t, {"Category": [("c", "Cell")], "X": [("m", lon)], "Y": [("m", lat)], "Series": [("c", cell)]}, f, "Where people died: every dot is two degrees of longitude by two of latitude", *g(0, 64, CW, 644), nz(), tip=c.tip,
                     legend=True, no_labels=True, ranges=((-130, 155), (-40, 70)), colors=(cell, {"1 Under 100 deaths": "#CFC6A2", "2 100 to 999": "#D9A441", "3 1,000 to 9,999": "#C2603C", "4 10,000 and over": "#6E1410"})))

    pid, vis, nz = c.new_page("countries", "Countries")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [country, region], [n, last, civshare], n, f, "Countries by deaths since 1989", *g(0, 64, mw, 644), nz(), n, size=11))
    add("clusteredBarChart", (mw + gap, 64, sw, 316), country, last, "Deaths in 2025", units=1)
    vis.append(v_heat(pid, t, region, decade, n, f, "Region by decade", *g(mw + gap, 392, sw, 316), nz(), size=11, totals=False, fill=(5, 4, 100)))

    pid, vis, nz = c.new_page("conflicts", "Conflicts")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [conflict], [n, events, last], n, f, "The deadliest conflicts", *g(0, 64, half, 644), nz(), n, size=11))
    add("lineChart", (half + gap, 64, half, 316), "Year", n, "Four wars, deaths by year", series=country, vfilter=(country, ["Ukraine", "Syria", "Ethiopia", "Sudan"]), extra=years)
    add("columnChart", (half + gap, 392, half, 316), "Year", nconf, "Conflicts with at least one death, by year", series=violence, colors=kinds, extra={**NO_LABELS, **year_axis(1989, 2025)})

    pid, vis, nz = c.new_page("civilians", "Civilians")
    add = adder(c, pid, vis, nz)
    add("columnChart", (0, 64, mw, 316), "Year", civ, "Civilians killed, by year", series=region, extra=years)
    add("clusteredBarChart", (mw + gap, 64, sw, 644), country, civ, "Civilians killed, by country", units=1)
    add("clusteredColumnChart", (0, 392, mw, 316), "Year", lastc, "Deaths in direct attacks on civilians, without Rwanda in 1994", extra=years)


def layout_rescues(c):
    """Fire brigade call-outs for animals. Dims: borough, animal group, rescue type, place, hour block, weekday, season, calendar month, cell band; needs a date. Pages: Station, Animals, Boroughs, Hours, Stories."""
    t, f, g, gap = c.table, c.fmts, c.g, c.gap
    boro, animal, kind, place, block, day, season, cal, cell = (c.d(i) for i in range(9))
    n, y25, cats, cost, avg, east, north, top, hours, tall = (c.m(i) for i in range(10))
    mw = round(CW * 0.6)
    sw = CW - mw - gap
    half = CW / 2 - gap / 2
    pid, vis, nz = c.new_page("overview", c.title)
    add = adder(c, pid, vis, nz)
    kpi_row(c, pid, vis, nz, [n, y25, cats, avg, cost], h=88, spark=0, plain=[n, y25, avg], prec=[cost, cats])
    add("columnChart", (0, 164, mw, 544), "Year", n, "Call-outs by year (2026 until October)", series=animal, extra={**NO_LABELS, **year_axis(2009, 2026)})
    add("clusteredBarChart", (mw + gap, 164, sw, 290), animal, n, "Who needed help", units=1)
    add("clusteredBarChart", (mw + gap, 466, sw, 242), kind, n, "What kind of rescue", units=1)

    pid, vis, nz = c.new_page("animals", "Animals")
    add = adder(c, pid, vis, nz)
    vis.append(v_heat(pid, t, animal, kind, n, f, "Animals and rescues", *g(0, 64, mw, 330), nz(), size=11, totals=False, fill=(9, 4, 200)))
    add("clusteredBarChart", (mw + gap, 64, sw, 330), animal, avg, "Average notional cost, pounds", units=1)
    add("lineChart", (0, 406, mw, 302), "Year", n, "Cats, birds, dogs and foxes by year", series=animal, vfilter=(animal, ["Cat", "Bird", "Dog", "Fox"]), extra={**NO_LABELS, **year_axis(2009, 2025)})
    add("clusteredBarChart", (mw + gap, 406, sw, 302), place, n, "Where the animal was", units=1)

    pid, vis, nz = c.new_page("boroughs", "Boroughs")
    add = adder(c, pid, vis, nz)
    vis.append(v_gen(pid, "map", "scatterChart", t, {"Category": [("c", "Cell")], "X": [("m", east)], "Y": [("m", north)], "Series": [("c", cell)]}, f, "London drawn from its rescues: a dot for every square kilometre", *g(0, 64, mw, 644), nz(), tip=c.tip,
                     legend=True, no_labels=True, ranges=((502, 562), (154, 202)), colors=(cell, {"1 One to four": "#F5C6BE", "2 Five to nine": "#EE8E80", "3 Ten to nineteen": "#D8434A", "4 Twenty and over": "#7A0F18"})))
    add("clusteredBarChart", (mw + gap, 64, sw, 644), boro, n, "Call-outs by borough", units=1)

    pid, vis, nz = c.new_page("hours", "Hours")
    add = adder(c, pid, vis, nz)
    vis.append(v_heat(pid, t, day, block, n, f, "Day of the week by hour", *g(0, 64, mw, 316), nz(), size=12, totals=False, fill=(7, 7, 160)))
    add("clusteredColumnChart", (mw + gap, 64, sw, 316), season, n, "By season", units=1)
    add("clusteredColumnChart", (0, 392, half, 316), "Hour", n, "Calls by the hour of the day", extra=NO_LABELS)
    add("lineChart", (half + gap, 392, half, 316), cal, n, "The year of the cat, the bird and the fox: calls by calendar month", series=animal, vfilter=(animal, ["Cat", "Bird", "Fox"]), extra=NO_LABELS)

    pid, vis, nz = c.new_page("stories", "Stories")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, ["What_happened", "Animal", boro, "Year"], [top], top, f, "The most expensive call-outs in the words of the brigade", *g(0, 64, mw + 90, 644), nz(), top, size=10))
    add("clusteredBarChart", (mw + 90 + gap, 64, sw - 90, 644), "Property", n, "The exact place", units=1)


def layout_climbs(c):
    """Climbers of the Himalaya (one row a climber and an expedition). Dims: peak, height class, season, nation, role, sex, age band, oxygen, death cause, death height, side, decade. Pages: Base camp, Peaks, Everest, Deaths, Climbers."""
    t, f, g, gap = c.table, c.fmts, c.g, c.gap
    peak, hclass, season, nation, role, sex, age, oxygen, cause, dheight, side, decade = (c.d(i) for i in range(12))
    n, tops, success, deaths, drate, exped, peaks, women, oxshare, tall = (c.m(i) for i in range(10))
    mw = round(CW * 0.6)
    sw = CW - mw - gap
    half = CW / 2 - gap / 2
    y = "Climb_year"
    ev = (peak, ["Everest"])
    died = (cause, ["Altitude sickness", "Exhaustion", "Exposure and cold", "Fall", "Crevasse", "Icefall collapse", "Avalanche", "Falling rock or ice", "Disappearance", "Other illness", "Other", "Unknown"])
    pid, vis, nz = c.new_page("overview", c.title)
    add = adder(c, pid, vis, nz)
    kpi_row(c, pid, vis, nz, [exped, n, tops, success, deaths], h=88, spark=0, plain=[exped, n, tops, deaths], prec=[success])
    add("columnChart", (0, 164, mw, 290), y, tops, "Summits by year", series=role, extra={**NO_LABELS, **FULL_AXIS, **year_axis(1950, 2026)})
    add("clusteredBarChart", (mw + gap, 164, sw, 544), peak, tops, "Peaks by number of summits", units=1)
    add("lineChart", (0, 466, mw / 2 - gap / 2, 242), decade, success, "Share of climbers who reached the top")
    add("lineChart", (mw / 2 + gap / 2, 466, mw / 2 - gap / 2, 242), decade, drate, "Death rate above base camp")

    pid, vis, nz = c.new_page("peaks", "Peaks")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [peak], [tall, n, tops, success, deaths, drate], drate, f, "The peaks over 8,000 metres", *g(0, 64, CW, 330), nz(), tall, vfilter=(hclass, ["1 8,000 m and over"]), size=10))
    vis.append(v_gen(pid, "risk", "scatterChart", t, {"Category": [("c", peak)], "X": [("m", success)], "Y": [("m", drate)], "Size": [("m", n)]}, f, "Success against danger, peaks over 8,000 metres", *g(0, 406, mw, 302), nz(), tip=c.tip, vfilter=(hclass, ["1 8,000 m and over"])))
    vis.append(v_heat(pid, t, hclass, season, success, f, "Success by height and season", *g(mw + gap, 406, sw, 302), nz(), size=9, totals=False, fill=(4, 4, 150)))

    pid, vis, nz = c.new_page("everest", "Everest")
    add = adder(c, pid, vis, nz)
    add("columnChart", (0, 64, mw, 330), y, tops, "Everest: summits by year and side", series=side, vfilter=ev, extra={**NO_LABELS, **year_axis(1980, 2026)})
    add("clusteredColumnChart", (mw + gap, 64, sw, 330), y, deaths, "Everest: deaths by year", vfilter=ev, extra={**NO_LABELS, **year_axis(1980, 2026)})
    add("columnChart", (0, 406, half, 302), decade, tops, "With or without bottled oxygen", series=oxygen, vfilter=ev, units=1)
    add("clusteredBarChart", (half + gap, 406, half, 302), nation, tops, "Everest: summits by nation", vfilter=ev, units=1)

    pid, vis, nz = c.new_page("deaths", "Deaths")
    add = adder(c, pid, vis, nz)
    add("clusteredBarChart", (0, 64, half, 330), cause, deaths, "Causes of death", vfilter=died, units=1)
    vis.append(only(v_heat(pid, t, cause, dheight, deaths, f, "Cause and height", *g(half + gap, 64, half, 330), nz(), size=9, totals=False, fill=(12, 6, 130)), t, cause, died[1], pid))
    add("columnChart", (0, 406, mw, 302), y, deaths, "Deaths by year", series=role, extra={**NO_LABELS, **year_axis(1950, 2026)})
    add("clusteredBarChart", (mw + gap, 406, sw, 302), peak, deaths, "Peaks with the most deaths", units=1)

    pid, vis, nz = c.new_page("climbers", "Climbers")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [nation], [n, tops, success, women, deaths], tops, f, "Nations", *g(0, 64, mw, 644), nz(), tops, size=11))
    add("lineChart", (mw + gap, 64, sw, 206), decade, women, "Share of women")
    add("clusteredColumnChart", (mw + gap, 282, sw, 206), age, success, "Success by age")
    add("clusteredBarChart", (mw + gap, 500, sw, 208), nation, tops, "Winter summits by nation", vfilter=(season, ["4 Winter"]), units=1)


def layout_trees(c):
    """The trees of a city. Dims: tree, species, district, place, stage, height band, main tree of the cell. Pages: Boulevard, Species, Districts, Size, Giants."""
    t, f, g, gap = c.table, c.fmts, c.g, c.gap
    tree, species, district, place, stage, hband, main = (c.d(i) for i in range(7))
    n, nspecies, plane, height, girth, remark, share, lat, lon, tallest, widest, named = (c.m(i) for i in range(12))
    mw = round(CW * 0.6)
    sw = CW - mw - gap
    half = CW / 2 - gap / 2
    tones = (main, {"Plane": "#4E8A4A", "Horse chestnut": "#8C4A3C", "Lime": "#C9A227", "Maple": "#D9772B", "Pagoda tree": "#3E8E9E", "Another tree": "#B9B3A0"})
    pid, vis, nz = c.new_page("overview", c.title)
    add = adder(c, pid, vis, nz)
    kpi_row(c, pid, vis, nz, [n, nspecies, plane, height, girth], h=88, spark=0, plain=[n, nspecies], prec=[plane])
    vis.append(v_gen(pid, "map", "scatterChart", t, {"Category": [("c", "Cell")], "X": [("m", lon)], "Y": [("m", lat)], "Series": [("c", main)]}, f, "Paris drawn from its trees: the most common tree of every block of 200 metres", *g(0, 164, mw + 110, 544), nz(), tip=c.tip,
                     legend=True, no_labels=True, ranges=((2.215, 2.475), (48.805, 48.915)), colors=tones))
    add("clusteredBarChart", (mw + 110 + gap, 164, sw - 110, 544), tree, named, "The most common trees", units=1)

    pid, vis, nz = c.new_page("species", "Species")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [species, tree], [n, height, girth, tallest], n, f, "Species", *g(0, 64, mw, 644), nz(), n, size=11))
    vis.append(v_treemap(pid, t, fld_col(t, tree), tree, n, f[n], "Trees by kind", *g(mw + gap, 64, sw, 316), nz(), tip=c.tip, units=1))
    add("hundredPercentStackedBarChart", (mw + gap, 392, sw, 316), tree, n, "Young or old?", series=stage, vfilter=(tree, ["Plane", "Horse chestnut", "Lime", "Maple", "Pagoda tree", "Oak", "Hackberry", "Pine"]), extra=NO_LABELS)

    pid, vis, nz = c.new_page("districts", "Districts")
    add = adder(c, pid, vis, nz)
    add("clusteredBarChart", (0, 64, sw, 644), district, n, "Trees by district", units=1)
    vis.append(only(v_heat(pid, t, district, tree, share, f, "Share of the district's trees", *g(sw + gap, 64, mw, 644), nz(), size=11, totals=False, fill=(25, 6, 190)), t, tree, ["Plane", "Horse chestnut", "Lime", "Maple", "Pagoda tree", "Oak"], pid))

    pid, vis, nz = c.new_page("size", "Size")
    add = adder(c, pid, vis, nz)
    add("clusteredColumnChart", (0, 64, half, 316), hband, n, "Trees by height", units=1)
    add("clusteredBarChart", (half + gap, 64, half, 316), place, n, "Where they stand", units=1)
    add("clusteredBarChart", (0, 392, half, 316), district, height, "Average height by district, metres")
    vis.append(v_gen(pid, "sc", "scatterChart", t, {"Category": [("c", tree)], "X": [("m", girth)], "Y": [("m", height)], "Size": [("m", n)]}, f, "Girth (cm) against height (m)", *g(half + gap, 392, half, 316), nz(), tip=c.tip,
                     vfilter=(tree, ["Plane", "Horse chestnut", "Lime", "Maple", "Pagoda tree", "Oak", "Hackberry", "Pine", "Ash", "Poplar", "Beech", "Birch", "Hornbeam", "Cherry and plum"])))

    pid, vis, nz = c.new_page("giants", "Remarkable")
    add = adder(c, pid, vis, nz)
    vis.append(v_rank(pid, t, [species, tree, district, "Address"], [widest, tallest], widest, f, "The trees the city calls remarkable, by girth", *g(0, 64, mw + 110, 644), nz(), widest, vfilter=("Remarkable", ["Yes"]), size=10))
    add("clusteredBarChart", (mw + 110 + gap, 64, sw - 110, 316), tree, remark, "Remarkable trees by kind", units=1)
    add("clusteredBarChart", (mw + 110 + gap, 392, sw - 110, 316), district, remark, "Remarkable trees by district", units=1)


def layout_spec(c):
    """The pages come from a JSON file (--pages) and not from code. A page = {"key", "tab", "title", "kpi": [measures], "prec": [measures], "rows": [[weight, [[weight, item or [items one under another]], ...]], ...]};
    the rows share the height and the items of a row its width by their weights. An item = {"kind", "cat", "m" (one or a list), "title"} and, if needed, series, sort, filter [column, [values]], units,
    labels (false = none), full (whole numbers on the axis), years [from, to], colors [column, {label: colour}], stack (100% kinds are kinds of Power BI). Kinds of its own: heat (cat, series, m, first = width of the headings),
    rank (cols, m, bar, sort_by, asc), 
    A page with "free": [[x, y, w, h, item], ...] has no grid: every item has its own place on the 1280 x 720 page, its own ink, muted and card colour (card "none" = straight on the picture), title_size and title_font,
    and two more kinds: text (text, size, bold, italic, font, align, ink) and kpi (m, size, color, font, align, label = false, prec). axes = false and legend = false hide them. The scene draws everything else; it finds the pages in st["pages"].
    More kinds: map (cell, m = [x, y], series, ranges, colors), bubble (cat, m = [x, y, size], series), treemap (cat, m)."""
    t, f, gap = c.table, c.fmts, c.gap

    def draw(it, x, y, w, h, pid, vis, nz, add):
        kind, title, flt = it["kind"], it["title"], tuple(it["filter"]) if it.get("filter") else None
        pos = c.g(x, y, w, h)
        if kind == "heat":
            fill = (it["n"][0], it["n"][1], it.get("first", 130)) if it.get("n") else None
            v = v_heat(pid, t, it["cat"], it["series"], it["m"], f, title, *pos, nz(), size=it.get("size", 9), totals=False, fill=fill)
            vis.append(only(v, t, *flt, pid) if flt else v)
        elif kind == "rank":
            vis.append(v_rank(pid, t, it["cols"], it["m"], it["bar"], f, title, *pos, nz(), it.get("sort_by", it["bar"]), vfilter=flt, direction="Ascending" if it.get("asc") else "Descending", size=it.get("size", 10)))
        elif kind == "treemap":
            vis.append(v_treemap(pid, t, fld_col(t, it["cat"]), it["cat"], it["m"], f[it["m"]], title, *pos, nz(), tip=c.tip, units=1))
        elif kind == "map":
            vis.append(v_gen(pid, "map", "scatterChart", t, {"Category": [("c", it["cell"])], "X": [("m", it["m"][0])], "Y": [("m", it["m"][1])], "Series": [("c", it["series"])]}, f, title, *pos, nz(), tip=c.tip,
                             legend=True, no_labels=True, ranges=it.get("ranges"), colors=(it["series"], it["colors"]) if it.get("colors") else None, vfilter=flt))
        elif kind == "bubble":
            roles = {"Category": [("c", it["cat"])], "X": [("m", it["m"][0])], "Y": [("m", it["m"][1])]}
            if len(it["m"]) > 2:
                roles["Size"] = [("m", it["m"][2])]
            if it.get("series"):
                roles["Series"] = [("c", it["series"])]
            vis.append(v_gen(pid, "bubble", "scatterChart", t, roles, f, title, *pos, nz(), tip=c.tip, legend=bool(it.get("series")), vfilter=flt, ranges=it.get("ranges")))
        else:
            extra = {}
            if it.get("labels") is False:
                extra.update(NO_LABELS)
            if it.get("full"):
                extra.update(FULL_AXIS)
            if it.get("years"):
                extra.update(year_axis(*it["years"]))
            kw = {k: it[k] for k in ("units", "y2") if it.get(k)}
            if it.get("colors"):
                kw["colors"] = tuple(it["colors"])
            add(kind, (x, y, w, h), it["cat"], it["m"], title, series=it.get("series"), sort=tuple(it["sort"]) if it.get("sort") else None, vfilter=flt, extra=extra or None, **kw)
        if it.get("also"):                       # a second visual-level filter
            cfg = filter_config(t, it["also"][0], it["also"][1], pid, "also-" + vis[-1]["name"])
            if vis[-1].get("filterConfig"):
                vis[-1]["filterConfig"]["filters"] += cfg["filters"]
            else:
                vis[-1]["filterConfig"] = cfg

    def draw_free(it, box, pid, vis, nz, add):
        """One item at a free place of the 1280 x 720 page; the item can have its own colours (ink, muted, card = none for no background)."""
        global INK, MUTED, CARD
        keep, flat, grid = (INK, MUTED, CARD), STYLE.get("flat"), c.g
        INK, MUTED = it.get("ink", INK), it.get("muted", it.get("ink", MUTED))
        STYLE["flat"] = it.get("card", "none" if flat else CARD) == "none"
        CARD = CARD if STYLE["flat"] else it.get("card", CARD)
        c.g = lambda *q: q
        try:
            if it["kind"] == "text":
                look = {"fontSize": f"{it.get('size', 14)}pt", "color": INK, **({"fontWeight": "bold"} if it.get("bold") else {}), **({"fontStyle": "italic"} if it.get("italic") else {}),
                        **({"fontFamily": it["font"]} if it.get("font") else {}), **({"_align": it["align"]} if it.get("align") else {})}
                vis.append(v_textbox(pid, f"text-{len(vis)}", *box, nz(), [(line, look) for line in it["text"].split("\n")]))
                vis[-1]["visual"]["visualContainerObjects"] = {k: v for k, v in card_objects().items() if k != "border"}
            elif it["kind"] == "kpi":
                vis.append(v_card(pid, t, it["m"], f[it["m"]], *box, nz(), plain=not it.get("prec"), prec=bool(it.get("prec"))))
                one, side = {"selector": {"id": "default"}}, tx(it.get("align", "left"))
                o = vis[-1]["visual"].setdefault("objects", {})
                o.setdefault("value", []).append({"properties": {"fontSize": num(it.get("size", 28)), "fontColor": solid(it.get("color", INK)), "horizontalAlignment": side, **({"fontFamily": tx(it["font"])} if it.get("font") else {})}, **one})
                o["label"] = [{"properties": {"show": flag(it.get("label") is not False), "fontColor": solid(MUTED), "fontSize": num(it.get("label_size", 11)), "horizontalAlignment": side}, **one}]
                o["outline"] = [{"properties": {"show": flag(False)}, **one}]
                o["fillCustom"] = [{"properties": {"show": flag(True), "fillColor": solid(CARD), "transparency": num(100)}, **one}]
                o["borderCustom"] = [{"properties": {"show": flag(False)}, **one}]
                o["padding"] = [{"properties": {q: num(0, "L") for q in ("topMargin", "rightMargin", "bottomMargin", "leftMargin")}, **one}]
            else:
                draw(it, *box, pid, vis, nz, add)
            for key, parts in (("axes", ("valueAxis", "categoryAxis")), ("legend", ("legend",))):
                if it.get(key) is False and it["kind"] not in ("text", "kpi"):
                    for part in parts:
                        o = vis[-1]["visual"].setdefault("objects", {}).setdefault(part, [{"properties": {}}])
                        o[0]["properties"]["show"] = flag(False)
                        if part != "legend":
                            o[0]["properties"]["showAxisTitle"] = flag(False)
            if it.get("title_size") and it.get("title"):
                vis[-1]["visual"]["visualContainerObjects"]["title"][0]["properties"]["fontSize"] = num(it["title_size"])
            if it.get("title_font") and it.get("title"):
                vis[-1]["visual"]["visualContainerObjects"]["title"][0]["properties"]["fontFamily"] = tx(it["title_font"])
        finally:
            (INK, MUTED, CARD), c.g, STYLE["flat"] = keep, grid, flat

    for page in PAGES:
        pid, vis, nz = c.new_page(page["key"], page.get("title", page["tab"]))
        add = adder(c, pid, vis, nz)
        for x, y, w, h, it in page.get("free", []):
            draw_free(it, (x, y, w, h), pid, vis, nz, add)
        if page.get("free"):
            continue
        top = 64
        if page.get("kpi"):
            kpi_row(c, pid, vis, nz, page["kpi"], h=88, spark=0, plain=[m for m in page["kpi"] if m not in page.get("prec", [])], prec=page.get("prec", []))
            top = 164
        rows = page["rows"]
        total = sum(q[0] for q in rows)
        free, y = 708 - top - gap * (len(rows) - 1), top
        for weight, items in rows:
            h, x = free * weight / total, 0
            wsum = sum(q[0] for q in items)
            for iw, it in items:
                w = (CW - gap * (len(items) - 1)) * iw / wsum
                part = it if isinstance(it, list) else [it]
                ph = (h - gap * (len(part) - 1)) / len(part)
                for j, one in enumerate(part):
                    draw(one, x, y + j * (ph + gap), w, ph, pid, vis, nz, add)
                x += w + gap
            y += h + gap


PAGES = []                    # the pages of the spec layout, read from --pages
LAYOUT_PAGES = {
    "dogs": [("overview", "Park"), ("names", "Names"), ("breeds", "Breeds"), ("places", "Neighbourhoods"), ("ages", "Ages"), ("details", "Details"), ("about", "About")],
    "strikes": [("overview", "Overview"), ("species", "Species"), ("airports", "Airports"), ("flight", "In flight"), ("damage", "Damage"), ("details", "Details"), ("about", "About")],
    "wars": [("overview", "Briefing"), ("map", "Map"), ("countries", "Countries"), ("conflicts", "Conflicts"), ("civilians", "Civilians"), ("details", "Details"), ("about", "About")],
    "rescues": [("overview", "Station"), ("animals", "Animals"), ("boroughs", "Boroughs"), ("hours", "Hours"), ("stories", "Stories"), ("details", "Details"), ("about", "About")],
    "climbs": [("overview", "Base camp"), ("peaks", "Peaks"), ("everest", "Everest"), ("deaths", "Deaths"), ("climbers", "Climbers"), ("details", "Details"), ("about", "About")],
    "trees": [("overview", "Boulevard"), ("species", "Species"), ("districts", "Districts"), ("size", "Size"), ("giants", "Remarkable"), ("details", "Details"), ("about", "About")],
    "top10": [("overview", "On now"), ("hits", "Hits"), ("world", "Countries"), ("language", "Languages"), ("poland", "Poland"), ("details", "Details"), ("about", "About")],
    "breaches": [("overview", "Case file"), ("leaks", "What leaks"), ("delay", "Delay"), ("passwords", "Passwords"), ("details", "Details"), ("about", "About")],
    "chess": [("overview", "Board"), ("nations", "Nations"), ("women", "Women"), ("ages", "Ages"), ("masters", "Masters"), ("details", "Details"), ("about", "About")],
    "unesco": [("overview", "Map"), ("countries", "Countries"), ("timeline", "Timeline"), ("criteria", "Criteria"), ("danger", "In danger"), ("details", "Details"), ("about", "About")],
    "pump": [("overview", "Prices"), ("taxes", "Taxes"), ("poland", "Poland"), ("shocks", "Shocks"), ("fuels", "Fuels"), ("details", "Details"), ("about", "About")],
    "flights": [("overview", "Board"), ("hours", "Hours"), ("airlines", "Airlines"), ("airports", "Airports"), ("causes", "Causes"), ("details", "Details"), ("about", "About")],
    "pulse": [("overview", "Overview"), ("rhythm", "Rhythm"), ("weather", "Weather"), ("seasons", "Seasons"), ("details", "Details"), ("about", "About")],
    "flow": [("overview", "Overview"), ("patients", "Patients"), ("stay", "Stay"), ("treatment", "Treatment"), ("details", "Details"), ("about", "About")],
    "lab": [("overview", "Overview"), ("chemistry", "Chemistry"), ("compare", "Compare"), ("bands", "Bands"), ("details", "Details"), ("about", "About")],
    "board": [("overview", "Overview"), ("teams", "Teams"), ("drivers", "Drivers"), ("trend", "Trend"), ("details", "Details"), ("about", "About")],
    "story": [("overview", "Overview"), ("study", "Study"), ("home", "Home"), ("habits", "Habits"), ("details", "Details"), ("about", "About")],
    "mix": [("overview", "Overview"), ("bands", "Bands"), ("seasons", "Seasons"), ("wind", "Wind"), ("details", "Details"), ("about", "About")],
    "atlas": [("overview", "Map"), ("states", "States"), ("strength", "Strength"), ("seasons", "Seasons"), ("paths", "Dots"), ("details", "Details"), ("about", "About")],
    "macro": [("overview", "Overview"), ("rates", "Rates"), ("jobs", "Inflation"), ("cycles", "Cycles"), ("details", "Details"), ("about", "About")],
    "catalog": [("overview", "Overview"), ("brands", "Brands"), ("engines", "Engines"), ("electric", "Electric"), ("details", "Details"), ("about", "About")],
    "climate": [("overview", "Overview"), ("stripes", "Stripes"), ("calendar", "Calendar"), ("extremes", "Extremes"), ("wet", "Rain and snow"), ("details", "Details"), ("about", "About")],
    "pyramid": [("overview", "Pyramid"), ("years", "Years"), ("states", "States"), ("regions", "Regions"), ("generations", "Generations"), ("details", "Details"), ("about", "About")],
    "people": [("overview", "Overview"), ("age", "Age"), ("women", "Women"), ("places", "Places"), ("shared", "Shared"), ("details", "Details"), ("about", "About")],
    "cycle": [("overview", "Overview"), ("cycles", "Cycles"), ("heat", "Heat map"), ("strength", "Strength"), ("quiet", "Quiet times"), ("details", "Details"), ("about", "About")],
    "quake": [("overview", "Map"), ("magnitude", "Magnitude"), ("depth", "Depth"), ("regions", "Regions"), ("time", "Time"), ("details", "Details"), ("about", "About")],
    "desk": [("overview", "Overview"), ("agencies", "Agencies"), ("time", "Time"), ("complaints", "Complaints"), ("boroughs", "Boroughs"), ("details", "Details"), ("about", "About")],
    "market": [("overview", "Dashboard"), ("map", "Map"), ("prices", "Prices"), ("hosts", "Hosts"), ("stays", "Stays"), ("details", "Details"), ("about", "About")],
    "grid": [("overview", "Overview"), ("mix", "Mix"), ("rhythm", "Rhythm"), ("extremes", "Extremes"), ("details", "Details"), ("about", "About")],
    "nutri": [("overview", "Overview"), ("macros", "Macros"), ("foods", "Rankings"), ("minerals", "Minerals"), ("bands", "Bands"), ("details", "Details"), ("about", "About")],
    "orbits": [("overview", "Sky"), ("orbits", "Orbits"), ("size", "Size"), ("hazards", "Hazards"), ("discovery", "Discovery"), ("details", "Details"), ("about", "About")],
    "transit": [("overview", "Overview"), ("recovery", "Recovery"), ("stations", "Stations"), ("lines", "Lines"), ("rhythm", "Rhythm"), ("details", "Details"), ("about", "About")],
    "world": [("overview", "World"), ("countries", "Countries"), ("ageing", "Ageing"), ("growth", "Growth"), ("lives", "Lives"), ("details", "Details"), ("about", "About")],
    "holiday": [("overview", "Overview"), ("seasons", "Seasons"), ("covid", "COVID"), ("mix", "Mix"), ("countries", "Countries"), ("details", "Details"), ("about", "About")],
    "bricks": [("overview", "Bricks"), ("themes", "Themes"), ("growth", "Growth"), ("giants", "Giants"), ("details", "Details"), ("about", "About")],
    "sats": [("overview", "Launches"), ("constellations", "Constellations"), ("orbits", "Orbits"), ("countries", "Countries"), ("rockets", "Rockets"), ("details", "Details"), ("about", "About")],
    "roads": [("overview", "Roads"), ("time", "Time"), ("conditions", "Conditions"), ("speed", "Speed"), ("places", "Places"), ("details", "Details"), ("about", "About")],
    "fx": [("overview", "Rates"), ("years", "Years"), ("shocks", "Shocks"), ("ranks", "Ranks"), ("lives", "Lives"), ("details", "Details"), ("about", "About")],
    "congress": [("overview", "Seats"), ("divide", "Divide"), ("ages", "Ages"), ("states", "States"), ("careers", "Careers"), ("details", "Details"), ("about", "About")],
    "storms": [("overview", "Seasons"), ("tracks", "Tracks"), ("intensity", "Intensity"), ("calendar", "Calendar"), ("records", "Records"), ("details", "Details"), ("about", "About")],
    "league": [("overview", "Seasons"), ("table", "Table"), ("points", "Points"), ("style", "Style"), ("referees", "Referees"), ("details", "Details"), ("about", "About")],
    "planets": [("overview", "Atlas"), ("methods", "Methods"), ("worlds", "Worlds"), ("neighbours", "Neighbours"), ("details", "Details"), ("about", "About")],
    "wikitop": [("overview", "Traffic"), ("stars", "Stars"), ("evergreens", "Evergreens"), ("calendar", "Calendar"), ("types", "Types"), ("details", "Details"), ("about", "About")],
    "nations": [("overview", "Wealth"), ("rich", "Rich and poor"), ("connected", "Connected"), ("power", "Power"), ("climate", "Climate"), ("details", "Details"), ("about", "About")],
    "prices": [("overview", "Prices"), ("countries", "Countries"), ("basket", "Basket"), ("shock", "Shock"), ("gaps", "Gaps"), ("details", "Details"), ("about", "About")],
    "estate": [("overview", "Prices"), ("regions", "Regions"), ("homes", "Homes"), ("buyers", "Buyers"), ("local", "Local"), ("shocks", "Shocks"), ("details", "Details"), ("about", "About")],
    "plants": [("overview", "Map"), ("fuels", "Fuels"), ("countries", "Countries"), ("age", "Age"), ("giants", "Giants"), ("details", "Details"), ("about", "About")],
    "refugees": [("overview", "Overview"), ("origins", "Origins"), ("hosts", "Hosts"), ("flows", "Flows"), ("inside", "Inside"), ("details", "Details"), ("about", "About")],
    "recalls": [("overview", "Recalls"), ("reasons", "Reasons"), ("foods", "Foods"), ("places", "Places"), ("response", "Response"), ("details", "Details"), ("about", "About")],
    "harvest": [("overview", "Harvest"), ("staples", "Staples"), ("producers", "Producers"), ("regions", "Regions"), ("growth", "Growth"), ("details", "Details"), ("about", "About")],
    "meteorites": [("overview", "Map"), ("timeline", "Timeline"), ("types", "Types"), ("places", "Places"), ("giants", "Giants"), ("details", "Details"), ("about", "About")],
    "cities": [("overview", "Stripes"), ("cities", "Cities"), ("decades", "Decades"), ("seasons", "Seasons"), ("records", "Records"), ("details", "Details"), ("about", "About")],
    "bump": [("overview", "Bump chart"), ("flows", "Flows"), ("table", "Rank table"), ("staying", "Staying power"), ("size", "Size"), ("details", "Details"), ("about", "About")],
}
LAYOUTS = {"pulse": layout_pulse, "flow": layout_flow, "lab": layout_lab, "board": layout_board, "story": layout_story, "mix": layout_mix, "atlas": layout_atlas, "macro": layout_macro, "catalog": layout_catalog, "climate": layout_climate, "pyramid": layout_pyramid, "bump": layout_bump,
           "people": layout_people, "cycle": layout_cycle, "quake": layout_quake, "desk": layout_desk, "market": layout_market, "grid": layout_grid,
           "nutri": layout_nutri, "orbits": layout_orbits, "transit": layout_transit,
           "world": layout_world, "holiday": layout_holiday, "bricks": layout_bricks,
           "sats": layout_sats, "roads": layout_roads, "fx": layout_fx,
           "congress": layout_congress, "storms": layout_storms, "league": layout_league, "planets": layout_planets, "wikitop": layout_wikitop, "nations": layout_nations, "prices": layout_prices, "estate": layout_estate, "plants": layout_plants, "refugees": layout_refugees, "recalls": layout_recalls, "harvest": layout_harvest, "meteorites": layout_meteorites, "cities": layout_cities,
           "top10": layout_top10, "breaches": layout_breaches, "chess": layout_chess, "unesco": layout_unesco, "pump": layout_pump, "flights": layout_flights,
           "dogs": layout_dogs, "strikes": layout_strikes, "wars": layout_wars, "rescues": layout_rescues, "climbs": layout_climbs, "trees": layout_trees, "spec": layout_spec}


def theme_json():
    call = {"INK": INK, "TEAL": TEAL, "ACCENT": ACCENT, "NAVY": NAVY}[STYLE["callout"]]
    return {"name": f"pbigen {STYLE_NAME}", "dataColors": STYLE["series"], "background": CARD, "foreground": INK, "tableAccent": TEAL,
            "good": TEAL, "neutral": MUTED, "bad": ACCENT, "maximum": TEAL, "center": MUTED, "minimum": ACCENT,
            "textClasses": {"callout": {"fontSize": 26, "fontFace": STYLE["font"] if STYLE["font"] != "Segoe UI" else "Segoe UI Semibold", "color": call},
                            "title": {"fontSize": 12, "fontFace": STYLE["font"] if STYLE["font"] != "Segoe UI" else "Segoe UI Semibold", "color": INK},
                            "header": {"fontSize": 12, "fontFace": STYLE["font"] if STYLE["font"] != "Segoe UI" else "Segoe UI Semibold", "color": INK},
                            "label": {"fontSize": 10, "fontFace": STYLE["font"], "color": MUTED}},
            "visualStyles": {"page": {"*": {"background": [{"color": {"solid": {"color": BG}}, "transparency": 0}],
                                            "outspace": [{"color": {"solid": {"color": NAVY if STYLE["dark"] else "#E5E7EB"}}, "transparency": 0}]}}}}


NAV_W, CX, CW = 0, 16, 1248                           # content column on the 1280 grid, set by apply_style
apply_style("clean")


def build_report(table, title, date, dims, metrics, measures, cols, about=None, source=None, layout="classic", insights=None):
    """Return ({relative path: json}, theme dict) for the PBIR definition folder."""
    rows_name = measures[0][0]
    customs = [m[0] for m in measures if m[3] == "custom"]
    heads = customs + [headline(m, measures) for m in metrics]
    fmts = {m[0]: m[2] for m in measures}
    m1 = heads[0] if heads else rows_name
    m2 = heads[1] if len(heads) > 1 else rows_name
    m3 = heads[2] if len(heads) > 2 else m1
    int_dims = {d["name"] for d in dims if d["kind"] == "int"}
    col_dims = int_dims | {d["name"] for d in dims if 7 <= d["distinct"] <= 15 and d["avg_len"] <= 10}

    keys = ["overview"] + (["breakdown"] if dims else []) + (["compare"] if dims and (len(heads) >= 2 or len(dims) >= 2) else []) \
        + (["trends"] if date else []) + (["matrix"] if dims else []) + ["details", "about"]
    labels = {"overview": "Overview", "breakdown": "Breakdown", "compare": "Compare", "trends": "Trends", "matrix": "Matrix", "details": "Details", "about": "About"}
    if layout != "classic":
        keys, labels = [k for k, _ in LAYOUT_PAGES[layout]], dict(LAYOUT_PAGES[layout])
        if layout in ("pulse", "mix", "macro", "climate", "cycle", "quake", "desk", "grid", "transit", "world", "holiday", "sats", "roads", "fx", "congress", "storms", "league", "wikitop", "nations", "prices", "estate", "refugees", "recalls", "harvest", "meteorites", "cities", "top10", "breaches", "unesco", "pump", "flights", "strikes", "wars", "rescues") and not date:
            sys.exit(f"the {layout} layout needs a date column")
    pid_of = {k: oid("page", k) for k in keys}
    tip_pid = oid("page", "tooltip")

    sl = []
    if date:
        sl.append((date["name"], date["name"], False))
    for d in dims[:3 if date else 4]:
        sl.append((d["name"], d["name"], True))
    sl = sl[:4]
    strip = [d["name"] for d in dims[:4]] if STYLE["top_slicers"] else []          # dropdowns in the header
    side = [d for d in dims[:3]] if STYLE["nav"] == "split" else [d for d in dims[:4]] if STYLE["nav"] == "app" else []        # slicers in the left panel
    top, bot = STYLE["top"], STYLE["bottom"]                  # where the content starts and ends on the 720 grid
    ys, hs = (bot - top) / 644, (bot - top) / 644

    pages = []                    # (id, display name, visuals, page extras)

    def dim_chart(page, dim, meas, pos, z, ttl=None):
        kind = "clusteredColumnChart" if dim["name"] in col_dims else "clusteredBarChart"
        return v_chart(page, kind, table, fld_col(table, dim["name"]), dim["name"], meas, fmts[meas], ttl or f"{meas} by {dim['name']}", *pos, z,
                       sort_by_measure=dim["name"] not in int_dims, tip=tip_pid)

    def new_page(key, heading):
        pid = pid_of[key]
        counter = [0]

        def nz():
            counter[0] += 10
            return counter[0]

        if STYLE["nav"] == "scene":             # the picture of the page holds the title and the tabs: only the words on the tabs are laid over it
            vis, t = [], STYLE.get("tabs")
            for i, k in enumerate(keys):
                active = k == key
                low = t["h"] * 0.42 if STYLE.get("tab_low") else 0
                colour = STYLE["nav_active_text"] if active else STYLE["nav_texts"][i % len(STYLE["nav_texts"])] if STYLE.get("nav_texts") else STYLE.get("nav_alt_text", STYLE["nav_text"]) if i % 2 else STYLE["nav_text"]
                bx, by, bw, bh = STYLE["tab_boxes"][i] if STYLE.get("tab_boxes") else (t["x"] + i * t["dx"], t["y"] + i * t["dy"] + low, t["w"], t["h"] - low)
                vis += v_button(pid, f"nav-{k}", bx, by, bw, bh, 10 + 2 * i, STYLE.get("tab_indent", "") + labels[k], ("page", pid_of[k]), fill=None,
                                text_color=colour, bold=active or STYLE_NAME == "marquee", size=STYLE.get("tab_size", 9 if bw < 100 else 11))
        elif STYLE["nav"] in ("left", "right"):
            x0 = 0 if STYLE["nav"] == "left" else 1280 - NAV_W
            vis = [v_shape(pid, "nav-bg", x0, 0, NAV_W, 720, 1, NAVY),
                   v_textbox(pid, "nav-title", x0 + 14, 18, NAV_W - 24, 56, 2, [(title, {"fontSize": "13pt", "fontWeight": "bold", "color": "#FFFFFF"})])]
            solid_active = STYLE_NAME in ("violet", "bordeaux", "radar", "blueprint")
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", x0 + 12, 96 + i * 44, NAV_W - 24, 36, 10 + 2 * i, labels[k], ("page", pid_of[k]),
                                fill=ACCENT if solid_active and active else (TEAL if active else None),
                                text_color=STYLE["nav_active_text"] if active and solid_active else ("#FFFFFF" if active else STYLE["nav_text"]), bold=active)
            if STYLE_NAME == "radar":           # a radar disc: three rings and a blip at the foot of the rail
                cx = x0 + NAV_W / 2
                for d, col in ((150, "#0A2219"), (104, "#0D2D22"), (58, "#103A2C")):
                    vis.append(v_shape(pid, f"radar-{d}", cx - d / 2, 560 - d / 2, d, d, 4, col, shape="oval"))
                vis.append(v_shape(pid, "radar-dot", cx + 16, 540, 8, 8, 5, TEAL, shape="oval"))
            vis.append(v_textbox(pid, "title", CX, 14, CW, 40, nz() + 100, [(heading, {"fontSize": "20pt", "fontWeight": "bold", "color": INK})], card=STYLE["title_card"]))
        elif STYLE["nav"] == "art":             # a picture page: a lettered title, a column of ink icons for the pages and, on the first page, a mascot and a trail
            first = key == keys[0]
            tw, th = png_size(ASSET_DIR / "title.png") if ASSET_DIR else (1200, 480)
            width = 560 if first else 340
            vis = [v_image(pid, "title", 400 if first else 30, 2 if first else 8, width, round(width * th / tw), 2, "title.png", alt=title)]
            icon_name = STYLE.get("icons", {})
            for i, k in enumerate(keys):
                active = k == key
                y0 = 16 + i * 80
                if active:
                    vis.append(v_shape(pid, f"nav-on-{k}", 1181, y0 - 5, 82, 82, 3, "#E4D8B8", shape="oval"))
                vis.append(v_image(pid, f"nav-{k}", 1186, y0, 72, 72, 10 + 2 * i, f"icon_{icon_name.get(k, k)}.png", ("page", pid_of[k]), alt=labels[k]))
            if first:
                vis.append(v_image(pid, "mascot", 8, 372, 150, 150, 4, "mascot.png"))
                vis.append(v_image(pid, "trail", 780, 236, 340, 92, 4, "trail.png"))
        elif STYLE["nav"] == "bottom":         # slim header on top, the page tabs along the bottom edge
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, 44, 1, NAVY), v_shape(pid, "nav-bg2", 0, 676, 1280, 44, 1, NAVY),
                   v_shape(pid, "nav-rule", 0, 43, 1280, 2, 3, TEAL),
                   v_textbox(pid, "nav-title", 14, 5, 700, 36, 2, [(title, {"fontSize": "14pt", "fontWeight": "bold", "color": TEAL})]),
                   v_textbox(pid, "nav-sub", 760, 9, 506, 30, 4, [(heading if key != "overview" else " ", {"fontSize": "11pt", "color": MUTED})])]
            bw = 128
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 16 + i * (bw + 8), 684, bw, 28, 10 + 2 * i, labels[k], ("page", pid_of[k]),
                                fill=TEAL if active else CARD, text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["nav"] == "float":           # a floating rounded side card with the title and the pages
            vis = [v_shape(pid, "nav-bg", 12, 12, NAV_W, 696, 1, NAVY, radius=26),
                   v_textbox(pid, "nav-title", 26, 30, NAV_W - 28, 100, 2, [(title, {"fontSize": "13pt", "fontWeight": "bold", "color": INK})])]
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 24, 156 + i * 46, NAV_W - 24, 38, 10 + 2 * i, labels[k], ("page", pid_of[k]),
                                fill=CARD if active else None, text_color=INK if active else STYLE["nav_text"], bold=active)
            vis.append(v_textbox(pid, "title", CX, 14, CW, 44, nz() + 100, [(heading, {"fontSize": "20pt", "fontWeight": "bold", "color": INK})]))
        elif STYLE["nav"] == "rail":            # a slim numbered rail, the report title and the page heading above the content
            vis = [v_shape(pid, "nav-bg", 0, 0, NAV_W, 720, 1, NAVY)]
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 8, 20 + i * 48, NAV_W - 16, 38, 10 + 2 * i, f"{i + 1}  {labels[k]}", ("page", pid_of[k]),
                                fill=TEAL if active else None, text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
            vis.append(v_textbox(pid, "nav-title", CX, 6, CW, 24, 2, [(title, {"fontSize": "10pt", "color": MUTED})]))
            vis.append(v_textbox(pid, "title", CX, 26, CW, 42, nz() + 100, [(heading, {"fontSize": "20pt", "fontWeight": "bold", "color": INK})]))
        elif STYLE["nav"] == "dock":            # a big italic title on top and a floating dock with the pages at the bottom
            bw = 104
            total = len(keys) * (bw + 6) - 6
            x0 = (1280 - total) / 2
            vis = [v_textbox(pid, "nav-title", 16, 6, 1100, 48, 2, [(title if key == "overview" else heading, {"fontSize": "22pt", "fontWeight": "bold", "fontStyle": "italic", "color": TEAL})]),
                   v_shape(pid, "nav-dock", x0 - 14, 672, total + 28, 40, 1, NAVY, radius=20)]
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", x0 + i * (bw + 6), 676, bw, 32, 10 + 2 * i, labels[k], ("page", pid_of[k]),
                                fill=TEAL if active else None, text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["nav"] == "split":           # a left panel with the filters, the page tabs across the top of the content
            vis = [v_shape(pid, "nav-bg", 0, 0, NAV_W, 720, 1, NAVY),
                   v_textbox(pid, "nav-title", 14, 14, NAV_W - 24, 64, 2, [(title, {"fontSize": "13pt", "fontWeight": "bold", "color": "#FFFFFF"})])]
            y0 = 92
            for i, d in enumerate(side):
                hh = min(40 + 24 * (d["distinct"] + (1 if d["missing_pct"] > 0 else 0)), 230)
                vis.append(v_slicer(pid, table, d["name"], d["name"], 12, y0, NAV_W - 24, hh, 40 + i, dropdown=False))
                y0 += hh + 8
            bw = (CW - 5 * 6) / len(keys)
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", CX + i * (bw + 6), 10, bw, 30, 10 + 2 * i, labels[k], ("page", pid_of[k]),
                                fill=TEAL if active else CARD, text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["nav"] == "app":             # a title bar, a sidebar with the pages and then the filters as dropdowns
            vis = [v_shape(pid, "app-side", 0, 40, NAV_W, 680, 1, STYLE["side"]), v_shape(pid, "app-bar", 0, 0, 1280, 40, 2, NAVY),
                   v_textbox(pid, "nav-title", 14, 5, 760, 32, 3, [(title, {"fontSize": "13pt", "fontWeight": "bold", "color": "#FFFFFF"})]),
                   v_textbox(pid, "nav-sub", 780, 9, 486, 26, 4, [(heading if key != "overview" else " ", {"fontSize": "10pt", "color": MUTED, "_align": "right"})])]
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 10, 52 + i * 33, NAV_W - 20, 29, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=TEAL if active else None,
                                text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
            y0 = 52 + len(keys) * 33 + 6
            vis.append(v_shape(pid, "nav-rule", 12, y0, NAV_W - 24, 1, 5, EDGE))
            vis.append(v_textbox(pid, "nav-filter", 12, y0 + 6, NAV_W - 24, 24, 6, [("Filter", {"fontSize": "11pt", "fontWeight": "bold", "color": INK})]))
            for j, d in enumerate(side):
                vis.append(v_slicer(pid, table, d["name"], lab(d["name"]).capitalize(), 10, y0 + 34 + j * 56, NAV_W - 20, 52, 40 + j, boxed=True))
        elif STYLE["nav"] == "dash":            # a full-height sidebar with the title and the pages, the page name as a big heading
            vis = [v_shape(pid, "dash-side", 0, 0, NAV_W, 720, 1, STYLE["side"]), v_shape(pid, "dash-edge", NAV_W, 0, 1, 720, 2, EDGE),
                   v_textbox(pid, "nav-title", 14, 16, NAV_W - 24, 84, 3, [(title, {"fontSize": "13pt", "fontWeight": "bold", "color": TEAL})])]
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 10, 116 + i * 40, NAV_W - 20, 32, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=TEAL if active else None,
                                text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
            vis.append(v_textbox(pid, "title", CX, 12, CW, 44, nz() + 100, [(heading, {"fontSize": "22pt", "fontWeight": "bold", "color": INK})]))
        elif STYLE["nav"] == "mini":            # a slim rail with numbered buttons and a tiny caption under each
            vis = [v_shape(pid, "nav-bg", 0, 0, NAV_W, 720, 1, NAVY)]
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 9, 14 + i * 58, NAV_W - 18, 30, 10 + 2 * i, str(i + 1), ("page", pid_of[k]),
                                fill=TEAL if active else None, text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=13)
                vis.append(v_textbox(pid, f"nav-cap-{k}", 2, 46 + i * 58, NAV_W - 4, 16, 11 + 2 * i, [(labels[k], {"fontSize": "7pt", "color": "#FFFFFF" if active else STYLE["nav_text"], "_align": "center"})]))
            vis.append(v_textbox(pid, "nav-title", CX, 6, CW, 24, 2, [(title, {"fontSize": "10pt", "color": MUTED})]))
            vis.append(v_textbox(pid, "title", CX, 26, CW, 42, nz() + 100, [(heading, {"fontSize": "20pt", "fontWeight": "bold", "color": INK})]))
        elif STYLE["header"] == "impact":       # a dark bar with the title and the pages, a night-sky strip under it with stars and a comet
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, 56, 1, NAVY), v_shape(pid, "sky", 0, 56, 1280, 34, 1, "#04060D")]
            for i in range(46):
                sz = 2 if i % 3 else 3
                vis.append(v_shape(pid, f"star-{i}", 8 + (i * 97) % 1240, 60 + (i * 53) % 26, sz, sz, 2, "#8EA0BF" if i % 4 else "#E8EEF9", shape="oval"))
            for j in range(18):
                d = 14 - j * 0.6
                col = "#FFFFFF" if j == 0 else ["#FFD166", "#FFB347", "#FF8A3D", "#E0702A", "#B8581E", "#8A4318"][min(5, (j - 1) // 3)]
                vis.append(v_shape(pid, f"comet-{j}", 1190 - j * 26, 73 - d / 2 + j * 0.4, d, d, 3, col, shape="oval"))
            vis.append(v_textbox(pid, "nav-title", 14, 10, 1280 - len(keys) * 104 - 30, 40, 4, [(title, {"fontSize": "17pt", "fontWeight": "bold", "color": "#FFFFFF"})]))
            bw = 100
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 1272 - (len(keys) - i) * (bw + 4) + 4, 14, bw, 28, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=TEAL if active else CARD,
                                text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["header"] == "stripes":      # a dark bar with the title, the pages and a caption, and one stripe for every year under it, coloured from the data
            cols = STYLE.get("stripes") or ["#9AA7B8"] * 60
            sw_ = 1280 / len(cols)
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, 54, 1, NAVY)]
            for i, col in enumerate(cols):
                vis.append(v_shape(pid, f"stripe-{i}", i * sw_, 54, sw_ + 0.6, 32, 2, col))
            vis.append(v_textbox(pid, "nav-title", 14, 4, 1280 - len(keys) * 104 - 30, 30, 4, [(title, {"fontSize": "16pt", "fontWeight": "bold", "color": "#FFFFFF"})]))
            vis.append(v_textbox(pid, "nav-cap", 14, 32, 700, 20, 5, [("One stripe for every year, 1926 (left) to 2025 (right): blue colder, red warmer than 1961-1990", {"fontSize": "7pt", "color": "#9AA7B8"})]))
            bw = 100
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 1272 - (len(keys) - i) * (bw + 4) + 4, 12, bw, 28, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=TEAL if active else "#2B3646",
                                text_color="#FFFFFF" if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["header"] == "stamp":        # a red-framed stamp box with the title and the pages as small stamps on a dark cover
            tw = 1280 - len(keys) * 108 - 36
            vis = [v_shape(pid, "stamp-frame", 12, 6, tw, 58, 1, TEAL), v_shape(pid, "stamp-paper", 15, 9, tw - 6, 52, 2, CARD),
                   v_textbox(pid, "nav-title", 24, 14, tw - 24, 42, 3, [(title, {"fontSize": "17pt", "fontWeight": "bold", "color": TEAL, "fontFamily": STYLE["font"]})])]
            bw = 102
            for i, k in enumerate(keys):
                active = k == key
                bx = 1272 - (len(keys) - i) * (bw + 6) + 6
                vis.append(v_shape(pid, f"stamp-{k}-f", bx, 16, bw, 34, 4 + i, TEAL if active else EDGE))
                vis.append(v_shape(pid, f"stamp-{k}-p", bx + 2, 18, bw - 4, 30, 5 + i, TEAL if active else CARD))
                vis += v_button(pid, f"nav-{k}", bx, 18, bw, 30, 20 + 2 * i, labels[k].upper(), ("page", pid_of[k]), fill=None, text_color="#FFFFFF" if active else INK, bold=active, size=9)
        elif STYLE["header"] == "label":        # a food label: a heavy title, a thick rule and a thin one, the pages as a row of plain words
            vis = [v_textbox(pid, "nav-title", 14, 2, 1252, 46, 2, [(title, {"fontSize": "24pt", "fontWeight": "bold", "color": INK, "fontFamily": STYLE["font"]})]),
                   v_shape(pid, "nav-thick", 16, 50, 1248, 8, 3, INK), v_shape(pid, "nav-thin", 16, 62, 1248, 2, 3, INK)]
            bw = 118
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 16 + i * (bw + 4), 68, bw, 26, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=INK if active else None, text_color="#FFFFFF" if active else INK, bold=True, size=10)
        elif STYLE["header"] == "furrows":      # a wheat-coloured bar, the title in green, the pages as green buttons and three furrows of soil under the bar
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, 62, 1, NAVY)]
            for i, col in enumerate(("#8B5E34", "#A9743F", "#6F4A28")):
                vis.append(v_shape(pid, f"furrow-{i}", 0, 62 + i * 8, 1280, 8, 2, col))
            vis.append(v_textbox(pid, "nav-title", 14, 10, 1280 - len(keys) * 104 - 30, 40, 4, [(title, {"fontSize": "17pt", "fontWeight": "bold", "color": TEAL})]))
            bw = 100
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 1272 - (len(keys) - i) * (bw + 4) + 4, 16, bw, 28, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=TEAL if active else CARD,
                                text_color="#FFFFFF" if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["header"] == "receipt":      # a till roll: a paper strip with the title in capitals, the pages numbered like items and a dashed rule below
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, 78, 1, NAVY),
                   v_textbox(pid, "nav-title", 14, 4, 1252, 30, 2, [(title.upper(), {"fontSize": "14pt", "fontWeight": "bold", "color": INK, "fontFamily": STYLE["font"]})]),
                   v_textbox(pid, "nav-dash", 14, 62, 1252, 16, 3, [("- " * 118, {"fontSize": "8pt", "color": MUTED, "fontFamily": STYLE["font"]})])]
            bw = 120
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 14 + i * (bw + 6), 34, bw, 26, 10 + 2 * i, f"{i + 1:02d} {labels[k].upper()}", ("page", pid_of[k]), fill=TEAL if active else None,
                                text_color="#FFFFFF" if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["header"] == "skyline":      # a sky-blue bar, two rows of buildings along its foot, the title and the pages above them
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, 78, 1, NAVY)]
            back = [30, 18, 26, 34, 14, 28, 22, 36, 16, 30, 24, 12, 32, 20, 28, 16, 34, 24, 18, 30]
            front = [14, 22, 10, 18, 26, 12, 20, 16, 24, 10, 22, 14]
            x0 = 6
            for i in range(30):
                bwid, bh = 38 + (i * 7) % 22, back[i % len(back)]
                vis.append(v_shape(pid, f"bld-b{i}", x0, 78 - bh, bwid, bh, 2, "#B9D4E6"))
                x0 += bwid + 2
                if x0 > 1280:
                    break
            x0 = 20
            for i in range(30):
                bwid, bh = 30 + (i * 11) % 26, front[i % len(front)]
                vis.append(v_shape(pid, f"bld-f{i}", x0, 78 - bh, bwid, bh, 3, TEAL))
                x0 += bwid + 12
                if x0 > 1280:
                    break
            vis.append(v_textbox(pid, "nav-title", 14, 6, 1280 - len(keys) * 104 - 30, 36, 4, [(title, {"fontSize": "16pt", "fontWeight": "bold", "color": TEAL})]))
            bw = 100
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 1272 - (len(keys) - i) * (bw + 4) + 4, 12, bw, 28, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=ACCENT if active else CARD,
                                text_color="#FFFFFF" if active else TEAL, bold=active, size=10)
        elif STYLE["header"] == "hazard":       # a near-black bar with a caution-tape strip of yellow and black blocks under it
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, 64, 1, NAVY)]
            for i in range(64):
                vis.append(v_shape(pid, f"tape-{i}", i * 20, 64, 20, 10, 2, TEAL if i % 2 == 0 else "#0E1114"))
            vis.append(v_textbox(pid, "nav-title", 14, 12, 1280 - len(keys) * 104 - 30, 40, 4, [(title, {"fontSize": "17pt", "fontWeight": "bold", "color": "#FFFFFF"})]))
            bw = 100
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 1272 - (len(keys) - i) * (bw + 4) + 4, 18, bw, 28, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=TEAL if active else CARD,
                                text_color=NAVY if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["header"] == "plaque":       # a serif title on the left, the pages in small capitals on the right, a double gold rule below
            vis = [v_textbox(pid, "nav-title", 12, 8, 560, 46, 2, [(title, {"fontSize": "20pt", "fontWeight": "bold", "color": TEAL, "fontFamily": STYLE["font"]})]),
                   v_shape(pid, "nav-r1", 16, 58, 1248, 2, 3, TEAL), v_shape(pid, "nav-r2", 16, 63, 1248, 1, 3, EDGE)]
            bw = 96
            for i, k in enumerate(keys):
                active = k == key
                x0 = 1264 - (len(keys) - i) * (bw + 2) + 2
                vis += v_button(pid, f"nav-{k}", x0, 22, bw, 26, 10 + 2 * i, labels[k].upper(), ("page", pid_of[k]), fill=None,
                                text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=9)
                if active:
                    vis.append(v_shape(pid, "nav-under", x0 + 14, 47, bw - 28, 2, 50, TEAL))
        elif STYLE["header"] == "orbit":        # a glowing sun and the title, then an orbit line with one dot for every page and its name below
            n = len(keys)
            step = 1248 / n
            vis = [v_shape(pid, "nav-halo", 14, 6, 52, 52, 1, "#4A2A0E", shape="oval"), v_shape(pid, "nav-sun", 23, 15, 34, 34, 2, TEAL, shape="oval"),
                   v_textbox(pid, "nav-title", 76, 10, 1100, 44, 3, [(title, {"fontSize": "20pt", "fontWeight": "bold", "color": INK})]),
                   v_shape(pid, "nav-orbit", 16, 68, 1248, 3, 4, STYLE.get("orbit", EDGE))]
            for i, k in enumerate(keys):
                active = k == key
                cx = 16 + (i + 0.5) * step
                d = 18 if active else 10
                vis.append(v_shape(pid, f"nav-dot-{k}", cx - d / 2, 69.5 - d / 2, d, d, 20 + i, ACCENT if active else MUTED, shape="oval"))
                vis += v_button(pid, f"nav-{k}", cx - step / 2 + 2, 80, step - 4, 22, 30 + 2 * i, labels[k], ("page", pid_of[k]), fill=None,
                                text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["header"] == "ledger":       # a title, then the pages as filled tabs sitting on a thick rule
            vis = [v_textbox(pid, "nav-title", 12, 6, 1240, 40, 2, [(title, {"fontSize": "20pt", "fontWeight": "bold", "color": NAVY})]), v_shape(pid, "nav-rule", 16, 73, 1248, 4, 3, TEAL)]
            bw = 112
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 16 + i * (bw + 4), 47, bw, 26, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=TEAL if active else EDGE,
                                text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["header"] == "studs":        # a yellow bar with a row of studs along the top, the title in black and the pages as red and white blocks
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, 60, 1, NAVY)]
            for i in range(42):
                vis.append(v_shape(pid, f"stud-{i}", 12 + i * 30, 3, 12, 12, 2, "#E6B800", shape="oval"))
            vis.append(v_textbox(pid, "nav-title", 12, 16, 1280 - len(keys) * 100 - 30, 40, 3, [(title, {"fontSize": "17pt", "fontWeight": "bold", "color": INK})]))
            bw = 96
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 1272 - (len(keys) - i) * (bw + 4) + 4, 24, bw, 28, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=TEAL if active else "#FFFFFF",
                                text_color="#FFFFFF" if active else INK, bold=active, size=10)
        elif STYLE["header"] == "lane":         # a tarmac bar with a dashed yellow centre line, the title in white and the pages as road signs
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, 64, 1, NAVY)]
            for i in range(32):
                vis.append(v_shape(pid, f"dash-{i}", 10 + i * 40, 56, 24, 4, 2, TEAL))
            vis.append(v_textbox(pid, "nav-title", 14, 8, 1280 - len(keys) * 104 - 40, 40, 3, [(title, {"fontSize": "17pt", "fontWeight": "bold", "color": "#FFFFFF"})]))
            bw = 100
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 1272 - (len(keys) - i) * (bw + 4) + 4, 14, bw, 30, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=TEAL if active else ACCENT,
                                text_color=INK if active else "#FFFFFF", bold=active, size=10)
        elif STYLE["header"] == "stars":        # a navy bar with a row of stars and a red rule, the title in a serif face and the pages as buttons
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, 64, 1, NAVY), v_shape(pid, "nav-rule", 0, 64, 1280, 4, 2, TEAL),
                   v_textbox(pid, "nav-stars", 14, 1, 1252, 16, 3, [("\u2605 " * 80, {"fontSize": "7pt", "color": ACCENT})]),
                   v_textbox(pid, "nav-title", 14, 16, 1280 - len(keys) * 100 - 40, 40, 4, [(title, {"fontSize": "17pt", "fontWeight": "bold", "color": "#FFFFFF", "fontFamily": STYLE["font"]})])]
            bw = 96
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 1272 - (len(keys) - i) * (bw + 4) + 4, 24, bw, 28, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=TEAL if active else "#2B467F",
                                text_color="#FFFFFF", bold=active, size=10)
        elif STYLE["header"] == "pitch":        # a bar of mown stripes with a white touchline, the pages as white boards and a yellow card for the open page
            vis = [v_shape(pid, f"stripe-{i}", i * 80, 0, 80, 64, 1, NAVY if i % 2 == 0 else "#13683A") for i in range(16)]
            vis.append(v_shape(pid, "touchline", 0, 61, 1280, 3, 2, "#FFFFFF"))
            vis.append(v_textbox(pid, "nav-title", 14, 12, 1280 - len(keys) * 100 - 40, 40, 4, [(title, {"fontSize": "17pt", "fontWeight": "bold", "color": "#FFFFFF"})]))
            bw = 96
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 1272 - (len(keys) - i) * (bw + 4) + 4, 16, bw, 28, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=TEAL if active else "#FFFFFF",
                                text_color=INK, bold=active, size=10)
        elif STYLE["header"] == "pillbar":      # a title on the left and the pages inside a rounded pill on the right
            bw = 88
            total = len(keys) * bw + 8
            x0 = 1264 - total
            vis = [v_textbox(pid, "nav-title", 12, 10, x0 - 24, 46, 2, [(title, {"fontSize": "20pt", "fontWeight": "bold", "color": INK})]),
                   v_shape(pid, "nav-pill", x0, 16, total, 36, 3, CARD, border=True, radius=60)]
            for i, k in enumerate(keys):
                active = k == key
                bx = x0 + 4 + i * bw
                if active:
                    vis.append(v_shape(pid, f"nav-on-{k}", bx, 19, bw, 30, 5, TEAL, radius=60))
                vis += v_button(pid, f"nav-{k}", bx, 19, bw, 30, 10 + 2 * i, labels[k], ("page", pid_of[k]), fill=None,
                                text_color="#FFFFFF" if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["header"] == "bullets":      # a black bar with the title and one coloured bullet for every page, the name under it
            n = len(keys)
            step = 96
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, 56, 1, NAVY), v_textbox(pid, "nav-title", 14, 8, 1280 - n * step - 30, 40, 2, [(title, {"fontSize": "15pt", "fontWeight": "bold", "color": "#FFFFFF"})])]
            for i, k in enumerate(keys):
                active = k == key
                cx = 1272 - (n - i - 0.5) * step
                col = STYLE["series"][i % len(STYLE["series"])]
                d = 28 if active else 22
                vis.append(v_shape(pid, f"nav-dot-{k}", cx - d / 2, 18 - d / 2, d, d, 4 + i, col, shape="oval"))
                vis += v_button(pid, f"nav-n-{k}", cx - d / 2, 18 - d / 2, d, d, 30 + 2 * i, str(i + 1), ("page", pid_of[k]), fill=None, text_color="#FFFFFF", bold=True, size=9)
                vis += v_button(pid, f"nav-{k}", cx - step / 2 + 2, 34, step - 4, 18, 50 + 2 * i, labels[k], ("page", pid_of[k]), fill=None,
                                text_color="#FFFFFF" if active else STYLE["nav_text"], bold=active, size=8)
        elif STYLE["header"] == "center":       # a centred light title, centred tabs with an underline and a hairline
            vis = [v_textbox(pid, "nav-title", 16, 8, 1248, 46, 2, [(title, {"fontSize": "24pt", "color": INK, "fontFamily": "Segoe UI Light", "_align": "center"})]),
                   v_shape(pid, "nav-rule", 16, 88, 1248, 1, 3, EDGE)]
            bw = 128
            x0 = (1280 - (len(keys) * (bw + 4) - 4)) / 2
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", x0 + i * (bw + 4), 58, bw, 26, 10 + 2 * i, labels[k], ("page", pid_of[k]),
                                fill=None, text_color=INK if active else MUTED, bold=active, size=11)
                if active:
                    vis.append(v_shape(pid, "nav-under", x0 + i * (bw + 4) + 16, 85, bw - 32, 3, 50, TEAL))
        elif STYLE["header"] == "masthead":     # a newspaper masthead: a serif title between double rules, small-caps sections
            vis = [v_shape(pid, "nav-r1", 16, 6, 1248, 4, 3, INK), v_shape(pid, "nav-r2", 16, 12, 1248, 1, 3, INK),
                   v_textbox(pid, "nav-title", 16, 14, 1248, 58, 2, [(title, {"fontSize": "28pt", "fontWeight": "bold", "color": INK, "_align": "center"})]),
                   v_shape(pid, "nav-r3", 16, 78, 1248, 1, 3, INK)]
            bw = 150
            x0 = (1280 - (len(keys) * (bw + 4) - 4)) / 2
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", x0 + i * (bw + 4), 84, bw, 24, 10 + 2 * i, labels[k].upper(), ("page", pid_of[k]),
                                fill=None, text_color=TEAL if active else INK, bold=active, size=10)
            vis += [v_shape(pid, "nav-r4", 16, 112, 1248, 1, 3, INK), v_shape(pid, "nav-r5", 16, 116, 1248, 3, 3, INK)]
        elif STYLE["header"] == "terminal":     # a thin black bar with an amber title and function-key tabs
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, 28, 1, NAVY), v_shape(pid, "nav-rule", 0, 28, 1280, 2, 3, TEAL),
                   v_textbox(pid, "nav-title", 8, 3, 620, 22, 2, [(title.upper(), {"fontSize": "10pt", "fontWeight": "bold", "color": TEAL})])]
            bw = 108
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 1280 - 8 - (len(keys) - i) * (bw + 4) + 4, 3, bw, 22, 10 + 2 * i, f"F{i + 1} {labels[k].upper()}", ("page", pid_of[k]),
                                fill=TEAL if active else None, text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=8)
        elif STYLE["header"] == "card":         # a floating header card with the title and round pills
            vis = [v_shape(pid, "nav-bg", 16, 10, 1248, 54, 1, CARD, border=True, radius=14),
                   v_textbox(pid, "nav-title", 30, 18, 520, 40, 2, [(title, {"fontSize": "15pt", "fontWeight": "bold", "color": INK})])]
            bw = 96
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 1264 - 12 - (len(keys) - i) * (bw + 6) + 6, 22, bw, 30, 10 + 2 * i, labels[k], ("page", pid_of[k]),
                                fill=TEAL if active else None, text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["header"] == "chips":        # a big title, numbered chips on the right and a thin rule
            vis = [v_textbox(pid, "nav-title", 14, 8, 640, 46, 2, [(title, {"fontSize": "17pt", "fontWeight": "bold", "color": INK})]),
                   v_shape(pid, "nav-rule", 16, 58, 1248, 2, 3, EDGE)]
            bw = 108
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 1264 - (len(keys) - i) * (bw + 6) + 6, 16, bw, 28, 10 + 2 * i, f"{i + 1}  {labels[k]}", ("page", pid_of[k]),
                                fill=TEAL if active else CARD, text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
        elif STYLE["header"] == "editorial":    # a serif headline, a heavy rule, text tabs with an underline
            vis = [v_textbox(pid, "nav-title", 12, 8, 900, 48, 2, [(title, {"fontSize": "24pt", "fontWeight": "bold", "color": INK, "fontFamily": STYLE["font"]})]),
                   v_shape(pid, "nav-rule", 16, 64, 1248, 3, 3, INK)]
            bw = 118
            for i, k in enumerate(keys):
                active = k == key
                vis += v_button(pid, f"nav-{k}", 16 + i * (bw + 6), 74, bw, 28, 10 + 2 * i, labels[k], ("page", pid_of[k]),
                                fill=None, text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=11)
                if active:
                    vis.append(v_shape(pid, "nav-under", 16 + i * (bw + 6) + 10, 101, bw - 20, 3, 50, ACCENT))
        else:
            hh = 56 if STYLE["header"] == "strip" else 52
            vis = [v_shape(pid, "nav-bg", 0, 0, 1280, hh, 1, NAVY),
                   v_textbox(pid, "nav-title", 14, 8 if STYLE["header"] == "strip" else 10, 300 if STYLE["header"] == "strip" else 330, 40, 2,
                             [(title, {"fontSize": "14pt", "fontWeight": "bold", "color": INK if STYLE["header"] == "strip" else TEAL})])]
            if STYLE["header"] == "strip":         # tabs in a row under the header, dropdown filters in the header
                bw = 112
                for i, k in enumerate(keys):
                    active = k == key
                    vis += v_button(pid, f"nav-{k}", 16 + i * (bw + 6), 64, bw, 30, 10 + 2 * i, labels[k], ("page", pid_of[k]),
                                    fill=TEAL if active else CARD, text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
                sw = (1280 - 330 - 16 - 3 * 10) / 4
                for i, dn in enumerate(strip):
                    vis.append(v_slicer(pid, table, dn, dn, 330 + i * (sw + 10), 4, sw, 50, 40 + i, boxed=True))
            else:                                  # title and tabs share one bar
                bw = min(116, (1280 - 360 - 16) / len(keys) - 6)
                for i, k in enumerate(keys):
                    active = k == key
                    vis += v_button(pid, f"nav-{k}", 360 + i * (bw + 6), 11, bw, 30, 10 + 2 * i, labels[k], ("page", pid_of[k]),
                                    fill=TEAL if active else CARD, text_color=STYLE["nav_active_text"] if active else STYLE["nav_text"], bold=active, size=10)
        pages.append((pid, labels[key], vis))
        return pid, vis, nz

    def g(x, y, w, h):
        return (CX + x, round(top + (y - 64) * ys, 1), w, round(h * hs, 1))

    if layout != "classic":
        gap_ = 12
        mw_ = round(CW * 0.61)
        ctx = SimpleNamespace(table=table, fmts=fmts, title=title, date=date, rows_name=rows_name, new_page=new_page, g=g, tip=tip_pid, gap=gap_, main_w=mw_, side_w=CW - mw_ - gap_,
                              trend_f=fld_col(table, "Month") if date else None, insights=[x.partition("|")[::2] for x in (insights or [])],
                              d=lambda i: dims[min(i, len(dims) - 1)]["name"], m=lambda i: heads[i] if i < len(heads) else rows_name)
        LAYOUTS[layout](ctx)
    else:
        # ---- 1. Overview (F pattern: KPIs on top, the main trend wide on the left, details below)
        pid, vis, nz = new_page("overview", title)
        cards = [rows_name] + heads[:4]
        gap = 12
        cw = (CW - gap * (len(cards) - 1)) / len(cards)
        trend_f = fld_col(table, "Month") if date else None
        for i, name in enumerate(cards):
            pos = g(i * (cw + gap), 64, cw, 110)
            if date and name in heads[:3]:
                z = nz()
                nz(); nz()
                vis += v_kpi(pid, table, name, fmts[name], trend_f, "Month", *pos, z)
            else:
                vis.append(v_card(pid, table, name, fmts[name], *pos, nz()))
        main_w = round(CW * 0.61)
        side_w = CW - main_w - gap
        small = [d for d in dims if d["distinct"] <= 6]
        if date:
            vis.append(v_chart(pid, "lineChart", table, trend_f, "Month", m1, fmts[m1], f"{m1} by month", *g(0, 186, main_w, 232), nz(), sort_by_measure=False, tip=tip_pid))
        elif dims:
            vis.append(dim_chart(pid, dims[0], m1, g(0, 186, main_w, 232), nz()))
        used = {dims[0]["name"]} if (dims and not date) else set()
        if small:
            d = next((x for x in small if x["name"] not in used), small[0])
            vis.append(v_chart(pid, "donutChart", table, fld_col(table, d["name"]), d["name"], rows_name, fmts[rows_name], f"Share of rows by {d['name']}",
                               *g(main_w + gap, 186, side_w, 232), nz(), tip=tip_pid))
            used.add(d["name"])
        rest = [d for d in dims if d["name"] not in used]
        if rest:
            vis.append(dim_chart(pid, rest[0], m2 if m2 != m1 or len(heads) < 2 else m1, g(0, 430, side_w, 278), nz()))
        if len(rest) > 1:
            vis.append(dim_chart(pid, rest[1], m1, g(side_w + gap, 430, main_w, 278), nz()))

        # ---- 2. Breakdown: the main measure by each category, sizes varied
        if "breakdown" in keys:
            pid, vis, nz = new_page("breakdown", f"{m1} by category")
            slots = [g(0, 64, main_w, 296), g(main_w + gap, 64, side_w, 296), g(0, 372, side_w, 336), g(side_w + gap, 372, main_w, 336)]
            for slot, d in zip(slots, dims[:4]):
                vis.append(dim_chart(pid, d, m1, slot, nz()))

        # ---- 3. Compare
        if "compare" in keys:
            pid, vis, nz = new_page("compare", "Compare categories")
            cat = next((d for d in dims if 4 <= d["distinct"] <= 40), dims[0])
            vis.append(v_scatter(pid, table, fld_col(table, cat["name"]), cat["name"], m2, m1, rows_name, fmts, f"{m1} against {m2} by {cat['name']}",
                                 *g(0, 64, main_w, 296), nz(), tip=tip_pid))
            tm = dims[1] if len(dims) > 1 else dims[0]
            vis.append(v_treemap(pid, table, fld_col(table, tm["name"]), tm["name"], rows_name, fmts[rows_name], f"Rows by {tm['name']}",
                                 *g(main_w + gap, 64, side_w, 296), nz(), tip=tip_pid))
            other = [d for d in dims if d is not tm and d is not cat] or [d for d in dims if d is not tm] or dims
            slots = [g(0, 372, side_w, 336), g(side_w + gap, 372, main_w, 336)]
            for i, slot in enumerate(slots):
                vis.append(dim_chart(pid, other[i % len(other)], [m2, m3][i], slot, nz()))

        # ---- 4. Trends
        if "trends" in keys:
            pid, vis, nz = new_page("trends", "Trends over time")
            trend_measures = (list(heads[:3]) + [rows_name])[:4]
            slots = [g(0, 64, main_w, 296), g(main_w + gap, 64, side_w, 296), g(0, 372, side_w, 336), g(side_w + gap, 372, main_w, 336)]
            for slot, meas in zip(slots, trend_measures):
                kind = "areaChart" if meas == rows_name else "lineChart"
                vis.append(v_chart(pid, kind, table, trend_f, "Month", meas, fmts[meas], f"{meas} by month", *slot, nz(), sort_by_measure=False, tip=tip_pid))

        # ---- 5. Matrix: a sorted bar instead of a table first, then the matrices
        if "matrix" in keys:
            pid, vis, nz = new_page("matrix", "Measures in a table")
            mm = heads[:4] if heads else [rows_name]
            vis.append(dim_chart(pid, dims[0], m1, g(0, 64, side_w, 644), nz()))
            vis.append(v_matrix(pid, table, [dims[0]["name"]], [], [rows_name] + mm[:4], fmts, f"Measures by {dims[0]['name']}", *g(side_w + gap, 64, main_w, 296), nz()))
            if len(dims) > 1:
                vis.append(v_matrix(pid, table, [dims[0]["name"]], [dims[1]["name"]], [m1], fmts, f"{m1} by {dims[0]['name']} and {dims[1]['name']}",
                                    *g(side_w + gap, 372, main_w, 336), nz()))
            else:
                vis.append(v_table(pid, table, [dims[0]["name"]], mm[:3], "Summary", *g(side_w + gap, 372, main_w, 336), nz()))

    # ---- 6. Details
    pid, vis, nz = new_page("details", "Details")
    shown = [c["name"] for c in cols if c["kind"] != "empty"][:14]
    vis.append(v_table(pid, table, shown, [rows_name], "Rows", *(STYLE.get("body") or g(0, 64, CW, 644)), nz()))

    # ---- 7. About
    pid = pid_of["about"]
    pid, vis, nz = new_page("about", "About this report")
    body, head = {"fontSize": "13pt", "color": INK}, {"fontSize": "15pt", "fontWeight": "bold", "color": INK}
    runs = [(about or f"A report built from a table of {len(cols)} columns.", body), ("", None), ("How to use it", head),
            ("Open the Filters pane on the right (the funnel tab) to filter by category or date; the selection applies to every page. Click a bar, a slice or a point to cross-filter the other charts, "
             "and hover over one to see a small summary card.", body)]
    if source:
        runs += [("", None), ("Data source", head), (source, body)]
    runs += [("", None), ("Measures", head)]
    runs += [(f"{m[0]} = {m[1]}", body) for m in measures if m[3] in ("rows", "custom")]
    vis.append(v_textbox(pid, "about", *(STYLE.get("body") or g(0, 64, CW, 644)), nz(), runs, card=True))
    if STYLE.get("scene"):
        vis[-1]["visual"]["visualContainerObjects"]["padding"] = [{"properties": {k: num(18) for k in ("top", "left", "right", "bottom")}}]

    # ---- tooltip page (320 x 240): the three main measures for whatever the mouse is over
    tip_vis = []
    for i, name in enumerate([m1, m2, m3] if len({m1, m2, m3}) == 3 else list(dict.fromkeys([rows_name, m1, m2]))[:3]):
        tip_vis.append(container(tip_pid, f"tip-{i}", 12, 12 + i * 76, 296, 68, 10 + i, {
            "visualType": "cardVisual",
            "query": {"queryState": {"Data": {"projections": [proj(fld_meas(table, name), table, name, fmts[name])]}}},
            "visualContainerObjects": card_objects(), "drillFilterOtherVisuals": True}, scale=1))

    files = {
        "version.json": {"$schema": f"{SCHEMA}/versionMetadata/{V_VERSION}/schema.json", "version": "2.0.0"},
        "pages/pages.json": {"$schema": f"{SCHEMA}/pagesMetadata/{V_PAGES}/schema.json", "pageOrder": [p[0] for p in pages] + [tip_pid], "activePageName": pages[0][0]},
    }
    key_of = {v: k for k, v in pid_of.items()}
    for pid, pname, visuals in pages:
        files[f"pages/{pid}/page.json"] = {"$schema": f"{SCHEMA}/page/{V_PAGE}/schema.json", "name": pid, "displayName": pname,
                                           "displayOption": "FitToPage", "height": PAGE_H, "width": PAGE_W, **({"objects": page_background("paper.jpg")} if STYLE.get("art") else {"objects": page_background(f"scene_{key_of[pid]}.jpg")} if STYLE.get("scene") else {})}
        for v in visuals:
            files[f"pages/{pid}/visuals/{v['name']}/visual.json"] = v
    files[f"pages/{tip_pid}/page.json"] = {"$schema": f"{SCHEMA}/page/{V_PAGE}/schema.json", "name": tip_pid, "displayName": "Tooltip", "displayOption": "ActualSize",
                                           "height": 240, "width": 320, "type": "Tooltip", "visibility": "HiddenInViewMode",
                                           "pageBinding": {"name": oid("binding", "tooltip"), "type": "Tooltip"},
                                           "objects": {"pageSize": [{"properties": {"pageSizeTypes": tx("Tooltip"), "pageSizeWidth": num(320), "pageSizeHeight": num(240)}}]}}
    for v in tip_vis:
        files[f"pages/{tip_pid}/visuals/{v['name']}/visual.json"] = v
    report_filters = []
    for col, label, dd in sl:
        if col in strip or col in [d["name"] for d in side]:
            continue            # already a slicer in the header or the side panel
        f = {"name": oid("report-filter", col), "field": fld_col(table, col), "type": "Categorical" if dd else "Advanced", "howCreated": "User"}
        report_filters.append(f)
    return files, theme_json(), report_filters


def find_base_theme():
    """Find the newest base theme file that Power BI Desktop ships with (it is copied into the report)."""
    roots = [Path("C:/Program Files/Microsoft Power BI Desktop")]
    try:        # the Microsoft Store version lives in a folder that cannot be listed, so ask Windows for its path
        out = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-AppxPackage Microsoft.MicrosoftPowerBIDesktop).InstallLocation"],
                             capture_output=True, text=True, timeout=60).stdout.strip()
        if out:
            roots.insert(0, Path(out))
    except (OSError, subprocess.SubprocessError):
        pass
    best = None
    for root in roots:
        try:
            for f in root.glob("**/sharedresources/BaseThemes/Fluent2-CY*.json"):
                if best is None or f.name > best.name:
                    best = f
        except (PermissionError, OSError):
            continue
    return best


def report_json(theme_name, filters=()):
    ver = IMPORT_VERSIONS
    return {"$schema": f"{SCHEMA}/report/{V_REPORT}/schema.json",
            "themeCollection": {"baseTheme": {"name": theme_name, "reportVersionAtImport": ver, "type": "SharedResources"},
                                "customTheme": {"name": CUSTOM_THEME, "reportVersionAtImport": ver, "type": "RegisteredResources"}},
            **({"filterConfig": {"filters": list(filters)}} if filters else {}),
            "objects": {"section": [{"properties": {"verticalAlignment": literal("Top")}}],
                        "outspacePane": [{"properties": {"expanded": {"expr": {"Literal": {"Value": "false"}}}}}]},
            "resourcePackages": [{"name": "SharedResources", "type": "SharedResources",
                                  "items": [{"name": theme_name, "path": f"BaseThemes/{theme_name}.json", "type": "BaseTheme"}]},
                                 {"name": "RegisteredResources", "type": "RegisteredResources",
                                  "items": [{"name": CUSTOM_THEME, "path": CUSTOM_THEME, "type": "CustomTheme"}] + [{"name": n, "path": n, "type": "Image"} for n in IMAGES]}],
            "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True,
                         "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}}


# ------------------------------------------------------------------ main
def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("data")
    ap.add_argument("--name", help="project name (default: file name)")
    ap.add_argument("--out", default="out")
    ap.add_argument("--title", help="report title")
    ap.add_argument("--sheet", help="Excel sheet name")
    ap.add_argument("--date", help="column to use as the date")
    ap.add_argument("--metrics", help="comma-separated numeric columns to build measures for")
    ap.add_argument("--dims", help="comma-separated categorical columns to use as slicers and chart axes")
    ap.add_argument("--culture", default="en-US")
    ap.add_argument("--stripes", help="a text file with comma-separated hex colours, one for every year, for the header of the warming style")
    ap.add_argument("--board", help='numbers for the price board of the station style, "label=1.74,..." (three), and a note after a "|"')
    ap.add_argument("--assets", help="a folder with the pictures of a picture style (paper.jpg, title.png, icon_*.png, mascot.png, trail.png: see pbiart_atlas.py)")
    ap.add_argument("--geo", help='geographic columns for map visuals, "Column=Category,...": for example "State=StateOrProvince,Lat=Latitude,Lon=Longitude"')
    ap.add_argument("--rows-name", default="Rows", help="name of the row-count measure, for example Patients or Wines")
    ap.add_argument("--style", choices=sorted(STYLES), default="clean",
                    help="look of the report: scene styles with drawn pages: marquee (cinema front), dossier (case file), gambit (chessboard), heritage (aqueduct), station (petrol station, see --board), departures (split-flap board); ember (night sky with a comet), warming (stripes of the years in the header, see --stripes), passport (dark green cover, cream cards, a red stamp box), label (white and black with heavy rules), field (wheat header with furrows), receipt (till roll, monospace, dashed rule), skyline (sky-blue header with buildings), voltage (near-black with a caution-tape strip), wiki (white, grey sidebar, blue links), sunrise (cream, orange header with dropdown filters), vintage (aged paper, ink icons, a lettered title, needs --assets), capitol (parchment, navy bar with stars), cyclone (deep sea blue, floating menu), pitch (mown stripes, yellow card), blueprint (drawing-board blue, orange menu), tarmac (a bar with a yellow centre line, road-sign tabs), bank (mint paper, green bars, gold, tabs at the bottom), atlas (UN blue, tabs on a rule), riviera (sand and teal with a filter panel), brick (yellow bar with studs), meadow (cream and forest green, pages in a pill), radar (green-black with a radar disc), loop (black bar with line-coloured bullets), helpdesk (navy web app with sidebar filters), orchid (dark indigo dashboard), lilac (light lavender dashboard), laurel (black and gold, serif title), solar (indigo with a sun and an orbit of pages), basalt (light with a slim numbered rail), frost (airy ice blue, centred title), pastel (pink and lavender, floating side card), newsprint (a front page in black and red), storm (slate with a numbered rail), terminal (amber on black), garage (cream with a bottom dock),  clean (light, left menu), midnight (dark blue, filters in the header), sunset (brown and orange, tabs on top), "
                         "violet (purple, left menu), neon (black with cyan, tabs at the bottom), paper (cream, serif headline), bordeaux (burgundy rail on the right)")
    ap.add_argument("--layout", choices=["classic", "pulse", "flow", "lab", "board", "story", "mix", "atlas", "macro", "catalog", "climate", "pyramid", "bump", "people", "cycle", "quake", "desk", "market", "grid", "nutri", "orbits", "transit", "world", "holiday", "bricks", "sats", "roads", "fx", "congress", "storms", "league", "planets", "wikitop", "nations", "prices", "estate", "plants", "refugees", "recalls", "harvest", "meteorites", "cities", "top10", "breaches", "chess", "unesco", "pump", "flights", "dogs", "strikes", "wars", "rescues", "climbs", "trees", "spec"], default="classic",
                    help="which pages and charts: classic (bars, donut, scatter, matrices), pulse (time series: combo, heat map, stacked area, gauge), "
                         "flow (categories: funnel, ribbon, waterfall, 100%% stacked), lab (numeric columns: gauge, small multiples, scatter by group), "
                         "board (a ranked table with data bars, actual against target), story (insight cards beside the charts), mix (stacked columns and bars, air-quality bands), "
                         "climate (warming stripes, a day-by-month heat map, extremes), pyramid (age pyramids, a tile map, generations), bump (rank-over-time chart and a rank table), "
                         "people (laureates: ages, women, places, shared prizes), cycle (a monthly series split into cycles: one line per cycle, cycle-by-year heat map), "
                         "quake (a dot map of grid cells, a log-scale magnitude chart, depth classes, regions), "
                         "desk (service-desk tickets: KPI tiles with sparklines, donuts, top lists, a day-by-hour heat map), market (a rental market: map of cells, prices, hosts), "
                         "grid (a power grid: generation mix, carbon intensity by month and hour), "
                         "nutri (a food composition table: macros, rankings, minerals), orbits (near-Earth objects: orbit space, sizes, discoveries), transit (a rail system: recovery, stations, lines), "
                         "world (country demography with a play-axis bubble chart), holiday (tourism seasons and the COVID dip), bricks (a set catalogue: themes, sizes, giants), "
                         "sats (a satellite catalogue: orbits, constellations, countries), roads (road collisions: time, conditions, speed, places), fx (exchange rates: strength, volatility, lifespans), "
                         "wikitop (the most viewed articles of an encyclopedia: traffic, stars, evergreens, calendar), nations (countries over time: wealth, a play-axis bubble chart, internet, electricity, carbon), prices (inflation by country and category: a country-by-year heat map, the basket, the 2022 shock), estate (house prices by area and month: nations, regions, home types, buyers, local authorities, booms and busts), plants (power plants: a world map of cells, fuels, countries, age, giants), refugees (forced displacement: origins, hosts, flows between regions, people inside their own country and returns), recalls (food recalls: reasons, foods, a state tile map, how fast firms act), harvest (crops and livestock: staples and yields, producers, regions, growth since 1961), meteorites (a world map of cells, timeline, types, places, giants), cities (temperature anomalies of big cities: warming stripes by continent, city ranking, decades heat table, seasons, records), planets (a catalogue of planets with the picture style vintage: found each year by method, kinds of world, neighbours), congress (a legislature: seats, ideology, ages, careers), storms (tropical cyclones: seasons, tracks, intensity, records), league (a football league: table, points, style, referees), "
                         "top10 (weekly top 10 lists: hits, countries, languages), breaches (data breaches: what leaks, delay, passwords), chess (rated players: nations, women, ages, masters), unesco (heritage sites: map, criteria, danger), pump (fuel prices: taxes, one country, shocks), flights (delays by hour, airline, airport and cause), "
                         "atlas (a tile-grid map and a dot map with a ranking), macro (latest values and changes, rates, cycles), catalog (a vehicle catalogue: brands, engines, electric)")
    ap.add_argument("--insight", action="append", help='for the story layout: an insight card as "BIG NUMBER|sentence", repeatable (six are used)')
    ap.add_argument("--measure", action="append", help='custom DAX measure "Name=DAX|format" ({T} = table name); custom measures are used first in cards and charts')
    ap.add_argument("--only-custom", action="store_true", help="build only the Rows measure and the --measure ones (no automatic Total/Average measures)")
    ap.add_argument("--about", help="text for the About page (what the data is)")
    ap.add_argument("--source", help="data source and licence, shown on the About page")
    ap.add_argument("--embed", action="store_true", help="store the data inside the model (CSV only) so the project does not depend on the file's location")
    ap.add_argument("--open", action="store_true", help="open the project in Power BI Desktop when done (Windows)")
    ap.add_argument("--pages", help="the JSON file with the pages of the spec layout (see layout_spec)")
    args = ap.parse_args()
    if (args.layout == "spec") != bool(args.pages):
        sys.exit("--layout spec and --pages go together")
    if args.pages:
        PAGES[:] = json.loads(Path(args.pages).read_text(encoding="utf-8"))
        LAYOUT_PAGES["spec"] = [(q["key"], q["tab"]) for q in PAGES] + [("details", "Details"), ("about", "About")]
    apply_style(args.style)
    if args.stripes:
        STYLE["stripes"] = [x.strip() for x in Path(args.stripes).read_text().split(",") if x.strip()]
    global ASSET_DIR
    ASSET_DIR = Path(args.assets).resolve() if args.assets else None
    if STYLE.get("art") and not ASSET_DIR:
        sys.exit(f"the {args.style} style is a picture style: draw the pictures with pbiart_atlas.py and pass the folder with --assets")

    data_path = Path(args.data).resolve()
    df, src = read_table(data_path, args.sheet)
    if src["kind"] == "excel":
        src["sheet_name"] = args.sheet or pd.ExcelFile(data_path).sheet_names[0]
    cols = classify(df, args.culture)
    cols = [c for c in cols if c["kind"] != "empty"]
    date, dims, metrics = pick_roles(cols, len(df), args)
    table = table_name(data_path, args.name)
    name = table
    title = args.title or data_path.stem.replace("_", " ").title()
    if args.only_custom:
        metrics = []
    custom = parse_custom_measures(args.measure, table)
    if any(m[0].lower() == args.rows_name.lower() for m in custom):      # the model would get the measure twice and Desktop would open an empty report
        sys.exit(f"the --rows-name {args.rows_name!r} is also the name of a --measure: choose another one")
    measures = build_measures(table, args.rows_name, metrics, custom)
    clash = sorted({m[0] for m in measures} & {c["name"] for c in cols} | ({"Month", "Year"} & {m[0] for m in measures} if date else set()))
    if clash:
        sys.exit(f"measure name(s) {', '.join(clash)} are also column names; a column and a measure cannot share a name in one table. Rename the measure.")
    if args.embed:
        if src["kind"] != "csv":
            sys.exit("--embed works with CSV input only")
        buf = io.StringIO()
        df.to_csv(buf, index=False, quoting=csv.QUOTE_MINIMAL)
        src["embedded"] = base64.b64encode(gzip.compress(buf.getvalue().encode("utf-8"), mtime=0)).decode("ascii")
        src["delimiter"] = ","

    out = Path(args.out) / name
    if out.exists():
        shutil.rmtree(out)
    sm, rp = out / f"{name}.SemanticModel", out / f"{name}.Report"

    write_json(out / f"{name}.pbip", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
                                      "version": "1.0", "artifacts": [{"report": {"path": f"{name}.Report"}}], "settings": {"enableAutoRecovery": True}})
    write_text(out / ".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")

    write_json(sm / "definition.pbism", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
                                         "version": "4.0", "settings": {}})
    write_text(sm / "definition" / "database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
    write_text(sm / "definition" / "model.tmdl",
               "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tdiscourageImplicitMeasures\n\tsourceQueryCulture: en-US\n\n"
               f"ref table {tq(table)}\n")
    m = m_query(src, table, cols, date, data_path)
    write_text(sm / "definition" / "tables" / f"{table}.tmdl", tmdl_table(table, cols, date, measures, m, dict(x.split("=", 1) for x in args.geo.split(",")) if args.geo else None))

    write_json(rp / "definition.pbir", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
                                        "version": "4.0", "datasetReference": {"byPath": {"path": f"../{name}.SemanticModel"}}})
    theme_file = find_base_theme()
    theme_name = theme_file.stem if theme_file else FALLBACK_THEME

    if theme_file:
        dest = rp / "StaticResources" / "SharedResources" / "BaseThemes" / theme_file.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(theme_file, dest)
    if STYLE.get("scene"):                   # draw the page pictures of a scene style
        import tempfile
        import pbiart_scenes
        board, _, note = (args.board or "").partition("|")
        STYLE["board_note"] = note
        ASSET_DIR = Path(tempfile.mkdtemp(prefix="pbigen_scene_"))
        STYLE["pages"] = {q["key"]: q for q in PAGES}
        pbiart_scenes.draw(STYLE["scene"], STYLE, [k for k, _ in LAYOUT_PAGES[args.layout]], title, ASSET_DIR, [tuple(x.split("=")) for x in board.split(",") if "=" in x])
    files, theme, report_filters = build_report(table, title, date, dims, metrics, measures, cols, args.about, args.source, args.layout, args.insight)
    write_json(rp / "definition" / "report.json", report_json(theme_name, report_filters))
    for rel, obj in files.items():
        write_json(rp / "definition" / rel, obj)
    write_json(rp / "StaticResources" / "RegisteredResources" / CUSTOM_THEME, theme)
    for n in IMAGES:
        src_img = ASSET_DIR / n
        if not src_img.exists():
            sys.exit(f"the style needs the picture {n} in --assets {ASSET_DIR} (see pbiart_atlas.py)")
        (rp / "StaticResources" / "RegisteredResources").mkdir(parents=True, exist_ok=True)
        shutil.copy(src_img, rp / "StaticResources" / "RegisteredResources" / n)

    longest = max(len(str(f.resolve())) for f in out.rglob("*") if f.is_file())
    if longest > 240:
        print(f"WARNING: the longest file path is {longest} characters. Windows stops at 260 and Power BI Desktop will fail to open the project "
              f"(\"Znaleziono problemy / Cannot read ...visual.json\"). Generate it in a shorter folder, for example --out C:/pbi.")
    print(f"read {len(df):,} rows x {len(cols)} columns from {data_path.name}")
    print(f"  date column : {date['name'] if date else '-'}")
    print(f"  dimensions  : {', '.join(d['name'] for d in dims[:6]) or '-'}")
    print(f"  metrics     : {', '.join(c['name'] for c in metrics) or '-'}")
    print(f"  measures    : {', '.join(m[0] for m in measures)}")
    print(f"wrote {out / (name + '.pbip')}")
    print("next: in Power BI Desktop click Refresh (banner at the top), then File > Save as > .pbix")
    if args.open and hasattr(os, "startfile"):
        os.startfile(out / f"{name}.pbip")


if __name__ == "__main__":
    main()
