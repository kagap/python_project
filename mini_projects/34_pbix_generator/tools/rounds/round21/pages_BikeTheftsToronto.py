"""Round 21: bicycles stolen in Toronto."""
from pages1 import ch
from pages2 import heat

BAND = {"1 One or two": "#A9D8C8", "2 3 to 9": "#3FA7D6", "3 10 to 29": "#7E57C2", "4 30 to 99": "#F28C1B", "5 100 or more": "#E0233E"}
PERIOD = ["Period", {"1 2014 to 2019": "#3FA7D6", "2 Pandemic, 2020 and 2021": "#E0489A", "3 Since 2022": "#F28C1B"}]
HOME = {"At home": "#E0489A", "Elsewhere": "#3FA7D6"}
PLACE = {"Apartment building": "#E0489A", "House": "#F07FB8", "Shed, yard or garage": "#B0307A", "Street or path": "#3FA7D6", "Shop, office or bank": "#F28C1B", "Parking lot": "#5C6BC0", "Another place": "#9AA7B0", "School or university": "#F2BE22", "Bar or restaurant": "#E0233E", "Transit": "#7E57C2", "Park or open area": "#2E9E5B"}
MOTOR = {"Electric bikes and scooters": "#F2BE22", "Other bikes": "#2E9E5B"}
TYPE = {"Mountain": "#2E9E5B", "Regular": "#3FA7D6", "Another type": "#9AA7B0", "Racer": "#E0233E", "Electric": "#F2BE22", "Touring": "#7E57C2", "Scooter": "#F28C1B", "BMX": "#E0489A", "Folding": "#1FA8A0", "Tricycle": "#5C6BC0"}
PAINT = {"Black": "#23282E", "Blue": "#2B6FD6", "Grey": "#7F8A93", "White": "#DDE3E6", "Red": "#D8232F", "Green": "#2E9E5B", "Silver": "#B4BEC5", "Orange": "#F57F17", "Brown and gold": "#9C6B30", "Purple": "#7E3FB5", "Yellow": "#F7D117", "Turquoise": "#22BFB5", "Pink": "#F483B7"}
MONTH = dict(zip("01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(","), ("#3FA7D6", "#5C6BC0", "#1FA8A0", "#2E9E5B", "#8BC34A", "#F2BE22", "#F28C1B", "#E0233E", "#E0489A", "#B0307A", "#7E57C2", "#2B6FD6")))
AFTER = dict(zip(("1 Same day", "2 Next day", "3 Two days", "4 3 to 7 days", "5 8 to 30 days", "6 Over a month"), ("#2E9E5B", "#8BC34A", "#F2BE22", "#F28C1B", "#E0233E", "#7E57C2")))
PRICE = dict(zip(("1 Under $200", "2 $200 to 499", "3 $500 to 999", "4 $1,000 to 1,999", "5 $2,000 to 4,999", "6 $5,000 or more"), ("#1FA8A0", "#2E9E5B", "#F2BE22", "#F28C1B", "#E0233E", "#7E57C2")))
RAIN = ("#E0233E", "#3FA7D6", "#F2BE22", "#2E9E5B", "#7E57C2", "#F28C1B", "#E0489A", "#1FA8A0")
MAKES = ["Giant", "Trek", "Norco", "CCM", "Supercycle", "Cannondale", "Raleigh", "Schwinn", "Specialized", "Kona", "GT", "Emmo (electric)", "Fuji", "Rocky Mountain", "Marin", "KHS"]
AREAS = ["Yonge-Bay Corridor", "Downtown Yonge East", "St Lawrence-East Bayfront-The Islands", "Wellington Place", "Kensington-Chinatown", "Annex", "Moss Park", "Church-Wellesley", "Harbourfront-CityPlace", "University", "South Riverdale", "Bay-Cloverhill"]
FULL = ["Year_no", list(range(2014, 2026))]
Y = [2013, 2027]
L = dict(labels=False)
each = lambda col, v: [col, {x: RAIN[i % 8] for i, x in enumerate(v)}]


def pages(clean):
    return [
        dict(key="overview", tab="Map", kpi=["Bikes", "Recovered", "Taken at home", "Median price ($)", "Bikes in 2025"], prec=["Recovered", "Taken at home"], rows=[
            [1, [[1.35, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="Where bikes vanish: a dot for each square of about 360 metres, coloured by the bikes stolen there", filter=["Cell_band", list(BAND)], ranges=[[-79.705, -79.04], [43.575, 43.845]], colors=BAND)],
                 [1, [ch("columnChart", "Year_no", "Bikes", "Fewer reports: 4,004 in 2018, 2,135 in 2025 (2026 to September)", series="Motor", colors=["Motor", MOTOR], years=Y, **L),
                      ch("clusteredBarChart", "Neighbourhood", "Bikes", "The neighbourhoods with the most stolen bikes", filter=["Neighbourhood", AREAS[:10]], colors=each("Neighbourhood", AREAS[:10]), units=1)]]]]]),
        dict(key="clock", tab="Clock", title="When bikes are stolen", rows=[
            [1, [[1, heat("Weekday", "Hour_text", "Bikes", "Bikes by weekday and hour: the evening rush home is the worst time", [7, 24], first=100, size=8)]]],
            [1, [[1.35, ch("clusteredColumnChart", "Month_stolen", "Bikes", "Bikes by month, reports of 2014 to 2025: a July has six times as many as a February", filter=FULL, colors=["Month_stolen", MONTH], units=1, sort=["c", "Month_stolen", "Ascending"])],
                 [1, ch("donutChart", "Reported_after", "Bikes", "How long until the police were told: most owners did it by the next day", colors=["Reported_after", AFTER])]]]]),
        dict(key="places", tab="Places", title="Where the bike was", rows=[
            [1, [[1, ch("clusteredBarChart", "Place", "Bikes", "Bikes by kind of place", colors=["Place", PLACE], units=1)],
                 [1.2, ch("hundredPercentStackedColumnChart", "Year_no", "Bikes", "At home or elsewhere: in the pandemic year 2020 home was 61%", series="At_home", colors=["At_home", HOME], years=Y, **L)]]],
            [1.05, [[1.7, heat("Neighbourhood", "Place", "Bikes", "The top neighbourhoods and their places", [10, 11], filter=["Neighbourhood", AREAS[:10]], first=190, size=7)],
                 [1, ch("clusteredBarChart", "Place", "Between midnight and 6:00", "Share taken between midnight and 6:00", colors=["Place", PLACE])]]]]),
        dict(key="bikes", tab="Bikes", title="What was stolen", rows=[
            [1, [[1.2, ch("clusteredBarChart", "Colour", "Bikes", "Bikes in their own colour: one in three is black", filter=["Colour", list(PAINT)], colors=["Colour", PAINT], units=1)],
                 [1, ch("clusteredBarChart", "Make", "Bikes", "The makes named most often, where a make is given", filter=["Make", MAKES], colors=each("Make", MAKES), units=1)]]],
            [0.8, [[1, ch("clusteredColumnChart", "Bike_type", "Bikes", "Bikes by type", colors=["Bike_type", TYPE], units=1)],
                 [1, ch("columnChart", "Year_no", "Electric share", "Share of electric bikes and scooters: 4% in 2018, 26% in 2023", series="Period", colors=PERIOD, years=Y)]]]]),
        dict(key="prices", tab="Prices", title="What they cost, and what came back", rows=[
            [1, [[1, ch("clusteredColumnChart", "Price_band", "Bikes", "Bikes by price in Canadian dollars, where a price is given", filter=["Price_band", list(PRICE)], colors=["Price_band", PRICE], units=1, sort=["c", "Price_band", "Ascending"])],
                 [1, ch("clusteredBarChart", "Make", "Median price ($)", "Median price by make", filter=["Make", MAKES], colors=each("Make", MAKES), units=1)]]],
            [0.85, [[1, ch("columnChart", "Year_no", "Median price ($)", "The median price rose from $600 in 2014 to $1,000 in 2026", series="Period", colors=PERIOD, years=Y, units=1)],
                 [1, ch("columnChart", "Year_no", "Bikes recovered", "Bikes marked as recovered, by year: 407 of 41,411", series="Period", colors=PERIOD, years=Y, units=1)]]]]),
    ]


sh = lambda c: f"DIVIDE(CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({c})), COUNTROWS({{T}}))"
P = {"BikeTheftsToronto": dict(csv="bikes.csv", pages=pages, title="Stolen in Toronto: 41,411 bikes, 407 found", style="padlock", rows="Bikes", dims="Neighbourhood,Place,Bike_type,Colour,Make,Price_band,Status,Reported_after,Month_stolen,Weekday,Hour_no,Year_no,At_home",
    about="Every bicycle in the public list of the Toronto Police Service whose theft was reported from 1 January 2014 to 30 September 2026: 41,411 bikes. One row is one bike, and one report can hold several. Only thefts that somebody reported are here. Many people never report a stolen bike, so the real number is higher, and a falling number of reports does not prove that fewer bikes are stolen. The police says that the data are preliminary and may not be verified. Years are the year of the report; months, weekdays and hours are those of the theft. The hour is often a guess: midnight and noon stand out because they are used when the time is not known. The police moves every place to the nearest crossing to protect people, so the map and the counts by neighbourhood are approximate; here the crossings were also joined into squares of about 360 metres. 369 bikes have no place. Prices are what the owner said, in Canadian dollars; 4,627 are missing, zero or below zero and are left out. Only 407 bikes carry the status recovered, about 1%; 654 are marked unknown, and it is not said how the status is kept up to date. The make is missing for 41% of the bikes. The colour is the first one named. Electric means the types electric and scooter; scooter also covers mobility scooters and kick scooters. Some rows look exactly alike and were kept as published. The report is not a work of the police and not approved by it.",
    source="Bicycle Thefts Open Data, Toronto Police Service, Public Safety Data Portal (data.tps.ca), https://www.arcgis.com/home/item.html?id=a89d10d5e28444ceb0c8d1d4c0ee39cc, state of 8 October 2026, retrieved on 23 December 2026. Contains information licensed under the Open Government Licence - Ontario, https://www.ontario.ca/page/open-government-licence-ontario. Prepared: codes written out with the code sheet of the police, 48 kinds of place joined into 11, colours and makes joined, price bands and map squares added.",
    m=[f"Recovered={sh('{T}[Status] = ' + chr(34) + 'Recovered' + chr(34))}|0.0%", f"Taken at home={sh('{T}[At_home] = ' + chr(34) + 'At home' + chr(34))}|0.0%", "Median price ($)=MEDIAN({T}[Price])|#,0", "Bikes in 2025=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Year_no] = 2025))|#,0",
       'Bikes recovered=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Status] = "Recovered"))|#,0', f"Electric share={sh('LEFT({T}[Motor], 8) = ' + chr(34) + 'Electric' + chr(34))}|0%", f"Between midnight and 6:00={sh('{T}[Hour_no] < 6')}|0%", "Longitude=AVERAGE({T}[Cell_lon])|0.000", "Latitude=AVERAGE({T}[Cell_lat])|0.000"])}
