"""Round 18, part 3: fireballs, Paris on film, Melbourne."""
import pandas as pd
from pages1 import ch, ratio
from pages2 import L, LATLON, heat, rank, wmap

WD = ["1 Monday", "2 Tuesday", "3 Wednesday", "4 Thursday", "5 Friday", "6 Saturday", "7 Sunday"]


def fireballs(clean):
    eb = {"1 Up to 0.1 kt": "#6F7FB0", "2 0.1 to 0.3 kt": "#6EC5FF", "3 0.3 to 1 kt": "#FFE08A", "4 1 to 5 kt": "#FF9A3C", "5 Over 5 kt": "#FF5D5D"}
    hb = ["1 Up to 25 km", "2 25 to 30 km", "3 30 to 35 km", "4 35 to 40 km", "5 40 to 50 km", "6 Over 50 km"]
    sb = ["1 Up to 13 km/s", "2 13 to 16 km/s", "3 16 to 20 km/s", "4 20 to 30 km/s", "5 Over 30 km/s"]
    m = dict(kind="map", cell="Fireball", m=["Longitude", "Latitude"], series="Energy_band", title="Where they burst: they fall everywhere, sea and land alike", ranges=[[-180, 180], [-90, 90]], colors=eb, filter=["Located", ["With a position"]])
    return [
        dict(key="overview", tab="Map", kpi=["Fireballs", "Energy together (kt TNT)", "Largest (kt TNT)", "Median (kt TNT)", "Average height of the burst (km)"], prec=["Median (kt TNT)", "Average height of the burst (km)"], rows=[
            [1, [[2.3, m], [1, ch("clusteredBarChart", "Energy_band", "Fireballs", "Fireballs by energy", units=1, sort=["c", "Energy_band", "Ascending"])]]]]),
        dict(key="giants", tab="Largest", title="The largest", rows=[
            [1, [[1.3, rank(["Fireball"], ["Energy (kt TNT)", "Speed (km/s)", "Height (km)"], "Energy (kt TNT)", "The most powerful fireballs since 1988")], [1, [ch("clusteredColumnChart", "Year", "Largest (kt TNT)", "The largest of each year (kt TNT)", years=[1994, 2026], **L), ch("clusteredColumnChart", "Energy_band", "Share of all the energy", "Few big ones hold most of the energy")]]]]]),
        dict(key="time", tab="Time", rows=[
            [1, [[1, ch("columnChart", "Year", "Fireballs", "Fireballs reported by year", years=[1994, 2026], series="Energy_band", colors=["Energy_band", eb], **L)]]],
            [1, [[1, ch("clusteredColumnChart", "Month_name", "Fireballs", "By month", units=1)], [1, ch("clusteredColumnChart", "Hour_utc", "Fireballs", "By hour (UTC)", units=1)]]]]),
        dict(key="flight", tab="Speed", title="Speed and height", rows=[
            [1, [[1, ch("clusteredColumnChart", "Speed_band", "Fireballs", "How fast, if measured", filter=["Speed_band", sb], units=1)], [1, ch("clusteredColumnChart", "Height_band", "Fireballs", "How high they burst, if measured", filter=["Height_band", hb], units=1)]]],
            [1, [[1, ch("clusteredColumnChart", "Energy_band", "Average height of the burst (km)", "The stronger, the deeper they get (km)")], [1, rank(["Fireball"], ["Speed (km/s)", "Height (km)", "Energy (kt TNT)"], "Speed (km/s)", "The fastest")]]]]),
        dict(key="earth", tab="Earth", title="Where on Earth", rows=[
            [1, [[1, ch("clusteredColumnChart", "Half", "Fireballs", "By hemisphere", filter=["Half", ["Northern hemisphere", "Southern hemisphere"]], units=1)], [1, ch("clusteredColumnChart", "Half", "Average energy (kt TNT)", "Average energy: the north has Chelyabinsk (kt TNT)", filter=["Half", ["Northern hemisphere", "Southern hemisphere"]])]]],
            [1, [[1, heat("Month_name", "Energy_band", "Fireballs", "Month and energy", [12, 5], first=110, size=9)], [1, rank(["Fireball"], ["Height (km)", "Energy (kt TNT)"], "Height (km)", "The deepest bursts", asc=True, filter=["Height_band", hb])]]]]),
    ]


