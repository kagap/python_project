"""Round 26: internet radio again, behind the dial glass of a table radio (data and measures of round 20)."""
import runpy
import sys; from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "round18")]
from pages1 import ch
from pages2 import WORLD, heat, rank, wmap

OLD = runpy.run_path(str(R / "round20" / "pages_RadioStations.py"))
ST, DE = OLD["ST"], OLD["DE"]
AMBER, RED, TEAL, IVORY, INK = "#FFB648", "#B5371D", "#2F7F79", "#F1E6CB", "#2B1509"
LIT = dict(ink=INK, muted="#4A2A14", title_size=13)
MAIN = {"News and talk": AMBER, "Pop and hits": "#FF5F7E", "Faith": "#7BE39A", "Rock and metal": "#6FA8FF", "Country and folk": "#FFF3D0", "Latin": "#FF7A2F", "Electronic and dance": "#3FD6D0"}
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)


def one(names, base, **mark):
    return {n: mark.get(n.split()[0].strip(","), base) for n in names}


def pages(clean):
    import pandas as pd
    d = pd.read_csv(clean / "radio.csv", keep_default_na=False)
    s = d[d.Part == "All stations"]
    genres = [g for g in OLD["G"] if g != "No genre given"]
    lang = [c for c in s.Language.value_counts().index if c not in ("Not given", "Another language", "Two or more")][:15]
    dec = sorted(d[d.Part == "Decade"].Decade.unique())
    dl = [c for c in d[d.Part == "Decade"].Country.value_counts().index if c != "Not given"][:9]
    land = list(s.groupby("Country").Clicks.sum().drop("Not given").nlargest(12).index)
    known, up = ["Genre", genres], ["c", "Decade", "Ascending"]
    return [
        dict(key="dial", tab="Dial", title="Radio on the internet", free=[
            [226, 34, 1010, 474, dict(wmap("", "Cell_genre", {g: MAIN.get(g, "#8A6A48") for g in OLD["G"]}, WORLD), filter=ST, also=["Place_known", [1]], axes=False, legend=False)],
            [52, 40, 190, 160, txt("A dot is a square of two\ndegrees in the colour of\nits leading genre.\n25,395 stations in all give\ntheir place.", 11)],
            [52, 176, 150, 112, dict(kind="kpi", m="Countries", size=44, color=AMBER, label_size=12)]]),
        dict(key="genres", tab="Genres", title="Few, but loud", free=[
            [552, 56, 676, 300, dict(ch("clusteredBarChart", "Genre", "Listens per station", "Listens per station in one day, by genre", filter=known, colors=["Genre", one(genres, TEAL, Reggae=RED)]), **LIT)],
            [552, 366, 676, 240, dict(ch("clusteredColumnChart", "Genre", "Stations", "Stations by genre, where the genre is known", filter=known, units=1, colors=["Genre", one(genres, "#C07A24", Reggae=RED)]), **LIT)]]),
        dict(key="languages", tab="Languages", title="English fills the air, Hindi fills the ears", free=[
            [200, 170, 372, 412, dict(ch("clusteredBarChart", "Language", "Stations", "Stations by language, if one is given", filter=["Language", lang], units=1, colors=["Language", one(lang, TEAL, English=RED)]), **LIT)],
            [658, 208, 446, 376, dict(ch("clusteredBarChart", "Language", "Listens per station", "Listens per station in one day", filter=["Language", lang], colors=["Language", one(lang, TEAL, Hindi=RED)]), **LIT)]]),
        dict(key="decades", tab="Decades", title="The 80s play on", free=[
            [48, 196, 684, 314, dict(ch("clusteredColumnChart", "Decade", "Stations naming the decade", "Stations that name the decade in their tags", filter=DE, sort=up, units=1, colors=["Decade", {x: "#FF5A3C" if x == "1980s" else AMBER for x in dec}]), title_size=13)],
            [790, 198, 438, 398, dict(heat("Country", "Decade", "Stations naming the decade", "Who plays which decade", [9, 9], filter=["Country", dl], also=DE, first=92, size=9), title_size=13)],
            [690, 52, 420, 60, txt("1,518 stations name the 1980s, more than any\nother decade. One station can name several.", 13, ink=IVORY)]]),
        dict(key="onair", tab="On air", title="Christmas tunes in first", free=[
            [360, 82, 536, 468, dict(rank(["Station", "Country", "Genre"], ["Listens in a day"], "Listens in a day", "The most played stations, the day before Christmas Eve", filter=["Top_rank", [1]], also=ST, size=10), title_size=12)],
            [954, 82, 284, 468, dict(ch("clusteredBarChart", "Country", "Listens in a day", "Listens by country of the station", filter=["Country", land], units=1, colors=["Country", dict.fromkeys(land, RED)]), **dict(LIT, title_size=12))],
            [24, 226, 290, 60, txt("640,859 listens in all in 24 hours", 12, ink=IVORY)]]),
    ]


P = {"RadioStations": dict(OLD["P"]["RadioStations"], pages=pages, style="tuner_dial")}
