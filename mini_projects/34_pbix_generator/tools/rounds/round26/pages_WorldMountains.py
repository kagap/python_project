"""Round 26: the mountains of the world again, on a relief of plywood layers. Measures and texts come from round 22."""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round18"))
from pages1 import ch
from pages2 import rank, wmap

import pandas as pd

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round22" / "pages_WorldMountains.py"))
o = old["P"]["WorldMountains"]
INK, CREAM = "#2B1A10", "#F6E7C4"
DARK = dict(zip(old["BAND"], ("#3F9A8C", "#7DB58F", "#C7CF90", "#EBC878", "#EFA04A", "#E2743A", "#D44A32", "#F2AFA6", "#FFFFFF")))          # on walnut
PALE = dict(zip(old["BAND"], ("#1F6A6C", "#4C8C7C", "#8AA66E", "#C9A23E", "#D08433", "#BC5B2A", "#963A20", "#6B2A1C", "#2B1A10")))         # on birch
MT, RO = old["MT"], old["RO"]
kpi = lambda m, size, **k: dict(kind="kpi", m=m, size=size, color=INK, font="Trebuchet MS", label=False, align="center", **k)
txt = lambda t, size, ink=INK, **k: dict(kind="text", text=t, size=size, ink=ink, **k)


def pages(clean):
    d = pd.read_csv(clean / "mountains.csv", keep_default_na=False, low_memory=False)
    d["h"], d["p"] = pd.to_numeric(d.Height_m), pd.to_numeric(d.Prominence_m)
    roof, t = d[d.Part == "Roof"].sort_values("h", ascending=False), d[d.Part == "Mountain"]
    best = list(t[t.Ultra.astype(str) == "1"].nlargest(13, "p").Mountain)
    return [
        dict(key="world", tab="World", title="Mountains of the world", free=[
            [44, 132, 1068, 552, wmap("A dot for each square of two degrees, in the colour of its highest mountain (m)", "Height_band", DARK, ranges=[[-182, 182], [-90, 84]]) | dict(filter=["Part", ["Map"]], axes=False, ink=CREAM, muted=CREAM, title_size=13)]]),
        dict(key="section", tab="Section", title="From pole to pole", free=[
            [44, 236, 1068, 448, ch("columnChart", "Lat_band", "Highest mountain (m)", "The highest mountain (m) in each step of five degrees, from the South Pole (-90) to the far north (80)", series="Height_band", filter=["Top", [1]], colors=["Height_band", PALE], years=[-94, 84], labels=False, ink=INK, title_size=13)],
            [776, 66, 308, 62, kpi("Highest mountain (m)", 46)], [776, 126, 308, 34, txt("metres: Mount Everest, near 28 degrees north", 10, align="center")]]),
        dict(key="roofs", tab="Roofs", title="The roof of every country", free=[
            [126, 248, 220, 46, kpi("Countries over 7,000 m", 32)], [126, 290, 220, 30, txt("countries reach over 7,000 m", 10, align="center")],
            [514, 40, 600, 640, ch("clusteredBarChart", "Country", "Highest point (m)", "The twenty highest: highest point of the country (m)", filter=["Country", list(roof.Country[:20])], also=RO, colors=["Country", dict(zip(roof.Country, roof.Height_band.map(PALE)))], units=1, ink=INK, title_size=14)],
            [42, 460, 418, 224, rank(["Country", "Mountain"], ["Highest point (m)"], "Highest point (m)", "And the lowest roofs", asc=True, filter=RO, also=["Country", list(roof.tail(7).Country)], size=10) | dict(ink=INK, title_size=13)]]),
        dict(key="alone", tab="Alone", title="Standing alone", free=[
            [42, 134, 636, 550, dict(kind="map", cell="Mountain", m=["Height (m)", "Prominence (m)"], series="Height_band", colors=DARK, title="To the right: height (m). Upwards: how far it rises above the lowest pass (m)", filter=["Ultra", [1]], also=MT, ink=CREAM, muted=CREAM, title_size=12)],
            [756, 134, 328, 76, kpi("Ultra-prominent mountains", 54)], [756, 208, 328, 58, txt("mountains on this list rise 1,500 m or more\nabove the lowest pass to a higher one", 10, align="center")],
            [728, 340, 388, 346, rank(["Mountain"], ["Prominence (m)", "Height (m)"], "Prominence (m)", "The thirteen that stand out most", filter=["Mountain", best], also=["Ultra", [1]], size=11) | dict(ink=INK, title_size=13)]]),
        dict(key="climbs", tab="First climbs", title="Fourteen giants", free=[
            [42, 160, 448, 522, rank(["Mountain"], ["First climbed", "Height (m)"], "First climbed", "The 14 main peaks over 8,000 m, in order of the first climb", filter=["Eight", [1]], also=MT, asc=True, size=16) | dict(ink=INK, title_size=12)],
            [536, 246, 578, 436, ch("columnChart", "Decade", "First ascents", "Recorded first climbs by decade and height of the mountain (m)", series="Height_band", filter=MT, colors=["Height_band", DARK], years=[1785, 2025], labels=False, ink=CREAM, muted=CREAM, title_size=13)],
            [776, 124, 308, 54, kpi("First ascents", 40)], [776, 176, 308, 32, txt("mountains have a year of the first climb", 10, align="center")]]),
    ]


C = old["C"]
P = {"WorldMountains": dict(o, pages=pages, style="relief_layers", m=o["m"] + ["Countries over 7,000 m=" + C("COUNTROWS({T})", "Roof", "{T}[Height_m] >= 7000") + "|0", "Ultra-prominent mountains=" + C("COUNTROWS({T})", "Mountain", "{T}[Ultra] = 1") + "|0"])}
