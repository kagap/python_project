"""Round 21: the clean table of the colour names. python -I prep_ColourNames.py RAW_DIR CLEAN_DIR"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "ColourNames", Path(sys.argv[2])
hexes = dict(x.split("\t")[:2] for x in (RAW / "rgb.txt").read_text(encoding="utf-8").splitlines() if "\t" in x)
RUDE = re.compile(r"shit|\bpoop?\b|puke|vomit|barf|piss|booger|snot|diarrhea|bile|gross|nasty|dried blood|indian red|\bsick\b")          # names on the author's list that do not belong in a public report
flat = lambda s: re.sub(r"[\s\-/]+", " ", s.lower().replace("gray", "grey")).strip()
LIST = {}
for k, v in hexes.items():
    if not RUDE.search(k):
        LIST.setdefault(flat(k), v.strip())
# common misspellings and joined words, joined with the name that was meant
WRONG = {"fuchsia": "fuschia fuscia fushia fuchia fusia fucsia fucia fusha", "turquoise": "turqoise turquiose turqouise turquise turquois turquose tuquoise turcoise", "lavender": "lavendar lavander lavinder lavandar lavener",
         "burgundy": "burgandy burgendy burgondy burghundy bugundy", "chartreuse": "chartruse chartruese chartruce charteuse chatreuse chartreusse chartreuce chartrusse", "periwinkle": "perriwinkle perrywinkle perwinkle perywinkle periwinke periwinkel",
         "maroon": "marroon marone maron maroone", "beige": "beigh bege beighe beig beije", "cerulean": "cerulian cerelean cereulean cerrulean", "mauve": "muave mauv maube"}
FIX = {w: k for k, v in WRONG.items() for w in v.split()}
FIX |= {"sea foam": "seafoam", "sea foam green": "seafoam green", "robins egg blue": "robin's egg blue", "robin egg blue": "robin's egg blue", "robins egg": "robin's egg", "pruple": "purple", "puple": "purple", "yello": "yellow", "violett": "violet", "darkgreen": "dark green", "darkblue": "dark blue", "lightblue": "light blue",
        "lightgreen": "light green", "yellowgreen": "yellow green", "bluegreen": "blue green", "greenblue": "green blue", "bluegrey": "blue grey", "greyblue": "grey blue", "seagreen": "sea green", "ocher": "ochre", "ocre": "ochre", "liliac": "lilac", "toupe": "taupe", "terra cotta": "terracotta", "terracota": "terracotta", "forrest green": "forest green", "aqua marine": "aquamarine",
        "golden rod": "goldenrod", "burnt siena": "burnt sienna", "kelley green": "kelly green", "light lavendar": "light lavender", "light urple": "light purple", "orangered": "orange red", "egg shell": "eggshell"}


def fix(s):
    s = re.sub(r"\bblueish\b", "bluish", s)
    s = re.sub(r"\bredish\b", "reddish", s)
    s = FIX.get(s, s)
    return " ".join(FIX.get(w, w) if FIX.get(w) in WRONG else w for w in s.split())


pat_a = re.compile(r'INSERT INTO "answers" VALUES\(\d+,(\d+),(?:[\d.e+]+|NULL),(\d+),(\d+),(\d+),(.*)\);$')
ans, usr = [], []
for x in open(RAW / "mainsurvey_sqldump.txt", encoding="utf-8", errors="replace"):
    if x.startswith('INSERT INTO "answers"'):
        ans.append(pat_a.match(x.rstrip("\n")).groups())
    elif x.startswith('INSERT INTO "users"'):
        head, tail = x.split("'0.0.0.0',", 1)
        cb, y, _, spam = re.search(r",(NULL|\d),(NULL|\d),(NULL|'.*'),([^,]+)\);$", tail.rstrip("\n")).groups()
        usr.append((int(re.search(r"VALUES\((\d+)", head).group(1)), cb, y, float(spam)))
u = pd.DataFrame(usr, columns=["user", "cb", "y", "spam"]).set_index("user")
a = pd.DataFrame(ans, columns=["user", "r", "g", "b", "raw"])
for c in ("user", "r", "g", "b"):
    a[c] = a[c].astype(int)
print("answers", len(a), "people", a.user.nunique())
a = a[a.user.map(u.spam).lt(0.5)]                                # the spam score of the survey: below 0.5 about 88% of the answers are names on the list, above it only a third
a["raw"] = a.raw.str[1:-1].str.replace("''", "'")
uniq = {s: flat(s) for s in a.raw.unique()}
a["spelt"] = a.raw.map(uniq)
canon = {s: fix(s) for s in a.spelt.unique()}
a["Name"] = a.spelt.map(canon)
a.loc[~a.Name.isin(LIST), "Name"] = None
print("kept", len(a), a.user.nunique(), "with a name of the list", a.Name.notna().sum(), a.Name.nunique())
n = a.groupby("Name").agg(Answers_n=("user", "size"), People_n=("user", "nunique"))
few = n[n.People_n < 100].index                                 # only names that at least 100 people gave
a.loc[a.Name.isin(few), "Name"] = None
total = len(a)
a["y"], a["cb"] = a.user.map(u.y), a.user.map(u.cb)

# small cubes of the colour space, 16 steps a side: what is the leading name and how many agree?
a["cube"] = (a.r // 16) * 256 + (a.g // 16) * 16 + a.b // 16
size = a.groupby("cube").size()
c = a.groupby(["cube", "Name"]).size().rename("n").reset_index()
c["share"] = c.n / c.cube.map(size)
lead = c.sort_values("n").groupby("cube").last()
peak = c[c.cube.map(size).ge(300)].groupby("Name").share.max()
a["hit"] = a.Name.eq(a.cube.map(lead.Name)).astype(int)
print("cubes", len(size), size.min(), size.median(), "mean agreement", a.hit.mean())

# the family: the last plain colour word in the name, else the plain word that is most common in the same cubes
BASIC = ["green", "blue", "purple", "pink", "brown", "red", "orange", "yellow", "grey", "black", "white"]
plain = a[a.Name.isin(BASIC)].groupby(["cube", "Name"]).size().unstack(fill_value=0)


def family(k, cubes):
    w = [x for x in k.split() if x in BASIC]
    if w:
        return w[-1].capitalize()
    v = cubes.value_counts()
    return plain.reindex(v.index).fillna(0).mul(v, axis=0).sum().idxmax().capitalize()


fam = {k: family(k, g.cube) for k, g in a[a.Name.notna()].groupby("Name")}
a["Fam"] = a.Name.map(fam)
fl = a.groupby(["cube", "Fam"]).size().rename("k").reset_index().sort_values("k").groupby("cube").last().Fam
a["famhit"], a["plain"] = a.Fam.eq(a.cube.map(fl)).astype(int), a.Name.isin(BASIC).astype(int)
n = a.groupby("Name").agg(Answers_n=("user", "size"), People_n=("user", "nunique"), Hits_n=("hit", "sum"))
for col, v in (("Yes_n", "1"), ("No_n", "0")):
    n[col] = a[a.y.eq(v)].groupby("Name").size()
name = n.reset_index().assign(Part="Name")
name["Peak_share"] = name.Name.map(peak).round(4)
name["Family"], name["Hex"], name["Words"] = name.Name.map(fam), name.Name.map(LIST), name.Name.str.count(" ").map({0: "1 One word", 1: "2 Two words"}).fillna("3 Three or more")
other = pd.DataFrame({"Part": ["Other answer"], "Answers_n": [a.Name.isna().sum()], "Yes_n": [(a.Name.isna() & a.y.eq("1")).sum()], "No_n": [(a.Name.isna() & a.y.eq("0")).sum()]})

# hue, saturation, lightness
v = a[["r", "g", "b"]].to_numpy() / 255
hi, lo = v.max(1), v.min(1)
d = hi - lo
dd = np.where(d == 0, 1, d)
hue = np.select([d == 0, hi == v[:, 0], hi == v[:, 1]], [0, ((v[:, 1] - v[:, 2]) / dd) % 6, (v[:, 2] - v[:, 0]) / dd + 2], (v[:, 0] - v[:, 1]) / dd + 4) * 60
light = (hi + lo) / 2
sat = np.where(d == 0, 0, d / np.where(1 - np.abs(2 * light - 1) == 0, 1, 1 - np.abs(2 * light - 1)))
a["hue"], a["light"], a["sat"] = hue, light * 100, sat
s = a[a.sat.ge(0.5)].copy()
s["hx"], s["ly"] = (s.hue // 4.5) * 4.5 + 2.25, (s.light // 3.4) * 3.4 + 1.7
ks = ["hx", "ly"]
sz = s.groupby(ks).size().rename("Answers_n")
cc = s.groupby([*ks, "Name"]).size().rename("n").reset_index().sort_values("n")
print("leading names on the map", cc.groupby(ks).last().Name.value_counts().to_dict())
SHOW = [x for x, k in cc.groupby(ks).last().Name.value_counts().items() if k >= 12]
dot = cc[cc.Name.isin(SHOW)].groupby(ks).last().join(sz).reset_index()
dot["Share"] = (dot.n / dot.Answers_n).round(4)
dot = dot[dot.Answers_n.ge(60)]
print("dots", len(dot), len(sz), SHOW)
dots = pd.DataFrame({"Part": "Dot", "Cell": [f"d{i}" for i in range(len(dot))], "Hue": dot.hx.values, "Light": dot.ly.values, "Lead_name": dot.Name.values, "Peak_share": dot.Share.values, "Answers_n": dot.Answers_n.values})
dots["Agree_band"] = pd.cut(dots.Peak_share, [0, .15, .25, .35, .5, 1], labels=["1 Under 15%", "2 15 to 25%", "3 25 to 35%", "4 35 to 50%", "5 Over 50%"]).astype(str)
s["Slice"] = (s.hue // 15 * 15).astype(int)
top = [x for x in s.Name.value_counts().index[:24]]
s["Shown"] = s.Name.where(s.Name.isin(top), "other names")
sl = s.groupby(["Slice", "Shown"]).size().rename("Answers_n").reset_index().rename(columns={"Shown": "Slice_name"}).assign(Part="Slice")
sl["Hue_slice"] = sl.Slice.map(lambda q: f"{q:03d}°")
print("top on the ring", top)

# words in front of a plain colour
MOD = ["light", "dark", "bright", "pale", "deep", "neon", "pastel", "dusty", "dull", "medium", "hot", "electric", "dirty", "faded", "muted", "soft"]
q = a[a.Name.notna()].groupby("Name").size().rename("Answers_n").reset_index()
w = q.Name.str.split()
q = q[w.str.len().eq(2) & w.str[0].isin(MOD) & w.str[-1].isin(BASIC)]
mod = pd.DataFrame({"Part": "Modifier", "Modifier": q.Name.str.split().str[0], "Family": q.Name.str.split().str[-1].str.capitalize(), "Answers_n": q.Answers_n})

sp = []
for k, bad in WRONG.items():
    x = a[a.spelt.isin([k, *bad.split()])]
    sp += [("Spelling", k, "As in the dictionary", int(x.spelt.eq(k).sum())), ("Spelling", k, "Another way", int(x.spelt.ne(k).sum()))]
sp = pd.DataFrame(sp, columns=["Part", "Word", "Spelt", "Answers_n"])
ex = a[a.spelt.isin(["fuchsia", *WRONG["fuchsia"].split()])].spelt.value_counts()
fu = pd.DataFrame({"Part": "Fuchsia", "Word": ex.index, "Answers_n": ex.values, "Spelt": ["As in the dictionary" if x == "fuchsia" else "Another way" for x in ex.index]})

grp = []
for g, mask in (("Y chromosome: yes", a.y.eq("1")), ("Y chromosome: no", a.y.eq("0")), ("Colour-blind: yes", a.cb.eq("1")), ("Colour-blind: no", a.cb.eq("0"))):
    x = a[mask]
    grp.append(("Group", g, int(x.Name.notna().sum()), x.user.nunique(), int(x.famhit.sum()), int(x.plain.sum())))
grp = pd.DataFrame(grp, columns=["Part", "Group_name", "Answers_n", "People_n", "Hits_n", "Plain_n"])
print(grp.assign(m=grp.Hits_n / grp.Answers_n, p=grp.Plain_n / grp.Answers_n), sp, fu, sep="\n")
all_ = pd.DataFrame({"Part": ["Everything"], "Answers_n": [total], "People_n": [a.user.nunique()], "Hits_n": [int(a.hit.sum())]})
t = pd.concat([name, other, dots, sl, mod, sp, fu, grp, all_])
for col in ("Name", "Family", "Hex", "Words", "Cell", "Lead_name", "Agree_band", "Hue_slice", "Slice_name", "Modifier", "Word", "Spelt", "Group_name"):
    t[col] = t[col].fillna("(all)")
for col in ("Answers_n", "People_n", "Hits_n", "Plain_n", "Yes_n", "No_n", "Slice"):
    t[col] = t[col].astype("Int64")
t.to_csv(CLEAN / "colours.csv", index=False)
print(len(t), t.Part.value_counts().to_dict(), total)
b = name.set_index("Name")
print(b.sort_values("Answers_n", ascending=False).head(24)[["Answers_n", "People_n", "Peak_share", "Family"]])
big = b[b.People_n >= 2000]
print("sure", big.Peak_share.nlargest(18).to_dict(), "\nunsure", big.Peak_share.nsmallest(18).to_dict(), len(big))
Y, N = a.y.eq("1").sum(), a.y.eq("0").sum()
r = (big.No_n / N) / (big.Yes_n / Y)
print(Y, N, r.nlargest(16).round(2).to_dict(), r.nsmallest(16).round(2).to_dict())
print({k: [x for x in b[b.Family.eq(k)].sort_values("Answers_n", ascending=False).index[:9]] for k in b.Family.unique()})
print(b.groupby("Family").Answers_n.sum().sort_values())
