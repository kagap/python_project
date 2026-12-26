"""Round 26: the vanishing cars again, in a scrapyard of pressed cubes (data and measures of round 18)."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "round18")]
import pages1
from pages1 import ch

RUST, BLUE, GOLD, WINE, SAGE, INK, CREAM = "#A4451F", "#2F5F73", "#D3A034", "#7B2A2F", "#5F8054", "#231A17", "#F3E9D2"
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)
L = dict(labels=False)
FATE = ["1 Under 1% left", "2 1 to 5% left", "3 5 to 25% left", "4 25 to 75% left", "5 Over 75% left"]
GONE = {"Ford Escort": BLUE, "Vauxhall Cavalier": RUST, "Ford Sierra": INK, "Austin Metro": SAGE, "Rover 200 Series": WINE}
MAKES = {"Rover": WINE, "Austin": GOLD, "BMW": BLUE, "Audi": INK, "Mercedes": SAGE}
FUEL = {"Petrol": GOLD, "Diesel": INK, "Hybrid": SAGE, "Electric": "#4F9DB8", "Gas and other": WINE}


def pages(clean):
    big = next(it["filter"][1] for row in pages1.cars(clean)[0]["rows"] for _, it in row[1] if it["kind"] == "rank")
    return [
        dict(key="vanished", tab="Vanished", title="Only 987 Cavaliers are left", free=[
            [686, 96, 572, 420, dict(ch("lineChart", "Year", "Cars on the road", "Cars on the road by year: five favourites of the nineties", series="Model", filter=["Model", list(GONE)], colors=["Model", GONE], full=True, years=[1994, 2026], **L), title_size=13)],
            [806, 524, 440, 60, txt("Of the 1,698,777 Ford Escorts of 1994, 13,890 are left.", 12, bold=True)]]),
        dict(key="crusher", tab="Crusher", title="Nearly gone", free=[
            [60, 224, 600, 376, dict(ch("clusteredColumnChart", "Fate", "Models", "Models by the share that is left, among all that once reached 2,000 cars", units=1, filter=["Fate", FATE], colors=["Fate", dict(zip(FATE, (RUST, "#C96F35", GOLD, SAGE, BLUE)))]), title_size=12)],
            [722, 224, 502, 376, dict(kind="rank", cols=["Model"], m=["Most ever on the road", "Cars on the road", "Share left"], bar="Share left", sort_by="Share left", asc=True, title="Once over 200,000 cars, now almost none", filter=["Model", big], size=10, title_size=12)]]),
        dict(key="makes", tab="Makes", title="Rover went, BMW came", free=[
            [48, 228, 724, 376, dict(ch("lineChart", "Year", "Cars on the road", "Cars on the road by make", series="Make", filter=["Make", list(MAKES)], colors=["Make", MAKES], full=True, years=[1994, 2026], **L), title_size=13)],
            [812, 24, 240, 300, dict(ch("clusteredBarChart", "Make", "Cars on the road", "The leaders today", units=1000, filter=["Make", ["Ford", "Volkswagen", "Vauxhall", "BMW", "Audi", "Toyota", "Mercedes", "Nissan"]], colors=["Make", dict.fromkeys(["Ford", "Volkswagen", "Vauxhall", "BMW", "Audi", "Toyota", "Mercedes", "Nissan"], WINE)]), title_size=13)]]),
        dict(key="fuels", tab="Fuels", title="Diesel came and went", free=[
            [446, 146, 806, 492, dict(ch("hundredPercentStackedColumnChart", "Year", "Cars on the road", "What the cars on the road run on, by year", series="Fuel", colors=["Fuel", FUEL], years=[1994, 2026], **L), title_size=13)],
            [30, 386, 366, 234, dict(ch("columnChart", "Year", "Cars on the road", "Electric cars: 14,290 in 2014, 1,992,875 now", series="Fuel", filter=["Fuel", ["Electric"]], colors=["Fuel", {"Electric": "#4F9DB8"}], full=True, years=[2011, 2026], **L), title_size=12, legend=False)]]),
        dict(key="garages", tab="Garages", title="Cars asleep", free=[
            [44, 232, 702, 412, dict(ch("columnChart", "Year", "Cars off the road (SORN)", "Cars declared off the road, by year", full=True, years=[2007, 2026], **L), ink=CREAM, muted="#D9CDB4", title_size=13)],
            [812, 232, 426, 412, dict(ch("clusteredBarChart", "Model", "Cars off the road (SORN)", "Which models sleep most", units=1, filter=["Model", ["Volkswagen Golf", "BMW 3 Series", "Ford Fiesta", "Ford Focus", "Vauxhall Corsa", "Vauxhall Astra", "Land Rover Discovery", "Renault Clio", "Volkswagen Polo", "Ford Mondeo"]]), ink=CREAM, muted="#D9CDB4", title_size=13)]]),
    ]


P = {"VanishingCars": dict(pages1.P["VanishingCars"], pages=pages, style="crushed_cars")}
