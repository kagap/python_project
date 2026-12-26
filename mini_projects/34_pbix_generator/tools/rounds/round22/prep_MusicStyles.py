"""Round 22: the clean table of the masters of Discogs. python -I prep_MusicStyles.py RAW_DIR CLEAN_DIR
First run: the dump is read once and the few fields that are used are kept in masters.tsv. Then everything is counted by Part."""
import csv
import gzip
import html
import math
import re
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import pandas as pd

raw, clean = Path(sys.argv[1]) / "MusicStyles", Path(sys.argv[2])
TSV = raw / "masters.tsv"
if not TSV.exists():
    one = lambda r, s: (r.search(s) or [None, ""])[1]
    YEAR, TITLE, ART = re.compile(r"<year>(.*?)</year>"), re.compile(r"</(?:year|styles|genres|artists)>\s*<title>(.*?)</title>", re.S), re.compile(r"<artist><id>(\d+)</id><name>(.*?)</name>", re.S)
    GEN, STY = re.compile(r"<genre>(.*?)</genre>"), re.compile(r"<style>(.*?)</style>")
    n, rest = 0, ""
    with gzip.open(raw / "masters.xml.gz", "rt", encoding="utf-8") as f, open(TSV, "w", encoding="utf-8", newline="") as o:
        w = csv.writer(o, delimiter="\t")
        while b := f.read(1 << 24):
            parts = (rest + b).split("</master>")
            rest = parts.pop()
            for p in parts:
                i = p.find("<master id=")
                if i < 0:
                    continue
                p = p[i:]
                j = p.find("<videos>")                                       # the videos have titles of their own
                p = p if j < 0 else p[:j]
                a = ART.findall(p)
                w.writerow([p[12:p.index('"', 12)], one(YEAR, p), html.unescape("|".join(GEN.findall(p))), html.unescape("|".join(STY.findall(p))), a[0][0] if a else "", html.unescape(a[0][1]) if a else "", " ".join(html.unescape(one(TITLE, p)).split())])
                n += 1
    print("masters", n, flush=True)

