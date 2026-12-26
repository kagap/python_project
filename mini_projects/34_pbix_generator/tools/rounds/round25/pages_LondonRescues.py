"""Round 25: the animal rescues of the London Fire Brigade again, as a picture book (data and texts of round 17)."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank, wmap

BRICK, BLUE, WOOD = "#C9583C", "#6E9BB5", "#B98450"


def pages(clean):
    d = pd.read_csv(clean / "rescues.csv", keep_default_na=False)
    d["Cost_gbp"] = pd.to_numeric(d.Cost_gbp, errors="coerce")
    animals = [a for a in d.Animal_group.unique() if a != "Not recorded"]
    months = sorted(d.Calendar.unique())
    told = d[~d.What_happened.str.startswith("(")]
    dear = list(told.sort_values("Cost_gbp", ascending=False).What_happened[:5])
    wet = list(d[d.Rescue_type == "From water"].Animal_group.value_counts().index[:6])
    return [
        dict(key="cat", tab="Cat", free=[
            [40, 306, 880, 326, dict(ch("columnChart", "Year", ["Calls for a cat", "Calls for other animals"], "", years=[2009, 2026], labels=False), legend=False)],
            [690, 176, 270, 100, dict(kind="text", text="The columns count the calls of each year.\n2026 has ten months only.", size=13, italic=True)]]),
        dict(key="fox", tab="Fox", free=[
            [40, 176, 820, 460, ch("clusteredColumnChart", "Calendar", "Call-outs", "Calls for a fox by month, all years together", units=1, filter=["Animal_group", ["Fox"]], colors=["Calendar", {m: WOOD for m in months}])],
            [900, 20, 352, 180, ch("clusteredBarChart", "Place", "Call-outs", "Where the fox was", units=1, filter=["Animal_group", ["Fox"]], colors=["Place", {x: "#DD6B2F" for x in d.Place.unique()}])]]),
        dict(key="pigeon", tab="Pigeon", free=[
            [50, 212, 838, 372, heat("Hour_block", "Calendar", "Call-outs", "Calls for a bird: the hour of the day and the month", [5, 12], first=96, filter=["Animal_group", ["Bird"]], size=13)]]),
        dict(key="dog", tab="Dog", free=[
            [232, 146, 520, 486, dict(wmap("London drawn from the calls for all animals: a dot is a square kilometre", "Cell_band", {"1 One to four": "#F4E3B2", "2 Five to nine": "#E9A94C", "3 Ten to nineteen": "#C9583C", "4 Twenty and over": "#6B1F2A"}, ranges=((500, 563), (153, 203))), cell="Cell", m=["East (km)", "North (km)"], axes=False)],
            [916, 42, 330, 258, ch("clusteredBarChart", "Animal_group", "Call-outs", "Pulled out of the water: dogs first", units=1, filter=["Animal_group", wet], also=["Rescue_type", ["From water"]], colors=["Animal_group", {a: "#4B7F92" for a in wet} | {"Dog": BRICK}])]]),
        dict(key="horse", tab="Horse", free=[
            [40, 226, 565, 410, ch("clusteredColumnChart", "Animal_group", "Average cost (£)", "Average cost of a call (£), a standard price and not a bill", units=1, sort=["m", "Average cost (£)", "Descending"], filter=["Animal_group", animals], colors=["Animal_group", {a: WOOD for a in animals} | {"Horse": BRICK}])],
            [634, 396, 610, 244, rank(["What_happened", "Animal", "Borough", "Year"], ["Highest cost (£)"], "Highest cost (£)", "The highest costs, in the words of the brigade", size=11, filter=["What_happened", dear])]]),
    ]


ABOUT = "Every call-out of the London Fire Brigade to help an animal, January 2009 to October 2026: 14,484 incidents. The kind of animal is what the control room wrote down, so a kitten is counted with the cats and an animal nobody could name is 'Not recorded'. The cost is notional: the brigade multiplies the hours of the engines by a standard price that rises every year, so it is not money paid, and a rise in the average is partly a rise in that price. The position is rounded by the source, and the map counts the call-outs of a square kilometre. The descriptions are the brigade's own words; the source withholds about a fifth of them, and the report says so. 2026 has ten months only. The drawings are not of real incidents, and the numbers in the drawn text are totals that the filters do not change."
SOURCE = "Animal rescue incidents attended by LFB, London Datastore (https://data.london.gov.uk/dataset/animal-rescue-incidents-attended-by-lfb), Open Government Licence v3.0, retrieved on 23 December 2026. Contains public sector information licensed under the Open Government Licence v3.0. Prepared: animals grouped, time bands and map squares added."
P = {"LondonRescues": dict(csv="rescues.csv", title="London's animal rescues: the fire brigade and the cat, 2009 to 2026", style="picture_book", pages=pages, date="Date", rows="Call-out rows",
    dims="Borough,Animal_group,Rescue_type,Place,Hour_block,Weekday,Season,Calendar,Cell_band", about=ABOUT, source=SOURCE,
    m=["Call-outs=COUNTROWS({T})|#,0", 'Calls for a cat=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Animal] = "Cat"))|#,0', 'Calls for other animals=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Animal] <> "Cat"))|#,0',
       'Share of cats=DIVIDE(CALCULATE(COUNTROWS({T}), {T}[Animal] = "Cat"), COUNTROWS({T}))|0.0%', "Notional cost (million £)=SUM({T}[Cost_gbp]) / 1000000|0.0",
       "Average cost (£)=AVERAGE({T}[Cost_gbp])|#,0", "East (km)=AVERAGE({T}[East_km])|0", "North (km)=AVERAGE({T}[North_km])|0", 'Highest cost (£)=CALCULATE(MAX({T}[Cost_gbp]), KEEPFILTERS({T}[What_happened] <> "(withheld by the source)"))|#,0',
       "Hours of the engines=SUM({T}[Engine_hours])|#,0", "Median cost (£)=MEDIAN({T}[Cost_gbp])|#,0"])}
