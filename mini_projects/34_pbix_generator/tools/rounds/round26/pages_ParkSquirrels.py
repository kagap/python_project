"""Round 26: the squirrel census of Central Park again, sewn in felt (data, measures and texts of round 19)."""
import runpy
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "round18")]
import pandas as pd
from pages1 import ch

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round19" / "pages_ParkSquirrels.py"))["P"]["ParkSquirrels"]
CREAM, MUSTARD, CHESTNUT, CINN, MOSS, DEEP, BERRY, GRAY, DARK, SAND, TEAL = "#F4E9D2", "#DDA63A", "#8A4524", "#CC6A2C", "#7B8A42", "#3C4A2C", "#9E3236", "#8B8F98", "#2B211D", "#E3C48F", "#3E7480"
FUR = {"Gray": "#6E737E", "Cinnamon": "#CF5F1B", "Black": "#1E1714", "Not noted": "#A9A58A"}
MOOD = {"Comes closer": CINN, "Does not care": "#94701F", "Runs away": BERRY, "Not noted": "#7C7F85"}
PART = dict(zip(("1 South", "2 Middle south", "3 Middle north", "4 North"), (CINN, "#D98B45", "#E0AE6C", "#E6C693")))
KNOWN = ["Fur", ["Gray", "Cinnamon", "Black"]]
NOTES = ["stole (found?) an entire sandwich", "jumping crazily / digging hole", "teasing barking dog", "checkin' his stashes", "wrestling with mother", "lounging on tree upside down", "bringing green leaves to nest", "eating bread it found on ground", "watching me scratching", "eating (red berries)",
         "being chased by dog", "collecting nest material", "playing tag together", "throwing down acorns", "climbing (up rocks)"]
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)


def pages(clean):
    d = pd.read_csv(clean / "squirrels.csv", keep_default_na=False)
    assert set(NOTES) <= set(d.Note_text)
    do = list(d.Doing.value_counts().index[:11])
    food = lambda t: MOSS if "Foraging" in t or "Eating" in t else CHESTNUT
    return [
        dict(key="friends", tab="Friends", title="Cinnamon comes closer", free=[
            [612, 150, 450, 330, dict(ch("clusteredColumnChart", "Fur", "Comes closer share", "Share that came closer to people, by fur", filter=KNOWN, colors=["Fur", FUR]), title_size=14)],
            [612, 486, 450, 64, txt("Of the cinnamon ones 11 in 100 came closer, of the\ngray ones 5. Only 103 of all sightings were black.", 12, align="center")],
            [1118, 604, 132, 74, dict(kind="kpi", m="Squirrels", size=26, color="#FFFFFF", ink="#FFFFFF", muted="#FFFFFF", label_size=11, align="center")]]),
        dict(key="park", tab="Park", title="The park, dot by dot", free=[
            [136, 108, 1112, 322, dict(kind="map", cell="Spot", m=["Metres from the south end", "Metres across"], series="Fur", title="Central Park on its side, south on the left, north on the right: a dot is a sighting", ranges=[[-60, 4180], [-880, 60]], colors=FUR, axes=False)],
            [150, 472, 1090, 220, dict(ch("clusteredColumnChart", "Part_of_park", "Cinnamon share", "Cinnamon squirrels are more common in the south: share of the sightings with a known fur", colors=["Part_of_park", PART], sort=["c", "Part_of_park", "Ascending"]), title_size=13)]]),
        dict(key="doing", tab="Doing", title="Lunch comes first", free=[
            [216, 192, 540, 420, dict(ch("clusteredBarChart", "Doing", "Squirrels", "What the squirrel was doing, sightings", filter=["Doing", do], units=1, colors=["Doing", {t: food(t) for t in do}]), title_size=14)],
            [862, 208, 390, 76, txt("of all sightings: the squirrel was looking for food.\nGreen bars are all about eating.", 14, bold=True, ink="#FFF8E8")],
            [868, 324, 380, 366, dict(ch("clusteredColumnChart", "Age_group", ["Foraging share", "Eating share"], "The young look for food less, but eat more", filter=["Age_group", ["Adult", "Juvenile"]]), title_size=13)]]),
        dict(key="shy", tab="Shy", title="The north runs away", free=[
            [150, 240, 662, 356, dict(ch("hundredPercentStackedBarChart", "Part_of_park", "Squirrels", "When a person came near, by part of the park", series="Mood", colors=["Mood", MOOD], sort=["c", "Part_of_park", "Ascending"]), title_size=14)],
            [882, 282, 352, 400, dict(ch("clusteredColumnChart", "Mood", "Foraging share", "Share looking for food, by mood", colors=["Mood", MOOD], filter=["Mood", ["Comes closer", "Does not care", "Runs away"]]), title_size=13)]]),
        dict(key="notes", tab="Notes", title="Notes from the field", free=[
            [470, 112, 764, 348, dict(kind="rank", cols=["Note_text", "Fur", "Age_group"], m=["Metres from the south end"], bar="Metres from the south end", title="What the volunteers wrote, and where", filter=["Note_text", NOTES], size=11)],
            [470, 496, 764, 198, dict(ch("clusteredColumnChart", "Height_ft", "Squirrels", "How high up in feet, guessed: 10, 15 and 20 are the favourites (first 60 feet)", years=[1, 60]), title_size=13)]]),
    ]


SHARE = 'Cinnamon share=DIVIDE(CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Fur] = "Cinnamon")), CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Fur] <> "Not noted")))|0.0%'
P = {"ParkSquirrels": dict(old, about=old["about"] + " The Reservoir on the map was drawn by hand over the gap in the dots.", pages=pages, style="autumn_felt", m=old["m"] + [SHARE])}
