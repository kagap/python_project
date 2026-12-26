"""Round 26: the colours of the stars as pure light (the measures come from round 21)."""
import runpy
from pathlib import Path

import pandas as pd
from pages1 import ch
from pages2 import rank

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round21" / "pages_StarColours.py"))
C, LEFT, MILKY, SEVEN, UP = (OLD[k] for k in ("C", "LEFT", "MILKY", "SEVEN", "UP"))
t = lambda text, size, ink="#DDE2EC", **q: dict(kind="text", text=text, size=size, ink=ink, font="Segoe UI", **q)
k = lambda m, size, color="#FFFFFF", **q: dict(kind="kpi", m=m, size=size, color=color, font="Segoe UI Light", label=False, **q)


def pages(clean):
    d = pd.read_csv(clean / "stars.csv", keep_default_na=False, low_memory=False)
    g = d[d.Constellation.ne("Not given")].groupby("Constellation").Colour_class.agg(n="size", blue=lambda s: s.str[0].isin(["1", "2"]).mean(), red=lambda s: s.str[0].isin(["6", "7"]).mean())
    g = g[g.n >= 40]
    blue, red = list(g.blue.nlargest(12).index), list(g.red.nlargest(12).index)
    return [
        dict(key="overview", tab="Light", free=[
            [296, 256, 944, 342, ch("clusteredColumnChart", "Colour_class", "Stars", "", filter=["Colour_class", SEVEN], colors=["Colour_class", {c: "#000000" for c in SEVEN}], units=1, sort=UP("Colour_class"), axes=False, ink="#000000")],
            [40, 160, 200, 60, k("Stars", 38)], [42, 222, 300, 60, t("stars that people can see without\na telescope, or almost. Each dark\ncolumn counts one colour.", 13)]]),
        dict(key="diagram", tab="Diagram", free=[
            [462, 24, 790, 626, dict(kind="map", cell="HR_cell", m=["Colour index", "Light (log scale)"], series="Cell_class", title="Colour from blue (left) to red (right), light from the Sun's (0) to 10,000 Suns (4)", ranges=[[-0.4, 2.2], [-1.6, 5.2]], colors=C, filter=["Cell_class", SEVEN], legend=False, title_size=12)],
            [38, 196, 290, 130, t("The long slope from the upper left\nis the main sequence: stars like\nour Sun, which stands at 0.65 and 0.\nThe cloud on the right: giants.", 12)],
            [38, 330, 290, 60, k("Share brighter than the Sun", 40, prec=True)], [40, 394, 260, 70, t("give more light than the Sun.\nFaint stars are missing here.", 12)],
            [38, 470, 200, 56, k("Red dwarfs", 40, "#FF4F5E")], [84, 488, 210, 50, t("red dwarfs only, the most\ncommon stars of all", 12)]]),
        dict(key="milky", tab="Milky Way", free=[
            [40, 130, 900, 520, dict(kind="map", cell="Star", m=["Along the Milky Way", "Above or below it"], series="Colour_class", title="The whole sky as an oval with the Milky Way along the middle, stars down to magnitude 5.4", ranges=[[-103, 103], [-52, 52]], colors=C, filter=["Naked_eye_map", ["On the map"]], axes=False, legend=False, title_size=12)],
            [950, 350, 306, 300, ch("clusteredBarChart", "Milky_band", "Share of blue stars", "Share of blue stars by distance\u00a0from it", colors=["Milky_band", MILKY], sort=UP("Milky_band"), title_size=12)]]),
        dict(key="light", tab="Old light", free=[
            [40, 262, 760, 390, ch("clusteredColumnChart", "Light_left", "Stars", "When the light we see tonight left its star", filter=["Light_left", list(LEFT)], colors=["Light_left", LEFT], units=1, sort=UP("Light_left"), title_size=14)],
            [830, 190, 180, 64, k("Median distance (light-years)", 40)], [940, 210, 320, 50, t("light-years: half of the stars are\nnearer, half are farther", 12)],
            [830, 266, 420, 386, rank(["Star"], ["Magnitude (low is bright)", "Distance (light-years)"], "Magnitude (low is bright)", "The brightest stars: near ones and far giants", asc=True, filter=["Bright_band", ["1 Up to 2"]], size=10)]]),
        dict(key="constellations", tab="Constellations", free=[
            [40, 130, 510, 520, ch("clusteredBarChart", "Constellation", "Share of blue stars", "Share of violet-blue and blue stars", filter=["Constellation", blue], colors=["Constellation", {q: "#4F9BFF" for q in blue}], title_size=13)],
            [730, 130, 510, 520, ch("clusteredBarChart", "Constellation", "Share of orange and red stars", "Share of orange and red stars", filter=["Constellation", red], colors=["Constellation", {q: "#FF6A4D" for q in red}], title_size=13)]]),
    ]


P = {"StarColours": dict(OLD["P"]["StarColours"], pages=pages, style="spectrum_band", about=OLD["P"]["StarColours"]["about"] + " The first page shows the seven main classes; 43 stars have another class or none.")}
