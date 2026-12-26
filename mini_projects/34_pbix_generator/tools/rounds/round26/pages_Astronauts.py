"""Round 26: everybody who has been in space, again, as a flight control console of the 1960s. Measures and texts come from round 22. After gen.py run finish_Astronauts.py: it calls finish_fx.py (letters in the charts) and makes the table of Details a list of all seats."""
import runpy
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round18"))
from pages1 import ch

o = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round22" / "pages_Astronauts.py"))["P"]["Astronauts"]
INK, PALE, AMBER, GREEN, RED, CYAN, CREAM = "#18211D", "#E4EFE4", "#FFB52E", "#7DF2A6", "#FF6A4A", "#8FDDF0", "#F3ECD6"
SHIP = {"1 Vostok, Voskhod": "#B7A2FF", "2 Mercury, Gemini": "#FFF6DC", "3 X-15": "#93A79D", "4 Apollo, Artemis": "#5FA8FF", "5 Soyuz": GREEN, "6 Shuttle": AMBER, "7 Shenzhou": RED, "8 Dragon, Starliner": CYAN, "9 Short hops": "#FF8FC7"}
BLOC = {"United States": AMBER, "Russia / USSR": GREEN, "China": RED, "All others": CYAN}
JOB = {"Military": "#93A79D", "Government civilian": GREEN, "Private guest or worker": CYAN, "Crew of a company": "#B7A2FF", "Tourist": "#FF8FC7"}
PLACE = {"1 Salyut and Skylab": "#8A5A2B", "2 Mir": "#1E7A4C", "3 Space Station ISS": "#E07A00", "4 Tiangong": "#C22F2A", "5 The Moon": "#4B5DB8", "6 Hubble telescope": "#1F8FA8", "7 Other ships": "#7B857F"}
DECS = [f"{y}s" for y in range(1960, 2030, 10)]
part = lambda p: ["Part", [p]]
asc = lambda c: ["c", c, "Ascending"]
txt = lambda t, size, ink=INK, **k: dict(kind="text", text=t, size=size, ink=ink, **k)
kpi = lambda m, size, **k: dict(kind="kpi", m=m, size=size, color=AMBER, font="Segoe UI Semibold", label=False, align="center", **k)
look = dict(ink=PALE, muted=PALE, title_size=14, title_font="Segoe UI", chart_size=14)
wide = dict(general=dict(responsive=False))
tight = {"categoryAxis": {"innerPadding": 22}, "general": {"responsive": False}}