def films(clean):
    d = pd.read_csv(clean / "films.csv", keep_default_na=False)
    ok = lambda c, n=300: [c, [v for v in d[c].value_counts().index if v != "Not stated"][:n]]
    cb = {"1 1 to 4 shoots": "#C9CBD0", "2 5 to 14": "#8FB3B8", "3 15 to 39": "#E0A030", "4 40 or more": "#C8102E"}
    return [
        dict(key="overview", tab="Map", kpi=["Shoots", "Productions", "Places", "Shoots in 2025", "Share of feature films"], prec=["Share of feature films"], rows=[
            [1, [[1.7, wmap("Paris as the cameras see it: a dot for every block with a shoot", "Cell_band", cb, ranges=[[2.24, 2.43], [48.812, 48.905]])], [1, ch("clusteredBarChart", "Place", "Shoots", "The favourite streets, squares and bridges", filter=ok("Place"), units=1)]]]]),
        dict(key="titles", tab="Productions", rows=[
            [1, [[1.2, rank(["Title", "Kind"], ["Shoots", "Places", "First shoot", "Last shoot"], "Shoots", "Productions with the most shoots", filter=ok("Title", 400))], [1, [ch("clusteredBarChart", "Director", "Shoots", "Directors, if stated", filter=ok("Director"), units=1), ch("clusteredBarChart", "Producer", "Shoots", "Producers, if stated", filter=ok("Producer"), units=1)]]]]]),
        dict(key="time", tab="Time", rows=[
            [1, [[1.5, ch("lineChart", "Month", "Shoots", "Shoots by month: the gap is the spring of 2020", **L)], [1, ch("columnChart", "Year", "Shoots", "By year and kind", series="Kind", **L)]]],
            [1, [[1, ch("clusteredColumnChart", "Month_name", "Shoots", "The best months for filming", units=1)], [1, ch("clusteredColumnChart", "Weekday", "Shoots", "First day of the shoot", units=1)]]]]),
        dict(key="districts", tab="Districts", rows=[
            [1, [[1, ch("clusteredBarChart", "District", "Shoots", "Shoots by arrondissement", units=1)], [1.3, heat("District", "Year", "Shoots", "Arrondissements over the years", [19, 10], first=120, size=8)]]]]),
        dict(key="stars", tab="Emily", title="Emily and the others", rows=[
            [1, [[1, ch("clusteredBarChart", "Place", "Shoots", "Where Emily in Paris was filmed", filter=["Title", ["Emily In Paris"]], units=1)], [1, ch("clusteredBarChart", "Place", "Shoots", "Where Lupin was filmed", filter=["Title", ["Lupin"]], units=1)], [1, ch("clusteredBarChart", "Place", "Shoots", "Where Dix pour cent was filmed", filter=["Title", ["Dix Pour Cent"]], units=1)]]]]),
    ]


