"""Round 24: the solar eclipses in a new look (first made in round 21)."""
import runpy
from pathlib import Path

import pandas as pd

from pages1 import ch

o = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round21" / "pages_SolarEclipses.py"))["P"]["SolarEclipses"]          # the old report: measures and source

GOLD, IVORY, COPPER, BLUE, JADE = "#D9A441", "#F6EDD8", "#D9623B", "#7FA8E0", "#6FC0A0"
KIND = {"1 Total": GOLD, "2 Annular": IVORY, "3 Hybrid": COPPER, "4 Partial": "#6D7FC0"}
SEASON = {"1 December to February": BLUE, "2 March to May": JADE, "3 June to August": GOLD, "4 September to November": COPPER, "5 Coast line": "#38427A"}
T = lambda text, size, ink=IVORY, **k: dict(kind="text", title="", text=text, size=size, ink=ink, card="none", **k)


def pages(clean):
    d = pd.read_csv(clean / "eclipses.csv", keep_default_na=False, low_memory=False)
    e = d[d.Part == "Eclipse"].copy()
    e["y"], e["min"], e["la"] = e.Year_no.astype(int), pd.to_numeric(e.Minutes), pd.to_numeric(e.Lat)
    t = e[e.Kind == "1 Total"]
    nxt = list(t[t.y.between(2027, 2045)].Eclipse)
    # the numbers that are drawn or written in the sentences
    top, m = t.nlargest(1, "min").iloc[0], t[t.Map_dot == "Yes"]
    assert len(t) == 3173 and (top.Eclipse, top.Duration) == ("16 Jul 2186", "7 min 29 s") and len(nxt) == 14 and nxt[0] == "2 Aug 2027"
    assert len(m) == 1918 and m.y.min() >= 1
    summer, winter = m[m.Season.str[0] == "3"], m[m.Season.str[0] == "1"]
    north, south = (summer.la > 0).mean(), (winter.la < 0).mean()
    h = e[e.Kind == "3 Hybrid"].groupby("Century").size()
    assert len(h) == 49 and h.max() == 25 and h.idxmax() in ("0", 0) and h.sum() == 569 and "-1100" not in map(str, h.index)
    assert e.Saros_length.astype(int).min() == 69                     # 68 steps of 18.03 years: over 1,200 years
    s = e[e.Saros_now == "Running in 2026"]
    one = s[s.Saros.astype(int) == 136]
    assert s.Saros.nunique() == 40 and (len(one), one.y.min(), one.y.max()) == (71, 1360, 2622) and "2 Aug 2027" in set(one.Eclipse)
    print(f"summer north {north:.3f}, winter south {south:.3f}")
    assert round(north * 100) == NORTH and round(south * 100) == SOUTH
    return [
        dict(key="corona", tab="Totality", free=[
            [526, 24, 586, 586, dict(kind="map", cell="Eclipse", m=["Across", "Up"], series="Kind", title="", ranges=[[-280, 280], [-280, 280]], filter=["Kind", ["1 Total"]], colors={"1 Total": "#F0C260"}, axes=False, legend=False, card="none")],
            [44, 326, 420, 130, T("Each gold point is a total eclipse, from\n2000 BCE to the year 3000. The years run\nclockwise, one ray for each century. The\nfarther from the Moon, the longer the dark:\nthe thin rings stand for 2, 4 and 6 minutes.", 14)],
            [44, 538, 440, 60, T("The longest of them all comes on\n16 July 2186, over the open sea.", 14)]]),
        dict(key="world", tab="Shadows", title="The shadow follows the summer", free=[
            [330, 84, 906, 472, dict(kind="map", cell="Eclipse", m=["Longitude", "Latitude"], series="Season", title="", ranges=[[-180, 180], [-90, 90]], filter=["Map_dot", ["Yes"]], colors=SEASON, axes=False, legend=False, card="none")],
            [350, 554, 880, 38, T(f"{NORTH}% of the total eclipses of June to August were greatest north of the equator, {SOUTH}% of those of December to February south of it.", 12.5)]]),
        dict(key="skyline", tab="Skyline", title="Hybrids come in waves", free=[
            [27, 226, 1226, 345, dict(ch("clusteredColumnChart", "Century", "Hybrids in the century", "", filter=["Part", ["Eclipse"]], sort=["c", "Century", "Ascending"], units=1), axes=False, legend=False, card="none", ink=PALE)],
            [40, 128, 390, 84, T("A hybrid eclipse shows a ring at one place of its\npath and a black Sun at another. Only 569 of\nthe 11,898 eclipses are of this kind.", 13)],
            [874, 128, 376, 84, T("Each tower is a century. 25 hybrids fall in the\nyears 1 to 100, none in the hundred years\nfrom 1100 to 1001 BCE.", 13, align="right")]]),
        dict(key="family", tab="Families", title="Forty families", free=[
            [262, 136, 990, 412, dict(kind="map", cell="Eclipse", m=["Year", "Saros number"], series="Kind", title="", ranges=[[780, 3010], [116, 157]], filter=["Saros_now", ["Running in 2026"]], colors=KIND, legend=False, ink=IVORY, card="none")],
            [262, 552, 990, 56, T("Each row is a Saros family: eclipses that follow each other after 18 years and 11 days. Its number is on the left.\nFamily 136 began in 1360, brings the long dark of 2 August 2027 and ends in 2622, after 71 eclipses.", 12.5)]]),
        dict(key="next", tab="Next", title="The next fourteen", free=[
            [40, 142, 604, 462, dict(kind="rank", cols=["Eclipse", "Country", "Duration"], m=["Catalogue number", "Longest (min)"], sort_by="Catalogue number", asc=True, bar="Longest (min)", title="", filter=["Eclipse", nxt], size=14, card="none")],
            [760, 566, 460, 40, T("6 min 23 s of dark, greatest over Egypt", 17, PALE, bold=True, align="center")]]),
    ]


