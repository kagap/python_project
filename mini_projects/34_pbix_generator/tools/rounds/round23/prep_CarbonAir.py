"""Round 23: the clean table of the CO2 in the air. python -I prep_CarbonAir.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "CarbonAir", Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / n, comment="#")
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
i = pd.read_csv(RAW / "ice.txt", comment="#", sep="\t", encoding="utf-8-sig")
i["yr"] = 1950 - i.age_gas_calBP
y = read("co2_annmean_mlo.csv")
old = i[i.yr < 1959].copy()                                                         # the ice until the instrument on Mauna Loa starts
ice = pd.concat([pd.DataFrame({"Time_no": old.yr.round(1), "CO2_ppm": old.co2_ppm, "Source_kind": "Air bubble in ice"}), pd.DataFrame({"Time_no": y.year + 0.5, "CO2_ppm": y["mean"], "Source_kind": "Mauna Loa, yearly average"})])
ice = ice.groupby(["Time_no", "Source_kind"], as_index=False).CO2_ppm.mean().round({"CO2_ppm": 2})
ice["Part"] = "Ice and air"
m = read("co2_mm_mlo.csv")
mm = pd.DataFrame({"Part": "Monthly", "Time_no": m["decimal date"].round(3), "Year_no": m.year, "Month_no": m.month, "Month_name": m.month.map(lambda k: MON[k - 1]), "CO2_ppm": m.average, "Trend_ppm": m.deseasonalized, "Source_kind": "Mauna Loa, monthly average"})
yy = pd.DataFrame({"Part": "Yearly", "Year_no": y.year, "Time_no": y.year + 0.5, "CO2_ppm": y["mean"], "Source_kind": "Mauna Loa, yearly average"})
g = read("co2_gr_mlo.csv")
gg = pd.DataFrame({"Part": "Growth", "Year_no": g.year, "Time_no": g.year.astype(float), "Growth_ppm": g["ann inc"], "Decade": (g.year // 10 * 10).astype(str) + "s", "Source_kind": "Mauna Loa, growth in the year"})
b = m[m.year.between(2016, 2025)]
s = (b.average - b.deseasonalized).groupby(b.month).mean()
br = pd.DataFrame({"Part": "Breath", "Month_no": s.index, "Month_name": [MON[k - 1] for k in s.index], "Season_ppm": s.round(3).values, "Source_kind": "Mauna Loa, average 2016 to 2025"})
t = pd.concat([ice, mm, yy, gg, br], ignore_index=True)
for c in ("Decade", "Month_name"):
    t[c] = t[c].fillna("(none)")
for c in ("Year_no", "Month_no"):
    t[c] = t[c].astype("Int64")
CLEAN.mkdir(exist_ok=True, parents=True)
t.to_csv(CLEAN / "CarbonAir.csv", index=False)
print(t.Part.value_counts().to_dict(), i[i.yr < 1750].co2_ppm.max(), (i.yr < 1750).sum(), i.yr.min())
print(s.round(2).to_dict(), "swing", s.max() - s.min())
e = m[m.year.between(1959, 1968)]; e = (e.average - e.deseasonalized).groupby(e.month).mean(); print("swing 1959-68", e.max() - e.min())
print(g.groupby(g.year // 10 * 10)["ann inc"].agg(["mean", "size"]), y["mean"].iloc[-1] / y["mean"].iloc[0])
