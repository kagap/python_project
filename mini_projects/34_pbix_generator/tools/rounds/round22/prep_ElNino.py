"""Round 22: the clean table of El Nino and La Nina. python -I prep_ElNino.py RAW_DIR CLEAN_DIR"""
import re
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "ElNino", Path(sys.argv[2])
SEAS = "DJF,JFM,FMA,MAM,AMJ,MJJ,JJA,JAS,ASO,SON,OND,NDJ".split(",")
MON = "Jan,Feb,Mar,Apr,May,Jun,Jul,Aug,Sep,Oct,Nov,Dec".split(",")
REG = {"12": "Nino 1+2 (coast of Peru)", "3": "Nino 3 (east)", "34": "Nino 3.4 (middle)", "4": "Nino 4 (west)"}
EN, LN, NO = "El Nino", "La Nina", "Neutral"
o = pd.read_csv(RAW / "oni.txt", sep=r"\s+")
r = pd.read_csv(RAW / "roni.txt", sep=r"\s+")
assert list(zip(o.SEAS, o.YR)) == list(zip(r.SEAS, r.YR))
o["R"], o["m"] = r.ANOM, o.SEAS.map(SEAS.index)


def episodes(v):
    """Five or more seasons in a row at +0.5 or more, or at -0.5 or less."""
    s = [1 if x >= .5 else -1 if x <= -.5 else 0 for x in v]
    out, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        if s[i] and j - i >= 5:
            out.append((EN if s[i] > 0 else LN, i, j - 1, max(range(i, j), key=lambda k: abs(v[k]))))
        i = j
    return out


def strength(v):
    v = abs(v)
    return "1 Weak" if v < 1 else "2 Moderate" if v < 1.5 else "3 Strong" if v < 2 else "4 Very strong"


ev = episodes(list(o.ANOM))
phase, name, erows = [NO] * len(o), ["(none)"] * len(o), []
for n, (kind, a, b, pk) in enumerate(ev):
    ya, yb = o.YR[a], o.YR[b]
    lab = f"{ya}" if ya == yb else f"{ya}-{str(yb)[2:]}"
    lab = lab + (" so far" if b == len(o) - 1 else "")
    phase[a:b + 1], name[a:b + 1] = [kind] * (b - a + 1), [f"{kind} {lab}"] * (b - a + 1)
    gap = ev[n + 1][1] - b - 1 if n + 1 < len(ev) else None
    after = "(still going)" if gap is None else f"{ev[n + 1][0]} within a year" if gap <= 12 else "Over a year without an episode"
    erows.append(dict(Part="Episode", Episode=f"{kind} {lab}", Phase=kind, Strength=strength(o.ANOM[pk]), Oni=o.ANOM[pk], Roni=o.R[a:b + 1].max() if kind == EN else o.R[a:b + 1].min(), Peak_season=f"{SEAS.index(o.SEAS[pk]) + 1:02d} {o.SEAS[pk]}", Months_n=b - a + 1, Year_no=ya, Afterwards=after))
o["Phase"], o["Episode"] = phase, name


def band(v):
    for lim, t in ((-1.5, "1 Strong cold, -1.5 or less"), (-1, "2 Cold, -1.5 to -1"), (-.5, "3 Cool, -1 to -0.5")):
        if v <= lim:
            return t
    return "4 Near normal" if v < .5 else "5 Warm, 0.5 to 1" if v < 1 else "6 Very warm, 1 to 1.5" if v < 1.5 else "7 Hot, 1.5 to 2" if v < 2 else "8 Very hot, 2 or more"