def melbourne(clean):
    bb = {"1 Under 150 an hour": "#B9BFC2", "2 150 to 400": "#2F6690", "3 400 to 900": "#F6AE2D", "4 Over 900": "#F26419"}
    m = dict(kind="map", cell="Sensor", m=["Longitude", "Latitude"], series="Busy_band", title="The sensors by people an hour", ranges=[[144.925, 144.98], [-37.83, -37.79]], colors=bb)
    a = "People an hour"
    return [
        dict(key="overview", tab="Rhythm", kpi=["People counted", "Sensors", a, "Working day, people an hour", "Weekend, people an hour"], rows=[
            [1, [[1.3, dict(kind="heat", cat="Hour", series="Weekday", m=a, title="The week of the city: people an hour at an average sensor", n=[23, 7], first=70, size=7)], [1, [ch("lineChart", "Hour", a, "Two different days", series="Day_kind", **L), ch("clusteredColumnChart", "Weekday", a, "By day of the week", units=1)]]]]]),
        dict(key="places", tab="Places", rows=[
            [1, [[1, m], [1, rank(["Sensor"], [a, "Weekend, people an hour", "Weekend against working day"], a, "The busiest places")]]]]),
        dict(key="hours", tab="Hours", rows=[
            [1, [[1, rank(["Sensor"], ["Share at night", a], "Share at night", "Night places: people between midnight and 5")], [1, rank(["Sensor"], ["Share in the morning", a], "Share in the morning", "Commuter places: people from 6 to 9")], [1, rank(["Sensor"], ["Weekend against working day", a], "Weekend against working day", "Weekend places")]]]]),
        dict(key="time", tab="Months", rows=[
            [1, [[1, ch("lineChart", "Month", a, "People an hour by month", **L)]]],
            [1, [[1, ch("lineChart", "Month", a, "Working days and weekends", series="Day_kind", **L)], [1, ch("clusteredColumnChart", "Month", "Sensors", "Sensors that sent data", **L)]]]]),
        dict(key="parts", tab="Day parts", title="Parts of the day", rows=[
            [1, [[1, ch("clusteredColumnChart", "Part_of_day", a, "People an hour by part of the day", series="Day_kind", units=1)], [1, heat("Part_of_day", "Weekday", a, "Part of the day and weekday", [5, 7], first=150, size=9)]]],
            [1, [[1, ch("clusteredBarChart", "Sensor", a, "Friday and Saturday late evening", filter=["Part_of_day", ["5 Late (20 to 23)"]], also=["Weekday", ["5 Friday", "6 Saturday"]], units=1)], [1, ch("clusteredBarChart", "Sensor", a, "Monday to Friday, morning", filter=["Part_of_day", ["2 Morning (6 to 9)"]], also=["Day_kind", ["Working day"]], units=1)]]]]),
    ]