def pages(clean):
    d = pd.read_csv(clean / "astronauts.csv", keep_default_na=False, low_memory=False)
    a = d[d.Part.eq("Person") & d.Country.ne("Not certain")].assign(D=lambda x: pd.to_numeric(x.Days))
    land, long = list(a.Country.value_counts().index[:9]), list(a.groupby("Country").D.sum().nlargest(8).index)
    stay = list(a.nlargest(9, "D").Person); who = dict(zip(a.Person, a.Country))
    w = d[d.Part.eq("Walk")].assign(H=lambda x: pd.to_numeric(x.Walk_hours)); out = list(w.groupby("Person").H.sum().nlargest(5).index)
    tone = lambda c: BLOC.get(c, CYAN)
    return [
        dict(key="overview", tab="Seats", title="Every seat to space", free=[
            [422, 34, 824, 444, dict(kind="map", cell="Dot", m=["Launch year", "Seats in the year"], series="Ship", title="", ranges=[[1960, 2027], [0, 71]], colors=SHIP, filter=part("Seat"), axes=False, legend=False, ink=PALE, chart_size=13,
                                     fx={"bubbles": {"bubbleSize": -12}, "categoryAxis": {"show": True, "fontSize": 13}, "shapes": {"markerShape": "square"}})],
            [30, 406, 334, 282, dict(ch("clusteredBarChart", "Ship", "Seats", "Seats by ship: half were on the Shuttle", colors=["Ship", SHIP], filter=["Ship", list(SHIP)], units=1, sort=asc("Ship"), **look), fx=tight)],
            [412, 636, 530, 66, txt("Each lamp is one person on one launch, in the colour of the ship.\nA column is a year. The fullest one is 2025, with 70 seats.", 19)],
            [972, 526, 84, 42, kpi("People", 24)], [1120, 526, 78, 42, kpi("Flights", 24)]]),
        dict(key="countries", tab="Nations", title="Two ways to count", free=[
            [32, 242, 376, 444, dict(ch("clusteredBarChart", "Country", "People", "People who have been in space", filter=["Country", land], colors=["Country", {c: tone(c) for c in land}], units=1, **look), fx=tight)],
            [466, 274, 778, 282, dict(ch("clusteredBarChart", "Country", "Days in space", "Days in space, all people of the country added up", filter=["Country", long], colors=["Country", {c: tone(c) for c in long}], units=1, **look), fx=tight)],
            [974, 116, 284, 112, txt("Days divided by people, in all.\nMost Americans flew on the\nShuttle, for a week or two.", 19)],
            [466, 606, 476, 96, txt("The United States sent 464 people, Russia and the Soviet Union 135.\nBut the Russians stayed for months: 34,166 days against 29,609.\nChina is third in both lists.", 18)]]),
        dict(key="stays", tab="Stays", title="Living in space", free=[
            [150, 108, 408, 60, txt("People in space on an average day\nof the year, by country", 21, PALE, align="center")],
            [84, 180, 540, 350, dict(ch("stackedAreaChart", "Year_no", "People in space", "", series="Bloc", filter=part("Year"), colors=["Bloc", BLOC], years=[1961, 2026], labels=False, **look), fx=wide)],
            [716, 126, 540, 34, txt("No year has had more. Oleg Kononenko has spent the most days up there.", 17)],
            [730, 194, 514, 364, dict(ch("clusteredBarChart", "Person", "Days in space", "The most days in space, all flights of a person together", filter=["Person", stay], also=part("Person"), colors=["Person", {p: tone(who[p]) for p in stay}], units=1, **look), fx=tight)],
            [722, 607, 104, 56, kpi("Years lived in space", 32)], [716, 672, 236, 32, txt("all 789 people added up", 17)]]),
        dict(key="walks", tab="Walks", title="Outside the ship", free=[
            [34, 166, 706, 178, dict(ch("clusteredBarChart", "Person", "Hours outside", "The most hours outside", filter=["Person", out], also=part("Walk"), colors=["Person", {p: tone(who[p]) for p in out}], **look), fx=tight)],
            [26, 408, 908, 270, dict(ch("columnChart", "Year_no", "Hours outside", "Hours outside by year and place", series="Place", filter=part("Walk"), colors=["Place", PLACE], years=[1964, 2027], labels=False, title_size=14, title_font="Segoe UI", chart_size=14, fx=wide))]]),
        dict(key="crews", tab="Crews", title="Who gets to fly", free=[
            [146, 88, 260, 64, txt("Share of seats\ntaken by women", 22, PALE, align="center")],
            [84, 156, 384, 246, dict(ch("clusteredColumnChart", "Decade", "Share of women", "", filter=part("Seat"), colors=["Decade", {q: AMBER for q in DECS}], sort=asc("Decade"), **look), fx=wide)],
            [580, 34, 662, 262, dict(ch("hundredPercentStackedColumnChart", "Decade", "Seats", "Seats by the job of the traveller: tourists arrive", series="Job", filter=part("Seat"), colors=["Job", JOB], sort=asc("Decade"), labels=False, **look), fx=wide)],
            [580, 354, 662, 168, dict(ch("clusteredColumnChart", "Decade", "Average age", "Average age at launch: from 37 to 50 years", filter=part("Age"), colors=["Decade", {q: GREEN for q in DECS}], sort=asc("Decade"), **look), fx=wide)],
            [606, 572, 338, 130, txt("One woman flew in the 1960s:\nValentina Tereshkova, in 1963.\nIn the 2020s, 75 of 315 seats so far\nwent to women.", 20)]]),
    ]


ab = o["about"] + " The dials on the page Nations divide the days of a country by its people. The Earth and the astronaut in the windows are drawings, not photographs."
P = {"Astronauts": dict(o, pages=pages, style="mission_control", about=ab)}
