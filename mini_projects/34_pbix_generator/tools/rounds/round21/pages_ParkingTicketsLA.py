"""Round 21: the parking tickets of Los Angeles."""
import pandas as pd
from pages1 import ch
from pages2 import heat

REASON = {"Street cleaning": "#FFB03A", "Meters": "#37D0C0", "Red zones and hydrants": "#FF4D5E", "Plates and registration": "#4DA8FF", "Permit parking": "#B58CFF", "Blocking the way": "#FF86B8", "No stopping": "#FF7A3C", "No parking": "#F4E04D",
          "Too long in one place": "#8FD14F", "Loading and short stops": "#D9A877", "Bus lanes and stops": "#00E08A", "Disabled places": "#7F95FF", "Not stated": "#847BA6", "Another reason": "#B9B2D1"}
SPOT = {"Cleaning": REASON["Street cleaning"], "Meters": REASON["Meters"], "Red zones": REASON["Red zones and hydrants"], "Plates": REASON["Plates and registration"], "Permits": REASON["Permit parking"], "Blocking": REASON["Blocking the way"], "Buses": REASON["Bus lanes and stops"], "Other": REASON["Another reason"], "No parking or stopping": "#F4E04D"}
PAINT = {"White": "#FFFFFF", "Black": "#0A0612", "Grey": "#8C93A1", "Silver": "#CDD3DC", "Blue": "#3E7BFF", "Red": "#F0384A", "Green": "#3BA55D", "Brown": "#8B5A3C", "Maroon": "#8E1F3B", "Gold": "#D9AE3C"}
WD = dict(zip("1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(","), ("#FF4D5E", "#FF7A3C", "#FFB03A", "#8FD14F", "#37D0C0", "#4DA8FF", "#B58CFF")))
L = dict(labels=False)
DAY, YEARS, REAL = ["Part", ["Day"]], [2013, 2027], ["Reason", [r for r in REASON if r not in ("Not stated", "Another reason")]]
MAIN = ["Street cleaning", "Meters", "Permit parking", "Red zones and hydrants", "No stopping"]


def pages(clean):
    d = pd.read_csv(clean / "tickets.csv", low_memory=False, keep_default_na=False)
    o = d[d.Part == "Offence"].drop_duplicates("Offence")
    price = list(o[o.Offence != "Truck over the time limit"].Offence)
    make = [m for m in d[d.Part == "Make"].Make.unique() if m != "Another make or not stated"]
    slots = [x for x in sorted(d.Slot.unique()) if x != "(all)"]
    hour = {x: ("#FF4D5E" if x < "10:00" else "#FFB03A" if x < "12:00" else "#37D0C0") for x in slots}
    mk = {m: ("#FF4D5E" if m == "Tesla" else "#4DA8FF") for m in make}
    return [
        dict(key="overview", tab="Map", kpi=["Tickets", "Fines (million $)", "Tickets a day", "Record day", "Street cleaning share"], prec=["Street cleaning share"], rows=[
            [1, [[1.25, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Top_reason", title="The most common reason in every part of the city, January 2025 to November 2026", ranges=[[-118.72, -118.08], [33.69, 34.35]], colors=SPOT, filter=["Part", ["Place"]])],
                 [1, [ch("clusteredBarChart", "Reason", "Tickets", "Tickets by reason, January 2014 to November 2026", filter=DAY, also=REAL, colors=["Reason", REASON], units=1), ch("columnChart", "Year_no", "Tickets", "Tickets by year and reason, if stated (2026 to November)", series="Reason", filter=DAY, also=REAL, colors=["Reason", REASON], years=YEARS, **L)]]]]]),
        dict(key="clock", tab="Clock", title="When the tickets are written, 2022 to 2026", rows=[
            [1, [[1, heat("Weekday", "Hour_text", "Tickets in an hour", "Tickets in an average hour: three waves at 8, 10 and 12", [7, 24], filter=["Part", ["Clock"]], size=9, first=100)]]],
            [1, [[1.5, ch("lineChart", "Hour_no", "Tickets in an hour", "An average weekday, Monday to Friday, by reason", series="Reason", filter=["Reason", MAIN], also=["Weekday", list(WD)[:5]], colors=["Reason", REASON], years=[0, 23], **L)], [1, ch("clusteredColumnChart", "Weekday", "Tickets a day", "Tickets on an average day of the week, 2014 to 2026", filter=DAY, colors=["Weekday", WD], units=1, sort=["c", "Weekday", "Ascending"])]]]]),
        dict(key="sweep", tab="Sweepers", title="The street sweepers", rows=[
            [1.1, [[1, heat("Year_no", "Month_name", "Tickets", "Street cleaning tickets by month: almost none from April to September 2020", [13, 12], filter=["Reason", ["Street cleaning"]], also=DAY, size=9, first=70)]]],
            [1, [[1.7, ch("clusteredColumnChart", "Slot", "Tickets in ten minutes", "Street cleaning tickets by the ten minutes they were written, 2022 to 2026: each wave peaks 10 to 30 minutes after the hour", filter=["Slot", slots], colors=["Slot", hour], sort=["c", "Slot", "Ascending"], **L)],
                 [1, ch("clusteredColumnChart", "Weekday", "Street cleaning share of the day", "Share of street cleaning in all tickets", filter=DAY, colors=["Weekday", WD], sort=["c", "Weekday", "Ascending"])]]]]),
        dict(key="money", tab="Money", title="What it costs", rows=[
            [1, [[1, ch("clusteredBarChart", "Offence", "Fine ($)", "The usual fine in dollars, 2025 and 2026", filter=["Offence", price], colors=["Offence", {q: REASON[r] for q, r in zip(o.Offence, o.Reason)}], units=1)],
                 [1.15, [ch("clusteredBarChart", "Reason", "Fines (million $)", "Fines by reason, 2014 to 2026 (million $)", filter=DAY, also=REAL, colors=["Reason", REASON], units=1), ch("columnChart", "Year_no", "Fines (million $)", "Fines by year and reason (million $)", series="Reason", filter=DAY, also=REAL, colors=["Reason", REASON], years=YEARS, **L)]],
                 [1, [ch("columnChart", "Year_no", "Tickets of the offence", "Bus lanes: from 2,618 tickets in 2024 to 110,398 in 2025", series="Reason", colors=["Reason", REASON], filter=["Offence", ["Bus lane"]], years=[2022, 2027], units=1), ch("columnChart", "Year_no", "Tickets of the offence", "Places for charging electric cars, tickets", series="Offence", colors=["Offence", {"Charging place for electric cars": "#B9B2D1"}], filter=["Offence", ["Charging place for electric cars"]], years=[2018, 2027], units=1)]]]]]),
        dict(key="cars", tab="Cars", title="The cars, 2022 to 2026", rows=[
            [1.15, [[1.7, heat("Make", "Reason", "Share of the reason", "Why each make gets tickets: share of the reason in the tickets of the make", [17, 8], filter=["Part", ["Make and reason"]], also=["Reason", ["Street cleaning", "Meters", "Red zones and hydrants", "Plates and registration", "Permit parking", "Blocking the way", "No stopping", "Bus lanes and stops"]], size=9, first=110)],
                    [1, ch("clusteredBarChart", "Make", "Tickets of the make", "Tickets by make", filter=["Make", make], colors=["Make", mk], units=1)]]],
            [0.7, [[1, ch("columnChart", "Year_no", "Tesla share of all tickets", "Tesla: share of all tickets", series="Make", colors=["Make", {"Tesla": "#FF4D5E"}], filter=["Make", ["Tesla"]], years=[2021, 2027])], [1.3, ch("clusteredColumnChart", "Colour", "Tickets of the colour", "Tickets by the colour of the car, ten most common", filter=["Colour", list(PAINT)], colors=["Colour", PAINT], units=1, sort=["m", "Tickets of the colour", "Descending"])]]]]),
    ]


def s(c, part, extra=""):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'


DAYS = 'CALCULATE(DISTINCTCOUNT({T}[Date]), KEEPFILTERS({T}[Part] = "Day"), REMOVEFILTERS({T}[Reason]))'
SWEEP = ', KEEPFILTERS({T}[Reason] = "Street cleaning")'
P = {"ParkingTicketsLA": dict(csv="tickets.csv", pages=pages, title="Los Angeles: 26.2 million parking tickets", style="meter", rows="Sum rows", dims="Reason,Offence,Make,Colour,Top_reason,Year_no,Month_name,Weekday,Part",
    about="Parking tickets written in Los Angeles from 1 January 2014 to 30 November 2026: 26,217,724 tickets with fines of 1,934 million dollars. December 2026 was left out because it was not complete, and so were dates before 2014 and dates in the future, which are clearly wrong. The money is the fine written in the data; 0.5% of the tickets have none. It is not what people paid: late fees, reductions and cancelled tickets are not shown. The city uses hundreds of short texts for the reasons; they were joined into groups by hand. The reason is missing for 2.9% of the tickets, most of them in 2020 to 2024, so the groups are a little too small in those years. On a few days almost nothing was recorded, for example 71 tickets on 31 January 2026 and only a few hundred a day on 10, 12 and 13 March 2026, so some tickets may be missing. In 2020 the city wrote almost no street cleaning tickets from April to September. From 2023 the text for a missing registration sticker is hardly used any more. The map uses squares of about 780 metres with 30 tickets or more, from January 2025 to November 2026; the colour shows the most common reason, not the number of tickets. A few positions lie outside the city and may be errors. The clock, the ten minutes and the cars use January 2022 to November 2026. More tickets for a make or a colour do not mean worse drivers: common cars get more tickets. The makes were read from short codes. The usual fine is the amount written most often since 2025. There are no licence plates, no car numbers and no addresses in this report.",
    source="Parking Citations, City of Los Angeles, Department of Transportation, https://data.lacity.org/d/4f5p-udkv, retrieved on 23 December 2026, licence Creative Commons CC0 1.0 Universal (public domain). Prepared: tickets added up on the server by day, time, reason, make, colour and rounded position.",
    m=[f"Tickets={s('Tickets_n', 'Day')}|#,0", f"Fines (million $)=DIVIDE({s('Fines_usd', 'Day')}, 1000000)|#,0", f"Tickets a day=DIVIDE({s('Tickets_n', 'Day')}, {DAYS})|#,0", f"Record day=MAXX(CALCULATETABLE(VALUES({{T}}[Date]), KEEPFILTERS({{T}}[Part] = \"Day\")), {s('Tickets_n', 'Day')})|#,0",
       f"Street cleaning share=DIVIDE({s('Tickets_n', 'Day', SWEEP)}, {s('Tickets_n', 'Day')})|0.0%", f"Street cleaning share of the day=DIVIDE({s('Tickets_n', 'Day', SWEEP)}, {s('Tickets_n', 'Day')})|0%",
       f"Tickets in an hour=DIVIDE({s('Tickets_avg', 'Clock')}, CALCULATE(DISTINCTCOUNT({{T}}[Weekday]), KEEPFILTERS({{T}}[Part] = \"Clock\"), REMOVEFILTERS({{T}}[Reason]), REMOVEFILTERS({{T}}[Hour_no])))|#,0", f"Tickets in ten minutes={s('Tickets_n', 'Ten minutes')}|#,0",
       'Fine ($)=CALCULATE(MAX({T}[Price_usd]), KEEPFILTERS({T}[Part] = "Offence"))|#,0', f"Tickets of the offence={s('Tickets_n', 'Offence')}|#,0", f"Tickets of the make={s('Tickets_n', 'Make')}|#,0", f"Tickets of the colour={s('Tickets_n', 'Paint')}|#,0",
       f"Share of the reason=DIVIDE({s('Tickets_n', 'Make and reason')}, {s('Tickets_n', 'Make and reason', ', REMOVEFILTERS({T}[Reason])')})|0%", f"Tesla share of all tickets=DIVIDE({s('Tickets_n', 'Make', ', KEEPFILTERS({T}[Make] = ' + chr(34) + 'Tesla' + chr(34) + ')')}, {s('Tickets_n', 'Make', ', REMOVEFILTERS({T}[Make])')})|0.0%", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
