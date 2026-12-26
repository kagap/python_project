"""Round 22: the clean table of the ozone hole. python -I prep_OzoneHole.py RAW_DIR CLEAN_DIR"""
import html
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "OzoneHole", Path(sys.argv[2])
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
LONG = "January February March April May June July August September October November December".split()
BAND = ["1 Under 1 (no hole)", "2 1 to 5", "3 5 to 10", "4 10 to 15", "5 15 to 20", "6 20 to 25", "7 Over 25"]
dec = lambda y: (y // 10 * 10).astype(str) + "s"
nice = lambda s: s.dt.day.astype(str) + " " + s.dt.month.map(lambda m: LONG[m - 1])


def daily(k):
    o = {}
    for y in range(1979, 2027):
        for l in (RAW / f"{k}_{y}.txt").read_text().splitlines():
            if re.match(r"\d{4}-\d\d-\d\d", l):
                a = l.split()
                o[a[0]] = float(a[1])
    return pd.Series(o).where(lambda v: v > -9000)


D = pd.DataFrame({"a": daily("to3areas"), "m": daily("to3mins"), "d": daily("omds")})
D.index = pd.to_datetime(D.index)
D = D[D.a.notna() | D.m.notna()].rename_axis("date").reset_index()
D["y"], D["mo"] = D.date.dt.year, D.date.dt.month
D["pos"] = D.mo + (D.date.dt.day - 0.5) / D.date.dt.days_in_month
out = [pd.DataFrame({"Part": "Day", "Date": D.date.dt.strftime("%Y-%m-%d"), "Year_no": D.y, "Month_name": D.mo.map(lambda m: MON[m - 1]), "Decade": dec(D.y), "Area_mkm2": D.a, "Lowest_DU": D.m, "Mass_mt": D.d})]
doy = (D.date - pd.to_datetime(D.y.astype(str) + "-08-01")).dt.days
q = D[(doy >= 0) & D.a.notna()].assign(k=doy // 3).groupby(["y", "k"], as_index=False).a.mean()
b = np.select([q.a < 1, q.a < 5, q.a < 10, q.a < 15, q.a < 20, q.a <= 25], BAND[:6], BAND[6])
out.append(pd.DataFrame({"Part": "Cell", "Year_no": q.y, "Month_pos": (8 + (q.k * 3 + 1.5) / 153 * 5).round(3), "Band": b, "Cell": q.y.astype(str) + "/" + q.k.astype(str)}))
# one line a year; 1995 has no season
L = D[D.y != 1995]
g = L.dropna(subset=["a"]).groupby("y")
w = L[(L.date.dt.strftime("%m%d") >= "0907") & (L.date.dt.strftime("%m%d") <= "1013")].groupby("y").a.mean()
big, thin = L.loc[g.a.idxmax()].reset_index(drop=True), L.loc[L[L.mo >= 9].dropna(subset=["m"]).groupby("y").m.idxmin()].reset_index(drop=True)
Y = pd.DataFrame({"Part": "Year", "Year_no": big.y, "Year_label": "Year " + big.y.astype(str), "Decade": dec(big.y), "Largest": big.a, "Largest_date": nice(big.date), "Thinnest": thin.m, "Thinnest_date": nice(thin.date), "Season_mean": big.y.map(w).round(3),
                  "Days10": big.y.map(g.a.apply(lambda v: (v >= 10).sum())), "Days20": big.y.map(g.a.apply(lambda v: (v >= 20).sum())), "Mass_max": big.y.map(L.groupby("y").d.max())})
out.append(Y)
k = L[L.mo >= 8].assign(k=lambda v: (v.date - pd.to_datetime(v.y.astype(str) + "-08-01")).dt.days // 3)
k["Curve"] = dec(k.y)
c = pd.concat([k] + [k[k.y == y].assign(Curve=f"Year {y}") for y in (2002, 2019, 2026)]).dropna(subset=["a"]).groupby(["Curve", "k"], as_index=False)[["a", "m"]].mean()
c = c[c.Curve != "1970s"]
out.append(pd.DataFrame({"Part": "Curve", "Curve": c.Curve, "Month_pos": (8 + (c.k * 3 + 1.5) / 153 * 5).round(3), "Area_mkm2": c.a.round(3), "Lowest_DU": c.m.round(1)}))
Z = ["(world)", "1 South pole, 90-60\u00b0S", "2 60-30\u00b0S", "3 30-10\u00b0S", "4 Equator", "5 10-30\u00b0N", "6 30-60\u00b0N", "7 North pole, 60-90\u00b0N"]
for i in range(1, 13):
    r = [l.split() for l in (RAW / f"to3latbnds_{i:02d}.txt").read_text().splitlines() if re.match(r"\d{4}\s", l)]
    r = pd.DataFrame(r).astype(float).set_index(0)
    r.columns = Z
    r = r.where(r > 0).drop(columns="(world)").stack().rename("v").reset_index()
    r.columns = ["y", "Zone", "v"]
    r = r[r.y < 2027]
    out.append(pd.DataFrame({"Part": "Zone", "Year_no": r.y.astype(int), "Decade": dec(r.y.astype(int)), "Month_name": MON[i - 1], "Zone": r.Zone, "Ozone_DU": r.v}))
for f, n in (("f11", "CFC-11"), ("f12", "CFC-12"), ("f113", "CFC-113")):
    r = [l.split() for l in (RAW / f"{f}.txt").read_text().splitlines() if re.match(r"\s*\d{4}\s+\d+\s", l)]
    r = pd.DataFrame([(int(v[0]), int(v[1]), float(v[6])) for v in r], columns=["y", "mo", "v"]).dropna()
    s = r.groupby("y").v.agg(["mean", "size"]).reset_index()
    print(n, r.iloc[0].tolist(), r.iloc[-1].tolist(), "peak", r.loc[r.v.idxmax()].tolist(), s.tail(3).values.tolist(), s.loc[s["mean"].idxmax()].tolist())
    s = s[s["size"] >= 6]
    out.append(pd.DataFrame({"Part": "Air", "Gas": n, "Year_no": s.y, "Ppt": s["mean"].round(2)}))
t = (RAW / "odgi.html").read_text(encoding="utf-8", errors="replace")
rows = [[re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]*>", "", v))).strip() for v in re.findall(r"<t[dh].*?</t[dh]>", x, re.S)] for x in re.findall(r"<tr.*?</tr>", t[t.find("Table 1"):], re.S)]
h = next(i for i, r in enumerate(rows) if r and r[0] == "Year")
G = {"CFC-12": "CFC-12", "CFC-11": "CFC-11", "CH3Cl": "Methyl chloride", "CH3Br": "Methyl bromide", "CCl4": "Carbon tetrachloride", "CH3CCl3": "Methyl chloroform", "halons": "Halons", "CFC-113": "CFC-113", "HCFCs": "HCFCs", "WMO Minor": "Other gases"}
for r in rows[h + 1:]:
    if not re.match(r"\d{4}$", r[0]):
        break
    v = dict(zip(rows[h], r))
    assert abs(sum(int(v[x]) for x in G) - int(v["SUM* (ppt)"])) <= 6, r
    out.append(pd.DataFrame({"Part": "Halogen", "Gas": list(G.values()), "Year_no": int(r[0]), "Halogen_ppt": [int(v[x]) for x in G]}))
    out.append(pd.DataFrame({"Part": "Index", "Year_no": [int(r[0])], "Odgi": [float(v["ODGI(new) Antarctic"])]}))
t = pd.concat(out)
for x in ("Date", "Largest_date", "Thinnest_date"):
    t[x] = t[x].fillna("")
for x in ("Month_name", "Decade", "Band", "Cell", "Curve", "Year_label", "Zone", "Gas"):
    t[x] = t[x].fillna("(all)")
for x in ("Year_no", "Days10", "Days20", "Halogen_ppt"):
    t[x] = t[x].astype("Int64")
t.to_csv(CLEAN / "ozone.csv", index=False)
print(len(t), t.Part.value_counts().to_dict(), t[t.Part == "Cell"].Band.value_counts().sort_index().to_dict())
print(Y.nlargest(6, "Largest")[["Year_no", "Largest", "Largest_date"]].values.tolist(), Y.nsmallest(6, "Thinnest")[["Year_no", "Thinnest", "Thinnest_date"]].values.tolist())
print(Y.set_index("Year_no")[["Season_mean", "Days20", "Days10"]].groupby(lambda y: y // 10 * 10).mean().round(2))
for a, b in ((1996, 2005), (2006, 2015), (2016, 2025), (2017, 2026)):
    v = Y[Y.Year_no.between(a, b)]
    print(a, b, v[["Season_mean", "Largest", "Thinnest", "Days20"]].mean().round(2).to_dict())
print(Y.nlargest(8, "Season_mean")[["Year_no", "Season_mean"]].values.tolist())
z = t[t.Part == "Zone"]
print(z.pivot_table(index="Zone", columns="Decade", values="Ozone_DU").round(0)); print(z[z.Month_name == "10 Oct"].pivot_table(index="Zone", columns="Decade", values="Ozone_DU").round(0))
