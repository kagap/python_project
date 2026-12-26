"""Round 23: the clean table of the disruptions of Dutch trains. python -I prep_DutchTrains.py RAW_DIR CLEAN_DIR"""
import math
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "DutchTrains", Path(sys.argv[2])
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
d = pd.concat([pd.read_csv(f, keep_default_na=False) for f in sorted(RAW.glob("disruptions-*.csv"))], ignore_index=True)
s = pd.to_datetime(d.start_time)
JOIN = {"person hit by a train": "Collision", "collision": "Collision", "": "Not given", "strike of Arriva staff": "Strike", "staking bij NS": "Strike", "strike at ProRail": "Strike", "staff strikes abroad": "Strike", "strike of Keolis staff": "Strike", "strike": "Strike",
        "people on the railway track": "People on the track", "person on the railway track": "People on the track", "people along the railway": "People on the track", "person along the track": "People on the track", "slippery railway tracks": "Slippery rails", "damaged overhead wires": "Damaged overhead wires"}
cause = d.statistical_cause_en.map(lambda v: JOIN.get(v, v[:1].upper() + v[1:]))
cause = cause.mask(d.statistical_cause_en.str.contains("strike|staking") & ~d.statistical_cause_en.str.contains("lightning"), "Strike")          # every strike, also the rare names
count = cause.value_counts()
cause = cause.where(cause.map(count).ge(100), "Another cause")
A = pd.DataFrame({"Part": "Disruption", "Date": s.dt.strftime("%Y-%m-%d"), "Line": d.ns_lines, "Cause": cause, "Cause_group": d.cause_group.replace("", "unknown").str.capitalize(), "Minutes": pd.to_numeric(d.duration_minutes, errors="coerce").astype("Int64"),
                  "Year_no": s.dt.year, "Month_name": s.dt.month.map(lambda m: MON[m - 1]), "Hour_no": s.dt.hour})
st = pd.read_csv(RAW / "stations.csv", keep_default_na=False).set_index("code")
q = d.assign(c=d.rdt_station_codes.str.split(", ")).explode("c").drop_duplicates(["rdt_id", "c"])
q = q[q.c.isin(st.index)].c.value_counts()
q = q[[st.country[c] == "NL" for c in q.index]]
lon, lat = [float(st.geo_lng[c]) for c in q.index], [float(st.geo_lat[c]) for c in q.index]
band = lambda n: "1 Under 250" if n < 250 else "2 250 to 499" if n < 500 else "3 500 to 999" if n < 1000 else "4 1,000 to 1,999" if n < 2000 else "5 2,000 or more"
B = pd.DataFrame({"Part": "Station", "Station": [st.name_long[c] for c in q.index], "Station_disruptions": q.values, "Station_band": [band(n) for n in q.values], "Map_x": [round(x * math.cos(math.radians(52.2)), 4) for x in lon], "Map_y": lat})
t = pd.concat([A, B])
for c in ("Line", "Cause", "Cause_group", "Month_name", "Station", "Station_band"):
    t[c] = t[c].fillna("(all)").replace("", "Not given")
t["Date"] = t.Date.fillna("")
for c in ("Year_no", "Hour_no", "Minutes", "Station_disruptions"):
    t[c] = t[c].astype("Int64")
t.to_csv(CLEAN / "trains.csv", index=False)
print(len(t), len(A), len(B), "no stations", d.rdt_station_codes.eq("").sum())
print(A.Cause.value_counts().to_string(), B.head(8).to_string(), B.Station_band.value_counts(), B[["Map_x", "Map_y"]].describe())
print(A.groupby("Cause").Minutes.median().sort_values().to_string())
print(d[cause.eq("Strike")].statistical_cause_en.value_counts().to_string())
