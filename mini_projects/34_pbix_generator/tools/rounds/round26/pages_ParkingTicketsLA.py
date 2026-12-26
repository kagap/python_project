"""Round 26: the parking tickets of Los Angeles again, in 1980s airbrush (data, measures and texts of round 21)."""
import runpy
import sys; from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round18"))
from pages1 import ch

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round21" / "pages_ParkingTicketsLA.py"))
DAY, REAL, SPOT, PAINT, WD = OLD["DAY"], OLD["REAL"], OLD["SPOT"], OLD["PAINT"], OLD["WD"]
INK, CREAM, PINK, TEAL, VIOLET = "#33193F", "#FFF4E2", "#FF3D8B", "#1FC8C0", "#7A4B8E"
txt = lambda t, size=14, ink=INK, **k: dict(kind="text", text=t, size=size, ink=ink, **k)
some = lambda col, vals, hot, base=VIOLET, on=PINK: [col, {v: on if v in hot else base for v in vals}]
plain = dict(padding=dict(left=0, right=0, top=0, bottom=0))


def pages(clean):
    d = pd.read_csv(clean / "tickets.csv", low_memory=False, keep_default_na=False)
    o = d[(d.Part == "Offence") & (d.Offence != "Truck over the time limit")].assign(n=lambda q: q.Tickets_n.astype(float), y=lambda q: q.Year_no.astype(int))
    price = list(o[o.y >= 2025].groupby("Offence").n.sum().nlargest(15).index) + ["Disabled place without a permit"]
    makes = [m for m in d[d.Part == "Make"].assign(n=lambda q: q.Tickets_n.astype(float)).groupby("Make").n.sum().sort_values(ascending=False).index if m != "Another make or not stated"][:11]
    slots = [x for x in sorted(d.Slot.unique()) if x != "(all)"]
    wave = {x: (PINK if x < "10:00" else "#FF7A1F" if x < "12:00" else "#0E9BA6") for x in slots}
    top = [r for r in REAL[1] if r not in ("Disabled places", "Bus lanes and stops")]
    neon = dict(SPOT, **{"Cleaning": "#FFB03A", "Red zones": "#FF4D5E"})
    return [
        dict(key="sunset", tab="Sunset", free=[
            [606, 306, 466, 388, dict(ch("clusteredBarChart", "Reason", "Tickets", "", filter=DAY, also=["Reason", top], colors=some("Reason", top, ["Street cleaning"]), units=1), chart_size=15)],
            [24, 486, 556, 222, dict(ch("clusteredColumnChart", "Year_no", "Tickets (million)", "Million tickets by year, 2020 the low point (2026 to November)", filter=DAY, years=[2013, 2027]), ink=CREAM, title_size=15, chart_size=14, fx=dict(dataPoint=dict(fill="#FFB03A"), general=dict(responsive=False)))]]),
        dict(key="sweep", tab="Sweepers", free=[
            [36, 262, 1050, 376, dict(ch("clusteredColumnChart", "Slot", "Tickets in ten minutes", "", filter=["Slot", slots], colors=["Slot", wave], sort=["c", "Slot", "Ascending"], labels=False), chart_size=14, fx=dict(plain, categoryAxis=dict(innerPadding=12)))],
            [44, 190, 620, 62, txt("Street cleaning tickets come in three waves, just after 8, 10 and 12.\nColumns: tickets in every ten minutes, 2022 to 2026.", 15, bold=True)],
            [716, 36, 354, 188, dict(ch("clusteredBarChart", "Weekday", "Street cleaning share of the day", "Share of street cleaning in all tickets", filter=DAY, colors=["Weekday", {k: PINK if k < "6" else VIOLET for k in WD}], sort=["c", "Weekday", "Ascending"]), title_size=14, chart_size=13, fx=dict(general=dict(responsive=False)))]]),
        dict(key="money", tab="Money", free=[
            [528, 92, 542, 570, dict(ch("clusteredBarChart", "Offence", "Fine ($)", "Usual fine in dollars since 2025 (not here: big trucks, 500)", filter=["Offence", price], colors=some("Offence", price, ["Bus lane", "Bus stop"]), units=1), chart_size=14, title_size=15)],
            [34, 508, 444, 194, dict(ch("clusteredColumnChart", "Year_no", "Tickets of the offence", "Bus lane tickets by year (2026 to November)", filter=["Offence", ["Bus lane"]], years=[2023.4, 2026.6], units=1), ink=CREAM, title_size=15, chart_size=15, fx=dict(dataPoint=dict(fill="#37E0D8"), general=dict(responsive=False)))],
            [40, 454, 440, 54, txt("Bus lane tickets went from 2,618 in 2024\nto 110,398 in 2025.", 15, CREAM, bold=True)]]),
        dict(key="cars", tab="Cars", free=[
            [28, 392, 730, 316, dict(ch("clusteredColumnChart", "Colour", "Tickets of the colour", "Tickets by the colour of the car, 2022 to 2026, ten most common", filter=["Colour", list(PAINT)], colors=["Colour", PAINT], units=1, sort=["m", "Tickets of the colour", "Descending"]), title_size=15, chart_size=14, fx=dict(categoryAxis=dict(innerPadding=16)))],
            [424, 36, 210, 84, txt("79% of all tickets\nwent to white, black,\ngrey and silver cars.", 15, "#0B3440", bold=True)],
            [788, 44, 284, 388, dict(ch("clusteredBarChart", "Make", "Tickets of the make", "Tickets by make", filter=["Make", makes], colors=some("Make", makes, ["Tesla"]), units=1), title_size=15, chart_size=14, fx=dict(labels=dict(labelPosition="OutsideEnd")))],
            [788, 440, 284, 230, dict(ch("clusteredColumnChart", "Year_no", "Tesla share of all tickets", "Tesla: share of all tickets", filter=["Make", ["Tesla"]], years=[2021, 2027]), title_size=15, chart_size=14, fx=dict(dataPoint=dict(fill=PINK), general=dict(responsive=False)))]]),
        dict(key="streets", tab="Streets", free=[
            [478, 14, 612, 692, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Top_reason", title="", ranges=[[-118.70, -118.12], [33.69, 34.35]], colors=neon, filter=["Part", ["Place"]], ink=CREAM, axes=False, legend=False, fx=dict(plain, bubbles=dict(bubbleSize=-8, markerShape="square")))],
            [34, 252, 420, 366, dict(ch("clusteredBarChart", "Top_reason", "Squares on the map", "Squares of 780 m by their most common reason", filter=["Part", ["Place"]], colors=["Top_reason", neon], units=1), ink=CREAM, title_size=14, chart_size=14)],
            [38, 196, 420, 50, txt("January 2025 to November 2026.\nSquares with 30 tickets or more.", 13, CREAM)]]),
    ]


OLDP = OLD["P"]["ParkingTicketsLA"]
P = {"ParkingTicketsLA": dict(OLDP, pages=pages, style="palm_neon", m=OLDP["m"] + ['Squares on the map=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Part] = "Place"))|#,0', 'Tickets (million)=DIVIDE(CALCULATE(SUM({T}[Tickets_n]), KEEPFILTERS({T}[Part] = "Day")), 1000000)|0.0'])}
