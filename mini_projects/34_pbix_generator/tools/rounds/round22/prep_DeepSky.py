"""Round 22: the clean table of the galaxies. python -I prep_DeepSky.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "DeepSky", Path(sys.argv[2])
read = lambda k: pd.concat([pd.read_csv(f, skiprows=1) for f in sorted(RAW.glob(k))], ignore_index=True)
z = read("zoo_*.csv")
z = z[z["class"].eq("GALAXY") & z.warning.eq(0) & z.redshift.gt(0)].reset_index(drop=True)
# distances from the redshift: a flat universe, 70 km/s/Mpc, 30% matter
g = np.linspace(0, 8, 80001)
E = np.sqrt(0.3 * (1 + g) ** 3 + 0.7)
step = g[1]
HT = 977.8 / 70                                                            # Hubble time, billions of years
cum = lambda f: np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * step)])
LOOK, COMOV = HT * cum(1 / (1 + g) / E), 299792.458 / 70 * cum(1 / E)
z["gly"], z["mpc"] = np.interp(z.redshift, g, LOOK), np.interp(z.redshift, g, COMOV)
z["Kind"] = np.select([z.spiral.eq(1), z.elliptical.eq(1)], ["Spiral", "Elliptical"], "Not certain")
ok = z.u.gt(0) & z.r.gt(0) & (z.u - z.r).between(0, 5)
z["ur"] = (z.u - z.r).where(ok)
CUT = [0, 1.25, 1.5, 1.75, 2, 2.25, 2.5, 2.75, 3, 3.25, 5]
CL = ["01 Bluest", "02", "03", "04", "05", "06", "07", "08", "09", "10 Reddest"]
CL = [c if " " in c else c + " step" for c in CL]
z["Colour_step"] = pd.cut(z.ur, CUT, labels=CL, right=False).astype(object).fillna("Not measured")
DB = [0, 0.5, 1, 1.5, 2, 2.5, 3, 20]
DL = ["1 Under 0.5", "2 0.5 to 1", "3 1 to 1.5", "4 1.5 to 2", "5 2 to 2.5", "6 2.5 to 3", "7 Over 3"]
z["Distance_band"] = pd.cut(z.gly, DB, labels=DL, right=False).astype(object)
a = z.groupby(["Kind", "Colour_step", "Distance_band"], as_index=False).agg(N=("ra", "size"), Votes=("nvote", "sum"))
a.insert(0, "Part", "Galaxies")
# the fan: a slice of the sky four degrees thick; only squares with clearly more galaxies than an average square at the same distance, so that the web shows
s = z[z.dec.between(0, 4) & z.ra.between(110, 250) & z.gly.between(0.08, 1.4)].copy()
w, t = 0.02, np.radians(s.ra - 180)
s["X"], s["Y"] = (-s.gly * np.sin(t) / w).round() * w, (s.gly * np.cos(t) / w).round() * w
f = s.groupby(["X", "Y"], as_index=False).agg(N=("ra", "size"), ur=("ur", "mean"), D=("gly", "mean"))
ring = (s.gly // 0.1).value_counts().sort_index()                          # galaxies in rings of 0.1 billion light years
area = np.radians(140) / 2 * (((ring.index + 1) * 0.1) ** 2 - (ring.index * 0.1) ** 2)
f["mean"] = (f.D // 0.1).map(dict(zip(ring.index, ring.values / area * w * w)))
f["over"] = f.N / f["mean"]
print("slice", len(s), "cells", len(f), {k: int(((f.over >= k) & (f.N >= 3)).sum()) for k in (1, 1.25, 1.5, 2)})
f = f[(f.over >= 1.25) & (f.N >= 3)].reset_index(drop=True)
print("dots", len(f), "galaxies in dots", f.N.sum(), f.N.sum() / len(s))
f["Tone"] = pd.cut(f.ur, [0, 2.2, 2.4, 2.6, 9], labels=["1 Blue: many young stars", "2 Mostly blue", "3 Mostly red", "4 Red: old stars"]).astype(object)
print(f.Tone.value_counts().to_dict())
f = f.assign(Part="Dot", Dot=[f"Dot {i + 1}" for i in range(len(f))]).drop(columns=["ur", "D", "mean", "over"]).round({"X": 2, "Y": 2})
# neighbours: galaxies as bright as -20.5 within reach everywhere up to redshift 0.08, counted in cubes with sides of 10 megaparsecs
z["M"] = z.r - 5 * np.log10(z.mpc.clip(1) * (1 + z.redshift) * 1e5)
v = z[z.redshift.between(0.02, 0.08) & z.M.between(-25, -20.5) & z.ur.notna()].copy()
ra, de = np.radians(v.ra), np.radians(v.dec)
for c, q in (("cx", np.cos(de) * np.cos(ra)), ("cy", np.cos(de) * np.sin(ra)), ("cz", np.sin(de))):
    v[c] = (v.mpc * q // 10).astype(int)
v["near"] = v.groupby(["cx", "cy", "cz"]).ra.transform("size") - 1
v["Crowd"] = pd.cut(v.near, [-1, 0, 2, 5, 10, 20, 999], labels=["1 Alone", "2 1 to 2", "3 3 to 5", "4 6 to 10", "5 11 to 20", "6 Over 20"]).astype(object)
v["Red"] = np.where(v.ur >= 2.5, "Red", "Blue")
n = v.groupby(["Crowd", "Kind", "Red"], as_index=False).agg(N=("ra", "size"))
n.insert(0, "Part", "Neighbours")
print("neighbours", len(v), v.groupby("Crowd").agg(n=("ra", "size"), e=("Kind", lambda k: (k == "Elliptical").sum() / (k != "Not certain").sum()), red=("Red", lambda k: (k == "Red").mean())))
# Galaxy Zoo 2: the clean answers
h = read("gz2_*.csv").drop_duplicates("specobjid").merge(z[["specobjid", "Colour_step"]], on="specobjid", how="left")
h["Colour_step"] = h.Colour_step.fillna("Not measured")
ANS = {"Arms": {"t11_arms_number_a31_1": "1 One arm", "t11_arms_number_a32_2": "2 Two arms", "t11_arms_number_a33_3": "3 Three arms", "t11_arms_number_a34_4": "4 Four arms", "t11_arms_number_a36_more_than_4": "5 Five or more"},
       "Winding": {"t10_arms_winding_a28_tight": "1 Tight", "t10_arms_winding_a29_medium": "2 Medium", "t10_arms_winding_a30_loose": "3 Loose"},
       "Bar": {"t03_bar_a06_bar": "Bar", "t03_bar_a07_no_bar": "No bar"},
       "Odd": {"t08_odd_feature_a19_ring": "Ring", "t08_odd_feature_a22_irregular": "Irregular", "t08_odd_feature_a24_merger": "Merger", "t08_odd_feature_a38_dust_lane": "Dust lane", "t08_odd_feature_a21_disturbed": "Disturbed", "t08_odd_feature_a20_lens_or_arc": "Lens or arc"},
       "Round": {"t07_rounded_a16_completely_round": "1 Round", "t07_rounded_a17_in_between": "2 Oval", "t07_rounded_a18_cigar_shaped": "3 Cigar"}}
q = []
for k, m in ANS.items():
    for c, name in m.items():
        x = h[h[c + "_flag"].eq(1)].groupby("Colour_step").size()
        q += [dict(Part="Question", Question=k, Answer=name, Colour_step=i, N=j) for i, j in x.items()]
# which way the arms turn: a clear vote is 80% or more
for c, name in (("p_cw", "Clockwise"), ("p_acw", "Anticlockwise")):
    q.append(dict(Part="Question", Question="Turn", Answer=name, N=int((z[c] >= 0.8).sum())))
# spectra: galaxies and quasars by the age of their light
t = pd.read_csv(RAW / "spectra.csv", skiprows=1)
t = t[t["class"].isin(["GALAXY", "QSO"]) & t.zbin.between(0, 49)]
t["age"] = np.interp((t.zbin + 0.5) / 10, g, LOOK)
t = t.assign(Part="Spectrum", Object=t["class"].map({"GALAXY": "Galaxy", "QSO": "Quasar"}), Redshift=(t.zbin + 0.5) / 10, Light_age=t.age.astype(int).map(lambda v: f"{v:02d} to {v + 1}"), N=t.n)[["Part", "Object", "Redshift", "Light_age", "N"]]
o = pd.concat([a, f, n, pd.DataFrame(q), t], ignore_index=True)
for c in ("Kind", "Colour_step", "Distance_band", "Tone", "Dot", "Crowd", "Red", "Question", "Answer", "Object", "Light_age"):
    o[c] = o[c].fillna("(all)")
for c in ("N", "Votes"):
    o[c] = o[c].astype("Int64")
o.to_csv(CLEAN / "deepsky.csv", index=False)
print(len(o), o.groupby("Part").N.agg(["size", "sum"]), "median age", z.gly.median(), z.nvote.sum(), z.Kind.value_counts().to_dict())
print(o[o.Question.isin(["Turn", "Arms", "Odd"])].groupby(["Question", "Answer"]).N.sum(), t.groupby(["Light_age", "Object"]).N.sum().unstack())
