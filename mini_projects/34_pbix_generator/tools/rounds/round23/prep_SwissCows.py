"""Round 23: the clean table of the Swiss cattle. python -I prep_SwissCows.py RAW_DIR CLEAN_DIR"""
import itertools
import json
import struct
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

RAW, CLEAN = Path(sys.argv[1]) / "SwissCows" / "data", Path(sys.argv[2])
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
EN = {"Kreuzung": "Crossbreeds", "Eringer": "Herens", "Grauvieh": "Grey cattle", "Ratisches Grauvieh": "Raetian grey cattle", "Wasserbueffel": "Water buffalo", "Weissblaue Belgier": "Belgian Blue", "Rotfleckvieh": "Red and white cattle", "Rasse unbekannt": "Breed not known", "Norwegische Rotbunte": "Norwegian Red", "Daenische Rotbunte": "Danish Red", "Hinterwaelder": "Hinterwald", "Zwergzebu": "Dwarf zebu"}
KT = {"Bern / Berne": "Bern", "Fribourg / Freiburg": "Fribourg", "Graubünden / Grigioni / Grischun": "Grisons", "Valais / Wallis": "Valais", "Genève": "Geneva", "Luzern": "Lucerne", "Zürich": "Zurich", "Appenzell Ausserrhoden": "Appenzell Outer Rhodes", "Appenzell Innerrhoden": "Appenzell Inner Rhodes"}
ISO = {"AG": "Aargau", "AR": "Appenzell Outer Rhodes", "AI": "Appenzell Inner Rhodes", "BL": "Basel-Landschaft", "BS": "Basel-Stadt", "BE": "Bern", "FR": "Fribourg", "GE": "Geneva", "GL": "Glarus", "GR": "Grisons", "JU": "Jura", "LU": "Lucerne", "NE": "Neuchâtel", "NW": "Nidwalden", "OW": "Obwalden", "SH": "Schaffhausen", "SZ": "Schwyz", "SO": "Solothurn", "SG": "St. Gallen", "TG": "Thurgau", "TI": "Ticino", "UR": "Uri", "VS": "Valais", "VD": "Vaud", "ZG": "Zug", "ZH": "Zurich"}
ZONE = {"Talzone": "1 Valley", "Hügelzone": "2 Hills", "Bergzone 1": "3 Mountain zone I", "Bergzone 2": "4 Mountain zone II", "Bergzone 3": "5 Mountain zone III", "Bergzone 4": "6 Mountain zone IV"}
read = lambda n: pd.read_csv(RAW / f"{n}.csv", sep=";", skiprows=1, encoding="utf-8")


def shape(path, want):
    """The rings of the records of a shapefile whose fields fit want(field dict)."""
    b = (path.with_suffix(".dbf")).read_bytes()
    n, head, size = struct.unpack("<IHH", b[4:12])
    fields, i, at = [], 32, 1
    while b[i] != 13:
        fields.append((b[i:i + 11].split(b"\0")[0].decode(), at, b[i + 16]))
        at += b[i + 16]
        i += 32
    s, pos = path.with_suffix(".shp").read_bytes(), 100
    for k in range(n):
        ln = struct.unpack(">i", s[pos + 4:pos + 8])[0] * 2
        rec = {f: b[head + k * size + a:head + k * size + a + w].decode("utf-8", "replace").strip("\0 ") for f, a, w in fields[:20]}
        if want(rec):
            c = s[pos + 8:pos + 8 + ln]
            p, q = struct.unpack("<ii", c[36:44])
            starts = [*struct.unpack(f"<{p}i", c[44:44 + 4 * p]), q]
            xy = np.frombuffer(c, "<f8", 2 * q, 44 + 4 * p).reshape(-1, 2)
            yield rec, [xy[u:v] for u, v in zip(starts, starts[1:])]
        pos += 8 + ln


def table(f):
    j = json.loads((RAW / f).read_text(encoding="utf-8"))
    axes = []
    for i in j["id"]:
        c = j["dimension"][i]["category"]
        axes.append([c["label"][k] for k in sorted(c["index"], key=c["index"].get)])
    v = j["value"]
    return pd.DataFrame([(*k, v.get(str(n)) if isinstance(v, dict) else v[n]) for n, k in enumerate(itertools.product(*axes))], columns=["What", "Canton", "Zone", "System", "Form", "Year_no", "n"])


