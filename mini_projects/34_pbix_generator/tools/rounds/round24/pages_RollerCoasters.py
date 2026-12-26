"""Round 24: the roller coasters again, on one track through all pages. Data, measures and texts come from round 21."""
import importlib.util
from pathlib import Path

import pandas as pd

spec = importlib.util.spec_from_file_location("old_coasters", Path(__file__).resolve().parents[1] / "round21" / "pages_RollerCoasters.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
from pages1 import ch

PINK, HOT, LEMON, SKY, BLUE, WHITE, PLUM = "#FF2E88", "#DD1468", "#FFE93B", "#7AD3F8", "#0E7FB8", "#FFFFFF", "#43104A"
CELL = {"1 Parks, no coaster listed": WHITE, "2 One roller coaster": LEMON, "3 Two to four": PINK, "4 Five or more": PLUM}
C = ["Kind", ["Roller coaster"]]
T = lambda text, size=14, ink=PLUM, **k: dict(kind="text", title="", text=text, size=size, ink=ink, card="none", **k)
Q = lambda it, ink=PLUM, **k: dict(it, card="none", ink=ink, **k)


def pages(clean):
    d = pd.read_csv(clean / "coasters.csv", keep_default_na=False, low_memory=False)
    c = d[d.Kind.eq("Roller coaster")]
    top = lambda q, n: [v for v in c[q].value_counts().index if v != "Not known"][:n]
    makers, land = top("Maker", 12), top("Country", 6)
    tall = list(c.assign(h=pd.to_numeric(c.Height_m)).nlargest(8, "h").Name)
    first = lambda keys, a, b: {k: a if i == 0 else b for i, k in enumerate(keys)}
    return [
        dict(key="drop", tab="The drop", free=[
            [40, 130, 960, 452, Q(ch("clusteredColumnChart", "Year_no", "Million visitors", "", filter=["Panel", ["Every year 2019 to 2024"]], also=["Year_no", list(range(2019, 2025))], years=[2018.4, 2024.6], units=1))],
            [1010, 190, 180, 380, T("36 large parks\nhad 256 million\nvisitors in 2019\nand 78 million\nin 2020, the year\nof the pandemic.\n \nThe climb back\ntook years: 2024\nis still below 2019.", 14, bold=True)]]),
        dict(key="map", tab="The map", title="Coaster country", free=[
            [84, 186, 760, 398, Q(dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="", ranges=[[-170, 180], [-56, 72]], colors=CELL, filter=["Cell_band", list(CELL)]), axes=False)],
            [955, 222, 202, 60, T("of the listed coasters\nare in the United States", 12, align="center", bold=True)],
            [880, 396, 376, 186, Q(ch("clusteredBarChart", "Country", "Roller coasters", "Coasters by country", filter=["Country", land], colors=["Country", first(land, HOT, WHITE)], units=1))]]),
        dict(key="tall", tab="The tallest", title="The tallest", free=[
            [70, 100, 780, 484, Q(ch("clusteredColumnChart", "Name", "Tallest (m)", "", filter=["Name", tall], also=C, colors=["Name", first(tall, HOT, SKY)], units=1, sort=["m", "Tallest (m)", "Descending"]))],
            [850, 226, 330, 80, T("Falcons Flight, Saudi Arabia, 2025.\nIt is also the fastest: 250 km/h.", 14, align="center", bold=True)],
            [968, 440, 230, 160, T("Height is known for only\n219 of 1,386 coasters, so\nsome giants are missing:\nSteel Dragon 2000 in\nJapan is one of them.", 12.5)]]),
        dict(key="years", tab="The years", title="Busy years", free=[
            [100, 336, 1090, 244, Q(ch("columnChart", "Year_opened", "Roller coasters", "", series="Kind", colors=["Kind", {"Roller coaster": LEMON}], filter=C, years=[1900, 2027], labels=False), ink=WHITE, legend=False)],
            [230, 122, 204, 210, Q(ch("clusteredColumnChart", "Build", "Roller coasters", "Steel or wood?", filter=["Build", ["Steel", "Wood"]], also=C, colors=["Build", {"Steel": BLUE, "Wood": "#E0A100"}], units=1))],
            [532, 168, 236, 110, T("138 coasters opened in the\n2010s, 119 in the 2000s.\nThe year is known for\n523 of 1,386.", 13.5, WHITE, bold=True)]]),
        dict(key="makers", tab="The makers", title="Who builds them?", free=[
            [470, 108, 700, 430, Q(ch("clusteredBarChart", "Maker", "Roller coasters", "Coasters by maker, for the 952 with a known maker", filter=["Maker", makers], colors=["Maker", first(makers, HOT, PLUM)], units=1), title_size=14)],
            [40, 336, 320, 130, T("Vekoma leads the list with\n132 coasters. The company\nis Dutch.", 15, bold=True)]]),
    ]


p = old.P["RollerCoasters"]
P = {"RollerCoasters": dict(p, pages=pages, style="loop_track")}
