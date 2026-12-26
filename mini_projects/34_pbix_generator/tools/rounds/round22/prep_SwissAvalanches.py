"""Round 22: the clean table of the avalanche accidents: no identifiers, no exact dates, no exact positions. python -I prep_SwissAvalanches.py RAW_DIR CLEAN_DIR"""
import math
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "SwissAvalanches", Path(sys.argv[2])
CANTON = dict(AI="Appenzell Innerrhoden", AR="Appenzell Ausserrhoden", BE="Bern", BERN="Bern", FR="Fribourg", GL="Glarus", GR="Graubünden", LI="Liechtenstein", LU="Lucerne", NE="Neuchâtel", NW="Nidwalden", OW="Obwalden", SG="St. Gallen", SO="Solothurn", SZ="Schwyz", TI="Ticino", UR="Uri", VD="Vaud", VS="Valais")
ACT = {"tour": "Ski tour", "offpiste": "Off-piste", "transportation.corridor": "Road, rail or path", "building": "In a building"}
ASPECT = {k: v for k, v in zip("N NE E SE S SW W NW".split(), "1 North,2 North-east,3 East,4 South-east,5 South,6 South-west,7 West,8 North-west".split(","))}
SLOPE = {"0_30": "1 Under 30°", "30_35": "2 30° to 35°", "35_40": "3 35° to 40°", "40_45": "4 40° to 45°", "45_90": "5 Over 45°"}
LEVEL = {1: "1 Low", 2: "2 Moderate", 3: "3 Considerable", 4: "4 High"}
MON = {10: "01 Oct", 11: "02 Nov", 12: "03 Dec", 1: "04 Jan", 2: "05 Feb", 3: "06 Mar", 4: "07 Apr", 5: "08 May", 6: "09 Jun", 7: "10 Jul", 8: "11 Aug", 9: "12 Sep"}
DAYS = "1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(",")
OUT = ["1 Somebody died", "2 Buried, all survived", "3 Caught, not buried"]


def clean(f, part):
    d = pd.read_csv(RAW / f, skiprows=3, encoding="utf-8-sig")
    date = pd.to_datetime(d.date)
    q = d["date.quality"]
    one = d.canton.fillna("").str.split(r"[/ ]", regex=True).str[0].str.upper()                     # two cantons: the first one
    w = d["hydrological.year"].str[:4].astype(int)
    a = d.activity
    alt = d["start.zone.elevation"]
    t = pd.DataFrame({"Part": part, "Winter": d["hydrological.year"], "Winter_end": w + 1, "Decade": (w // 10 * 10).astype(str) + "s", "Month_name": date.dt.month.map(MON).where(q.fillna(99).le(2), "Not known"), "Weekday": date.dt.dayofweek.map(DAYS.__getitem__).where(q.eq(0), "Not known"),
                      "Canton": one.map(CANTON).fillna("Not known"), "Municipality": d.municipality.fillna("Not known"), "Activity": a.map(ACT).where(~a.fillna("").str.contains(","), "Several at once").fillna("Not known"), "Aspect": d["start.zone.slope.aspect"].map(ASPECT).fillna("Not known"),
                      "Altitude_m": alt.astype("Int64"), "Altitude_band": alt.map(lambda v: "Not known" if v != v else "1 Under 1,500 m" if v < 1500 else "2 1,500 to 1,999 m" if v < 2000 else "3 2,000 to 2,499 m" if v < 2500 else "4 2,500 to 2,999 m" if v < 3000 else "5 3,000 m or higher"),
                      "Slope": d["start.zone.inclination"].map(SLOPE).fillna("Not known"), "Danger_level": d["forecasted.dangerlevel.rating1"].map(LEVEL).fillna("No level given"),
                      "Caught_n": d["number.caught"], "Buried_n": d["number.fully.buried"], "Dead_n": d["number.dead"]})
    t["Outcome"] = [OUT[0] if x else OUT[1] if b else OUT[2] for x, b in zip(t.Dead_n, t.Buried_n)]
    t["Single"] = [("1 Fully buried" if b else "2 Not fully buried") if c == 1 else "More than one caught" for c, b in zip(t.Caught_n, t.Buried_n)]
    t["Lat"], t["Lon"] = (d["start.zone.coordinates.latitude"] / .02).round() * .02, (d["start.zone.coordinates.longitude"] / .028).round() * .028          # a grid of about 2 km
    print(part, one[~one.isin(CANTON)].tolist())
    return t


a = clean("all.csv", "Since 1970")
f = clean("fatal.csv", "Deadly since 1936")
t = pd.concat([a, f], ignore_index=True)
t[["Lat", "Lon"]] = t[["Lat", "Lon"]].round(3)
t["Cell"] = "C " + t.Lat.map("{:.2f}".format) + " " + t.Lon.map("{:.3f}".format)
t["Cell_worst"] = t.groupby(["Part", "Cell"]).Outcome.transform("min")
ang = t.Aspect.str[0].map({str(i + 1): i * 45 for i in range(8)})                                    # the rose: the direction is the aspect, the distance from the middle the depth below 4,500 m
jit = pd.Series([((i * 0.6180339887) % 1 - .5) * 38 for i in t.index])
rad, r = (ang + jit).map(math.radians), (4500 - t.Altitude_m.astype(float)) / 1000
ok = t.Part.eq("Deadly since 1936") & ang.notna() & r.notna()
t["Rose_x"], t["Rose_y"] = (r * rad.map(math.sin)).where(ok).round(3), (r * rad.map(math.cos)).where(ok).round(3)
t["Rose_dot"] = [f"D{i}" if k else "(none)" for i, k in zip(t.index, ok)]
t["Rose_colour"] = t.Aspect.where(ok, "(none)")
rings = [dict(Part="Ring", Rose_dot=f"R{m}-{k}", Rose_colour=f"Ring at {m:,} m", Rose_x=round((4500 - m) / 1000 * math.sin(math.radians(k * 3)), 3), Rose_y=round((4500 - m) / 1000 * math.cos(math.radians(k * 3)), 3)) for m in (3000, 2000, 1000) for k in range(120)]
t = pd.concat([t, pd.DataFrame(rings)], ignore_index=True)
for c in t.columns:
    if t[c].dtype == object or str(t[c].dtype).startswith("str"):
        t[c] = t[c].fillna("(all)")
for c in ("Winter_end", "Altitude_m", "Caught_n", "Buried_n", "Dead_n"):
    t[c] = t[c].astype("Int64")
t.to_csv(CLEAN / "swissavalanches.csv", index=False)
print(len(t), ok.sum(), t[t.Part == "Since 1970"].Cell.nunique(), t.isna().sum().to_dict())
for c in ("Canton", "Activity", "Altitude_band", "Outcome", "Single", "Cell_worst"):
    print(t.groupby(["Part", c]).size().to_dict())
s = t[(t.Part == "Since 1970") & (t.Caught_n == 1)]
print(s.groupby(["Decade", "Single"]).Dead_n.agg(["size", "sum", "mean"]))
