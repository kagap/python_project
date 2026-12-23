"""Round 19: the electric cars of the state of Washington."""
import pandas as pd
from pages1 import ch, ratio
from pages2 import heat, rank

MAKE = {"Tesla": "#E6007E", "Chevrolet": "#D9A400", "Nissan": "#E53935", "Ford": "#2979FF", "Kia": "#00A676", "Toyota": "#FF7A00", "Hyundai": "#00A8C6", "BMW": "#8E44EC", "Rivian": "#6DA32F", "Another make": "#A3A8BC"}
KIND = {"Battery only": "#00A676", "Plug-in hybrid": "#FF7A00"}
L = dict(labels=False)


def cycle(names, palette):
    """A colour for every bar, the palette over and over."""
    return {n: palette[i % len(palette)] for i, n in enumerate(names)}


def pages(clean):
    d = pd.read_csv(clean / "electric.csv")
    s = lambda c, n: list(d.groupby(c).Cars_count.sum().nlargest(n).index)
    named = ["Make_colour", [m for m in MAKE if m != "Another make"]]
    big = ["County", s("County", 12)]
    yr = [2011, 2027]
    bat = ["Kind", ["Battery only"]]
    bands = ["Range_band", sorted(b for b in d.Range_band.unique() if b != "Not researched")]
    rb = dict(zip(bands[1], ["#E53935", "#FF7A00", "#D9A400", "#6DA32F", "#00A676", "#2979FF"]))
    top = ["Make", s("Make", 12)]
    yrs = ["Model_year", list(range(2015, 2027))]
    return [
        dict(key="overview", tab="Overview", kpi=["Electric cars", "Battery only share", "Tesla share", "Makes", "Models"], prec=["Battery only share", "Tesla share"], rows=[
            [1, [[1.7, ch("columnChart", "Model_year", "Electric cars", "Cars on the register by model year and make", series="Make_colour", years=yr, colors=["Make_colour", MAKE], **L)],
                 [1, [ch("clusteredBarChart", "Make_colour", "Electric cars", "The nine biggest makes, and the rest", colors=["Make_colour", MAKE], units=1), ch("donutChart", "Kind", "Electric cars", "Battery or battery and engine", colors=["Kind", KIND])]]]]]),
        dict(key="makes", tab="Makes", rows=[
            [1, [[1.5, heat("Make", "Model_year", "Share of the model year", "Share of each make among the cars of a model year", [10, 12], filter=top, also=yrs, size=9, first=110)]]],
            [0.9, [[1.2, ch("hundredPercentStackedColumnChart", "Model_year", "Electric cars", "Nine makes against each other", series="Make_colour", filter=named, years=[2011, 2026], colors=["Make_colour", MAKE], **L)], [1, rank(["Make"], ["Electric cars", "Models", "Battery only share"], "Electric cars", "Makes")]]]]),
        dict(key="models", tab="Models", rows=[
            [1, [[1.1, dict(kind="treemap", cat="Model", m="Electric cars", title="Every model by the number of cars")], [1, rank(["Model"], ["Electric cars", "First model year"], "Electric cars", "The most common models")]]],
            ]),
        dict(key="counties", tab="Counties", rows=[
            [1, [[1, ch("clusteredBarChart", "County", "Electric cars", "Electric cars by county", units=1, colors=["County", cycle(s("County", 40), list(MAKE.values())[:-1])])],
                 [1.7, [heat("County", "Make_colour", "Share of the county", "What the 12 biggest counties drive: share of the make", [10, 9], filter=big, also=named, size=9, first=90), ch("clusteredBarChart", "City", "Electric cars", "Cities", units=1, colors=["City", cycle(s("City", 40), list(MAKE.values())[:-1])])]]]]]),
        dict(key="range", tab="Range", title="How far they go, where it is known", rows=[
            [1, [[1.3, ch("lineChart", "Model_year", "Average range (miles)", "Average range of battery cars, model years with researched data (miles)", filter=bat, also=["Model_year", list(range(2011, 2021))], years=[2011, 2020])], [1, ch("clusteredColumnChart", "Range_band", "Electric cars", "Cars by researched range", filter=bands, units=1, colors=["Range_band", rb])]]],
            [1, [[1.3, rank(["Model"], ["Longest range (miles)", "Electric cars"], "Longest range (miles)", "The longest researched range", filter=bat)], [1, ch("clusteredBarChart", "Kind", "Average range (miles)", "Average range on the battery alone (miles)", colors=["Kind", KIND])]]]]),
    ]


C = "SUM({T}[Cars_count])"
P = {"ElectricCars": dict(csv="electric.csv", pages=pages, title="Electric cars of Washington state", style="chargers", rows="Combinations of car and place", dims="Make,Model,Kind,County,City,Model_year,Make_colour,Range_band",
    about="Every battery car and plug-in hybrid registered in the state of Washington in the United States: 304,884 cars, as the Department of Licensing listed them on 23 December 2026. The 777 cars with an owner's address in another state were left out. This is a picture of one day: a car that was sold elsewhere or scrapped is gone from it, so the model years do not show how many cars were sold in a year, and the model years 2026 and 2027 are not complete. The state is not the whole country: it has cheap power from water and many people who work in technology. The range is the distance on the battery alone in miles, and the state gives it for only 103,049 cars, about a third: since the model year 2021 it is missing for most battery cars, so the line of the average range stops at the model year 2020. A row in the data is a combination of county, city, model year, model and range, with the number of cars.",
    source="Electric Vehicle Population Data, Washington State Department of Licensing, data.wa.gov, https://data.wa.gov/d/f6w7-q2d2, Open Data Commons Open Database License (ODbL) 1.0, retrieved on 23 December 2026. Prepared: cars counted by place, year, model and range, names tidied, bands added; this derived table is offered under the same licence.",
    m=[f"Electric cars={C}|#,0", f'Battery only share=DIVIDE(CALCULATE({C}, KEEPFILTERS({{T}}[Kind] = "Battery only")), {C})|0.0%', f'Tesla share=DIVIDE(CALCULATE({C}, KEEPFILTERS({{T}}[Make] = "Tesla")), {C})|0.0%', "Makes=DISTINCTCOUNT({T}[Make])|0", "Models=DISTINCTCOUNT({T}[Model])|0",
       f"Share of the model year=DIVIDE({C}, CALCULATE({C}, REMOVEFILTERS({{T}}[Make])))|0.0%", f"Share of the county=DIVIDE({C}, CALCULATE({C}, REMOVEFILTERS({{T}}[Make_colour])))|0.0%", "First model year=MIN({T}[Model_year])|0", "Average range (miles)=" + ratio("Range_sum", "Range_cars") + "|0", "Longest range (miles)=MAX({T}[Range_miles])|0"])}
