"""Round 23: the clean table of the London Underground. python -I prep_TubeLondon.py RAW_DIR CLEAN_DIR"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "TubeLondon", Path(sys.argv[2])
DAY = {"MON": "1 Monday", "TWT": "2 Tuesday to Thursday", "FRI": "3 Friday", "SAT": "4 Saturday", "SUN": "5 Sunday"}
sheet = lambda d, s: pd.read_excel(RAW / f"NBT25{d}.xlsx", sheet_name=s, header=2)
quarters = lambda f: [k for k in f.columns if isinstance(k, str) and re.fullmatch(r"\d{4}-\d{4}", k)]
FIX = {"Paddington TfL": "Paddington", "Edgware Road (Bak)": "Edgware Road (Bakerloo)", "Edgware Road (DIS)": "Edgware Road (Circle)", "Hammersmith (DIS)": "Hammersmith (District)", "Heathrow Terminals 123 LU": "Heathrow Terminals 2 & 3"}
name = lambda s: FIX.get(s, re.sub(r" LU$", "", s))
POS = {"Bank and Monument": "Bank", "Edgware Road (Circle)": "Edgware Road (Circle Line)", "Hammersmith (District)": "Hammersmith (Dist&Picc Line)", "Hammersmith (H&C)": "Hammersmith (H&C Line)", "Shepherd's Bush": "Shepherd's Bush (Central)"}
where = {s["commonName"].replace(" Underground Station", ""): (s["lat"], s["lon"]) for f in RAW.glob("sp_*.json") for s in json.loads(f.read_text(encoding="utf-8"))}
out = []

b = pd.read_excel(RAW / "boarders.xlsx", header=2)
b = b[b["Line Code"].notna() & b.Mode.isin(["LU", "EZL"])].melt(["Mode", "Line Code", "Line Name"], list(range(2016, 2026)), "Year_no", "People")
b["Line Name"] = b["Line Name"].replace({"Elizabeth Line": "Elizabeth line", "H&C and Circle": "Circle, Hammersmith & City"})
out.append(pd.DataFrame({"Part": b.Mode.map({"LU": "Line and year", "EZL": "Elizabeth line and year"}), "Year_no": b.Year_no, "Line_name": b["Line Name"], "People": b.People}))

E_, X_ = {d: sheet(d, "Station_Entries") for d in DAY}, {d: sheet(d, "Station_Exits") for d in DAY}
hour = lambda f, h: f[[k for k in quarters(f) if int(k[:2]) == h]].sum(axis=1)
PERIOD = [(5, "1 Early"), (7, "2 Morning rush"), (10, "3 Midday"), (16, "4 Evening rush"), (19, "5 Evening"), (22, "6 Late")]
for d, label in DAY.items():
    e, x = (f[f.ASC.str.endswith("u", na=False)] for f in (E_[d], X_[d]))
    q = e[quarters(e)].sum()
    t = pd.DataFrame({"Quarter": [f"{k[:2]}:{k[2:4]}" for k in q.index], "People": q.values})
    t["h"] = t.Quarter.str[:2].astype(int)
    t["Hour_text"] = t.Quarter.str[:2] + "h"
    t["Half_hour"] = t.Quarter.str[:3] + t.Quarter.str[3:].map({"00": "00", "15": "00", "30": "30", "45": "30"})
    t["Half_hour"] = [("next day " if h < 5 else "") + v for h, v in zip(t.h, t.Half_hour)]
    t["Period"] = t.h.map(lambda h: "6 Late" if h < 5 else [n for a, n in PERIOD if h >= a][-1])
    out.append(t.drop(columns="h").assign(Part="Entries by quarter hour", Day_type=label))
    for h in range(24):
        for f, w in ((e, "In"), (x, "Out")):
            v = hour(f, h)
            out.append(pd.DataFrame({"Part": "Station and hour", "Day_type": label, "Station": f.Station.map(name), "Hour_text": f"{h:02d}h", "Way": w, "People": v}).query("People > 0"))

a = []
for y in range(2017, 2026):
    s = list(pd.read_excel(RAW / f"ac{y}.xlsx", sheet_name=None, header=None).values())[-1]
    i = 0 if s.iloc[:, 0].eq("LU").any() else 1
    s = s[s.iloc[:, i].eq("LU")]
    a.append(pd.DataFrame({"ASC": s.iloc[:, i + 2], "Year_no": y, "People": pd.to_numeric(s.iloc[:, -1], errors="coerce")}))
a = pd.concat(a)
a = a[a.People.gt(0)]
e, x = (f["TWT"][f["TWT"].ASC.str.endswith("u", na=False)].set_index("ASC") for f in (E_, X_))
names = e.Station.map(name)
print("not in the station list:", sorted(set(a.ASC) - set(names.index)), "no count for 2025:", sorted(set(names.index) - set(a[a.Year_no.eq(2025)].ASC)))
a = a[a.ASC.isin(names.index)]
st = pd.DataFrame({"Station": names, "In_morning": e["AM Peak"], "Out_morning": x["AM Peak"], "People": a[a.Year_no.eq(2025)].set_index("ASC").People})
st["r"] = st.In_morning / (st.In_morning + st.Out_morning)
st["Morning"] = pd.cut(st.r, [-1, 0.4, 0.6, 2], labels=["3 Work: more come out", "2 A bit of both", "1 Home: more go in"]).astype(str)
p = st.Station.map(lambda s: where[POS.get(s, s)])
st["Lat"], st["Lon"] = p.str[0], p.str[1]
print(st.Morning.value_counts().to_dict(), st.isna().sum().to_dict())
kind = st.Morning.to_dict()
# the map names only some stations; the others get an invisible text of their own, because the labels of a bubble chart are its categories
SHOWN = "Chesham,Amersham,Watford,Uxbridge,Epping,Upminster,Morden,Wimbledon,Richmond,Heathrow Terminals 2 & 3,Cockfosters,High Barnet,Stanmore,Edgware,Brixton,Walthamstow Central,Barking,North Greenwich,Ealing Broadway".split(",")
assert set(SHOWN) <= set(st.Station)
st["Map_label"] = [s if s in SHOWN else f"{i:09b}".replace("0", "\u200b").replace("1", "\u200c") for i, s in enumerate(st.Station)]
out.append(st.drop(columns="r").assign(Part="Station", Year_no=2025))
out.append(pd.DataFrame({"Part": "Station and year", "Station": a.ASC.map(names), "Year_no": a.Year_no, "People": a.People, "Morning": a.ASC.map(kind)}))

L, F = sheet("TWT", "Link_Loads"), sheet("TWT", "Link_Frequencies")
L = L[L.Line.isin(["Bakerloo", "Central", "District", "H&C and Circle", "Jubilee", "Metropolitan", "Northern", "Piccadilly", "Victoria", "Waterloo & City"])].merge(F, on="Link", suffixes=("", "_f"))
for h in range(24):
    k = [c for c in quarters(L) if int(c[:2]) == h and c + "_f" in L]
    t = pd.DataFrame({"Part": "Stretch and hour", "Line_name": L.Line.replace({"H&C and Circle": "Circle, Hammersmith & City"}), "Way": L.Dir, "Hour_text": f"{h:02d}h", "People": L[k].sum(axis=1), "Trains": L[[c + "_f" for c in k]].sum(axis=1)})
    t["Stretch"] = [f"{o:02d} {name(p)} > {name(r)}" for o, p, r in zip(L.Order.astype(int), L["From Station"], L["To Station"])]
    out.append(t[t.Trains.gt(0)])

d = pd.concat(out, ignore_index=True)
d["Day_type"] = d.Day_type.fillna(d.Part.map({"Stretch and hour": "2 Tuesday to Thursday"}))
for c in ("Line_name", "Day_type", "Quarter", "Hour_text", "Half_hour", "Period", "Station", "Way", "Morning", "Stretch", "Map_label"):
    d[c] = d[c].fillna("(all)")
for c in ("People", "In_morning", "Out_morning", "Trains"):
    d[c] = d[c].round(1)
d["Year_no"] = d.Year_no.fillna(2025).astype(int)
d.to_csv(CLEAN / "tube.csv", index=False)
print(len(d), d.Part.value_counts().to_dict())
