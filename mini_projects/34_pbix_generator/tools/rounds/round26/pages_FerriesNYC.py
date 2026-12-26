"""Round 26: the NYC Ferry again, on signal flags. Measures and texts come from round 20."""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round18"))
from pages1 import ch

import pandas as pd

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round20" / "pages_FerriesNYC.py"))
o, s, SE = old["P"]["FerriesNYC"], old["s"], old["SE"]
BLUE, YELLOW, RED, WHITE, BLACK = "#0A3FA8", "#FFCB05", "#DC1F2E", "#FFFFFF", "#0B0B0F"
BIG = "Franklin Gothic Heavy"
MONTH = list(old["MONTH"])
kpi = lambda m, size, color, **k: dict(kind="kpi", m=m, size=size, color=color, font=BIG, label=False, **k)
txt = lambda t, size, ink, **k: dict(kind="text", text=t, size=size, ink=ink, **k)


def pages(clean):
    d = pd.read_csv(clean / "ferries.csv", low_memory=False, keep_default_na=False)
    names = [x for x in d[d.Part == "Landing"].Landing.unique() if x != "Not given"]
    homes = {n: YELLOW if n in ("Astoria", "Greenpoint", "Soundview", "Ferry Point Park") else "#8E93A3" for n in names}
    day = ["Part", ["Day"]]
    return [
        dict(key="harbour", tab="Harbour", title="All aboard", free=[
            [158, 266, 306, 66, kpi("Boardings", 41, YELLOW)],
            [156, 336, 306, 100, txt("boardings of the NYC Ferry,\nJuly 2017 to October 2026", 15, WHITE)],
            [156, 470, 306, 130, txt("A bigger dot is a busier landing.\nThe place of a dot is approximate.\nSome names are left out.", 13, WHITE)],
            [486, 54, 740, 584, dict(kind="bubble", cat="Pier", m=["Longitude", "Latitude", "Boardings by landing"], series="Borough", title="", filter=["Landing", names], ranges=[[-74.1, -73.79], [40.575, 40.82]], axes=False, ink=BLACK)]]),
        dict(key="summer", tab="Summer", title="Summer and winter", free=[
            [158, 140, 470, 120, kpi("Summer day", 100, BLACK)], [156, 268, 470, 80, txt("boardings on an average day\nfrom June to August", 16, BLACK)],
            [158, 444, 470, 80, kpi("Winter day", 60, BLUE)], [156, 528, 470, 64, txt("on an average day from December to February", 14, BLACK)],
            [660, 20, 600, 400, ch("clusteredColumnChart", "Month_name", "Boardings a day", "Boardings on an average day, by month", filter=day, colors=["Month_name", {m: YELLOW if m[:2] in ("06", "07", "08") else "#FFFFFF" for m in MONTH}], units=1, sort=["c", "Month_name", "Ascending"], ink=WHITE, title_size=15)],
            [660, 440, 600, 262, ch("columnChart", "Year_no", "Boardings", "All boardings by year; 2017 from July, 2026 to October", series="Part", legend=False, filter=day, colors=["Part", {"Day": WHITE}], years=[2016, 2027], labels=False, ink=WHITE, title_size=13)]]),
        dict(key="routes", tab="Routes", title="One line carries most", free=[
            [158, 276, 276, 130, kpi("Share of the East River route", 96, WHITE)],
            [156, 412, 276, 200, txt("of all boardings are on the\nEast River route, more\nthan on the next two\nroutes together.", 15, WHITE)],
            [456, 84, 424, 540, ch("clusteredBarChart", "Route", "Boardings", "Boardings, 2017 to 2026", colors=["Route", {r: RED if r == "East River" else BLUE for r in old["ROUTE"]}], units=1, ink=BLACK)],
            [906, 84, 360, 450, ch("clusteredBarChart", "Route", "Weekend day against a weekday", "A weekend day against a weekday", filter=["Route", old["BIG"]], colors=["Route", {r: YELLOW if r in ("South Brooklyn", "Rockaway") else WHITE for r in old["ROUTE"]}], ink=WHITE)],
            [906, 548, 360, 130, txt("Over 100%: a weekend day is busier.\nThe boats to the beach at Rockaway\nand along South Brooklyn fill up\nwhen nobody has to work.", 13, WHITE)]]),
        dict(key="landings", tab="Landings", title="Who lives here", free=[
            [158, 196, 306, 130, kpi("Ferry Point Park before 10", 100, RED)],
            [156, 330, 306, 220, txt("of weekday boardings at Ferry\nPoint Park in the Bronx are\nbefore ten in the morning:\nmany people seem to live there.\nIn Wall Street, full of offices,\nonly 7% board so early.", 15, BLACK)],
            [496, 14, 764, 536, ch("clusteredBarChart", "Landing", "Share boarding before 10 on weekdays", "Share of weekday boardings before 10:00, 2022 to 2026 (yellow: over half)", filter=["Landing", names], colors=["Landing", homes], ink=WHITE, title_size=14)],
            [496, 578, 250, 124, kpi("Wall Street share", 84, BLACK)],
            [760, 596, 500, 100, txt("of all boardings since 2017 are at Wall Street,\nthe busiest of the 25 landings", 17, BLACK)]]),
        dict(key="clock", tab="Clock", title="The clock of the ferry", free=[
            [156, 128, 1100, 372, ch("lineChart", "Hour_no", "Boardings in an hour", "Boardings in an average hour, 2022 to 2026 (17 is the hour from 5 to 6 p.m.)", series="Week_part", filter=["Part", ["Rhythm"]], colors=["Week_part", {"Monday to Friday": WHITE, "Weekend": YELLOW}], sort=["c", "Hour_no", "Ascending"], years=[5, 23], labels=False, ink=WHITE, title_size=15)],
            [156, 520, 700, 192, ch("clusteredColumnChart", "Weekday", "Boardings in a day", "Boardings on an average day of the week, 2022 to 2026", filter=["Part", ["Rhythm"]], colors=["Weekday", {w: RED if w == "6 Saturday" else BLACK for w in old["WD"]}], units=1, sort=["c", "Weekday", "Ascending"], ink=BLACK)],
            [880, 524, 380, 110, txt("Working days have two peaks,\nat eight and at five. A weekend day\nhas one long hump and more people.", 15, BLACK)]]),
    ]


Q = chr(34)
WK = f", KEEPFILTERS({{T}}[Schedule] = {Q}Weekday{Q}), KEEPFILTERS({{T}}[Landing] = {Q}Ferry Point Park{Q})"
P = {"FerriesNYC": dict(o, pages=pages, style="harbor_flags", about=o["about"].replace("The page Rhythm and", "The page Clock and"), m=o["m"] + [
    f"Share of the East River route=DIVIDE({s('Boardings_n', 'Day', f', KEEPFILTERS({{T}}[Route] = {Q}East River{Q})')}, {s('Boardings_n', 'Day')})|0%",
    f"Wall Street share=DIVIDE({s('Boardings_n', 'Landing', f', KEEPFILTERS({{T}}[Landing] = {Q}Wall Street{Q})')}, {s('Boardings_n', 'Landing')})|0%",
    f"Ferry Point Park before 10=DIVIDE({s('Boardings_n', 'Landing hours', WK + ', KEEPFILTERS({T}[Hour_no] < 10)')}, {s('Boardings_n', 'Landing hours', WK)})|0%"])}
