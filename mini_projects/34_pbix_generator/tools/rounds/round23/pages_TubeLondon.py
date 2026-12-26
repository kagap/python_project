"""Round 23: the London Underground."""
import pandas as pd
from pages1 import ch
from pages2 import heat

LINE = {"Bakerloo": "#A65A2A", "Central": "#D62B1F", "District": "#00782A", "Circle, Hammersmith & City": "#E0A100", "Jubilee": "#7B868C", "Metropolitan": "#8A1C5C", "Northern": "#14203F", "Piccadilly": "#1C3F94", "Victoria": "#1296D4", "Waterloo & City": "#4FAE94"}
PER = {"1 Early": "#9CC4DE", "2 Morning rush": "#F0B323", "3 Midday": "#F4EAD2", "4 Evening rush": "#E9452F", "5 Evening": "#9CC4DE", "6 Late": "#6F8FC4"}
RED, BLUE, CREAM, GOLD, INK = "#D62B1F", "#17357E", "#F4EAD2", "#F0B323", "#14203F"
MOVED = ["Farringdon", "Tottenham Court Road", "Paddington", "Oxford Circus", "Waterloo", "Bank and Monument", "Canary Wharf"]
txt = lambda t, size, ink=INK, **k: dict(kind="text", text=t, size=size, ink=ink, **k)


def pages(clean):
    d = pd.read_csv(clean / "tube.csv", low_memory=False, keep_default_na=False)
    top = list(d[d.Part.eq("Station")].astype({"People": str}).assign(P=lambda t: pd.to_numeric(t.People)).nlargest(14, "P").Station)
    q = d[d.Part.eq("Entries by quarter hour")].drop_duplicates("Half_hour")
    half = {h: PER[p] for h, p in zip(q.Half_hour, q.Period) if not h.startswith("next day")}
    vic = sorted(d[d.Part.eq("Stretch and hour") & d.Line_name.eq("Victoria") & d.Way.eq("SB")].Stretch.unique())
    return [
        dict(key="overview", tab="The lines", free=[
            [484, 192, 600, 336, ch("clusteredBarChart", "Line_name", "Rides in 2025", "", colors=["Line_name", LINE], units=1e6)],
            [484, 540, 600, 170, ch("clusteredColumnChart", "Year_no", "Rides", "All lines by year: still a fifth below 2019 (million)", years=[2015, 2026], units=1e6)]]),
        dict(key="clock", tab="The clock", free=[
            [40, 200, 400, 72, dict(kind="kpi", m="People in the busiest 15 minutes", size=52, color=CREAM, label=False)],
            [40, 272, 520, 60, txt("people go in through the gates between 17:30 and 17:45\non a day from Tuesday to Thursday. No quarter hour is busier.", 13, CREAM)],
            [30, 366, 1056, 340, ch("clusteredColumnChart", "Half_hour", "People entering", "People going in, by half hour, Tuesday to Thursday (thousand)", filter=["Half_hour", list(half)], also=["Day_type", ["2 Tuesday to Thursday"]], colors=["Half_hour", half], sort=["c", "Half_hour", "Ascending"], labels=False, ink=CREAM, muted=CREAM)]]),
        dict(key="homes", tab="Home or work", free=[
            [16, 14, 1080, 690, dict(kind="bubble", cat="Map_label", m=["Longitude", "Latitude", "People in a year"], series="Morning", title="7 to 10 in the morning: do more people go in, or come out? Bigger dot, busier station", filter=["Part", ["Station"]], ranges=[[-0.64, 0.28], [51.39, 51.72]], axes=False)],
            [690, 626, 394, 60, txt("Blue: people leave home. Red: people arrive.\nOnly 51 of 270 stations are red.", 13, INK, align="right")]]),
        dict(key="stations", tab="Stations", free=[
            [40, 88, 420, 82, dict(kind="kpi", m="Waterloo, average day", size=60, color=CREAM, label=False)],
            [40, 168, 420, 48, txt("people in and out at Waterloo on an average day", 13, CREAM)],
            [40, 280, 420, 82, dict(kind="kpi", m="Roding Valley, whole year", size=60, color=GOLD, label=False)],
            [40, 360, 420, 48, txt("people in and out at Roding Valley in all of 2025", 13, CREAM)],
            [520, 26, 570, 430, dict(ch("clusteredBarChart", "Station", "People in a year", "The busiest stations in 2025 (million in and out)", filter=["Station", top], colors=["Station", {s: CREAM for s in top}], units=1e6), ink=CREAM, muted=CREAM)],
            [590, 470, 500, 240, dict(ch("clusteredBarChart", "Station", "Change since 2019", "2025 against 2019: Farringdon up, Bank down", filter=["Station", MOVED], colors=["Station", {s: GOLD for s in MOVED}]), ink=CREAM, muted=CREAM)]]),
        dict(key="squeeze", tab="The squeeze", free=[
            [30, 134, 1060, 446, dict(heat("Stretch", "Hour_text", "Victoria line, people on a train", "Victoria line to the south: people on an average train, by hour (Tuesday to Thursday)", [15, 19], first=230, size=9, filter=["Stretch", vic]), also=["Hour_text", [f"{h:02d}h" for h in range(5, 24)]])]]),
    ]


