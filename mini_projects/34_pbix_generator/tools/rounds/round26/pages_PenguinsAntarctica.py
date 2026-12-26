"""Round 26: the penguin colonies of Antarctica, white on white."""
import runpy
import sys
from pathlib import Path

import pandas as pd
from pages1 import ch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "round18"))
old = runpy.run_path(str(HERE / "round21" / "pages_PenguinsAntarctica.py"))
INK, ORANGE, BLUE, SKY, PALE = "#14202B", "#E8590C", "#2F6F98", "#7FB2D0", "#B7D3E4"
SPECIES = ["Adélie", "Chinstrap", "Emperor", "Gentoo", "King", "Macaroni"]
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "penguins.csv", keep_default_na=False, low_memory=False)
    t = d[d.Part.eq("Trend") & d.Species.eq("Adélie") & d.Area.ne("East Antarctica")]
    shore = {r.Colony_species: INK if r.Area.startswith("Ross") else ORANGE for r in t.itertuples()}
    big = d[d.Part.eq("Latest") & d.Species.eq("Adélie")].assign(n=lambda x: x.Latest_n.astype(float)).nlargest(12, "n")
    line = lambda c, title, y, **k: ch("lineChart", "Season_start", "Nests in the season", title, series="Species", filter=["Colony", [c]], also=["Part", ["Series"]], colors=["Species", {"Adélie": INK, "Gentoo": ORANGE, "Chinstrap": SKY}], years=y, **L, **k)
    return [
        dict(key="ice", tab="Ice", free=[
            [640, 116, 580, 454, dict(kind="map", cell="Cell", m=["Across (km)", "Up (km)"], series="Who", title="", ranges=[[-3300, 3300], [-2580, 2580]], colors={**{s: INK for s in SPECIES}, "Two species or more": ORANGE, "(Coast)": "#A9CBE0"}, filter=["Part", ["Site", "Coast"]], axes=False, legend=False)],
            [40, 392, 540, 236, ch("clusteredBarChart", "Species", "Colonies", "Colonies by species: a place can have several", filter=["Part", ["Colony"]], colors=["Species", {s: INK for s in SPECIES}], units=1, title_size=13)]]),
        dict(key="split", tab="Two coasts", free=[
            [24, 252, 860, 378, ch("clusteredColumnChart", "Colony_species", "Change of nests", "Change of nests, last three counted seasons against the first three. A column is a colony: orange = Peninsula and its islands, black = Ross Sea", filter=["Colony_species", list(shore)], colors=["Colony_species", shore], sort=["m", "Change of nests", "Ascending"], axes=False, title_size=11, **L)],
            [900, 252, 256, 378, ch("hundredPercentStackedColumnChart", "Species", "Watched colonies", "All watched colonies by species", series="Trend", filter=["Species", ["Adélie", "Chinstrap", "Gentoo"]], also=["Part", ["Trend"]], colors=["Trend", {"1 Lost more than half": ORANGE, "2 Fell 10 to 50%": "#F5B48B", "3 Changed under 10%": "#D5DEE4", "4 Grew 10 to 100%": "#5B6B78", "5 More than doubled": INK}], title_size=11, legend=False, **L)]]),
        dict(key="swap", tab="Swap", free=[
            [352, 48, 870, 372, line("Biscoe Point", "Nests at Biscoe Point by season: Adélies black, gentoos orange", [1984, 2012], title_size=13, legend=False)],
            [650, 474, 600, 162, line("Petermann Island", "The same exchange at Petermann Island", [1982, 2020], title_size=12, legend=False)]]),
        dict(key="crowd", tab="Crowd", free=[
            [40, 290, 640, 346, ch("clusteredBarChart", "Colony", "Latest nests", "The largest Adélie colonies: nests at the latest count", filter=["Colony", list(big.Colony)], also=["Species", ["Adélie"]], colors=["Colony", {c: ORANGE if c == "Cape Adare" else INK for c in big.Colony}], units=1, title_size=13)],
            [720, 290, 520, 346, ch("lineChart", "Season_start", "Nests in the season", "Cape Adare: from 241,272 nests in 1983 to more than twice as many", filter=["Colony", ["Cape Adare"]], also=["Part", ["Series"]], years=[1983, 2018], title_size=13, **L)]]),
        dict(key="count", tab="Counting", free=[
            [36, 176, 830, 264, ch("columnChart", "Decade", "Counts", "Counts by decade: orange = from satellites, first used in the 2000s", series="Method", filter=["Part", ["All counts"]], colors=["Method", {"On the ground": INK, "Aircraft": BLUE, "Satellite": ORANGE, "Ship": SKY, "Photo from the ground": PALE, "Drone": "#F5B48B", "Not known": "#C9D3DA"}], sort=["c", "Decade", "Ascending"], title_size=13, **L)],
            [36, 446, 560, 192, ch("columnChart", "Month_counted", "Counts", "By month, if known: nests first, chicks later", series="Kind", filter=["Part", ["All counts"]], also=["Month_counted", ["1 Jul to Sep", "2 Oct", "3 Nov", "4 Dec", "5 Jan", "6 Feb", "7 Mar"]], colors=["Kind", {"Nests": INK, "Chicks": ORANGE, "Adults": SKY}], sort=["c", "Month_counted", "Ascending"], title_size=12, **L)]]),
    ]


o = old["P"]["PenguinsAntarctica"]
ab = o["about"].replace("The pages Change and Long watch use", "The pages Two coasts and Swap use").replace("left out of Change.", "left out of Two coasts.")
P = {"PenguinsAntarctica": dict(o, pages=pages, style="ice_type", m=[m for m in o["m"] if not m.startswith(("Nests at Cape", "Watched colonies that", "Adélie col", "Emperor col", "Counted in", "Longitude", "Latitude"))], about=ab + " The small drawn penguins and the numbers cut from ice stand for the whole data and do not move with a filter.")}
