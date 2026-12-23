"""Round 20: the colours of the cars stopped by the police in Montgomery County, Maryland."""
from pages1 import ch
from pages2 import heat

CAR = {"Black": "#1E2026", "Silver": "#B3BCC6", "White": "#E3E7EC", "Gray": "#757E89", "Blue": "#1769D2", "Red": "#D8232A", "Green": "#1D8A43", "Gold": "#D9A41E", "Beige": "#DCC79A", "Brown": "#7A4A25", "Orange": "#FF7A00", "Yellow": "#FFDD00", "Purple": "#7B3FE4", "Pink": "#FF6FB5", "Not given": "#C9BFDD"}
REASON = {"Registration and plates": "#FFC800", "Speed": "#E53935", "Traffic lights and signs": "#17A34A", "Licence and insurance": "#7A3FF2", "Other mistakes in driving": "#FF7A00", "Lights and equipment": "#0A8FD8", "Alcohol and drugs": "#E0218A", "Phone in hand": "#00A3A3", "Something else": "#8A909C", "Seat belts and child seats": "#8D5A2B", "Tinted windows": "#22242B"}
KIND = {"Citation": "#E0218A", "Warning": "#FFC800", "Repair order": "#0A8FD8"}
MAKES = ["Toyota", "Honda", "Ford", "Nissan", "Chevrolet", "Hyundai", "Mercedes-Benz", "Acura", "BMW", "Lexus", "Volkswagen", "Jeep", "Subaru", "Kia", "Audi", "Tesla"]
PAL = ["#FFC800", "#E0218A", "#FF7A00", "#17A34A", "#0A8FD8", "#7A3FF2", "#E53935"]
BRIGHT, PLAIN = ["Green", "Red", "Gold", "Beige", "Blue"], ["Black", "White", "Gray", "Silver"]
MAIN = ["Black", "Silver", "White", "Gray", "Blue", "Red", "Green", "Gold", "Beige"]
L = dict(labels=False)
C = ["Colour", CAR]


def pages(clean):
    return [
        dict(key="overview", tab="Colours", kpi=["Stops", "Tickets and warnings", "Black, white, gray or silver", "Green, model year 1996", "Green, model year 2016"], prec=["Black, white, gray or silver", "Green, model year 1996", "Green, model year 2016"], rows=[
            [1, [[1, ch("clusteredBarChart", "Colour", "Stops", "Stops by the colour of the car", colors=C, units=1)],
                 [1.6, ch("hundredPercentStackedColumnChart", "Model_year", "Stops by model year", "How the colour went out of cars: stopped cars by model year", series="Colour", colors=C, years=[1989, 2027], **L)]]]]),
        dict(key="fashion", tab="Fashion", title="The colour of stopped cars by model year", rows=[
            [1, [[1, ch("lineChart", "Model_year", "Share of the model year", "Green, red, gold, beige and blue", series="Colour", filter=["Colour", BRIGHT], colors=C, years=[1990, 2026], **L)], [1, ch("lineChart", "Model_year", "Share of the model year", "Black, white, gray and silver", series="Colour", filter=["Colour", PLAIN], colors=["Colour", {**CAR, "White": "#D8C7A0", "Silver": "#7FA9DC"}], years=[1990, 2026], **L)]]],
            [0.8, [[1, ch("columnChart", "Model_year", "Stops by model year", "Number of stops by model year", series="Colour", colors=C, years=[1989, 2027], **L)]]]]),
        dict(key="makes", tab="Makes", rows=[
            [1, [[1, ch("clusteredBarChart", "Make", "Stops", "Stops by make: the common makes come first", filter=["Make", MAKES], colors=["Make", {m: PAL[i % 7] for i, m in enumerate(MAKES)}], units=1)],
                 [1.7, heat("Make", "Colour", "Share of the make", "The colours of each make: share of its stops", [16, 9], filter=["Make", MAKES], also=["Colour", MAIN], size=11, first=110)]]]]),
        dict(key="reasons", tab="Reasons", title="What was written down", rows=[
            [1, [[1, ch("clusteredBarChart", "Reason", "Violations by reason", "Tickets, warnings and repair orders by reason", colors=["Reason", REASON], units=1)],
                 [1.7, heat("Reason", "Colour", "Against all cars", "Reason and colour: 1.00 is the share among all cars, 1.39 is 39% more", [11, 9], filter=["Colour", MAIN], also=["Reason", [r for r in REASON if r != "Something else"]], size=12, first=200)]]]]),
        dict(key="clock", tab="Clock", title="When and what", rows=[
            [1, [[1, heat("Weekday", "Hour", "Stops by hour", "Stops by weekday and hour, 2012 to 2026", [7, 24], size=9, first=110)]]],
            [1, [[1.2, ch("columnChart", "Year_of_stop", "Violations by kind", "Fewer citations, more warnings (2026 to 22 December)", series="Kind", filter=["Kind", list(KIND)], colors=["Kind", KIND], years=[2011, 2027], **L)], [1, ch("clusteredColumnChart", "Hour", "Stops by hour", "Stops by hour of the day", years=[-1, 24], **L)]]]]),
    ]


