"""Round 23: the clean table of the solar flares, one row per flare. python -I prep_SolarFlares.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

f = pd.read_csv(Path(sys.argv[1]) / "SolarFlares" / "flares.csv", parse_dates=["time", "start_time", "end_time"], low_memory=False)
lat, lon = (f[f"flare_loc_swpc_hgs_{k}"].fillna(f[f"flare_loc_xrs_hgs_{k}"]) for k in ("lat", "lon"))
cyc = pd.cut(f.time, pd.to_datetime(["1990-01-01", "1996-08-01", "2008-12-01", "2019-12-01", "2100-01-01"]), right=False, labels=["Cycle 22 (end)", "Cycle 23", "Cycle 24", "Cycle 25 (so far)"]).astype(str)
t = pd.DataFrame({"Flare": f.flare_class.str.cat(f.time.dt.strftime("%Y-%m-%d %H:%M"), sep=" "), "Date": f.time.dt.strftime("%Y-%m-%d"), "Year_no": f.time.dt.year, "Class": f.flare_class.str[0],
                  "Strength_x": (f.xrsb_irrad / 1e-4).round(6), "Minutes": (f.end_time - f.start_time).dt.total_seconds() / 60, "Energy_jm2": f.integrated_irrad_end, "Quiet_glow": f.background_irrad, "Cycle": cyc,
                  "Latitude_deg": lat.round(1), "Longitude_deg": lon.round(1)})
t["Year_pos"] = (f.time.dt.year + (f.time.dt.dayofyear - 1) / 365.25).round(3)
ar = f.active_region
first = f.groupby("active_region").time.min().dt.strftime("%b %Y")
t["Region"] = ar.map(lambda v: f"AR {int(v):04d}, {first[v]}" if v == v else "(not given)")
q = f.time.dt.year.astype(str) + "q" + f.time.dt.quarter.astype(str)
band = (lat // 2 * 2 + 1).where(lat.abs() <= 45)
t["Cell"] = [f"{a} {int(b):+d}" if b == b and c in "CMX" else "(none)" for a, b, c in zip(q, band, t.Class)]
t["Belt"] = ["(none)" if c == "(none)" else "North" if b > 0 else "South" for c, b in zip(t.Cell, band)]
t["Star"] = "Sun"                                             # one label for all rows: it gives a chart of one line its own colour
t["Many"] = t.Cell.map(t.Cell.value_counts()).map(lambda n: "1 to 4 flares" if n < 5 else "5 to 19 flares" if n < 20 else "Over 19 flares").where(t.Belt.ne("(none)"), "(none)")
t["Power"] = pd.cut(t.Strength_x, [0, 1, 5, 10, 100], right=False, labels=["(under X1)", "X 1 to 5", "X 5 to 10", "X10 and more"]).astype(str)
t["Cell_x"] = (f.time.dt.year + (f.time.dt.quarter - 0.5) / 4).where(t.Cell.ne("(none)"))
t["Cell_y"] = band.where(t.Cell.ne("(none)"))
t.to_csv(Path(sys.argv[2]) / "flares.csv", index=False)
big = t.Class.isin(["M", "X"])
print(len(t), t.Cell.nunique(), t[big].groupby("Cycle").size(), t[t.Class.eq("X")].groupby("Cycle").size())
e = t.groupby("Class").Energy_jm2.sum(); print((e / e.sum()).round(4).to_dict(), t.Class.value_counts(normalize=True).round(4).to_dict())
z = t[t.Cell.ne("(none)")]; print(z.groupby("Year_no").Latitude_deg.agg([lambda s: s.abs().median(), "size"]).T.round(1).to_string(), (z.Latitude_deg.abs() <= 35).mean(), (z.Latitude_deg.abs() < 5).mean())
print(t.groupby("Year_no").Quiet_glow.median().map("{:.2e}".format).to_dict())
print(t[big & t.Region.ne("(not given)")].Region.value_counts().head(14), big.sum(), (big & t.Region.ne("(not given)")).sum())
m = t[big].groupby(t.Date.str[:7]).size(); print(m.nlargest(5)); y = t.groupby(["Year_no", "Class"]).size().unstack(); print(y.X.nlargest(3), (y.M + y.X).nlargest(3))
r = t[t.Region.ne("(not given)")].assign(b=big).groupby("Region").b.sum().sort_values(ascending=False)
print("regions", len(r), "with a big flare", (r > 0).sum(), "top 5% hold", r.head(round(len(r) * 0.05)).sum() / r.sum(), round(len(r) * 0.05))
