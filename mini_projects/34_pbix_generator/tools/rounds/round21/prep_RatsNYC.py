"""Round 21: the clean table of the rat inspections. python -I prep_RatsNYC.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "RatsNYC", Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / f"{n}.csv", keep_default_na=False, dtype=str)
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
SPAN = lambda y: "2010 to 2019" if y < 2020 else "2020 and 2021" if y < 2022 else "2022 to 2026"
RES = {"Passed": "1 Passed", "Failed for Other Reason": "2 Failed, but no rat signs", "Failed for Rat Activity": "3 Rat signs", "Failed for Rat Activity and Other Reason": "3 Rat signs"}


def count(d):
    d["n"] = d.n.astype(int)
    d["Year_no"] = d.y.astype(int) if "y" in d else d.ym.str[:4].astype(int)
    d["Result_first"] = d.result.map(RES)
    assert d.Result_first.notna().all()
    d["rats"] = d.n.where(d.Result_first.eq("3 Rat signs"), 0)
    return d


m = count(read("month"))
m["Month_name"] = m.ym.str[5:7].astype(int).map(lambda x: MON[x - 1])
m = m.groupby(["Year_no", "Month_name", "borough", "Result_first"], as_index=False)[["n", "rats"]].sum()
month = pd.DataFrame({"Part": "Month", "Year_no": m.Year_no, "Month_name": m.Month_name, "Borough": m.borough, "Result_first": m.Result_first, "Inspections_n": m.n, "Rats_n": m.rats})

BAND = ["1 Under 10%", "2 10 to 19%", "3 20 to 29%", "4 30 to 39%", "5 40% or more"]
q = m.groupby("Year_no")[["n", "rats"]].sum()
month["Year_band"] = m.Year_no.map(pd.cut(q.rats / q.n, [-1, .1, .2, .3, .4, 2], right=False, labels=BAND).astype(str))

a = count(read("nta"))
a["Span"] = a.Year_no.map(SPAN)
a = a.groupby(["borough", "nta", "Span"], as_index=False)[["n", "rats"]].sum()
a["nta"] = a.nta.replace("", "Not given")
late = a[a.Span.eq("2022 to 2026")].groupby("nta").n.sum()
area = pd.DataFrame({"Part": "Area", "Borough": a.borough, "Neighbourhood": a.nta, "Span": a.Span, "Area_inspections": a.n, "Area_rats": a.rats, "Area_size": a.nta.map(late).fillna(0).ge(1500).map({True: "1,500 to 4,999", False: "Under 1,500"})})
area.loc[area.Neighbourhood.eq("Not given"), "Area_size"] = "Under 1,500"
area["Area_size"] = area.Area_size.mask(area.Neighbourhood.map(late).fillna(0).ge(5000) & area.Neighbourhood.ne("Not given"), "5,000 or more")
main = area[area.Span.eq("2022 to 2026")].sort_values("Area_inspections").drop_duplicates("Neighbourhood", keep="last").set_index("Neighbourhood").Borough
area["Borough"] = area.Neighbourhood.map(main).fillna(area.Borough).where(area.Neighbourhood.ne("Not given"), area.Borough)          # a few lots carry the borough of the other side of the border

area = area.groupby(["Part", "Borough", "Neighbourhood", "Span", "Area_size"], as_index=False)[["Area_inspections", "Area_rats"]].sum()

g = read("grid").astype({"a": float, "o": float, "n": int, "rat": int, "lots": int})
g = g[g.a.gt(12000)].groupby(["a", "o"], as_index=False)[["n", "rat", "lots"]].sum()
print("squares", len(g), "inspections", g.n.sum())
g = g[g.n.ge(15) & g.lots.ge(5)]
grid = pd.DataFrame({"Part": "Map", "Cell": "c " + g.a.astype(int).astype(str) + " " + g.o.astype(int).astype(str), "Lat": (g.a / 300).round(4), "Lon": (g.o / 225).round(4), "Band": pd.cut(g.rat / g.n, [-1, .1, .2, .3, .4, 2], right=False, labels=BAND).astype(str), "Map_inspections": g.n, "Map_rats": g.rat})
print("squares shown", len(grid), "with", g.n.sum(), "inspections")

s = read("signs")
s["n"], s["y"] = s.n.astype(int), s.y.astype(int)
NAME = {"Burrows": "Burrows", "Droppings": "Droppings", "Runways": "Runways and rub marks", "Gnawing": "Gnawing marks", "Tracks": "Tracks", "Rats": "Live rats", "Garbage": "Garbage", "Harborage": "Clutter and weeds", "Mice": "Mice"}
rows = [s.assign(sign="Any")]
for k, v in NAME.items():
    rows.append(s[s.observations.str.split(",").map(lambda x: k in [q.strip() for q in x])].assign(sign=v))
x = pd.concat(rows).groupby(["y", "borough", "sign"], as_index=False).n.sum()
signs = pd.DataFrame({"Part": "Signs", "Year_no": x.y, "Borough": x.borough, "Sign": x.sign, "Sign_n": x.n})

v = pd.concat([read(f"visits_{y}") for y in range(2010, 2027)])
v["d"] = pd.to_datetime(v.inspection_date)
first = v[v.inspection_type.eq("Initial") & v.result.str.contains("Rat Activity")].sort_values("d").drop_duplicates("job_id").set_index("job_id")
c = v[v.inspection_type.eq("Compliance")].join(first.d.rename("d0"), on="job_id", how="inner")
c = c[c.d > c.d0].sort_values("d").drop_duplicates("job_id").set_index("job_id")
OUT = {"Passed": "1 Passed", "Failed for Other Reason": "2 Failed, but no rat signs", "Failed for Rat Activity": "3 Rat signs again", "Failed for Rat Activity and Other Reason": "3 Rat signs again"}
first["out"] = c.result.map(OUT)
first["out"] = first.out.fillna("4 No second visit found")
days = (c.d.dt.normalize() - c.d0.dt.normalize()).dt.days
first["wait"] = pd.cut(days, [-1, 14, 28, 42, 56, 84, 9999], labels=["1 Within 2 weeks", "2 Weeks 3 and 4", "3 Weeks 5 and 6", "4 Weeks 7 and 8", "5 Weeks 9 to 12", "6 Later"]).astype(object)
first["wait"] = first.wait.fillna("No second visit")
first["y"] = first.d.dt.year
first["b"] = first.bbl.str[0].map({"1": "Manhattan", "2": "Bronx", "3": "Brooklyn", "4": "Queens", "5": "Staten Island"}).fillna("Not given")
z = first.groupby(["y", "b", "out", "wait"]).size().reset_index(name="n")
print("cases", len(first), first.out.value_counts().to_dict(), "median days", days.median())
visits = pd.DataFrame({"Part": "Second visit", "Year_no": z.y, "Borough": z.b, "Outcome": z.out, "Wait": z.wait, "Cases_n": z.n})

w = read("work")
w = w[~w.inspection_type.isin(["Initial", "Compliance"])]
ACT = {"Bait applied": "Bait applied", "Monitoring visit": "Bait checked", "Stoppage done": "Holes closed", "Cleanup done": "Clean-up"}
w["n"] = w.n.astype(int)
work = pd.DataFrame({"Part": "Work", "Year_no": w.y.astype(int), "Borough": w.borough, "Action": w.result.map(ACT), "Action_n": w.n})
assert work.Action.notna().all()

t = pd.concat([month, area, grid, signs, visits, work])
for k in ("Month_name", "Borough", "Result_first", "Neighbourhood", "Span", "Area_size", "Year_band", "Cell", "Band", "Sign", "Outcome", "Wait", "Action"):
    t[k] = t[k].fillna("(all)").replace("", "Not given")
for k in t.columns[t.columns.str.endswith(("_n", "_no", "inspections", "_rats"))]:
    t[k] = t[k].astype("Int64")
t.to_csv(CLEAN / "rats.csv", index=False)
print(len(t), t.groupby("Part").size().to_dict(), t.isna().sum().to_dict())
q = area[area.Area_size.ne("Under 1,500")].pivot_table(index="Neighbourhood", columns="Span", values=["Area_rats", "Area_inspections"], aggfunc="sum")
q = (q.Area_rats / q.Area_inspections * 100).round(1)
print(len(q), q.sort_values("2022 to 2026").iloc[[0, 1, 2, 3, 4, 5, -6, -5, -4, -3, -2, -1]])
print((signs.groupby("Sign").Sign_n.sum() / signs[signs.Sign.eq("Any")].Sign_n.sum()).round(4).to_dict())