AN = "People an hour"
part = lambda p: f'DIVIDE(CALCULATE(SUM({{T}}[People_count]), {{T}}[Part_of_day] = "{p}"), SUM({{T}}[People_count]))'
dk = lambda k: f'CALCULATE(DIVIDE(SUM({{T}}[People_count]), SUM({{T}}[Hours_count])), {{T}}[Day_kind] = "{k}")'
P = {
    "Fireballs": dict(csv="fireballs.csv", pages=fireballs, title="Fireballs over the Earth, 1988 to 2026", style="bolide", rows="Fireball rows", dims="Energy_band,Height_band,Speed_band,Half,Located,Month_name,Hour_utc,Fireball", date="Date",
        about="Bright meteors recorded by sensors of the US government and published by the Center for Near Earth Object Studies of NASA's Jet Propulsion Laboratory: 1,074 events from 15 April 1988 to 4 October 2026. The source says that it is not a complete list, so the changes over the years say more about reporting than about the sky, and the years before 1994 hold single events. The energy is the total impact energy in kilotons of TNT, worked out by the source from the light; the bomb of Hiroshima had about 15. A position is given for 888 events, a height for 602 and a speed for 363; averages use only those. All times are in universal time. The names of places next to the largest events were added by hand.",
        source="Fireball Data API, Center for Near Earth Object Studies, NASA/JPL (https://cneos.jpl.nasa.gov/fireballs/), retrieved on 23 December 2026. Prepared: signs of the coordinates, bands of energy, height and speed added.",
        m=["Fireballs=COUNTROWS({T})|#,0", "Energy together (kt TNT)=SUM({T}[Impact_kt])|#,0", "Largest (kt TNT)=MAX({T}[Impact_kt])|#,0.0", "Median (kt TNT)=MEDIAN({T}[Impact_kt])|0.00", "Average height of the burst (km)=AVERAGE({T}[Altitude_km])|0.0", "Average energy (kt TNT)=AVERAGE({T}[Impact_kt])|0.00"] + LATLON
          + ["Energy (kt TNT)=MAX({T}[Impact_kt])|#,0.00", "Speed (km/s)=MAX({T}[Speed_km_s])|0.0", "Height (km)=MIN({T}[Altitude_km])|0.0", "Share of all the energy=DIVIDE(SUM({T}[Impact_kt]), CALCULATE(SUM({T}[Impact_kt]), REMOVEFILTERS({T}[Energy_band])))|0.0%"]),
    "ParisOnFilm": dict(csv="films.csv", pages=films, title="Paris on film: 15,852 shoots, 2016 to 2025", style="clapper", rows="Shoot rows", dims="Kind,Title,Director,Producer,Place,District,Weekday,Month_name,Cell_band", date="Date",
        about="Outdoor shoots in Paris that needed a permit from the city, 2016 to 2025: feature films, TV films, TV series and web series. A row is one place in one production, so a film with ten places is there ten times. Shoots indoors, in studios, by news teams, for advertising or by students are not in the data. The city stresses that the places are those asked for, so a shoot may have been moved or dropped. Titles are often working titles, and the seasons of a series were put together where the name allowed it. A street is counted under the name in the address, without the house number. A dot on the map is a block of about 450 by 450 metres; places outside the city are left out of the picture but not of the numbers.",
        source="Lieux de tournage \u00e0 Paris, Ville de Paris, Mission Cin\u00e9ma (https://opendata.paris.fr/explore/dataset/lieux-de-tournage-a-paris), Open Database License (ODbL), retrieved on 23 December 2026. Contains information from this database, which is made available under the ODbL; the derived table in this report is offered under the same licence. Prepared: titles, names and streets cleaned, blocks added.",
        m=["Shoots=COUNTROWS({T})|#,0", 'Productions=CALCULATE(DISTINCTCOUNT({T}[Title]), {T}[Title] <> "Not stated")|#,0', "Places=DISTINCTCOUNT({T}[Place])|#,0", "Shoots in 2025=CALCULATE(COUNTROWS({T}), YEAR({T}[Date]) = 2025)|#,0", 'Share of feature films=DIVIDE(CALCULATE(COUNTROWS({T}), {T}[Kind] = "Feature film"), COUNTROWS({T}))|0.0%',
           "Longitude=AVERAGE({T}[Lon])|0.000", "Latitude=AVERAGE({T}[Lat])|0.000", "First shoot=MIN({T}[Date])|yyyy-MM-dd", "Last shoot=MAX({T}[Date])|yyyy-MM-dd"]),
    "MelbournePulse": dict(csv="melbourne.csv", pages=melbourne, title="The pulse of Melbourne, hour by hour", style="crossing", rows="Sensor rows", dims="Sensor,Weekday,Hour,Part_of_day,Day_kind,Busy_band", date="Date",
        about="People counted by the sensors of the City of Melbourne from 24 December 2024 to 22 December 2026, 647 million passages. A sensor counts everybody who walks past it, in both directions, so one person is counted at every sensor they pass and the sum is not a number of visitors. Sensors come and go and have gaps, so the report compares people an hour: the count divided by the number of hours with data. The average sensor changes when a quiet or a busy sensor is added, which can move the line by month without any change in the streets. The rows are summed by month, weekday and hour, so single days cannot be seen, and public holidays count as the weekday they fall on. The first and the last month are not complete. The sensors stand mostly in the city centre.",
        source="Pedestrian Counting System (counts per hour) and sensor locations, City of Melbourne Open Data (https://data.melbourne.vic.gov.au/explore/dataset/pedestrian-counting-system-monthly-counts-per-hour), licence CC BY 4.0, retrieved on 23 December 2026. Changed: 1.6 million hourly counts summed by sensor, month, weekday and hour.",
        m=["People counted=SUM({T}[People_count])|#,0", "Sensors=DISTINCTCOUNT({T}[Sensor])|0", AN + "=" + ratio("People_count", "Hours_count") + "|#,0", "Working day, people an hour=" + dk("Working day") + "|#,0", "Weekend, people an hour=" + dk("Weekend") + "|#,0",
           "Weekend against working day=DIVIDE(" + dk("Weekend") + ", " + dk("Working day") + ")|0%", "Share at night=" + part("1 Night (0 to 5)") + "|0.0%", "Share in the morning=" + part("2 Morning (6 to 9)") + "|0.0%", "Longitude=AVERAGE({T}[Lon])|0.000", "Latitude=AVERAGE({T}[Lat])|0.000"]),
}
