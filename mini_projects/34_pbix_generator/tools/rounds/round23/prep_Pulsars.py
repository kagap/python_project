"""Round 23: the clean table of the pulsars, one row for each. python -I prep_Pulsars.py RAW_DIR CLEAN_DIR"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "Pulsars", Path(sys.argv[2])
C = "no name nref l b p perr pref p1 p1err p1ref dist z x y assoc survey year type binary binref comp age field edot".split()
R = []
for s in open(RAW / "query.csv", encoding="utf8"):
    s = re.sub(r"(ar_drift\d\d)(?=\S)", r"\1 ", s.replace("&nbsp", ""))          # one reference fills its column and touches the next one
    t = s.split()
    if t and t[0].isdigit():
        assert len(t) == len(C), t
        R.append(t)
d = pd.DataFrame(R, columns=C).replace("*", np.nan)
for c in "l b p p1 dist z x y year age field edot".split():
    d[c] = pd.to_numeric(d[c])
TEL = {"FAST, China": "fast_", "Parkes, Australia": "pks|htru_pks", "MeerKAT, South Africa": "meerkat|mmgps", "Arecibo, Puerto Rico": "ar1|ar2|ar3|ar4|ar327|palfa", "Green Bank, USA": "gb1|gb2|gb3|gb4|gbt350|gbncc", "Molonglo, Australia": "mol", "Fermi and its targets": "Fermi"}
# the query gives the model of the orbit; a partner is also known where the database file has a period of the orbit or a type of the partner
bound, one = set(), None
for s in open(RAW / "psrcat.db", encoding="utf8"):
    q = s.split()
    if q and q[0] == "PSRJ":
        one = q[1]
    elif q and q[0] in ("BINARY", "PB", "BINCOMP"):
        bound.add(one)
first = d.survey.str.split(",").str[0]
d["tel"] = "Other searches"
for k, v in TEL.items():
    d.loc[first.str.match(f"(?:{v})"), "tel"] = k
print(first[d.tel.eq("Other searches")].value_counts().to_dict())
kind = np.select([d.type.fillna("").str.contains("AXP"), d.p < 0.03, d.p.notna()], ["Magnetar", "Fast: under 30 ms", "Ordinary"], "No period")
ok = d.p1 > 0
lp = np.log10(d.p)
b = np.floor(lp / 0.1 + 1e-9)
W = 0.25
near = d.dist.notna() & (np.hypot(d.x, d.y - 8.5) <= 15)
gx, gy = (np.floor(d.x / W) * W + W / 2).where(near), (np.floor((d.y - 8.5) / W) * W + W / 2).where(near)
cell = (gx.astype(str) + " / " + gy.astype(str)).where(near, "(outside)")
n = cell.map(cell[near].value_counts())
t = pd.DataFrame({
    "Pulsar": d.name, "Kind": kind, "Telescope": d.tel, "Found_year": d.year.astype(int), "Turn_ms": (d.p * 1000).round(3), "Turns_per_s": (1 / d.p).round(4), "Distance_kpc": d.dist, "Light_years": (d.dist * 3261.56).round(),
    "Age_years": d.age, "Field_bn_gauss": (d.field / 1e9).round(3), "Galactic_longitude": d.l, "Galactic_latitude": d.b,
    "Partner": np.where(d.name.isin(bound), "Has a partner", "Alone or not known"), "Home": np.select([d.assoc.fillna("").str.contains("GC:"), d.assoc.fillna("").str.contains("EXGAL")], ["Star cluster", "Another galaxy"], "Milky Way field"),
    "On_screen": np.where(ok & d.p.notna(), "Yes", "No"), "Log_period": lp.where(ok).round(4), "Log_slowing": np.log10(d.p1.where(ok)).round(4),
    "Period_step": (b * 0.1 + 0.05).round(2), "Radar_cell": cell, "Radar_x": gx, "Radar_y": gy,
    "Echo": np.select([~near, n == 1, n <= 3, n > 3], ["(outside)", "1 One pulsar", "2 Two or three", "3 Four or more"], "(outside)")})
t.to_csv(CLEAN / "pulsars.csv", index=False)
print(len(t), t.Kind.value_counts().to_dict(), t.On_screen.value_counts().to_dict(), t.Echo.value_counts().to_dict(), cell[near].nunique(), t.Home.value_counts().to_dict(), t.Partner.value_counts().to_dict())
print(t[t.Found_year >= 2019].groupby(["Found_year", "Telescope"]).size().unstack(fill_value=0).to_string()); print(t.Telescope.value_counts().to_dict())
q = t[t.Distance_kpc.notna()]
print("median dist", q.Distance_kpc.median(), (q.Distance_kpc < 5).mean(), len(q), q.Light_years.min(), "GC side", (q.Distance_kpc.lt(15) & (d.y < 8.5)).sum(), (d.dist.notna() & (d.y < 8.5)).mean())
print(t.groupby("Kind")[["Turn_ms", "Age_years", "Field_bn_gauss"]].agg(["median", "count"]).to_string(), t.groupby("Kind").Partner.value_counts().unstack().to_string(), t.isna().sum().to_dict())
print(t.groupby("Period_step").size().to_dict())
print(t[t.Kind == "Magnetar"][["Pulsar", "Turn_ms", "Age_years"]].describe().to_string())
