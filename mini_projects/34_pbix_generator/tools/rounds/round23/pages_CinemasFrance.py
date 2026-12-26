"""Round 23: the cinemas of France, as a film noir title sequence."""
import pandas as pd
from pages1 import ch
from pages2 import heat

BLACK, WHITE, ORANGE, GREY = "#0C0B0B", "#F5F1E8", "#E8431A", "#8D8780"
KIND = {"Multiplex": ORANGE, "One screen": BLACK, "Several screens": "#A39C92"}
SIZE = ["1 screen", "2 to 3 screens", "4 to 7 screens", "8 to 11 screens", "Over 11 screens"]
T = lambda text, size=13, **k: dict(kind="text", text=text, size=size, **k)
C, Y = ["Part", ["Cinema"]], ["Part", ["Year"]]


def pages(clean):
    best = [n for n in pd.read_csv(clean / "cinemas.csv", low_memory=False).Best.unique() if n != "(all)"]
    return [
        dict(key="spot", tab="Spotlight", free=[
            [352, 250, 746, 450, dict(ch("clusteredColumnChart", "Year_no", "Tickets for each show", "", years=[1979, 2026], filter=Y))],
            [30, 436, 300, 66, T("Tickets sold for an average show\nin 2025. In 1982 it was 52.", 13, ink=WHITE, bold=True)],
            [392, 214, 330, 34, T("Tickets for each show, 1980 to 2025", 13, bold=True)]]),
        dict(key="crowd", tab="The crowd", free=[
            [36, 250, 960, 420, dict(ch("clusteredColumnChart", "Year_no", "Tickets in the year", "Cinema tickets sold in France by year, 1938 to 2025 (no number for 1941)", filter=Y, years=[1937, 2026], labels=False), title_size=13)],
            [40, 190, 640, 44, T("412 million tickets in 1957, 184 million in 1969", 17, bold=True)],
            [890, 40, 230, 60, dict(kind="kpi", m="Tickets in 2025", size=40, color=WHITE, label=False)],
            [890, 100, 230, 54, T("tickets in 2025, 14% fewer\nthan the year before", 12, ink=WHITE, bold=True)]]),
        dict(key="map", tab="Map", free=[
            [40, 60, 600, 600, dict(kind="map", cell="Dot", m=["Longitude", "Latitude"], series="Kind", title="", ranges=[[-5.4, 10.0], [41.2, 51.4]], colors=KIND, filter=C, axes=False, legend=False)],
            [700, 172, 400, 36, T("One dot for each cinema open in 2025", 14, ink=WHITE, bold=True)],
            [698, 238, 412, 456, dict(ch("barChart", "Region", "Tickets by cinema", "Tickets sold in 2025 by region", series="Kind", colors=["Kind", KIND], filter=C, labels=False), title_size=13)]]),
        dict(key="giants", tab="Giants", free=[
            [590, 60, 510, 340, dict(ch("clusteredBarChart", "Size", ["Share of cinemas", "Share of tickets"], "Small rooms are many, big ones sell", filter=["Size", SIZE], sort=["c", "Size", "Ascending"]), title_size=14)],
            [566, 410, 530, 276, dict(ch("clusteredBarChart", "Best", "Tickets by cinema", "The best sellers of 2025, tickets", filter=C, also=["Best", best], colors=["Best", {n: ORANGE if "Les Halles" in n else BLACK for n in best}]), title_size=14)],
            [30, 420, 380, 90, T("254 multiplexes against\n1,806 other cinemas", 17, ink=WHITE, bold=True)],
            [30, 520, 380, 130, T("More than half of all cinemas, 1,114, have a\nsingle screen. Together they sell 9% of\nthe tickets.", 13, ink=WHITE)]]),
        dict(key="blackout", tab="Blackout", free=[
            [40, 160, 1070, 540, dict(heat("Year_text", "Month_name", "Tickets in the month", "", [14, 12], first=70, size=14, filter=["Part", ["Month"]], also=["Year_text", [f"Y{y}" for y in range(2012, 2026)]]), ink=WHITE, muted=WHITE, card=BLACK)],
            [740, 22, 370, 110, T("Tickets by month. The pandemic closed the\ncinemas twice: in April 2020 nobody paid\nfor a seat. December 2025, with 20.9 million,\nwas the best month since December 2019.", 12, ink=WHITE, bold=True)]]),
    ]


def s(c, part, *f):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}")' + "".join(", " + x for x in f) + ")"


N = 'CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Part] = "Cinema")'
P = {"CinemasFrance": dict(csv="cinemas.csv", pages=pages, title="Dark rooms: the cinemas of France", style="film_noir", rows="Rows of data", dims="Region,Kind,Size,Place,Art_house,Part",
    about="The cinemas of France and the tickets they sell, from the CNC, the national centre of cinema. Three parts. Cinema: the 2,060 cinemas of mainland France and Corsica that were active in 2025, with screens, seats, shows, tickets and position; 115 of them travel from town to town and appear as one dot. Year: tickets of all cinemas from 1938 to 2025; there is no number for 1941, and shows are counted only from 1980. Month: tickets by month from 1980. The three parts overlap, so do not add them up. The sum of the single cinemas for 2025 is 156,134,321 tickets, the national figure is 156,151,628. A ticket is one visit, not one person. Tickets for each show means tickets divided by shows, an average that hides full Saturday nights and empty Monday afternoons. A multiplex is what the CNC marks as one. Before 1980 the CNC counted in another table, so small breaks are possible. In 2020 and 2021 cinemas were closed for months. The overseas departments are not in the list of cinemas. The region Paris region is Ile-de-France.",
    source="Centre national du cinéma et de l'image animée (CNC): list of active cinemas and attendance of cinemas, https://www.data.gouv.fr/datasets/5437eb4e88ee387cb58f5e86 and https://www.data.gouv.fr/datasets/54340f3688ee387369b698a1, Licence Ouverte; positions and tickets of each cinema from the map file on https://www.cnc.fr, which allows reuse with the source named. Files updated on 11 May 2026, retrieved on 24 December 2026. Prepared: names of regions and sizes in English, sizes grouped, addresses and owners left out.",
    m=[f"Tickets for each show=DIVIDE({s('Tickets_n', 'Year', 'KEEPFILTERS({T}[Year_no] >= 1980)')}, {s('Shows_n', 'Year')})|0", f"Tickets in the year={s('Tickets_n', 'Year')}|#,0", f"Tickets in 2025={s('Tickets_n', 'Year', '{T}[Year_no] = 2025')}|#,0", f"Tickets in the month={s('Tickets_n', 'Month')}|#,0",
       f"Tickets by cinema={s('Tickets_n', 'Cinema')}|#,0", f"Screens={s('Screens_n', 'Cinema')}|#,0", f"Seats={s('Seats_n', 'Cinema')}|#,0", f"Cinemas={N})|#,0",
       f"Share of cinemas=DIVIDE({N}), {N}, REMOVEFILTERS({{T}}[Size])))|0%", f"Share of tickets=DIVIDE({s('Tickets_n', 'Cinema')}, {s('Tickets_n', 'Cinema', 'REMOVEFILTERS({T}[Size])')})|0%",
       "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
