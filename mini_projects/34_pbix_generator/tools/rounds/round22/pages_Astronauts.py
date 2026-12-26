"""Round 22: everybody who has been in space."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

SHIP = {"1 Vostok, Voskhod": "#D7263D", "2 Mercury, Gemini": "#7B5CD6", "3 X-15": "#5B6472", "4 Apollo, Artemis": "#F2B705", "5 Soyuz": "#2E9E5B", "6 Shuttle": "#1F77D0", "7 Shenzhou": "#FF7A1A", "8 Dragon, Starliner": "#12B5C9", "9 Short hops": "#EC4F9B"}
BLOC = {"United States": "#1F77D0", "Russia / USSR": "#2E9E5B", "China": "#FF7A1A", "All others": "#EC4F9B"}
PLACE = {"1 Salyut and Skylab": "#D7263D", "2 Mir": "#2E9E5B", "3 Space Station ISS": "#1F77D0", "4 Tiangong": "#FF7A1A", "5 The Moon": "#F2B705", "6 Hubble telescope": "#7B5CD6", "7 Other ships": "#8A97A8"}
JOB = {"Military": "#2E9E5B", "Government civilian": "#1F77D0", "Private guest or worker": "#F2B705", "Crew of a company": "#7B5CD6", "Tourist": "#EC4F9B"}
DEC = dict(zip((f"{y}s" for y in range(1960, 2030, 10)), ("#D7263D", "#FF7A1A", "#F2B705", "#2E9E5B", "#12B5C9", "#1F77D0", "#7B5CD6")))
RAIN = ["#1F77D0", "#2E9E5B", "#FF7A1A", "#EC4F9B", "#7B5CD6", "#12B5C9", "#F2B705", "#D7263D"]
FL = dict(zip(("1 flight", "2 flights", "3 flights", "4 flights", "5 or more"), RAIN))
LEN = dict(zip(("1 Minutes", "2 Under a day", "3 Up to a week", "4 Up to a month", "5 Up to 5 months", "6 5 to 8 months", "7 Longer"), ("#EC4F9B", "#D7263D", "#FF7A1A", "#F2B705", "#2E9E5B", "#1F77D0", "#7B5CD6")))
L = dict(labels=False)
part = lambda p: ["Part", [p]]
asc = lambda c: ["c", c, "Ascending"]


def pages(clean):
    d = pd.read_csv(clean / "astronauts.csv", keep_default_na=False, low_memory=False)
    a = d[d.Part.eq("Person") & d.Country.ne("Not certain")].assign(D=lambda x: x.Days.astype(float))
    land = list(a.Country.value_counts().index[:14])
    long = list(a.groupby("Country").D.sum().nlargest(12).index)
    col = {c: RAIN[i % 8] for i, c in enumerate(dict.fromkeys(land + long))}
    return [
        dict(key="overview", tab="Launches", kpi=["People", "Flights", "Countries", "Women", "Years lived in space"], prec=[], rows=[
            [1, [[2.3, dict(kind="map", cell="Dot", m=["Launch year", "Seats in the year"], series="Ship", title="Every dot is one person on one flight, 1961 to December 2026, coloured by the ship", ranges=[[1960, 2028], [0, 72]], colors=SHIP, filter=part("Seat"))],
                 [1, [ch("clusteredBarChart", "Ship", "Seats", "Seats by ship: half of them were on the Space Shuttle", colors=["Ship", SHIP], filter=["Ship", list(SHIP)], units=1, sort=asc("Ship")),
                      ch("clusteredBarChart", "Reach", "People", "How far people got", filter=part("Person"), colors=["Reach", {"1 Short hop only": "#EC4F9B", "2 Earth orbit": "#1F77D0", "3 Flew to the Moon": "#12B5C9", "4 Walked on the Moon": "#F2B705"}], units=1, sort=asc("Reach"))]]]]]),
        dict(key="countries", tab="Countries", rows=[
            [1, [[1, ch("clusteredBarChart", "Country", "People", "People who have been in space, by country", filter=["Country", land], colors=["Country", col], units=1)],
                 [1, [ch("clusteredBarChart", "Country", "Days in space", "Days in space: Russia leads with far fewer people", filter=["Country", long], colors=["Country", col], units=1)]],
                 [1.15, heat("Country", "Decade", "People", "Newcomers by country and decade", [14, 7], filter=["Country", land], also=part("Person"), first=115, size=8)]]]]),
        dict(key="stays", tab="Long stays", title="Living in space", rows=[
            [1, [[1, ch("columnChart", "Year_no", "People in space", "People in space on an average day of the year", series="Bloc", filter=part("Year"), colors=["Bloc", BLOC], years=[1960, 2027], **L)]]],
            [1.15, [[1.3, rank(["Person", "Country"], ["Days in space", "Flights made"], "Days in space", "The most days in space, all flights together", filter=part("Person"), size=9)],
                    [1, ch("clusteredColumnChart", "Length_band", "Seats", "Seats by the length of the flight", filter=["Length_band", list(LEN)], colors=["Length_band", LEN], units=1, sort=asc("Length_band"))]]]]),
        dict(key="walks", tab="Spacewalks", title="Outside the ship", rows=[
            [1, [[1, ch("columnChart", "Year_no", "Hours outside", "Hours outside by year and place, added up for each person", series="Place", filter=part("Walk"), colors=["Place", PLACE], years=[1964, 2027], **L)]]],
            [1.15, [[1.2, rank(["Person", "Country"], ["Hours outside", "Spacewalks made"], "Hours outside", "The most hours outside", filter=part("Walk"), size=9)],
                    [1, ch("clusteredBarChart", "Place", "Hours outside", "Hours outside by place", filter=["Place", list(PLACE)], colors=["Place", PLACE], units=1, sort=asc("Place"))]]]]),
        dict(key="crews", tab="Crews", title="Who gets to fly", rows=[
            [1, [[1, ch("clusteredColumnChart", "Decade", "Share of women", "Share of seats taken by women", filter=part("Seat"), colors=["Decade", DEC], sort=asc("Decade"))],
                 [1, ch("clusteredColumnChart", "Decade", "Average age", "Crews get older: average age at launch", filter=part("Age"), colors=["Decade", DEC], sort=asc("Decade"))],
                 [1, ch("donutChart", "Flights_band", "People", "People by number of flights", filter=["Flights_band", list(FL)], colors=["Flights_band", FL])]]],
            [1.1, [[1.1, ch("hundredPercentStackedColumnChart", "Decade", "Seats", "Seats by the job of the traveller", series="Job", filter=part("Seat"), colors=["Job", JOB], sort=asc("Decade"), **L)],
                   [1.2, heat("Age_band", "Decade", "People by age", "Age at launch by decade: number of seats", [9, 7], filter=part("Age"), first=110, size=9)]]]]),
    ]


s = lambda c, p, *f: f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{p}")' + "".join(f", KEEPFILTERS({x})" for x in f) + ")"
P = {"Astronauts": dict(csv="astronauts.csv", pages=pages, title="Everybody who has been in space: 789 people", style="spacewalk", rows="Count rows", dims="Person,Country,Ship,Mission,Job,Reach,Place,Length_band,Decade,Year_no,Part",
    about="All 789 people who flew higher than 80 kilometres from 12 April 1961 to 8 December 2026, on 413 flights. The limit of 80 kilometres is that of the source; with the limit of 100 kilometres, used by many others, the X-15 and some tourist flights would not count. A seat is one person on one launch, so a person with three flights has three seats: 1,610 in all. The three people of the Challenger flight of 1986 who had never flown before are not counted, because the ship did not reach space. Ten people were in space when the list was made; their days are counted up to 8 December 2026. The country is the citizenship at the last flight, and the source does not always separate Russia from the Soviet Union, so the two are one here. East Germany and Czechoslovakia are counted as countries of their own; the citizenship of one person is not certain. Women is the number in the source; the share is their share of seats. Time outside is measured in the same way for all countries, from an empty airlock to a filled one, so it differs a little from the numbers of the space agencies; it includes walks on the Moon and work in an open airlock, and two people outside for an hour make two hours. The ship Short hops means SpaceShipOne, SpaceShipTwo and New Shepard. Passengers and crew who only made short hops with a private company are counted but not named. Ages are shown only in groups; for five seats the age is not known. 2026 is not complete.",
    source="Jonathan McDowell, Human Spaceflight lists, https://planet4589.org/space/astro/web/, version of 8 December 2026, retrieved on 24 December 2026: lists of travellers, missions, rides and spacewalks. The pages of these lists name no licence of their own; the General Catalog of Artificial Space Objects on the same site is under CC BY 4.0 (https://planet4589.org/space/gcat). Data from J. McDowell, planet4589.org. Prepared: names of countries, groups of ships and places, people in space on an average day calculated.",
    m=[f"People={s('N', 'Person')}|#,0", 'Flights=CALCULATE(DISTINCTCOUNT({T}[Flight_id]), KEEPFILTERS({T}[Part] = "Seat"))|0', 'Countries=CALCULATE(DISTINCTCOUNT({T}[Country]), KEEPFILTERS({T}[Part] = "Person"), KEEPFILTERS({T}[Country] <> "Not certain"))|0', f"Women={s('Woman', 'Person')}|0",
       f"Years lived in space=DIVIDE({s('Days', 'Person')}, 365.25)|0", f"Seats={s('N', 'Seat')}|#,0", f"Days in space={s('Days', 'Person')}|#,0", f"Flights made={s('Flights_n', 'Person')}|0", f"People in space={s('In_space', 'Year')}|0.0", f"Hours outside={s('Walk_hours', 'Walk')}|#,0.0", f"Spacewalks made={s('N', 'Walk')}|0",
       f"Share of women=DIVIDE({s('Woman', 'Seat')}, {s('N', 'Seat')})|0.0%", f"Average age=DIVIDE({s('Age_sum', 'Age')}, {s('N', 'Age', '{T}[Age_band] <> ' + chr(34) + '(all)' + chr(34))})|0.0", f"People by age={s('N', 'Age')}|0", "Launch year=AVERAGE({T}[Year_no])|0", "Seats in the year=AVERAGE({T}[Seat_no])|0"])}
