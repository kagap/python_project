"""Round 23: the clean table of the weather in Gale crater, one row for each sol. python -I prep_MarsWeather.py RAW_DIR CLEAN_DIR"""
import json
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "MarsWeather", Path(sys.argv[2])
d = pd.DataFrame(json.load(open(RAW / "msl.json", encoding="utf8"))["soles"]).replace("--", None)
for c in "sol ls min_temp max_temp pressure min_gts_temp max_gts_temp".split():
    d[c] = pd.to_numeric(d[c])
d = d.sort_values("sol").reset_index(drop=True)
mm = lambda s: pd.to_datetime(s, format="%H:%M")
year = 31 + (d.ls.diff() < -180).cumsum()
t = pd.DataFrame({"Sol": d.sol, "Earth_date": d.terrestrial_date, "Mars_year": "MY " + year.astype(str), "Mars_month": "M" + (d.ls // 30 + 1).astype(int).map("{:02d}".format), "Sun_angle": d.ls,
                  "Sun_step": (d.ls // 10 * 10 + 5).astype(int), "Sol_step": (d.sol // 20 * 20 + 10).astype(int),
                  "Air_high_c": d.max_temp, "Air_low_c": d.min_temp, "Ground_high_c": d.max_gts_temp, "Ground_low_c": d.min_gts_temp, "Pressure_pa": d.pressure,
                  "UV_index": d.local_uv_irradiance_index.str.replace("_", " ").fillna("Not given"), "Sky": d.atmo_opacity.fillna("Not given"), "Sunrise": "at " + d.sunrise, "Sunset": "at " + d.sunset,
                  "Daylight_h": ((mm(d.sunset) - mm(d.sunrise)).dt.total_seconds() / 3600).round(2)})
t["Storm_window"] = t.Sol.between(2030, 2200).map({True: "Yes", False: "No"})
t["Above_zero"] = (t.Air_high_c > 0).map({True: "Yes", False: "No"}).where(t.Air_high_c.notna(), "Not given")
t.to_csv(CLEAN / "mars.csv", index=False)
print(len(t), t.isna().sum().to_dict(), t.Daylight_h.describe().to_dict(), t.Sky.value_counts().to_dict())
print(t.pivot_table(index="Mars_month", columns="Mars_year", values="Air_high_c").round(0).to_string())
print(t.pivot_table(index="Mars_month", columns="Mars_year", values="Air_high_c", aggfunc="count").to_string())
print(t[t.Storm_window == "Yes"][["Sol", "Earth_date", "Air_high_c", "Air_low_c"]].iloc[::3].to_string())
print(t.groupby("Sun_step").Pressure_pa.mean().round(0).to_dict())
print(t.pivot_table(index="Sun_step", columns="Mars_year", values="Pressure_pa").agg(["min", "max"]).round(0).to_string())
print(t.groupby("Mars_month")[["Air_high_c", "Air_low_c", "Ground_high_c", "Ground_low_c", "Daylight_h"]].mean().round(1).to_string(), t[["Air_high_c", "Air_low_c", "Ground_high_c", "Ground_low_c"]].mean())
