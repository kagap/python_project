"""Round 19: the squirrel census of Central Park."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

FUR = {"Gray": "#7A8CA8", "Cinnamon": "#F26B21", "Black": "#2B2540", "Not noted": "#D9A8F0"}
MOOD = {"Does not care": "#12A5A5", "Runs away": "#EF3E5B", "Comes closer": "#C97F00", "Not noted": "#857D9C"}
PART = {"1 South": "#EF3E5B", "2 Middle south": "#F7B500", "3 Middle north": "#12A5A5", "4 North": "#7B4DDB"}
ACT = ["Foraging", "Eating", "Running", "Climbing", "Chasing"]
HL = {"None noted": "#B9B3C9", "Cinnamon": "#F26B21", "White": "#58B7F0", "Cinnamon, White": "#F7B500", "Gray": "#7A8CA8", "Gray, White": "#12A5A5", "Black": "#2B2540", "Black, Cinnamon, White": "#7B4DDB", "Black, White": "#3D6FD9", "Black, Cinnamon": "#A8442A", "Gray, Black": "#4F9D3A"}
KNOWN = ["Fur", ["Gray", "Cinnamon", "Black"]]


def pages(clean):
    d = pd.read_csv(clean / "squirrels.csv", keep_default_na=False)
    notes = d[(d.Note_text.str.len() > 14)].drop_duplicates("Note_text").Note_text
    notes = list(notes.loc[notes.str.len().sort_values(ascending=False).index][:60])
    meets = d[(d.Contact_text.str.len() > 14)].drop_duplicates("Contact_text").Contact_text
    meets = list(meets.loc[meets.str.len().sort_values(ascending=False).index][:60])
    do = d.Doing.value_counts().index[:12]
    pal = ["#12A5A5", "#7B4DDB", "#EF3E5B", "#F7B500", "#3D6FD9", "#B9B3C9", "#F26B21", "#4F9D3A", "#D64FB5", "#58B7F0", "#A8442A", "#8A7BE0"]
    acts = [a + " share" for a in ACT]
    return [
        dict(key="overview", tab="Park", kpi=["Squirrels", "Cinnamon squirrels", "Black squirrels", "Comes closer share", "Runs away share"], prec=["Comes closer share", "Runs away share"], rows=[
            [1.35, [[1, dict(kind="map", cell="Spot", m=["Metres from the south end", "Metres across"], series="Fur", title="Central Park on its side, south on the left: every dot is a squirrel", ranges=[[-60, 4180], [-880, 60]], colors=FUR)]]],
            [1, [[1, ch("clusteredBarChart", "Fur", "Squirrels", "By the colour of the fur", colors=["Fur", FUR], units=1)], [1, ch("clusteredColumnChart", "Part_of_park", "Squirrels", "By part of the park", colors=["Part_of_park", PART], units=1)], [1, ch("clusteredBarChart", "Mood", "Squirrels", "When a person comes near", colors=["Mood", MOOD], units=1)]]]]),
        dict(key="fur", tab="Fur", rows=[
            [1.75, [[1, ch("hundredPercentStackedColumnChart", "Part_of_park", "Squirrels", "The south has more cinnamon squirrels", series="Fur", filter=KNOWN, colors=["Fur", FUR])], [1, ch("clusteredBarChart", "Highlights", "Squirrels", "Highlights in the fur", colors=["Highlights", HL], units=1)]]],
            [1, [[1, heat("Fur", "Highlights", "Squirrels", "Fur and highlights together", [4, 11], first=90, size=9)]]]]),
        dict(key="doing", tab="Doing", title="What they do", rows=[
            [1, [[1, ch("clusteredBarChart", "Doing", "Squirrels", "What the squirrel was doing", filter=["Doing", list(do)], colors=["Doing", dict(zip(do, pal))], units=1)],
                 [1.2, [ch("clusteredColumnChart", "Fur", acts, "Share doing it, by fur", filter=KNOWN), ch("clusteredColumnChart", "Shift_name", acts, "Morning and afternoon")]]]]]),
        dict(key="mood", tab="Mood", title="Friend or runner", rows=[
            [1, [[1, ch("hundredPercentStackedBarChart", "Fur", "Squirrels", "Cinnamon squirrels come closer more often", series="Mood", filter=KNOWN, colors=["Mood", MOOD])], [1, ch("hundredPercentStackedBarChart", "Part_of_park", "Squirrels", "By part of the park", series="Mood", colors=["Mood", MOOD])]]],
            [1, [[1, ch("clusteredColumnChart", "Age_group", ["Tail flag share", "Tail twitch share", "Voice share"], "Signals: tails and voices, by age", filter=["Age_group", ["Adult", "Juvenile"]])], [1, ch("clusteredColumnChart", "Fur", "Average height (ft)", "How high up a tree, if noted (feet)", filter=KNOWN, colors=["Fur", FUR])]]]]),
        dict(key="notes", tab="Notes", title="Notes from the field", rows=[
            [1, [[1, rank(["Note_text", "Fur", "Age_group"], ["Metres from the south end"], "Metres from the south end", "What the counters wrote about it", filter=["Note_text", notes])], [1, rank(["Contact_text", "Fur", "Age_group"], ["Metres from the south end"], "Metres from the south end", "And about meetings with people and dogs", filter=["Contact_text", meets])]]]]),
    ]


sh = lambda c: f"AVERAGE({{T}}[{c}])|0.0%"
fur = lambda v: f'CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({{T}}[Fur] = "{v}"))|#,0'
mood = lambda v: f'DIVIDE(CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({{T}}[Mood] = "{v}")), COUNTROWS({{T}}))|0.0%'
P = {"ParkSquirrels": dict(csv="squirrels.csv", pages=pages, title="The squirrels of Central Park", style="acorn", rows="Sighting rows", dims="Fur,Highlights,Age_group,Part_of_park,Mood,Place,Shift_name,Hectare",
    about="The Squirrel Census of October 2018: volunteers walked through Central Park in New York in the mornings and afternoons and wrote down every eastern gray squirrel they saw. The file has 3,023 sightings on eleven days between 6 and 20 October 2018. A sighting is not always a different animal, since the same squirrel may have been counted by two shifts, so the number is not the population of the park. All colours belong to the same species. Black squirrels are few (103), so their shares are uncertain. A squirrel can do several things at once, so the shares of what they do add up to more than 100%. Mood takes the first that applies: comes closer, runs away, does not care. Height is known only for squirrels above the ground, in feet, as the counters estimated it. The map is turned so that the long side of the park runs from left (south, 59th Street) to right (north, 110th Street). The parts of the park are equal bands of the census grid, not official areas.",
    source="2018 Central Park Squirrel Census - Squirrel Data, The Squirrel Census, on NYC Open Data (data.cityofnewyork.us, vfnx-vebw), retrieved on 23 December 2026; the page names no licence, NYC Open Data is open to everyone to use. Prepared: activities joined into one text, positions turned into metres along and across the park, bands added.",
    m=["Squirrels=COUNTROWS({T})|#,0", "Cinnamon squirrels=" + fur("Cinnamon"), "Black squirrels=" + fur("Black"), "Comes closer share=" + mood("Comes closer"), "Runs away share=" + mood("Runs away"), "Metres from the south end=AVERAGE({T}[Along_m])|#,0", "Metres across=AVERAGE({T}[Across_m])|#,0"]
      + [f"{a} share=" + sh(a + "_n") for a in ACT] + ["Tail flag share=" + sh("Tail_flag_n"), "Tail twitch share=" + sh("Tail_twitch_n"), "Voice share=" + sh("Voice_n"), "Average height (ft)=CALCULATE(AVERAGE({T}[Height_ft]), {T}[Height_ft] > 0)|0.0"])}