s = pd.DataFrame({"Part": "Season", "Cell": o.YR.astype(str) + " " + o.SEAS, "Year_no": o.YR, "Month_no": o.m + 1, "Season": [f"{m + 1:02d} {q}" for m, q in zip(o.m, o.SEAS)], "Oni": o.ANOM, "Roni": o.R, "Sst": o.TOTAL, "Band": o.ANOM.map(band), "Phase": o.Phase, "Episode": o.Episode,
                  "Decade": (o.YR // 10 * 10).astype(str) + "s", "Year_later": [phase[i + 12] if i + 12 < len(o) else "(not known yet)" for i in range(len(o))]})
txt = (RAW / "soi.txt").read_text().split("STANDARDIZED")[1]
soi = {}
for line in txt.splitlines():
    if re.match(r"^(19|20)\d\d", line):
        for m, v in enumerate(re.findall(r"-?\d+\.\d", line[4:])):
            if float(v) > -900:
                soi[int(line[:4]) * 12 + m] = float(v)
key = s.Year_no * 12 + s.Month_no - 1
s["Soi"] = [round(sum(soi[k + d] for d in (-1, 0, 1)) / 3, 2) if all(k + d in soi for d in (-1, 0, 1)) else None for k in key]
print("corr", s[["Oni", "Soi"]].corr().iloc[0, 1])
race = []
for y in (1972, 1982, 1997, 2015, 2023, 2026):
    q = o[(o.YR * 12 + o.m).between(y * 12, y * 12 + 17)].reset_index()
    race.append(pd.DataFrame({"Part": "Race", "Racer": f"{y}-{str(y + 1)[2:]}" if y < 2026 else "2026 so far", "Step_no": range(1, len(q) + 1), "Oni": q.ANOM, "Roni": q.R}))
x = pd.read_csv(RAW / "sstoi.txt", sep=r"\s+", header=0, names=["y", "m", "t12", "12", "t3", "3", "t4", "4", "t34", "34"])
reg = x.melt(["y", "m"], ["12", "3", "34", "4"], "g", "Anom")
reg = pd.DataFrame({"Part": "Region month", "Region": reg.g.map(REG), "Year_no": reg.y, "Month_no": reg.m, "Month_name": reg.m.map(lambda k: f"{k:02d} {MON[k - 1]}"), "Anom": reg.Anom, "k": reg.y * 12 + reg.m - 1})
nm = dict(zip(key, s.Episode))
reg["Episode"] = reg.k.map(nm).fillna("(none)")
reg = reg.drop(columns="k")
wk = []
for line in (RAW / "week.txt").read_text().splitlines():
    if re.match(r"^\s*\d\d[A-Z]{3}\d{4}", line):
        dt = pd.to_datetime(line.split()[0][:9], format="%d%b%Y")
        v = re.findall(r"-?\d+\.\d", line.strip()[9:])
        assert len(v) == 8, line
        wk += [(dt, g, float(a)) for g, a in zip(("12", "3", "34", "4"), v[1::2])]
w = pd.DataFrame(wk, columns=["d", "g", "Anom"])
w["Year_no"], w["Week_no"] = w.d.dt.year, (w.d.dt.dayofyear - 1) // 7 + 1
w = w[w.Year_no.eq(2026) | (w.Year_no.isin([1982, 1997, 2015]) & w.g.eq("34"))]
w = pd.DataFrame({"Part": "Week", "Region": w.g.map(REG), "Year_no": w.Year_no, "Racer": w.Year_no.map({1982: "1982-83", 1997: "1997-98", 2015: "2015-16", 2026: "2026 so far"}), "Week_no": w.Week_no, "Anom": w.Anom})
t = pd.concat([s, pd.DataFrame(erows), *race, reg, w])
for c in "Cell,Season,Band,Phase,Episode,Decade,Year_later,Strength,Peak_season,Afterwards,Racer,Region,Month_name".split(","):
    t[c] = t[c].fillna("(all)")
for c in "Year_no,Month_no,Months_n,Step_no,Week_no".split(","):
    t[c] = t[c].astype("Int64")
t.to_csv(CLEAN / "elnino.csv", index=False)
e = pd.DataFrame(erows)
print(len(t), t.Part.value_counts().to_dict(), s.Phase.value_counts().to_dict())
print(e.groupby("Phase").agg(n=("Oni", "size"), mean=("Months_n", "mean"), mx=("Months_n", "max")), pd.crosstab(e.Phase, e.Afterwards), pd.crosstab(e.Phase, e.Peak_season), pd.crosstab(e.Phase, e.Strength), sep="\n")
print(pd.crosstab(s.Phase, s.Year_later), pd.crosstab(s.Season, s.Phase), s.groupby("Decade").Sst.mean(), pd.crosstab(s.Decade, s.Phase), sep="\n")
print(reg[reg.Episode.str.startswith("El")].groupby(["Episode", "Region"]).Anom.max().unstack())
print(w[w.Week_no.ge(49)].to_string())
