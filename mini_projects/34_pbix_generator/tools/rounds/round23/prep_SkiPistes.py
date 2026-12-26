"""Round 23: the clean table of pistes, lifts and ski areas. python -I prep_SkiPistes.py RAW_DIR CLEAN_DIR"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "SkiPistes", Path(sys.argv[2])
COLOUR = {"green": "1 Green", "blue": "2 Blue", "red": "3 Red", "black": "4 Black", "orange": "5 Off piste or extreme", "grey": "6 Not known"}
LIFT = {"chair_lift": "1 Chairlift", "gondola": "2 Gondola", "cable_car": "3 Cable car", "mixed_lift": "2 Gondola", "t-bar": "4 T-bar", "platter": "5 Button lift", "j-bar": "6 Other drag lift", "drag_lift": "6 Other drag lift", "rope_tow": "7 Rope tow", "magic_carpet": "8 Moving carpet"}
SHORT = {"Skicircus Saalbach-Hinterglemm Leogang Fieberbrunn": "Skicircus Saalbach", "4 Vallées – Verbier/La Tzoumaz/Nendaz/Veysonnaz/Thyon": "4 Vallées", "Zermatt - Breuil-Cervinia": "Zermatt and Cervinia", "SkiWelt Wilder Kaiser - Brixental": "SkiWelt Wilder Kaiser"}


def latin(n):
    """The first of several names that is written in Latin letters, else the first."""
    if not isinstance(n, str) or not n.strip():
        return "(no name)"
    parts = [p.strip() for p in n.split(",") if p.strip()] or [n]
    n = next((p for p in parts if re.search(r"[A-Za-zÀ-ž]", p)), parts[0])
    n = SHORT.get(n, n)[:60]
    return f"No. {n}" if re.fullmatch(r"[\d.,/ -]+", n) else n


land = lambda s: s.fillna("Not given").map(lambda c: "On a border" if ";" in c else c)
r = pd.read_csv(RAW / "runs.csv", low_memory=False)
nordic = r[r.uses.fillna("").str.split(";").map(lambda u: "nordic" in u) & r.geometry.eq("LineString")]
r = r[r.uses.fillna("").str.split(";").map(lambda u: "downhill" in u) & r.geometry.eq("LineString")]
runs = pd.DataFrame({"Part": "Piste", "Country": land(r.countries), "Name": r.name.map(latin), "Ski_area": r.ski_area_names.map(latin), "Colour": r.color.map(COLOUR), "Km": (r.inclined_length_m / 1000).round(3), "Drop_m": r.descent_m, "Top_m": r.max_elevation_m})
nordic = nordic.assign(Country=land(nordic.countries)).groupby("Country").inclined_length_m.sum().div(1000).round(3).reset_index(name="Km").assign(Part="Nordic trails")
l = pd.read_csv(RAW / "lifts.csv", low_memory=False)
l = l[l.status.eq("operating") & l.ski_area_ids.notna() & l.lift_type.isin(LIFT)]
lifts = pd.DataFrame({"Part": "Lift", "Country": land(l.countries), "Name": l.name.map(latin), "Ski_area": l.ski_area_names.map(latin), "Lift_type": l.lift_type.map(LIFT), "Km": l.inclined_length_m / 1000, "Drop_m": l.vertical_m, "Top_m": l.max_elevation_m})
rows = []
for f in json.loads((RAW / "ski_areas.geojson").read_text(encoding="utf-8"))["features"]:
    p, c = f["properties"], f["geometry"]["coordinates"]
    if p["status"] != "operating" or "downhill" not in p["activities"]:
        continue
    while isinstance(c[0], list):
        c = c[0]
    s = p.get("statistics") or {}
    by = s.get("runs", {}).get("byActivity", {}).get("downhill", {}).get("byDifficulty", {})
    who = sorted({q["localized"]["en"]["country"] for q in p["places"]})
    rows.append(dict(Part="Ski area", Country=who[0] if len(who) == 1 else "On a border" if who else "Not given", Name=latin(p["name"]), Km=round(sum(v["lengthInKm"] for v in by.values()), 3), Lifts_n=sum(v["count"] for v in s.get("lifts", {}).get("byType", {}).values()),
                     Top_m=s.get("maxElevation"), Drop_m=round(s["maxElevation"] - s["minElevation"]) if s.get("maxElevation") is not None and s.get("minElevation") is not None else None, Lon=c[0], Lat=c[1]))
areas = pd.DataFrame(rows)
areas["Ski_area"] = areas.Name
g = areas.assign(x=(areas.Lon // 1.25) * 1.25 + 0.625, y=(areas.Lat // 1) + 0.5).groupby(["x", "y"]).size().reset_index(name="Areas_n")
cells = pd.DataFrame({"Part": "Map square", "Cell": [f"{a:.1f} / {b:.1f}" for a, b in zip(g.x, g.y)], "Lon": g.x, "Lat": g.y, "Areas_n": g.Areas_n, "Cell_band": pd.cut(g.Areas_n, [0, 1, 5, 15, 999], labels=["1 One ski area", "2 2 to 5", "3 6 to 15", "4 Over 15"]).astype(str)})
d = pd.concat([runs, nordic, lifts, areas.drop(columns=["Lon", "Lat"]), cells], ignore_index=True)
for c in ("Country", "Name", "Ski_area", "Colour", "Lift_type", "Cell", "Cell_band"):
    d[c] = d[c].fillna("(none)")
d.to_csv(CLEAN / "ski.csv", index=False)
print(len(d), d.Part.value_counts().to_dict(), runs.Km.sum(), areas[areas.Km.gt(0)].Km.median(), areas[areas.Lifts_n.gt(0)].Lifts_n.median(), len(cells), cells.Cell_band.value_counts().to_dict(), nordic.Km.sum(), lifts.Drop_m.sum(), lifts.Drop_m.sum() / 8849)
print(areas.nlargest(16, "Km")[["Name", "Country", "Km", "Lifts_n"]].to_string())
