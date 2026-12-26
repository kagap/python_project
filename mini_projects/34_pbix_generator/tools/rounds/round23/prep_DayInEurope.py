"""Round 23: the clean table of the day in Europe. python -I prep_DayInEurope.py RAW_DIR CLEAN_DIR"""
import math
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "DayInEurope", Path(sys.argv[2])
GEO = dict(AT="Austria", BG="Bulgaria", DE="Germany", EE="Estonia", FI="Finland", HR="Croatia", HU="Hungary", NL="Netherlands", NO="Norway", PL="Poland", RS="Serbia")
SEX = dict(F="Women", M="Men", T="Everybody")
KIND = {"AC0_X_021": "1 Sleep and washing", "AC021": "2 Eating", "AC1_2": "3 Work and study", "AC910_920": "4 Way to work or school", "AC3_713_936-980": "5 Home, shopping, care", "AC4-8_998_X_713_821": "6 Free time", "AC821": "7 Television", "AC995-999": "8 Not stated"}
MAIN = {"AC01": "Sleep", "AC021": "Eating", "AC03": "Washing and dressing", "AC1": "Paid work", "AC2": "Study", "AC3_713": "Home, shopping, care", "AC4-8_998_X_713": "Free time", "AC9": "Travel and not stated"}
SCREEN = {"AC821": "1 Television and video", "AC733-735": "2 Computer and video games", "AC72": "3 Other computer time", "AC514-516": "4 Calls, chats, social media"}
AGE = {"Y10-14": "10 to 14", "Y15-24": "15 to 24", "Y25-34": "25 to 34", "Y35-44": "35 to 44", "Y45-54": "45 to 54", "Y55-64": "55 to 64", "Y65-74": "65 to 74", "Y_GE75": "75 or older", "TOTAL": "All ages"}
minutes = lambda s: s.map(lambda v: int(v.split(":")[0]) * 60 + int(v.split(":")[1]))

q = pd.read_csv(RAW / "tus_20startime.csv")
q = q[q.startime.ne("TOTAL") & q.acl18.isin(KIND)]
clock = pd.DataFrame({"Part": "Clock", "Country": q.geo.map(GEO), "Sex": q.sex.map(SEX), "Activity": q.acl18.map(KIND), "Clock_time": q.startime.str[1:3] + ":" + q.startime.str[3:5], "Hour_no": (q.startime.str[1:3].astype(int) + q.startime.str[3:5].astype(int) / 60).round(4), "Share_pct": q.OBS_VALUE})
a = pd.read_csv(RAW / "tus_20age.csv")
a = a[a.unit.eq("TIME_SP") & a.age.isin(AGE)]
main = a[a.acl18.isin(MAIN)]
act = pd.DataFrame({"Part": "Day", "Country": main.geo.map(GEO), "Sex": main.sex.map(SEX), "Age": main.age.map(AGE), "Activity": main.acl18.map(MAIN), "Minutes_n": minutes(main.OBS_VALUE)})
sc = a[a.acl18.isin(SCREEN)]
scr = pd.DataFrame({"Part": "Screens", "Country": sc.geo.map(GEO), "Sex": sc.sex.map(SEX), "Age": sc.age.map(AGE), "Activity": sc.acl18.map(SCREEN), "Minutes_n": minutes(sc.OBS_VALUE)})
o = pd.read_csv(RAW / "tus_00age.csv")
o = o[o.unit.eq("TIME_SP") & o.acl00.eq("AC82") & o.age.eq("Y45-64") & o.sex.eq("T") & o.TIME_PERIOD.eq(2010) & o.geo.isin(GEO)]
n = pd.read_csv(RAW / "tus_20age.csv")
n = n[n.unit.eq("TIME_SP") & n.acl18.eq("AC821") & n.age.eq("Y45-64") & n.sex.eq("T") & n.geo.isin(o.geo)]
tv = pd.concat([pd.DataFrame({"Part": "Ten years", "Country": x.geo.map(GEO), "Sex": "Everybody", "Age": "45 to 64", "Activity": "Television and video", "Survey_round": r, "Minutes_n": minutes(x.OBS_VALUE)}) for x, r in ((o, "Round 2010"), (n, "Round 2020"))])

e = clock[clock.Sex.eq("Everybody")].groupby(["Hour_no", "Clock_time", "Activity"], as_index=False).Share_pct.mean()          # each country counts the same
dots = []
for (h, t), g in e.groupby(["Hour_no", "Clock_time"]):                      # 144 spokes of 20 dots, noon at the top, midnight at the foot
    v = g.set_index("Activity").Share_pct
    v = v / v.sum() * 20
    c = v.astype(int)
    for k in (v - c).nlargest(20 - int(c.sum())).index:
        c[k] += 1
    w, i = math.radians((h + 1 / 12 - 12) * 15), 0
    for k in sorted(c.index):
        for _ in range(c[k]):
            r = 126 + i * 10.4
            dots.append(dict(Part="Ring", Dot=f"{t} dot {i + 1}", Dot_x=round(400 + r * math.sin(w), 1), Dot_y=round(360 + r * math.cos(w), 1), Activity=k, Clock_time=t))
            i += 1
t = pd.concat([clock, act, scr, tv, pd.DataFrame(dots)])
for c in ("Country", "Sex", "Age", "Activity", "Survey_round", "Dot", "Clock_time"):
    t[c] = t[c].fillna("(all)")
t["Clock_time"] = t.Clock_time.map(lambda v: v if v == "(all)" else "at " + v)
t["Minutes_n"] = t.Minutes_n.astype("Int64")
t.to_csv(CLEAN / "timeuse.csv", index=False)
print(len(t), t.groupby("Part").size().to_dict(), len(dots))
x = act[(act.Sex == "Everybody") & (act.Age == "All ages")].groupby("Activity").Minutes_n.mean()
print(x, x.sum())
z = act[(act.Age == "All ages") & act.Activity.isin(["Paid work", "Home, shopping, care"])].pivot(index="Country", columns=["Activity", "Sex"], values="Minutes_n")
print(z, z.mean())
print(scr[scr.Sex == "Everybody"].groupby(["Age", "Activity"]).Minutes_n.mean().unstack().round(1).assign(s=lambda q: q.sum(axis=1)))
print(tv.pivot(index="Country", columns="Survey_round", values="Minutes_n"), tv.groupby("Survey_round").Minutes_n.mean())
s = clock[(clock.Sex == "Everybody") & clock.Activity.str.startswith("1") & (clock.Clock_time == "07:00")].set_index("Country").Share_pct
print(s.sort_values(), s.mean())
print(act[(act.Sex == "Everybody") & (act.Age == "All ages") & act.Activity.isin(["Sleep", "Eating"])].pivot(index="Country", columns="Activity", values="Minutes_n"))