def s(c, part, extra=""):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'


VIC = ', KEEPFILTERS({T}[Line_name] = "Victoria"), KEEPFILTERS({T}[Way] = "SB")'
Y = lambda y: f", {{T}}[Year_no] = {y}"
P = {"TubeLondon": dict(csv="tube.csv", pages=pages, title="The London Underground, hour by hour", style="tube_roundel", rows="Data rows", dims="Line_name,Station,Day_type,Hour_text,Way,Period,Morning,Year_no,Part",
    about="", source="", m=[
        f"Rides={s('People', 'Line and year')}|#,0", f"People entering={s('People', 'Entries by quarter hour')}|#,0",
        "People in the busiest 15 minutes=MAXX(CALCULATETABLE(VALUES({T}[Quarter]), KEEPFILTERS({T}[Part] = \"Entries by quarter hour\")), " + s("People", "Entries by quarter hour", ', {T}[Day_type] = "2 Tuesday to Thursday"') + ")|#,0",
        f"People in a year={s('People', 'Station')}|#,0", f"Waterloo, average day=DIVIDE({s('People', 'Station', ', {T}[Station] = ' + chr(34) + 'Waterloo' + chr(34))}, 365)|#,0", f"Roding Valley, whole year={s('People', 'Station', ', {T}[Station] = ' + chr(34) + 'Roding Valley' + chr(34))}|#,0",
        f"Change since 2019=DIVIDE({s('People', 'Station and year', Y(2025))}, {s('People', 'Station and year', Y(2019))}) - 1|+0%;-0%;0%",
        f"Rides in 2025={s('People', 'Line and year', Y(2025))}|#,0", f"Victoria line, people on a train=DIVIDE({s('People', 'Stretch and hour', VIC)}, {s('Trains', 'Stretch and hour', VIC)})|#,0",
        f"People on a train=DIVIDE({s('People', 'Stretch and hour')}, {s('Trains', 'Stretch and hour')})|#,0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
P["TubeLondon"]["about"] = ("How people use the London Underground: 1,587,169,741 rides in 2025. A ride is one boarding of a line, so a trip with a change counts twice, and all of these numbers are estimates of Transport for London, made from tickets and gates. The Circle line and the Hammersmith & City line are counted together. "
    "The years of the lines are financial years as the source gives them. The day is a typical day in autumn 2025 without strikes, big events or closures, so it is busier than the average of the year; it starts at 5:00, and the chart leaves out the hours after midnight. "
    "People at a station are entries and exits added up over the year; people who only change trains are not in them. Stations that share their gates with the Elizabeth line, such as Farringdon, or with the railway can include passengers of those trains. Kensington (Olympia) has no count for 2025. "
    "Home or work: from 7:00 to 10:00, Tuesday to Thursday, blue stations have over 60% of their people going in, red ones under 40%, yellow ones are between. "
    "The Squeeze divides the people on a stretch of track in an hour by the trains planned in that hour. It is an average, single trains are fuller or emptier. The highest value is 635, from Euston to Warren Street between 8:00 and 9:00.")
P["TubeLondon"]["source"] = ("Powered by TfL Open Data. NUMBAT 2025, annualised boarders 2016 to 2025 and Annual Station Counts 2017 to 2025, https://crowding.data.tfl.gov.uk, positions of stations from https://api.tfl.gov.uk, retrieved on 24 December 2026. Licence: TfL Transport Data Service terms, based on version 2.0 of the Open Government Licence, https://tfl.gov.uk/corporate/terms-and-conditions/transport-data-service. "
    "Contains OS data © Crown copyright and database rights 2016 and Geomni UK Map data © and database rights [2019]. This report is not made or endorsed by TfL. Prepared: names of stations shortened, quarter hours added up, stations grouped by the morning, people divided by trains.")