PALE = "#F3D58F"
NORTH, SOUTH = 67, 63
ANGLE = "(MAX({T}[Year_no]) + 2000) / 5000 * 2 * PI()"
P = {"SolarEclipses": dict(o, pages=pages, style="totality",
    m=o["m"] + ['Hybrids in the century=CALCULATE(SUM({T}[N]), KEEPFILTERS({T}[Kind] = "3 Hybrid")) + 0|0', f"Across=VAR mins = MAX({{T}}[Minutes]) RETURN IF(ISBLANK(mins), BLANK(), SIN({ANGLE}) * (138 + 16 * mins))|0", f"Up=VAR mins = MAX({{T}}[Minutes]) RETURN IF(ISBLANK(mins), BLANK(), COS({ANGLE}) * (138 + 16 * mins))|0"],
    about=("Every eclipse of the Sun from the year -1999 (2000 BCE) to 3000, as calculated by Fred Espenak and Jean Meeus: 11,898 eclipses. In a total eclipse (3,173) the Moon covers the Sun, in an annular one (3,956) it is too small and leaves a ring, a hybrid one (569) changes between the two along its path, and in a partial one (4,200) the middle of the shadow misses the Earth. "
           "Dates up to 4 October 1582 are in the Julian calendar, later ones in the Gregorian; the seasons are in the Gregorian calendar for all years. The year 0 of astronomers is 1 BCE. "
           "Totality: the minutes are for the central line at the place of the greatest eclipse. 26 total eclipses only graze the Earth, have no central line and no point on the picture. "
           "Shadows: total eclipses from the year 1 to 3000. A point is the place of the greatest eclipse, where the axis of the shadow passes closest to the centre of the Earth. It is one place of a path thousands of kilometres long, so the country in the lists is not the only one that sees the eclipse, and it is the country of today on a simplified map. "
           "The rotation of the Earth is known only roughly for ancient times and the far future, so longitudes there can be wrong by many degrees. "
           "Families: the 40 Saros families that are alive in 2026, cut at the year 3000. "
           "This report is not a guide to safe viewing: never look at the Sun without protection."))}