def s(c, part, extra=""):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'


GREEN = lambda y: f'DIVIDE({s("Stops_n", "Age", f", {{T}}[Model_year] = {y}, {{T}}[Colour] = " + chr(34) + "Green" + chr(34))}, {s("Stops_n", "Age", f", {{T}}[Model_year] = {y}, REMOVEFILTERS({{T}}[Colour])")})|0.0%'
ALLC = ", REMOVEFILTERS({T}[Colour])"
P = {"CarColours": dict(csv="carcolours.csv", pages=pages, title="1.2 million police stops by the colour of the car", style="spraycan", rows="Sum rows", dims="Colour,Make,Reason,Kind,Weekday,Model_year,Year_of_stop,Hour,Part",
    about="Traffic stops by the police of Montgomery County in Maryland, next to Washington, from 1 January 2012 to 22 December 2026: 1,187,198 stops of cars and light trucks, with 2,082,992 citations, warnings and repair orders, because one stop can end with several. Motorcycles, heavy trucks and trailers were left out. This report cannot say whether some colour is stopped more often than it should be: nobody counted the colours of all cars on the road, so black leads the list at least partly because there are many black cars. For the same reason the page Fashion shows cars that were stopped, not cars that were sold, and for old model years only the cars still driven after 2012. A car stopped twice counts twice. The officer writes down the colour and the make; shades were joined (maroon with red, bronze and copper with gold, tan and cream with beige) and about 4,000 spellings of the makes were tidied by the first letters, so 2% are under another make. The reason comes from the number of the law. Only electronic tickets are in the data. The driver, the place and the officer are not in this report, and no single stop was downloaded.",
    source="Traffic Violations, Montgomery County, Maryland, data.montgomerycountymd.gov, https://data.montgomerycountymd.gov/d/4mse-ku6q, retrieved on 23 December 2026; the page names no licence. Prepared: stops and violations added up on the server by colour, make, hour, year, model year and law, then colours, makes and reasons grouped.",
    m=[f"Stops={s('Stops_n', 'Make')}|#,0", f"Tickets and warnings={s('Violations_n', 'Make')}|#,0", 'Black, white, gray or silver=DIVIDE(' + s("Stops_n", "Make", ', KEEPFILTERS({T}[Colour] IN {"Black", "White", "Gray", "Silver"})') + ", " + s("Stops_n", "Make") + ")|0.0%",
       "Green, model year 1996=" + GREEN(1996), "Green, model year 2016=" + GREEN(2016), f"Stops by model year={s('Stops_n', 'Age')}|#,0", f"Share of the model year=DIVIDE({s('Stops_n', 'Age')}, {s('Stops_n', 'Age', ALLC)})|0.0%",
       f"Share of the make=DIVIDE({s('Stops_n', 'Make')}, {s('Stops_n', 'Make', ALLC)})|0.0%", f"Violations by reason={s('Violations_n', 'Reason')}|#,0",
       f"Against all cars=DIVIDE(DIVIDE({s('Violations_n', 'Reason')}, {s('Violations_n', 'Reason', ', REMOVEFILTERS({T}[Reason])')}), DIVIDE({s('Violations_n', 'Reason', ALLC)}, {s('Violations_n', 'Reason', ALLC + ', REMOVEFILTERS({T}[Reason])')}))|0.00",
       f"Stops by hour={s('Stops_n', 'Time')}|#,0", f"Violations by kind={s('Violations_n', 'Kind')}|#,0"])}
