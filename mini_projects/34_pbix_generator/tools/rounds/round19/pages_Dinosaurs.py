"""Round 19: dinosaurs."""
import pandas as pd
from pages1 import ch
from pages2 import LATLON, WORLD, heat, rank

GROUP = {"1 Theropods": "#E4572E", "2 Long-necks": "#17A398", "3 Ornithopods": "#8E5BD9", "4 Other or uncertain": "#B7A78F", "5 Armoured": "#F2A900", "6 Horned": "#D6336C", "7 Dome-heads": "#2F7FD6"}
PERIOD = {"1 Triassic": "#8E5BD9", "2 Jurassic": "#17A398", "3 Cretaceous": "#E4572E"}
EVID = {"Bones and teeth": "#F2A900", "Footprints": "#2F7FD6", "Eggs and other traces": "#D6336C"}
RAINBOW = ["#E4572E", "#17A398", "#8E5BD9", "#F2A900", "#D6336C", "#2F7FD6", "#6AA329", "#9A7B5B"]
AGES = ["1 Over 220", "2 200 to 220", "3 180 to 200", "4 160 to 180", "5 140 to 160", "6 120 to 140", "7 100 to 120", "8 80 to 100", "9 Under 80"]


def each(col, labels):
    return [col, {v: RAINBOW[i % 8] for i, v in enumerate(labels)}]


def pages(clean):
    d = pd.read_csv(clean / "dinosaurs.csv", keep_default_na=False)
    top = list(d.Country.value_counts().index[:14])
    n = d[d.Genus_flag == 1]
    B, F, E = (["Evidence", [e]] for e in EVID)
    named = lambda e: ["Dinosaur", list(n[n.Evidence == e].Dinosaur.value_counts().index[:12 if e != "Bones and teeth" else 300])]
    fam = [f for f in d[d.Evidence == "Bones and teeth"].Family.value_counts().index if f != "Not stated"][:14]
    states = [s for s in d.State_name.value_counts().index if s != "Not known"][:16]
    return [
        dict(key="overview", tab="Map", kpi=["Finds", "Sites", "Named genera", "Countries", "Share named to genus"], prec=["Share named to genus"], rows=[
            [1, [[2.4, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Group", title="Where dinosaurs were found: a dot for each group in a square of 1.5 degrees", ranges=[[-180, 180], [-86, 90]], colors=GROUP)],
                 [1, [ch("clusteredBarChart", "Group", "Finds", "Finds by group", units=1, colors=["Group", GROUP]), ch("donutChart", "Period", "Finds", "Finds by period", colors=["Period", PERIOD])]]]]]),
        dict(key="time", tab="Time", title="160 million years", rows=[
            [1.1, [[1, ch("columnChart", "Age_band", "Finds", "Finds by age, millions of years ago: from the first dinosaurs to the last", series="Group", labels=False, colors=["Group", GROUP])]]],
            [1, [[1.5, ch("hundredPercentStackedColumnChart", "Age_band", "Finds", "Who lived when: share of the finds", series="Group", labels=False, colors=["Group", GROUP])], [1, ch("clusteredColumnChart", "Period", "Named genera", "Named genera by period", units=1, colors=["Period", PERIOD])]]]]),
        dict(key="names", tab="Names", rows=[
            [1, [[1.5, rank(["Dinosaur", "Group"], ["Finds of bones", "Countries", "Oldest (mln years)", "Youngest (mln years)"], "Finds of bones", "The most often found, bones and teeth", filter=named("Bones and teeth"))],
                 [1, [ch("clusteredBarChart", "Family", "Finds", "Families, bones and teeth, if stated", filter=["Family", fam], also=B, units=1, colors=each("Family", fam)), ch("clusteredBarChart", "Group", "Named genera", "Named genera by group", units=1, colors=["Group", GROUP])]]]]]),
        dict(key="traces", tab="Footprints", title="Footprints and eggs", rows=[
            [1, [[1, ch("clusteredBarChart", "Dinosaur", "Finds", "Footprints: the most common kinds of track", filter=F, also=named("Footprints"), units=1, colors=each("Dinosaur", named("Footprints")[1]))],
                 [1, ch("clusteredBarChart", "Dinosaur", "Finds", "Eggs: the most common kinds of egg", filter=E, also=named("Eggs and other traces"), units=1, colors=each("Dinosaur", named("Eggs and other traces")[1]))]]],
            [1, [[1, ch("hundredPercentStackedColumnChart", "Period", "Finds", "Tracks fill the early periods, eggs the last", series="Evidence", colors=["Evidence", EVID])], [1, ch("clusteredBarChart", "Country", "Finds", "Countries with the most footprints", filter=F, units=1, colors=each("Country", list(d[d.Evidence == "Footprints"].Country.value_counts().index)))]]]]),
        dict(key="countries", tab="Countries", rows=[
            [1, [[1.5, heat("Country", "Group", "Finds", "Which country has which dinosaurs", [11, 7], first=120, filter=["Country", top], size=9)], [1, ch("clusteredBarChart", "State_name", "Finds", "States and provinces with the most finds", filter=["State_name", states], units=1, colors=each("State_name", states))]]],
            [0.8, [[1, rank(["Country"], ["Finds", "Sites", "Named genera", "Oldest (mln years)", "Youngest (mln years)"], "Finds", "Countries")]]]]),
    ]


P = {"Dinosaurs": dict(csv="dinosaurs.csv", pages=pages, title="Dinosaurs: 21,285 finds on every continent", style="saurian", rows="Find rows", dims="Country,Group,Period,Evidence,Dinosaur,Family,Age_band,State_name,Species_name",
    about="Finds of dinosaurs from the Mesozoic in the Paleobiology Database: one row for each kind of dinosaur that scientists reported from one place, 21,285 in all from 10,856 sites. A find is not one animal: it can be a single tooth or a whole bonebed. Birds, their closest relatives (Avialae) and everything younger than the end of the Cretaceous were left out. The database is typed in from publications, so it shows where people dug and published as much as where dinosaurs lived: North America and Europe are covered far better than Africa. 11,901 finds were never named to a genus, so names cover 44% of the finds. Tracks and eggs carry names of their own (Grallator is a footprint, Megaloolithus an egg), because it is rarely known who left them. The age is the middle of the range that the source gives, and that range can span millions of years. Groups follow the classification of the database; ornithischians that fit none of the five big groups, early dinosaurs and doubtful finds are under other or uncertain. The map uses today's coordinates, not those of the ancient continents. The last age band is shorter than the others: it ends 66 million years ago.",
    source="The Paleobiology Database (paleobiodb.org), occurrences of Dinosauria downloaded on 23 December 2026, licence CC0 1.0. Prepared: birds and finds outside the Mesozoic removed, groups joined from the classification of the database, periods, age bands and map squares added.",
    m=["Finds=COUNTROWS({T})|#,0", "Sites=DISTINCTCOUNT({T}[Site_no])|#,0", "Named genera=CALCULATE(DISTINCTCOUNT({T}[Dinosaur]), KEEPFILTERS({T}[Genus_flag] = 1))|#,0", 'Countries=CALCULATE(DISTINCTCOUNT({T}[Country]), KEEPFILTERS({T}[Country] <> "Not known"))|0',
       "Share named to genus=DIVIDE(SUM({T}[Genus_flag]), COUNTROWS({T}))|0.0%"] + LATLON
      + ['Finds of bones=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Evidence] = "Bones and teeth"))|#,0', "Oldest (mln years)=MAX({T}[Oldest_ma])|0.0", "Youngest (mln years)=MIN({T}[Youngest_ma])|0.0"])}
