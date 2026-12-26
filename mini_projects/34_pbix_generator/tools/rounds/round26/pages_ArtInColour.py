"""Round 26: the colours of the Art Institute of Chicago as wet paint."""
import runpy
import sys
from pathlib import Path

import pandas as pd
from pages1 import ch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round18"))
old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round19" / "pages_ArtInColour.py"))
COL, HUE, BRIGHT = old["COL"], old["HUE"], old["BRIGHT"]
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "art.csv", keep_default_na=False)
    per = [p for p in sorted(d.Period.unique()) if p != "Not known"]
    top = lambda c, n: [v for v in d[c].value_counts().index if v != "Not stated"][:n]
    big = d[d.Artist.ne("Not stated")].groupby("Artist").Colour_flag.agg(["size", "mean"])
    big = big[big["size"] >= 100].sort_values("mean")
    kinds = top("Work_type", 14) + ["Graphic Design"]
    places = ["Japan", "Scotland", "China", "England", "Egypt", "Italy", "France", "United States", "Germany", "Netherlands"]
    one = lambda c, v, hot, a, b: [c, {k: a if k in hot else b for k in v}]
    return [
        dict(key="drips", tab="Drips", free=[
            [236, 112, 880, 590, ch("clusteredColumnChart", "Colour", "Works, hanging", "", filter=["Colour", BRIGHT], colors=["Colour", COL], units=1, axes=False)],
            [40, 300, 190, 62, dict(kind="kpi", m="Works", size=27, label_size=10)],
            [40, 372, 190, 62, dict(kind="kpi", m="Works in a strong colour", size=27, prec=True, label_size=10)],
            [40, 444, 190, 62, dict(kind="kpi", m="Artists", size=27, label_size=10)]]),
        dict(key="wheel", tab="Wheel", free=[
            [72, 82, 560, 560, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Hue_band", title="", ranges=[[-104, 104], [-104, 104]], colors=HUE, axes=False, legend=False)],
            [736, 200, 370, 490, ch("clusteredBarChart", "Colour", "Works", "Works by their key colour, greys and browns too", units=1, colors=["Colour", COL], title_size=12)]]),
        dict(key="time", tab="Centuries", free=[
            [30, 138, 1070, 372, ch("hundredPercentStackedBarChart", "Period", "Works", "", series="Colour", filter=["Period", per], also=["Colour", BRIGHT], colors=["Colour", COL], sort=["c", "Period", "Ascending"], legend=False, **L)],
            [40, 520, 1050, 190, ch("lineChart", "Decade", "Average saturation", "How pure the key colour is, all works by decade (%): the 1770s are the peak, the 1950s the low", years=[1700, 2020], title_size=12, **L)]]),
        dict(key="kinds", tab="Kinds", free=[
            [40, 166, 610, 380, ch("clusteredBarChart", "Work_type", "Works in a strong colour", "Share of works in a strong colour, by kind", filter=["Work_type", kinds], colors=one("Work_type", kinds, ["Graphic Design", "Photograph"], "#F2C400", "#FFFFFF"), ink="#FFFFFF", title_size=13)],
            [690, 166, 390, 380, ch("clusteredBarChart", "Place", "Works in a strong colour", "And by place of origin", filter=["Place", places], colors=one("Place", places, ["Japan"], "#F2C400", "#FFFFFF"), ink="#FFFFFF", title_size=13)]]),
        dict(key="artists", tab="Artists", free=[
            [36, 140, 690, 540, dict(kind="bubble", cat="Artist", m=["Average saturation", "Average lightness", "Works"], title="Blobs: artists with the most works. Right = purer colour, up = lighter", filter=["Artist", list(big.sort_values("size").index[-17:])], title_size=12)],
            [744, 300, 350, 384, ch("clusteredBarChart", "Artist", "Works in a strong colour", "The most colourful, 100 works or more", filter=["Artist", list(big.index[-12:])], colors=["Artist", {k: old["R"][i % 8] for i, k in enumerate(big.index[-12:])}], title_size=12)]]),
    ]


o = old["P"]["ArtInColour"]
P = {"ArtInColour": dict(o, pages=pages, style="paint_drip", m=o["m"] + ["Works, hanging=0 - COUNTROWS({T})|#,0;#,0;0"],
                         about=o["about"].replace("The wheel shows", "On the page Drips the columns hang from the top and are as long as the number of works; the drawn drops do not move with a filter. The wheel shows"))}
