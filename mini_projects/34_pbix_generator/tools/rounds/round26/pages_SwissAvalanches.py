"""Round 26: avalanche accidents in Switzerland as a Swiss Style poster (measures and texts of round 22)."""
import runpy
import sys
from pathlib import Path

import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "round18")]
from pages1 import ch

O = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round22" / "pages_SwissAvalanches.py"))
OLD, ALL, FAT, ALT, LEVEL, SLOPE, ASPECT, RING = O["P"]["SwissAvalanches"], O["ALL"], O["FAT"], O["ALT"], O["LEVEL"], O["SLOPE"], O["ASPECT"], O["RING"]
INK, RED, W, GREY, PALE = "#0B0B0B", "#E2001A", "#FFFFFF", "#8C8C8C", "#C4C4C4"
OUT = {"1 Somebody died": RED, "2 Buried, all survived": INK, "3 Caught, not buried": "#A8A8A8"}
BURY = {"1 Fully buried": RED, "2 Not fully buried": INK}
ACT = {"In a building": RED, "Road, rail or path": "#F08A90", "Several at once": "#5A5A5A", "Ski tour": INK, "Off-piste": GREY, "Not known": PALE}
NORTH = ("1 North", "2 North-east", "8 North-west")
text = lambda s, size=12, **k: dict(kind="text", text=s, size=size, **k)
up = lambda c: ["c", c, "Ascending"]
lit = lambda names, *hot: {n: RED if n in hot else INK for n in names}


def pages(clean):
    d = pd.read_csv(clean / "swissavalanches.csv", keep_default_na=False)
    for c in ("Caught_n", "Buried_n", "Dead_n"):
        d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
    a, f = d[d.Part.eq("Since 1970")], d[d.Part.eq("Deadly since 1936")]
    one = a[a.Caught_n.eq(1)].groupby("Single").Dead_n.agg(["size", "sum"])
    one = 100 * one["sum"] / one["size"]
    w, lev = f.groupby("Winter_end").Dead_n.sum(), a[a.Danger_level.isin(LEVEL)].Danger_level.value_counts()
    rose, sl = f[f.Rose_colour.isin(ASPECT)].Rose_colour.value_counts(), a.groupby("Slope")[["Dead_n", "Caught_n"]].sum()
    # every number that is written on the pages
    assert len(a) == 4868 and [round(q) for q in one] == [45, 2]
    assert w.astype(float).idxmax() == "1951" and w["1951"] == 99 and f[f.Winter_end.eq("1951") & f.Activity.eq("In a building")].Dead_n.sum() == 58
    assert lev.sum() == 2928 and round(100 * lev["3 Considerable"] / lev.sum()) == 60
    b = f[f.Activity.eq("In a building")]
    assert b.Winter_end.astype(int).max() <= 2000
    assert rose.sum() == 1336 and rose[list(NORTH)].sum() == 717 and round(100 * 717 / 1336) == 54
    assert list(a.Canton.value_counts().index[:2]) == ["Graubünden", "Valais"] and list(a.Canton.value_counts()[:2]) == [1812, 1542]
    assert round(100 * sl.Dead_n["4 40° to 45°"] / sl.Caught_n["4 40° to 45°"]) == 23
    return [
        dict(key="survival", tab="Buried", title="Buried or not", free=[
            [392, 34, 660, 448, ch("clusteredColumnChart", "Decade", "Died when caught alone", "Died when caught alone, by decade of the winter", series="Single", filter=["Single", list(BURY)], also=ALL, colors=["Single", BURY], sort=up("Decade"))]]),
        dict(key="overview", tab="Where", title="Where people were caught", free=[
            [30, 16, 1020, 530, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_worst", title="One dot for each square of 2 km, by its worst accident", ranges=[[5.95, 10.6], [45.75, 47.45]], colors=OUT, filter=ALL, axes=False)],
            [660, 552, 350, 62, text("From October 1970 to May 2025, in all.\nGraubünden has 1,812 of them and Valais 1,542.", 12)]]),
        dict(key="compass", tab="Compass", title="The compass of danger", free=[
            [28, 214, 300, 130, text("54 in 100 of the deadly avalanches\nin the picture started on slopes that\nface north-west, north or north-east.\nEach dot is one of 1,336 since 1936.", 12, ink=W)],
            [432, 20, 640, 524, dict(kind="map", cell="Rose_dot", m=["East and west", "North and south"], series="Rose_colour", title="North is up. High summits in the middle, rings at 3,000, 2,000 and 1,000 m", ranges=[[-5.2, 5.2], [-3.9, 3.9]], colors={k: RED if k in NORTH else INK for k in ASPECT} | {k: PALE for k in RING}, filter=["Rose_colour", list(ASPECT) + list(RING)], axes=False, legend=False)],
            [372, 556, 660, 156, ch("clusteredColumnChart", "Altitude_band", "Accidents", "Accidents since 1970 by altitude of the start", filter=["Altitude_band", list(ALT)], also=ALL, colors=["Altitude_band", lit(ALT, "3 2,000 to 2,499 m")], sort=up("Altitude_band"), units=1)]]),
        dict(key="winters", tab="Winters", title="Deaths by winter since 1936", free=[
            [30, 244, 1000, 466, ch("columnChart", "Winter_end", "Deaths since 1936", "Deaths by the year in which the winter ends: no death in a building is recorded after 2000", series="Activity", filter=FAT, colors=["Activity", ACT], years=[1936, 2026], labels=False)]]),
        dict(key="danger", tab="Danger", title="Danger level and slope", free=[
            [36, 372, 460, 338, ch("clusteredColumnChart", "Danger_level", "Accidents", "Accidents by danger level (level 5: none)", filter=["Danger_level", list(LEVEL)], also=ALL, colors=["Danger_level", lit(LEVEL, "3 Considerable")], sort=up("Danger_level"), units=1)],
            [526, 394, 490, 316, ch("clusteredColumnChart", "Slope", "Deaths in 100 caught", "Deaths in 100 people caught, by steepness", filter=["Slope", list(SLOPE)], also=ALL, colors=["Slope", lit(SLOPE, "4 40° to 45°")], sort=up("Slope"))]]),
    ]


P = {"SwissAvalanches": dict(OLD, pages=pages, style="swiss_grid")}
