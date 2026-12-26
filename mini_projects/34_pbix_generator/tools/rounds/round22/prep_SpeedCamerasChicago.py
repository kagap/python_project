"""Round 22: the clean table of the camera violations in Chicago. python -I prep_SpeedCamerasChicago.py RAW_DIR CLEAN_DIR"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "SpeedCamerasChicago", Path(sys.argv[2])
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
DAYS = "1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(",")
KIND = {"speed": "Speed camera", "red": "Red light camera"}
RULE = pd.Timestamp("2021-03-01")


def area_of(lon, lat):
    """The community area of every point, from the outlines of the city."""
    out = np.full(len(lon), "Not given", dtype=object)
    for f in json.loads((RAW / "areas.csv").read_text(encoding="utf-8"))["features"]:
        hit = np.zeros(len(lon), bool)
        for poly in f["geometry"]["coordinates"]:
            for ring in poly:
                x, y = np.array(ring).T
                for x1, y1, x2, y2 in zip(x[:-1], y[:-1], x[1:], y[1:]):
                    if y1 != y2:
                        hit ^= ((y1 > lat) != (y2 > lat)) & (lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1)
        out[hit] = f["properties"]["community"].title().replace("Ohare", "O'Hare").replace("Mckinley", "McKinley")
    return out


def nice(s):
    s = re.sub(r"\s+", " ", s.strip()).title()
    s = re.sub(r"(\d)(St|Nd|Rd|Th)\b", lambda m: m[1] + m[2].lower(), s)
    return s.replace(" And ", " and ").replace("I55", "I-55")


parts = []
for n, kind in KIND.items():
    r = lambda k: pd.read_csv(RAW / f"{n}_{k}.csv")
    ident = lambda c: c.map(lambda v: v if isinstance(v, str) else f"{int(v)}")
    d = r("day")
    d["date"] = pd.to_datetime(d.violation_date)
    day = pd.DataFrame({"Part": "Day", "Kind": kind, "Date": d.date.dt.strftime("%Y-%m-%d"), "Violations_n": d.total, "Cameras_n": d.cameras, "Year_no": d.date.dt.year, "Month_name": d.date.dt.month.map(lambda m: MON[m - 1]), "Weekday": d.date.dt.dayofweek.map(DAYS.__getitem__)})
    near = d.date.between("2021-02-15", "2021-03-14")
    day["Day_label"] = d.date.dt.strftime("%b %d").where(near)
    day["Rule"] = np.where(d.date < RULE, "1 Before 1 March 2021", "2 Since 1 March 2021")
    parts.append(day)

    p = r("place").dropna(subset=["camera_id"])
    p["camera_id"] = ident(p.camera_id)
    p = p.sort_values("rows").drop_duplicates("camera_id", keep="last").set_index("camera_id")          # the spelling used on most days
    p["label"] = p.place.map(nice) + " (" + p.index + ")"
    for c in ("lat", "lon"):          # a few cameras have no position: take the one of the other camera at the same crossing
        p[c] = p[c].fillna(p.groupby("place")[c].transform("mean"))
    ok = p.lat.notna()
    p["area"] = "Not given"
    p.loc[ok, "area"] = area_of(p.lon[ok].to_numpy(), p.lat[ok].to_numpy())
    print(kind, "without area", p[p.area.eq("Not given")][["place", "lat"]].values.tolist())
    m = r("month").dropna(subset=["camera_id"])
    m["camera_id"] = ident(m.camera_id)
    m["month"] = pd.to_datetime(m.month)
    first = m.groupby("camera_id").month.min()
    m["k"] = (m.month.dt.year - m.camera_id.map(first).dt.year) * 12 + m.month.dt.month - m.camera_id.map(first).dt.month
    fy = m.camera_id.map(first).dt.year
    cohort = (fy.isin([2023, 2025])) & (n == "speed") & (m.k >= 1) & (m.month < "2026-10-01")          # the first month is not whole
    total = m.groupby("camera_id").total.sum().sort_values(ascending=False)
    share = pd.Series(np.arange(1, len(total) + 1) / len(total), index=total.index)
    group = pd.cut(share, [0, .1, .25, .5, 1.01], labels=["1 Top 10% of the cameras", "2 Next 15%", "3 Next 25%", "4 The other half"]).astype(str)
    parts.append(pd.DataFrame({"Part": "Camera month", "Kind": kind, "Camera": m.camera_id.map(p.label), "Area": m.camera_id.map(p.area), "Violations_n": m.total, "Camera_days": m["rows"], "Year_no": m.month.dt.year, "Month_name": m.month.dt.month.map(lambda v: MON[v - 1]),
                               "Months_on": m.k.where(cohort), "Started": ("Started in " + fy.astype(str)).where(cohort), "Camera_group": m.camera_id.map(group), "Rule": np.where(m.month < RULE, "1 Before 1 March 2021", "2 Since 1 March 2021")}))
    s = m[m.month >= RULE].groupby("camera_id")[["total", "rows"]].sum()
    a = (s.total / s["rows"]).rename("a")
    cam = p.join(a)
    parts.append(pd.DataFrame({"Part": "Camera", "Kind": kind, "Camera": cam.label, "Area": cam.area, "Lon": cam.lon, "Lat": cam.lat, "Year_no": cam.index.map(first).year,
                               "Band": pd.cut(cam.a, [0, 5, 20, 50, 100, 9999], right=False, labels=["1 Under 5 a day", "2 5 to 19", "3 20 to 49", "4 50 to 99", "5 100 or more"]).astype(object)}))
    if n == "speed":
        t = r("top").head(100)
        parts.append(pd.DataFrame({"Part": "Record day", "Kind": kind, "Camera": t.camera_id.map(p.label), "Date": t.violation_date.str[:10], "Violations_n": t.violations, "Day_text": pd.to_datetime(t.violation_date).dt.strftime("%Y %b %d, %a")}))
t = pd.concat(parts)
t["Span"] = np.where(t.Year_no.between(2022, 2025), "2022 to 2025", "Other years")
t["Cell"] = t.Kind.str[0] + t.Camera.fillna("")
for c in ("Date",):
    t[c] = t[c].fillna("")
for c in ("Kind", "Camera", "Area", "Month_name", "Weekday", "Day_label", "Day_text", "Rule", "Started", "Camera_group", "Band", "Cell"):
    t[c] = t[c].fillna("(all)")
for c in ("Year_no", "Months_on", "Violations_n", "Camera_days", "Cameras_n"):
    t[c] = t[c].astype("Int64")
t.to_csv(CLEAN / "cameras.csv", index=False)
print(len(t), t.groupby(["Part", "Kind"]).Violations_n.agg(["size", "sum"]), t[t.Part == "Camera"].groupby(["Kind", "Band"]).size())
q = t[t.Started != "(all)"].groupby(["Started", "Months_on"]).agg(v=("Violations_n", "sum"), d=("Camera_days", "sum"), n=("Camera", "nunique"))
print((q.v / q.d).astype(float).round(0).unstack(0).join(q.n.unstack(0), rsuffix=" n").T.to_string())
x = t[t.Part == "Camera month"].groupby(["Kind", "Camera_group"]).Violations_n.sum().unstack()
print(x.div(x.sum(axis=1), axis=0), t[(t.Part == "Camera month") & (t.Year_no >= 2021)].groupby(["Kind", "Area"]).Violations_n.sum().groupby("Kind").nlargest(8))
