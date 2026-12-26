"""Round 24: the castles again, as an illuminated manuscript."""
import importlib.util
from pathlib import Path

import pandas as pd
from pages1 import ch
from pages2 import rank

_s = importlib.util.spec_from_file_location("old_castles", Path(__file__).resolve().parents[1] / "round21" / "pages_Castles.py")
old = importlib.util.module_from_spec(_s)
_s.loader.exec_module(old)
INK, PALE = "#2C1D12", "#E9DDB9"
KIND = {"Castle": "#C4351F", "Castle ruin or site": "#4B7F4A", "Chateau or Schloss": "#1F4C97", "Fort or fortress": "#2F8C8C", "Motte or ringwork": "#8A6B4F", "Palace": "#D8A22B", "Tower house": "#7B2F5B"}
DOTS = {"Castle": "#F0563C", "Castle ruin or site": "#7CC98F", "Chateau or Schloss": "#F8EBC8", "Fort or fortress": "#8CC4F2", "Motte or ringwork": "#E39BC8", "Palace": "#F2B632", "Tower house": "#E39BC8"}
BOX = [[-11, 42], [35, 66]]
text = lambda t, **k: dict(kind="text", text=t, **k)
mp = lambda cell, colors, box: dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series=cell, title="", ranges=box, colors=colors, filter=[cell, list(colors)], axes=False, legend=False)


def pages(clean):
    d = pd.read_csv(clean / "castles.csv", keep_default_na=False, low_memory=False)
    top = [c for c in d.Country_group.value_counts().index if c != "Other countries"][:14]
    gone = [x for x in d[d.State == "Gone"].Country_group.value_counts().index if x != "Other countries"][:7]
    d["w"], d["a"] = pd.to_numeric(d.Wiki_pages), pd.to_numeric(d.Altitude_m, errors="coerce")
    read, high = list(d.nlargest(20, "w").Wikidata_id), list(d.nlargest(6, "a").Wikidata_id)
    c = ["c", "Century", "Ascending"]
    return [
        dict(key="map", tab="Map", title="Castles and palaces of Europe", free=[
            [106, 312, 240, 62, dict(kind="kpi", m="Places", size=46, color="#C4351F", font="Georgia", label=False)],
            [104, 374, 236, 170, text("castles, palaces and\nforts stand in this book,\nfrom Wikidata, which\nvolunteers fill. A dot is\na square of half a degree.", size=17, ink=INK)],
            [680, 52, 532, 552, mp("Cell_kind", DOTS, BOX)]]),
        dict(key="word", tab="Words", title="What is a castle?", free=[
            [66, 98, 524, 500, ch("hundredPercentStackedBarChart", "Country_group", "Places", "", series="Kind", filter=["Country_group", top], colors=["Kind", KIND], labels=False) | dict(ink=INK, muted=INK)],
            [676, 318, 262, 104, text("Four of five entries in France\nare chateaux, and four of five\nin Poland are palaces: palac\nis the word for a manor too.", size=17, ink=INK)],
            [942, 318, 254, 104, text("In Germany one in three is a\nruin or a former site: its lost\ncastles have entries of their\nown.", size=17, ink=INK)],
            [676, 424, 520, 196, ch("clusteredBarChart", "Kind", "Places", "All places by kind", colors=["Kind", KIND], units=1) | dict(ink=INK, muted=INK)]]),
        dict(key="time", tab="Centuries", title="The age of castles, the age of palaces", free=[
            [880, 44, 336, 150, text("Castles peak in the 13th century,\npalaces in the 19th. The century\nof building is known for only\n17 of 100 places.", size=18, ink=INK)],
            [318, 220, 888, 384, ch("columnChart", "Century", "Places", "Places by century of building", series="Kind", filter=["Century", list(old.CEN)], colors=["Kind", KIND], sort=c, labels=False) | dict(ink=INK, muted=INK, title_size=13)]]),
        dict(key="lost", tab="Lost", title="Gone, or in ruins", free=[
            [64, 52, 528, 552, mp("Cell_state", {"Gone": "#E2B13C", "Ruin": "#E8543C"}, [[-11, 31], [36, 60]])],
            [680, 286, 256, 130, text("Three of four places marked\nas gone are in Germany. It has\nlong lists of lost castles, which\ndoes not mean it lost more.", size=17, ink=PALE)],
            [944, 286, 256, 130, text("Most entries say nothing of\ntheir state: only 13 of 100 do.\nA dark place on the map may\nbe full of ruins.", size=17, ink=PALE)],
            [680, 420, 520, 200, ch("clusteredBarChart", "Country_group", "Marked as gone", "Places marked as gone", filter=["Country_group", gone], colors=["Country_group", {g: "#E2B13C" for g in gone}], units=1) | dict(ink=PALE, muted=PALE)]]),
        dict(key="famous", tab="Famous", title="Versailles is read about most", free=[
            [318, 204, 284, 150, text("It has 110 pages in Wikipedia\nand its sister projects. The\nhighest places here are forts\nin the Alps, but only 3 of\n100 places give a height.", size=17, ink=INK)],
            [70, 406, 520, 192, ch("clusteredBarChart", "Place", "Altitude (m)", "The highest above the sea, where given (m)", filter=["Wikidata_id", high], colors=["Place", {p: "#1F4C97" for p in d.nlargest(6, "a").Place}], units=1) | dict(ink=INK, muted=INK)],
            [690, 98, 518, 500, dict(rank(["Place", "Country"], ["Wiki pages"], "Wiki pages", "", filter=["Wikidata_id", read]), size=14, ink=INK, muted=INK)]]),
    ]


P = {"Castles": dict(old.P["Castles"], pages=pages, style="illuminated",
    about=old.P["Castles"]["about"].replace("On the maps a dot", "The first map ends at 42 degrees east and 66 degrees north, the map of lost places at 31 degrees east and 60 degrees north; the counts include the places outside. On the maps a dot"))}