names = read("cattle-topNamesFemale")
names = pd.concat([names.assign(Part="Names by language", Language=names.OwnerLanguage.map({"de": "German", "fr": "French", "it": "Italian"}), Cows=names.CountLanguage, Place=names.RankLanguage),
                   names[names.RankOverall.le(10)].drop_duplicates("Name").assign(Part="Top names", Language="All", Cows=lambda d: d.CountTotal, Place=lambda d: d.RankOverall)])[["Part", "Language", "Name", "Place", "Cows"]]
b = read("cattle-breeds").melt(["Year", "Month"], var_name="Breed", value_name="Cattle")
b = b[b.Month.eq(9) & b.Cattle.gt(0)]
breeds = pd.DataFrame({"Part": "Breeds", "Breed": b.Breed.replace(EN), "Year_no": b.Year, "Cattle": b.Cattle})
births = read("cattle-births")
births = births[births.Year.le(2025)]
births = pd.DataFrame({"Part": "Births", "Year_no": births.Year, "Month_name": births.Month.map(lambda m: MON[m - 1]), "Calves": births.Total})
y = table("canton_year.json").dropna(subset="n")
y["Year_no"] = y.Year_no.astype(int)
KIND = {"Tiere - Kühe allgemein": "Cows", "Tiere - Milchkühe": "Dairy cows", "Tiere - Übrige Kühe": "Other cows", "Tiere - Kälber und andere Rinder - 1jährig": "Calves up to 1 year", "Tiere - Übrige Rinder": "Other cattle"}
y["Kind"] = y.What.map(KIND)
y = y.dropna(subset="Kind")
k = y[y.Canton.ne("Schweiz") & y.Year_no.eq(2025)]
canton = pd.DataFrame({"Part": "Cantons", "Canton": k.Canton.replace(KT), "Kind": k.Kind, "Year_no": 2025, "Cattle": k.n})
z = table("canton_zone.json").dropna(subset="n")
z = z[z.Canton.eq("Schweiz") & z.Zone.isin(ZONE) & z.What.isin(KIND)]
zone = pd.DataFrame({"Part": "Zones", "Zone": z.Zone.map(ZONE), "Kind": z.What.map(KIND), "Year_no": 2025, "Cattle": z.n})
step, cells, area = 400, [], {}
for rec, rings in shape(RAW / "adm1.shp", lambda r: r["iso_a2"] == "CH"):
    n = ISO[rec["iso_3166_2"][-2:]]
    m = Image.new("1", (round(5 * step), round(2.3 * step)))
    dr = ImageDraw.Draw(m)
    for r in rings:                                # a ring that turns the other way is a hole
        dr.polygon([((x - 5.8) * step, (47.95 - q) * step) for x, q in r], fill=int(((r[1:, 0] - r[:-1, 0]) * (r[1:, 1] + r[:-1, 1])).sum() > 0))
    a = np.asarray(m)
    lat = 47.95 - np.arange(a.shape[0]) / step
    area[n] = float((a.sum(1) * np.cos(np.radians(lat))).sum() * (111.2 / step) ** 2)
    cells += [(n, x, q) for q in np.arange(45.8, 47.85, 0.034) for x in np.arange(5.9, 10.55, 0.05) if a[round((47.95 - q) * step), round((x - 5.8) * step)]]
print("area", round(sum(area.values())), {k: round(v) for k, v in area.items()})
tot = canton.groupby("Canton").Cattle.sum()
canton["Km2"] = canton.Canton.map(area).round(1).where(~canton.Canton.duplicated())
dens = {c: tot[c] / area[c] for c in tot.index}
band = lambda v: "under 15" if v < 15 else "15 to 39" if v < 40 else "40 to 69" if v < 70 else "70 or more"
maps = pd.DataFrame({"Part": "Map", "Cell": [f"D{i}" for i in range(len(cells))], "Canton": [c[0] for c in cells], "Dot_lon": [round(c[1], 3) for c in cells], "Dot_lat": [round(c[2], 3) for c in cells], "Density": [band(dens[c[0]]) for c in cells]})
t = pd.concat([names, breeds, births, canton, zone, maps], ignore_index=True)
for c in ("Language", "Name", "Breed", "Month_name", "Kind", "Canton", "Zone", "Cell", "Density"):
    t[c] = t[c].fillna("(all)")
for c in ("Place", "Cows", "Cattle", "Calves", "Year_no"):
    t[c] = t[c].astype("Int64")
t.to_csv(CLEAN / "SwissCows.csv", index=False)
print(len(t), t.Part.value_counts().to_dict())
print(pd.Series(dens).round(1).sort_values().to_dict(), tot.sort_values().to_dict())
