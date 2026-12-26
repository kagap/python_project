"""Round 22: the clean table of the sea ice. python -I prep_SeaIce.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "SeaIce", Path(sys.argv[2])
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
LONG = "January February March April May June July August September October November December".split()
POLE = {"N": "Arctic", "S": "Antarctic"}
BAND = ["1 Over 2 less", "2 1 to 2 less", "3 0.5 to 1 less", "4 Near the average", "5 0.5 to 1 more", "6 Over 1 more"]
NAME = {"Baffin": "Baffin Bay", "Barents": "Barents Sea", "Beaufort": "Beaufort Sea", "Bering": "Bering Sea", "CanadianArchipelago": "Canadian islands", "Central-Arctic": "Central Arctic", "Chukchi": "Chukchi Sea", "East-Siberian": "East Siberian Sea", "Greenland": "Greenland Sea", "Hudson": "Hudson Bay", "Kara": "Kara Sea", "Laptev": "Laptev Sea",
        "Okhotsk": "Sea of Okhotsk", "St-Lawrence": "Gulf of St Lawrence", "Bell-Amundsen": "Bellingshausen and Amundsen", "Indian": "Indian Ocean side", "Pacific": "Pacific Ocean side", "Ross": "Ross Sea", "Weddell": "Weddell Sea"}
dec = lambda y: (y // 10 * 10).astype(str) + "s"
nice = lambda s: s.dt.day.astype(str) + " " + s.dt.month.map(lambda m: LONG[m - 1])
out = []
for h, pole in POLE.items():
    d = pd.read_csv(RAW / f"{h}_seaice_extent_daily_v4.0.csv", skiprows=[1], skipinitialspace=True)
    d.columns = [c.strip() for c in d.columns]
    d["date"] = pd.to_datetime(d[["Year", "Month", "Day"]])
    c = pd.read_csv(RAW / f"{h}_seaice_extent_climatology_1981-2010_v4.0.csv", skiprows=1, skipinitialspace=True)
    c.columns = [x.strip() for x in c.columns]
    d["doy"] = d.date.dt.dayofyear
    d["diff"] = d.Extent - d.doy.map(c.set_index("DOY")["Average Extent"])
    out.append(pd.DataFrame({"Part": "Day", "Pole": pole, "Date": d.date.dt.strftime("%Y-%m-%d"), "Year_no": d.Year, "Month_name": d.Month.map(lambda m: MON[m - 1]), "Decade": dec(d.Year), "Extent_mkm2": d.Extent, "Difference": d["diff"].round(3)}))
    d = d[d.Year >= 1979]
    pos = lambda k, n: 1 + (k * n + n / 2) / 366 * 12
    q = d.assign(k=((d.doy - 1) // 6).clip(upper=60)).groupby(["Year", "k"], as_index=False)["diff"].mean()
    b = np.select([q["diff"] < -2, q["diff"] < -1, q["diff"] < -0.5, q["diff"] <= 0.5, q["diff"] <= 1], BAND[:5], BAND[5])
    out.append(pd.DataFrame({"Part": "Cell", "Pole": pole, "Year_no": q.Year, "Decade": dec(q.Year), "Month_pos": pos(q.k, 6).round(3), "Band": b, "Difference": q["diff"].round(3), "Cell": pole[:3] + " " + q.Year.astype(str) + "/" + q.k.astype(str)}))
    d["k"] = ((d.doy - 1) // 5).clip(upper=72)
    e = d[d.Year >= 1980]
    q = e.assign(Curve=dec(e.Year)).groupby(["Curve", "k"], as_index=False).Extent.mean()
    one = {"Arctic": [2012], "Antarctic": [2014, 2023]}[pole]
    q = pd.concat([q] + [e[e.Year == y].assign(Curve=f"Year {y}").groupby(["Curve", "k"], as_index=False).Extent.mean() for y in one])
    out.append(pd.DataFrame({"Part": "Curve", "Pole": pole, "Curve": q.Curve, "Month_pos": pos(q.k, 5).round(3), "Extent_mkm2": q.Extent.round(4)}))
    g = d.groupby("Year").Extent
    lo, hi = d.loc[g.idxmin()].reset_index(drop=True), d.loc[g.idxmax()].reset_index(drop=True)
    out.append(pd.DataFrame({"Part": "Year", "Pole": pole, "Year_no": lo.Year, "Year_label": "Year " + lo.Year.astype(str), "Decade": dec(lo.Year), "Low": lo.Extent, "Low_date": nice(lo.date), "High": hi.Extent, "High_date": nice(hi.date)}))
    e = d[~((d.Month == 2) & (d.Day == 29))]
    for kind, w in (("Record low", e.loc[e.groupby(["Month", "Day"]).Extent.idxmin()]), ("Record high", e.loc[e.groupby(["Month", "Day"]).Extent.idxmax()])):
        w = w.groupby("Year").size().reset_index(name="n")
        out.append(pd.DataFrame({"Part": "Record", "Pole": pole, "Kind": kind, "Year_no": w.Year, "Year_label": "Year " + w.Year.astype(str), "Decade": dec(w.Year), "Record_days": w.n}))
    m = pd.ExcelFile(RAW / "Sea_Ice_Index_Monthly_Data_by_Year_G02135_v4.0.xlsx").parse(f"{h}H-Extent", index_col=0)
    for mm in ("March", "September", "February"):
        s = m.loc[1979:2026, mm].astype(float)
        print(pole, mm, "trend a year", round(np.polyfit(s.index, s, 1)[0], 4), "1980s", round(s[1980:1989].mean(), 3), "2020s", round(s[2020:2026].mean(), 3))
    s = m.loc[1979:2025, "Annual"].astype(float)
    print("annual lowest", s.nsmallest(4).to_dict())
    x = pd.ExcelFile(RAW / f"{h}_Sea_Ice_Index_Regional_Daily_Data_G02135_v4.0.xlsx")
    for s in [s for s in x.sheet_names if s.endswith("Extent-km^2")]:
        r = x.parse(s)
        r["month"] = r.month.ffill()
        yc = [c for c in r.columns if str(c)[:4].isdigit()]
        r = r.melt(["month", "day"], yc, "y", "v").dropna(subset=["v"])
        r["y"] = r.y.astype(str).str[:4].astype(int)
        r = r[r.y >= 1980].groupby(["y", "month"], as_index=False).v.mean()
        r["Decade"] = dec(r.y)
        r = r.groupby(["Decade", "month"], as_index=False).v.mean()
        out.append(pd.DataFrame({"Part": "Region", "Pole": pole, "Region": NAME[s.replace("-Extent-km^2", "")], "Decade": r.Decade, "Month_name": r.month.map(lambda v: MON[LONG.index(v.strip())]), "Region_km2": r.v.round(0)}))
t = pd.concat(out)
GROUP = {"Barents Sea": "Barents and Kara", "Kara Sea": "Barents and Kara", "Laptev Sea": "Laptev, East Siberian", "East Siberian Sea": "Laptev, East Siberian", "Beaufort Sea": "Beaufort, Chukchi", "Chukchi Sea": "Beaufort, Chukchi", "Hudson Bay": "Hudson, Baffin", "Baffin Bay": "Hudson, Baffin",
         "Bering Sea": "Southern seas", "Sea of Okhotsk": "Southern seas", "Gulf of St Lawrence": "Southern seas", "Greenland Sea": "Greenland", "Canadian islands": "Canadian islands"}
now = t[t.Part.eq("Region") & t.Decade.eq("2020s")].assign(Part="Region 2020s", Region=lambda v: v.Region.map(GROUP).fillna(v.Region))
now = now.groupby(["Part", "Pole", "Region", "Decade", "Month_name"], as_index=False).Region_km2.sum()
south = t.Part.eq("Region") & t.Pole.eq("Antarctic")
t.loc[south, "Region"] = t[south].Region + " (S)"
t = pd.concat([t, now])
for c in ("Date", "Low_date", "High_date"):
    t[c] = t[c].fillna("")
for c in ("Month_name", "Decade", "Band", "Cell", "Curve", "Year_label", "Kind", "Region"):
    t[c] = t[c].fillna("(all)")
for c in ("Year_no", "Record_days", "Region_km2"):
    t[c] = t[c].astype("Int64")
t.to_csv(CLEAN / "seaice.csv", index=False)
print(len(t), t.Part.value_counts().to_dict())
print(t[t.Part == "Cell"].groupby(["Pole", "Band"]).size())
for p in POLE.values():
    y = t[(t.Part == "Year") & (t.Pole == p)]
    print(y.nsmallest(5, "Low")[["Year_no", "Low", "Low_date"]].to_string(), y.nlargest(5, "High")[["Year_no", "High", "High_date"]].to_string(), y.nsmallest(4, "High")[["Year_no", "High", "High_date"]].to_string(), y.groupby("Decade")[["Low", "High"]].mean())
    w = t[(t.Part == "Record") & (t.Pole == p)]
    print(w.pivot_table(index="Decade", columns="Kind", values="Record_days", aggfunc="sum"), w[w.Kind == "Record low"].nlargest(6, "Record_days")[["Year_no", "Record_days"]].values.tolist())
r = t[t.Part == "Region"]
print((r.pivot_table(index="Region", columns="Decade", values="Region_km2").astype(float) / 1000).round(0))
q = r[r.Month_name.eq("09 Sep") & r.Pole.eq("Arctic") | r.Month_name.eq("02 Feb") & r.Pole.eq("Antarctic")].pivot_table(index="Region", columns="Decade", values="Region_km2").astype(float)
print((q / 1000).round(0).assign(ch=(q["2020s"] / q["1980s"] - 1).round(3)))
