"""Round 23: one row per yearly peak with a flow, with the record of every gauge marked. python prep_RiverFloodsUSA.py RAW_DIR CLEAN_DIR"""
import io
import re
import sys
from pathlib import Path

import pandas as pd

raw, clean = Path(sys.argv[1]) / "RiverFloodsUSA", Path(sys.argv[2])
BASIN = {"01": "New England", "02": "Mid Atlantic", "03": "South Atlantic and Gulf", "04": "Great Lakes", "05": "Ohio", "06": "Tennessee", "07": "Upper Mississippi", "08": "Lower Mississippi", "09": "Red River of the North", "10": "Missouri", "11": "Arkansas and Red", "12": "Texas Gulf", "13": "Rio Grande", "14": "Upper Colorado", "15": "Lower Colorado", "16": "Great Basin", "17": "Pacific Northwest", "18": "California"}
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
FULL = "January February March April May June July August September October November December".split()
SHORT = {"R": "River", "Rv": "River", "Rvr": "River", "Riv": "River", "Nr": "near", "Near": "near", "At": "at", "Bl": "below", "Blw": "below", "Below": "below", "Ab": "above", "Abv": "above", "Above": "above", "C": "Creek", "Ck": "Creek", "Cr": "Creek", "Of": "of", "Fk": "Fork", "F": "Fork", "Nf": "North Fork", "Sf": "South Fork", "Mf": "Middle Fork", "And": "and", "The": "the", "Rte": "Route", "Br": "Bridge", "Fla": "FL", "Flo": "FL", "Maine": "ME", "Nebr": "NE", "Nebraska": "NE", "Calif": "CA", "Ariz": "AZ", "Ala": "AL", "Tenn": "TN", "Miss": "MS", "Wash": "WA", "Oreg": "OR", "Colo": "CO", "Ga": "GA", "Mont": "MT", "Minn": "MN", "Wis": "WI", "Ill": "IL", "Ind": "IN", "Tex": "TX", "Utah": "UT", "Iowa": "IA", "Ohio": "Ohio"}
STATES = set("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC".split())


def rdb(p):
    return pd.read_csv(io.StringIO("\n".join(q for q in p.read_text(encoding="utf-8", errors="replace").splitlines() if not q.startswith("#"))), sep="\t", dtype=str).iloc[1:]


def nice(s):
    w = re.sub(r"[.,]+(?=\s|$)", " ", s).split()
    out = []
    for i, x in enumerate(w):
        if i == len(w) - 1 and x.upper() in STATES:
            out.append(x.upper())
            continue
        t = x if not x.isupper() and not x.islower() else x.capitalize()
        out.append(SHORT.get(t, t) if t != "Ohio" else t)
    out[0] = out[0][:1].upper() + out[0][1:]
    if len(out) > 1 and out[-1] in STATES:
        return " ".join(out[:-1]) + ", " + out[-1]
    return " ".join(out)


FIX = [(r" A (Oroville|Scotia)", r" at \1"), ("at the Dalles", "at The Dalles"), (r"Us (\d+)", r"US \1"), ("near WA Dc Little Falls Pump Sta", "near Washington, DC"), ("at Milner Id Total Flow", "at Milner, ID (total flow)")]


def name(s):
    t = nice(s)
    for a, b in FIX:
        t = re.sub(a, b, t)
    return t


c = pd.concat([rdb(f) for f in sorted((raw / "cat").glob("*.rdb"))]).drop_duplicates("site_no").set_index("site_no")
p = pd.concat([rdb(f) for f in sorted((raw / "peaks").glob("*.rdb"))], ignore_index=True)
p["Flow"] = pd.to_numeric(p.peak_va, errors="coerce")
p = p.dropna(subset=["Flow"]).reset_index(drop=True)
p["Year_no"] = p.peak_dt.str[:4].astype(int)
mm = p.peak_dt.str[5:7].astype(int)
p["Month_name"] = [f"{m:02d} {MON[m - 1]}" if m else "Not known" for m in mm]
p["Gauge"] = p.site_no.map(c.station_nm).map(name)
dup = p.groupby("Gauge").site_no.nunique()
p.loc[p.Gauge.isin(dup[dup > 1].index), "Gauge"] += " (" + p.site_no + ")"
p["Basin"] = p.site_no.map(c.huc_cd).str[:2].map(BASIN)
p["Lat"], p["Lon"] = p.site_no.map(c.dec_lat_va).astype(float).round(3), p.site_no.map(c.dec_long_va).astype(float).round(3)
g = p.groupby("site_no").Flow
p["Median_flow"], p["Peaks_of_gauge"] = g.transform("median"), g.transform("size")
rec = p.loc[g.idxmax()].index
p["Record"] = "No"
p.loc[rec, "Record"] = "Yes"
p["Times_median"] = (p.Flow / p.Median_flow.where(p.Median_flow > 0)).round(2)
ry = p.loc[rec].set_index("site_no").Year_no
p["Record_era"] = pd.cut(p.site_no.map(ry), [0, 1929, 1959, 1989, 2100], labels=["1 Before 1930", "2 1930 to 1959", "3 1960 to 1989", "4 Since 1990"]).astype(str)
p["Flood_month"] = [f"{FULL[m - 1]} {y}" if m else "Not known" for m, y in zip(mm, p.Year_no)]
p["Dam_code"] = p.peak_cd.fillna("").str.split(",").map(lambda s: "Regulated" if {"5", "6"} & set(s) else "Not marked")
p["Stage_ft"] = pd.to_numeric(p.gage_ht, errors="coerce")
p["Peak_day"] = p.peak_dt.where(~p.peak_dt.str.contains("-00"), p.peak_dt.str.replace("-00", "", regex=False))
p["Peak_day"] = "d " + p.Peak_day
p = p[["Gauge", "Basin", "Lat", "Lon", "Year_no", "Month_name", "Flood_month", "Peak_day", "Flow", "Stage_ft", "Median_flow", "Times_median", "Record", "Record_era", "Dam_code", "Peaks_of_gauge"]].sort_values(["Gauge", "Year_no"])
p.to_csv(clean / "RiverFloodsUSA.csv", index=False)
print(len(p), p.Gauge.nunique())