SHORT = {"Folk, World, & Country": "Folk, world and country", "Funk / Soul": "Funk and soul", "Stage & Screen": "Stage and screen", "Non-Music": "Spoken word and sounds", "Children's": "For children", "Brass & Military": "Brass and military", "Hip Hop": "Hip hop"}
RING = ["Rock", "Pop", "Funk / Soul", "Blues", "Jazz", "Classical", "Stage & Screen", "Folk, World, & Country", "Latin", "Reggae", "Hip Hop", "Electronic", "Non-Music", "Children's", "Brass & Military"]          # clockwise from the top of the record
d = pd.read_csv(TSV, sep="\t", header=None, names=["id", "year", "genre", "style", "aid", "artist", "title"], dtype=str, keep_default_na=False)
d["y"] = pd.to_numeric(d.year, errors="coerce").fillna(0).astype(int)
d.loc[d.y.gt(2026) | d.y.lt(1890), "y"] = 0                                    # no year, or a slip of the pen
g = d.assign(g=d.genre.str.split("|")).explode("g")
g = g[g.g.isin(RING)]
g = g.drop_duplicates(["id", "g"])
g["G"] = g.g.replace(SHORT)
dec = lambda y: f"{y // 10 * 10}s"
parts = []
a = d[d.y > 0].groupby("y").size()
parts.append(pd.DataFrame({"Part": "All", "Year_no": [0, *a.index], "Works_n": [int((d.y == 0).sum()), *a.values]}))
b = g.groupby(["G", "y"]).size().reset_index(name="n")
parts.append(pd.DataFrame({"Part": "Genre", "Genre": b.G, "Year_no": b.y, "Works_n": b.n}))
# the record: a ring for five years, its dots shared out by genre
dots = []
g5 = g[g.y.between(1950, 2024)].assign(p=lambda q: (q.y - 1950) // 5).groupby(["p", "g"]).size().unstack(fill_value=0)[RING]
for p, row in g5.iterrows():
    r = 9 + 1.55 * p
    n = round(2 * math.pi * r / 0.92)
    q = row / row.sum() * n
    k = q.astype(int)
    for i in (q - k).sort_values(ascending=False).index[: n - k.sum()]:
        k[i] += 1
    names = [x for x in RING for _ in range(k[x])]
    for i, x in enumerate(names):
        t = math.pi / 2 - 2 * math.pi * (i + 0.5) / n
        dots.append((f"D{p:02d}-{i:03d}", SHORT.get(x, x), round(r * math.cos(t), 3), round(r * math.sin(t), 3), f"{1950 + 5 * p} to {1954 + 5 * p}"))
parts.append(pd.DataFrame(dots, columns=["Dot", "Genre", "Dot_x", "Dot_y", "Ring"]).assign(Part="Dot"))
# styles: the genre of a style is the most common one among its works
s = d[["id", "style", "y"]].assign(s=d["style"].str.split("|")).explode("s")
s = s[s.s.ne("")].drop_duplicates(["id", "s"])
big = s.s.value_counts()
sg = s[["id", "s"]].merge(g[["id", "G"]], on="id").groupby(["s", "G"]).size().reset_index(name="n").sort_values("n").drop_duplicates("s", keep="last").set_index("s").G
s["D"] = s.y.map(lambda y: dec(y) if y >= 1950 else "Before 1950 or no year")
t = s.groupby(["s", "D"]).size().reset_index(name="n")
parts.append(pd.DataFrame({"Part": "Style", "Style": t.s, "Genre": t.s.map(sg), "Decade": t.D, "Works_n": t.n}))
yy = s[s.y.between(1950, 2025)].groupby(["s", "y"]).size().unstack(fill_value=0)
yy = yy[yy.sum(axis=1) >= 5000]
peak = yy.idxmax(axis=1)
parts.append(pd.DataFrame({"Part": "Peak", "Style": peak.index, "Genre": peak.index.map(sg), "Peak_year": peak.values, "Works_n": yy.sum(axis=1).values, "Late_n": yy.loc[:, 2016:2025].sum(axis=1).values}))
# pairs of genres, in both directions
c = Counter()
for x in g.sort_values("G").groupby("id").G.agg(list)[lambda v: v.map(len) > 1]:
    c.update(combinations(x, 2))
tot = g.G.value_counts()
parts.append(pd.DataFrame([("Pair", x, y, n, tot[x]) for (i, j), n in c.items() for x, y in ((i, j), (j, i))], columns=["Part", "Genre", "With_genre", "Works_n", "Base_n"]))
parts.append(pd.DataFrame([("Pair name", f"{i} + {j}", n) for (i, j), n in c.items()], columns=["Part", "Pair", "Works_n"]))
# artists: the first name of a work
nobody = d.aid[d.artist.isin(["Various", "Unknown Artist", "No Artist", "Traditional", "Anonymous", "Artist Unknown", "Folklore"])].unique()
art = d[d.aid.ne("") & ~d.aid.isin(nobody)]
top = art.groupby(["aid", "artist"]).size().nlargest(40)
ag = art[["id", "aid"]][art.aid.isin(top.index.get_level_values(0))].merge(g[["id", "G"]], on="id").groupby(["aid", "G"]).size().reset_index(name="n").sort_values("n").drop_duplicates("aid", keep="last").set_index("aid").G
parts.append(pd.DataFrame([("Artist", n, ag[i], v) for (i, n), v in top.items()], columns=["Part", "Artist", "Genre", "Works_n"]))
parts.append(pd.DataFrame({"Part": ["Fact"] * 3, "Fact": ["Artists", "Styles", "Several genres"], "Works_n": [art.aid.nunique(), s.s.nunique(), int(g.groupby("id").size().gt(1).sum())]}))
# words in the titles
WORD = re.compile(r"[^\W\d_]{3,}")
STOP = set("the and for you from with les des der die und das del los las your une que this that all are are's est dans pour mit von den sur not out feat aus per con dem ein eine het van een por une non och til are was don can its their our what when who his her she they them has have una sous".split())
w = d[["id"]].assign(w=d.title.str.lower().map(lambda x: list(set(WORD.findall(x)) - STOP))).explode("w").dropna()
allw = w.w.value_counts()
print("words", allw.head(60).to_dict())
gw = w[w.w.isin(allw[allw > 1500].index)].merge(g[["id", "G"]], on="id").groupby(["w", "G"]).size().reset_index(name="n")
gw["share"] = gw.n / gw.G.map(tot)
gw["lift"] = gw.share / gw.w.map(allw / len(d))
for x, q in gw[gw.share > 0.004].sort_values("lift", ascending=False).groupby("G"):
    print(x, [(i.w, round(i.share * 1000, 1), round(i.lift, 1)) for i in q.head(9).itertuples()])
pick = "love live christmas night dance baby blues soul black man jazz amor dub remix money death symphony concerto soundtrack march children".split()
q = gw[gw.w.isin(pick)]
parts.append(pd.DataFrame({"Part": "Word", "Word": q.w.str.capitalize(), "Genre": q.G, "Works_n": q.n, "Base_n": q.G.map(tot)}))
out = pd.concat(parts)
for k in out.columns:
    if k.endswith("_n") or k in ("Year_no", "Peak_year"):
        out[k] = out[k].astype("Float64").astype("Int64")
    elif not k.startswith("Dot_"):
        out[k] = out[k].fillna("(all)")
out.loc[out.Part.isin(["All", "Genre"]) & out.Year_no.gt(0), "Decade"] = out.Year_no[out.Part.isin(["All", "Genre"]) & out.Year_no.gt(0)].map(dec)
out.loc[out.Year_no.eq(0), "Decade"] = "No year"
out.loc[out.Year_no.eq(0), "Year_no"] = pd.NA
out.to_csv(clean / "music.csv", index=False)
print(len(out), out.Part.value_counts().to_dict(), out[out.Part == "Fact"][["Fact", "Works_n"]].values.tolist())
print(out[out.Part == "Artist"][["Artist", "Genre", "Works_n"]].head(24).values.tolist())
print(out[out.Part == "Peak"].sort_values("Peak_year")[["Style", "Peak_year", "Works_n", "Late_n"]].values.tolist())
print((g5.div(g5.sum(axis=1), axis=0) * 100).round(1).to_string())
print(sg[["Vocal", "Experimental", "Ballad", "Soundtrack"]].to_dict(), out[out.Part == "Pair name"].nlargest(12, "Works_n")[["Pair", "Works_n"]].values.tolist())
