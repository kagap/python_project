"""Round 21: the clean table of the video games. python -I prep_VideoGames.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "VideoGames", Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / f"{n}.csv", keep_default_na=False)
name = dict(read("names").values)
d = read("dates")
d = d[~d["rank"].str.contains("Deprecated") & (d.precision >= 9) & (d.date.str[:10] <= "2026-12-23")]              # the year is known, and the game is out
d["y"] = d.date.str[:4].astype(int)
year = d.groupby("g").y.min()
it = read("items").drop_duplicates("g").set_index("g")
steam = set(read("steam").g)
p = read("props")
p = p[p.g.isin(year.index)]
p["n"] = p.v.map(name)
p["y"] = p.g.map(year)
g = pd.DataFrame({"y": year})
g["links"] = it.links.reindex(g.index).fillna(0).astype(int)
g["Source"] = ["1 Has a wiki page" if w else "2 Only on Steam" if i in steam else "3 Neither" for i, w in zip(g.index, g.links > 0)]
known = set(g[g.links > 0].index)
k = p[p.g.isin(known)]
PER = lambda y: "Before 1980" if y < 1980 else "2025 and 2026" if y >= 2025 else f"{y // 5 * 5} to {y // 5 * 5 + 4}"

# ---- platforms
JOIN = {"MS-DOS": "DOS", "Apple II series": "Apple II", "Apple IIGS": "Apple II", "Famicom Disk System": "Nintendo Entertainment System", "arcade video game machine": "Arcade machines", "Amiga 1200": "Commodore Amiga", "Nintendo DSi": "Nintendo DS", "iPadOS": "iOS", "Mac operating system": "Classic Mac OS", "Mac": "Classic Mac OS",
        "Sega CD/Mega CD": "Sega Genesis/Mega Drive", "MSX2": "MSX"}
SHORT = {"Nintendo Entertainment System": "Nintendo NES", "Super Nintendo Entertainment System": "Super Nintendo", "Sega Genesis/Mega Drive": "Sega Mega Drive", "Xbox Series X and Series S": "Xbox Series X and S", "Nintendo GameCube": "GameCube", "PlayStation Portable": "PSP", "iOS": "iPhone and iPad", "Commodore Amiga": "Amiga", "Microsoft Windows": "Windows"}
FAM = {"Atari consoles": ("Atari 2600", "Atari 5200", "Atari 7800", "Atari Jaguar", "Atari Lynx"), "Nintendo": ("Nintendo", "Game Boy", "Wii", "Virtual Boy", "Game & Watch"), "PlayStation": ("PlayStation",), "Xbox": ("Xbox",), "Sega": ("Sega", "Dreamcast", "Game Gear", "SG-1000"), "Arcade machines": ("Arcade", "arcade", "Neo Geo"), "Windows, Mac, Linux": ("Windows", "macOS", "Linux", "Mac OS", "DOS", "personal computer"),
       "Phones and tablets": ("iOS", "Android", "Windows Phone", "mobile phone", "Java Platform", "Symbian", "BlackBerry", "tvOS", "N-Gage"),
       "Home computers": ("Commodore", "ZX Spectrum", "Amstrad", "Atari ST", "MSX", "Atari 8-bit", "Apple II", "NEC PC", "BBC Micro", "TRS-80", "FM Towns", "Sharp", "Acorn", "Oric", "Dragon 32", "FM-7", "TI-99", "Thomson", "VIC-20", "ZX81", "Archimedes")}
fam = lambda n: "Phones and tablets" if n == "Windows Phone" else next((f for f, w in FAM.items() if any(n.startswith(x) if x == "Wii" else x in n for x in w)), "Other")
la = read("launch")
la["n"] = la.platform.map(name).map(lambda n: JOIN.get(n, n))
launch = la[la.date.str[:2].isin(["19", "20"])].assign(y=lambda q: q.date.str[:4].astype(int)).groupby("n").y.min().to_dict()
launch |= {"Atari ST": 1985, "Arcade machines": 1971, "Commodore Amiga": 1985}                                       # not in Wikidata: added by hand
a = k[(k.p == "P400") & k.n.notna()].copy()
a["n"] = a.n.map(lambda n: JOIN.get(n, n))
q = d[d.platform.isin(name)].assign(n=lambda t: t.platform.map(name).map(lambda n: JOIN.get(n, n))).groupby(["g", "n"]).y.min()       # the date given for this platform
a = a.drop_duplicates(["g", "n"]).set_index(["g", "n"])
a["own"] = q.reindex(a.index)
a = a.reset_index()
a["py"] = a.own.fillna(a.y).astype(int)
old = a.py < a.n.map(launch).fillna(0)
print("game and platform", len(a), "with a date of their own", int(a.own.notna().sum()), "older than the platform", int(old.sum()))
a["Family"] = a.n.map(fam)
print(a[a.Family == "Other"].n.value_counts().head(25).to_dict())
ok = a[~old]
f = ok.drop_duplicates(["g", "Family"]).groupby(["Family", "py"]).size().rename("Games_n").reset_index()
f = pd.DataFrame({"Part": "Maker", "Family": f.Family, "Year_no": f.py, "Games_n": f.Games_n})
cnt = a.groupby("n").size()
heat = [n for n in cnt.index if cnt[n] >= 260 and n in launch]
b = ok[ok.n.isin(heat) & ok.py.between(1980, 2026)].groupby(["n", "py"]).size().rename("Games_n").reset_index()
b["best"] = b.groupby("n").Games_n.transform("max")
plat = pd.DataFrame({"Part": "Platform", "Platform": b.n.map(lambda n: f"{launch[n]} {SHORT.get(n, n)}"), "Family": b.n.map(fam), "Year_no": b.py, "Games_n": b.Games_n, "Best_share": (100 * b.Games_n / b.best).round(1)})

# ---- genres: a game counts in each of its genres
GROUP = (("Shooter", ("shoot", "run and gun", "bullet hell")), ("Role-playing", ("role-playing", "roguelike", "roguelite", "dungeon crawl")), ("Sports", ("sports", "football", "basketball", "baseball", "hockey", "golf", "tennis", "boxing", "wrestling", "fishing", "fitness", "skateboard", "snowboard")), ("Racing", ("racing",)),
         ("Fighting", ("fighting", "beat 'em up", "hack and slash")), ("Platform", ("platform", "Metroidvania")), ("Puzzle and board", ("puzzle", "tile-matching", "board video", "card", "chess", "mahjong", "match-three", "hidden object", "trivia", "maze")), ("Strategy", ("strategy", "tactic", "4X", "wargame", "tower defense")),
         ("Simulation", ("simulat", "city-building", "sandbox")), ("Adventure and story", ("adventure", "visual novel", "interactive fiction", "interactive film", "dating sim", "otome", "point-and-click", "walking simulator")), ("Music", ("music", "rhythm")), ("Action", ("action", "stealth", "survival", "horror")))
SPEC = {"platform game": "Platform", "shoot 'em up": "Shoot 'em up", "maze video game": "Maze", "first-person shooter": "First-person shooter", "third-person shooter": "Third-person shooter", "fighting game": "Fighting", "beat 'em up": "Beat 'em up", "racing video game": "Racing", "role-playing video game": "Role-playing", "action role-playing game": "Action role-playing", "action-adventure game": "Action-adventure", "real-time strategy": "Real-time strategy",
        "visual novel": "Visual novel", "puzzle video game": "Puzzle", "survival horror": "Survival horror", "music video game": "Music", "massively multiplayer online role-playing game": "Online role-playing", "Metroidvania": "Metroidvania", "roguelike": "Roguelike", "interactive fiction": "Interactive fiction", "educational video game": "Educational"}
e = k[(k.p == "P136") & k.n.notna()].copy()
e["Group"] = e.n.map(lambda n: "Action" if n == "action game" else next((x for x, w in GROUP if any(z in n for z in w)), None))
print("genres outside the groups", e[e.Group.isna()].n.value_counts().head(20).to_dict())
gr = e.dropna(subset=["Group"]).drop_duplicates(["g", "Group"])
x = gr.groupby(["Group", "y"]).size().rename("Games_n").reset_index()
genre = pd.DataFrame({"Part": "Genre", "Genre_group": x.Group, "Year_no": x.y, "Games_n": x.Games_n})
e["Period"] = e.y.map(PER)
base = e.groupby("Period").g.nunique()
z = e[e.n.isin(SPEC)].groupby(["n", "Period"]).g.nunique().rename("Games_n").reset_index()
spec = pd.DataFrame({"Part": "Genre share", "Genre": z.n.map(SPEC), "Period": z.Period, "Games_n": z.Games_n, "Genre_share": (z.Games_n / z.Period.map(base)).round(5)})

# ---- countries, developers, series
UK = dict.fromkeys(("England", "Scotland", "Wales", "Northern Ireland"), "United Kingdom") | {"People's Republic of China": "China"}
c = k[(k.p == "P495") & k.n.notna()].copy()
c["n"] = c.n.replace(UK)
c = c.drop_duplicates(["g", "n"])
top = list(c.n.value_counts().index[:9])
c["Country"] = c.n.where(c.n.isin(top), "Other countries")
c = c.drop_duplicates(["g", "Country"])
x = c.groupby(["Country", "y"]).size().rename("Games_n").reset_index()
land = pd.DataFrame({"Part": "Country", "Country": x.Country, "Year_no": x.y, "Games_n": x.Games_n, "Period": x.y.map(PER)})
v = k[(k.p == "P178") & k.n.notna()]
x = v[v.n.isin(v.n.value_counts().index[:20])].groupby("n").agg(Games_n=("g", "nunique"), First=("y", "min"), Last=("y", "max")).reset_index()
dev = pd.DataFrame({"Part": "Studio", "Studio": x.n, "Games_n": x.Games_n})
s = k[(k.p == "P179") & k.n.notna()].drop_duplicates(["g", "n"])
s = s[s.groupby("n").g.transform("size") >= 10]
x = s.groupby(["n", "y"]).size().rename("Games_n").reset_index()
ser = pd.DataFrame({"Part": "Series", "Series": x.n, "Year_no": x.y, "Games_n": x.Games_n, "Period": x.y.map(PER)})

# ---- the games: one row for each game with a wiki page, the others added up
adult = set(p[(p.p == "P136") & p.n.fillna("").str.contains("erot|eroge|hentai|adult|nukige|harem", case=False)].g)
first = lambda t, col: t.drop_duplicates("g").set_index("g")[col]
w = g[g.links > 0].copy()
title = [e1 or m for e1, m in zip(it.en.reindex(w.index).fillna(""), it["mul"].reindex(w.index).fillna(""))]
game = pd.DataFrame({"Part": "Game", "Source": w.Source, "Game": ["(adult game, name left out)" if i in adult else t or f"(no name, {i})" for i, t in zip(w.index, title)], "Year_no": w.y, "Genre_group": first(gr, "Group").reindex(w.index), "Country": first(c, "Country").reindex(w.index), "Wiki_pages": w.links, "Games_n": 1})
o = g[g.links == 0].groupby(["Source", "y"]).size().rename("Games_n").reset_index()
rest = pd.DataFrame({"Part": "Game", "Source": o.Source, "Game": "(games without a wiki page, added up)", "Year_no": o.y, "Games_n": o.Games_n})
t = pd.concat([game, rest, plat, f, genre, spec, land, dev, ser])
for col in ("Source", "Game", "Genre_group", "Genre", "Country", "Platform", "Family", "Studio", "Series", "Period"):
    t[col] = t[col].fillna("(all)")
for col in ("Year_no", "Games_n", "Wiki_pages"):
    t[col] = t[col].astype("Int64")
t.to_csv(CLEAN / "games.csv", index=False)
print(len(t), t.groupby("Part").Games_n.sum().to_dict(), "adult", len(adult & known))
print(g.Source.value_counts().to_dict(), "on Steam", len(steam & set(g.index)))
print(pd.crosstab(g.y, g.Source).loc[2003:].to_string())
print(sorted(plat.Platform.unique()), len(plat.Platform.unique()))
print((spec.pivot(index="Genre", columns="Period", values="Genre_share") * 100).round(1).to_string())
print(f[f.Year_no >= 1978].pivot(index="Year_no", columns="Family", values="Games_n").iloc[::4].to_string())
cc = land.pivot_table(index="Period", columns="Country", values="Games_n", aggfunc="sum"); print((100 * cc.div(cc.sum(axis=1), axis=0)).round(0).to_string())
print(dev.sort_values("Games_n").to_string())
print("have", {q1: k[k.p == q1].g.nunique() for q1 in k.p.unique()}, len(known))
