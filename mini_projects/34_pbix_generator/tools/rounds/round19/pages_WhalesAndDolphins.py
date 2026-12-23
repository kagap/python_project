"""Round 19: whales and dolphins."""
import pandas as pd
from pages1 import ch
from pages2 import WORLD, heat, rank, wmap

G = {"Rorquals": "#1D6FE0", "Ocean dolphins": "#FF5A5F", "Porpoises": "#8E44EC", "Sperm whales": "#F5A300", "Right and grey whales": "#00A878", "Beaked whales": "#E0389A", "Beluga and narwhal": "#12B5CB", "River dolphins": "#8BB800"}
RED = {"1 Critically endangered": "#D7263D", "2 Endangered": "#F46036", "3 Vulnerable": "#F5B700", "4 No threatened class given": "#2EB8A6"}
Z = {"1 North of 60 N": "#6A4CDB", "2 40 to 60 N": "#1D6FE0", "3 Tropic to 40 N": "#12B5CB", "4 Tropics, north": "#00A878", "5 Tropics, south": "#8BB800", "6 Tropic to 40 S": "#F5A300", "7 40 to 60 S": "#FF5A5F", "8 South of 60 S": "#E0389A"}
PLACE, YEAR = ["Part", ["Place"]], ["Part", ["Year"]]
PER = ["1 Before 1900", "2 1900 to 1949", "3 1950 to 1974", "4 1975 to 1999", "5 2000 to 2009", "6 2010 to 2019", "7 Since 2020"]


def pages(clean):
    d = pd.read_csv(clean / "whales.csv", low_memory=False)
    p = d[d.Part == "Place"]
    n = p.groupby("Whale").N_count.sum().sort_values(ascending=False)
    grp = {w: c for w, c in p.groupby("Whale").Group.first().map(G).items()}
    top, few = list(n.index[:24]), list(n.index[-14:])
    col = ["Whale", {w: grp[w] for w in top + few}]
    big = ["Humpback whale", "Fin whale", "Common minke whale", "Sperm whale", "Blue whale", "Killer whale", "North Atlantic right whale", "Grey whale", "Bowhead whale", "Harbour porpoise", "Common bottlenose dolphin", "Beluga"]
    rows = lambda t, m="Records", **k: ch("clusteredBarChart", "Group", m, t, colors=["Group", G], units=1, **k)
    risk = list(p[p.Red_list.str[0].isin(["1", "2", "3"])].groupby("Whale").N_count.sum().index)
    return [
        dict(key="overview", tab="Map", kpi=["Records", "Species", "Squares of the sea", "First year", "Share since 2010"], prec=["Share since 2010"], rows=[
            [1, [[2.5, wmap("Who was recorded most: a dot for each square of four degrees, coloured by the leading group", "Cell", G, ranges=[[-180, 180], [-80, 88]]) | dict(series="Cell_group", filter=PLACE)], [1, rows("Records by group")]]]]),
        dict(key="species", tab="Species", rows=[
            [1, [[1, ch("clusteredBarChart", "Whale", "Records", "The most recorded, coloured by group", filter=["Whale", top], colors=col, units=1)],
                 [1, [ch("clusteredBarChart", "Whale", "Squares of the sea", "Seen in the most squares: the wanderers", filter=["Whale", list(p.groupby("Whale").Cell.nunique().nlargest(12).index)], colors=["Whale", grp], units=1), ch("clusteredBarChart", "Whale", "Records", "The least recorded", filter=["Whale", few], colors=col, units=1)]]]]]),
        dict(key="time", tab="Years", title="Two centuries of records", rows=[
            [1.1, [[1, ch("columnChart", "Decade", "Records with a year", "Records by decade: first the whalers, then the watchers", series="Group", filter=YEAR, colors=["Group", G], years=[1840, 2020], labels=False)]]],
            [1, [[1, heat("Whale", "Period", "Records with a year", "Records by period: counts follow the work of people, not only the number of whales", [12, 7], filter=["Whale", big], also=YEAR, first=170, size=9)]]]]),
        dict(key="zones", tab="Waters", title="From the Arctic to the Antarctic", rows=[
            [1, [[1, heat("Group", "Zone", "Share of the group", "Where each group is recorded: share of its records by latitude", [8, 8], filter=PLACE, first=170, size=10)]]],
            [1, [[1, ch("clusteredColumnChart", "Zone", "Records", "Records by latitude", filter=PLACE, colors=["Zone", Z], sort=["c", "Zone", "Ascending"], units=1)], [1, ch("clusteredColumnChart", "Zone", "Species", "Species by latitude", filter=PLACE, colors=["Zone", Z], sort=["c", "Zone", "Ascending"], units=1)]]]]),
        dict(key="risk", tab="At risk", title="Species at risk", rows=[
            [1, [[1.5, rank(["Whale", "Latin", "Red_list"], ["Records", "Squares of the sea", "Last year"], "Records", "Species in a threatened class, fewest records first", asc=True, filter=["Whale", risk])],
                 [1, [ch("clusteredColumnChart", "Red_list", "Species", "Species by class", colors=["Red_list", RED], units=1), rows("Threatened species by group", m="Threatened species")]]]]]),
    ]


R = '{T}[Part] = "Place"'
P = {"WhalesAndDolphins": dict(csv="whales.csv", pages=pages, title="Whales and dolphins: 2.4 million records", style="pod", rows="Count rows", dims="Group,Whale,Family,Teeth,Red_list,Zone,Period,Part",
    about="Records of 94 species of whales, dolphins and porpoises in OBIS, the Ocean Biodiversity Information System of UNESCO: sightings, sounds, satellite tags, strandings and old catches of whalers. A record is not an animal: a tagged whale can give thousands of records, and a square with many dots is a square where people looked, near coasts, along survey lines and on whaling grounds. So the numbers cannot be read as how many whales there are or as growth of the population. This report uses only counts: records by species and square of about 1.4 degrees (2,441,556) and records by species and year (2,369,386, those with a year). The two counts cannot be crossed: filters of year do not change the map. The map joins the squares into squares of four degrees and shows the group with the most records in each. A few squares lie on land because of wrong or rounded positions. The English names were added by the author of the report; the threatened classes are those of the IUCN Red List as OBIS gives them.",
    source="OBIS (2026) Ocean Biodiversity Information System, Intergovernmental Oceanographic Commission of UNESCO, obis.org, API v3 (checklist, statistics by year, occurrence grid), retrieved on 23 December 2026. The records come from 1,448 datasets of many providers, each with its own licence (CC0, CC BY or CC BY-NC); only counts are used here. Prepared: English names, groups, zones and periods added.",
    m=[f"Records=CALCULATE(SUM({{T}}[N_count]), KEEPFILTERS({R}))|#,0", "Records with a year=CALCULATE(SUM({T}[N_count]), KEEPFILTERS({T}[Part] = \"Year\"))|#,0", "Species=DISTINCTCOUNT({T}[Latin])|0", f"Squares of the sea=CALCULATE(DISTINCTCOUNT({{T}}[Cell]), KEEPFILTERS({R}))|#,0",
       "First year=CALCULATE(MIN({T}[Year_seen]), {T}[Year_seen] > 0)|0", "Last year=MAX({T}[Year_seen])|0", 'Share since 2010=DIVIDE(CALCULATE(SUM({T}[N_count]), KEEPFILTERS({T}[Year_seen] >= 2010)), CALCULATE(SUM({T}[N_count]), KEEPFILTERS({T}[Part] = "Year")))|0.0%',
       'Threatened species=CALCULATE(DISTINCTCOUNT({T}[Latin]), KEEPFILTERS({T}[Red_list] IN {"1 Critically endangered", "2 Endangered", "3 Vulnerable"}))|0',
       f"Share of the group=DIVIDE(CALCULATE(SUM({{T}}[N_count]), KEEPFILTERS({R})), CALCULATE(SUM({{T}}[N_count]), {R}, ALL({{T}}[Zone])))|0%",
       "Longitude=AVERAGE({T}[Cell_lon])|0.0", "Latitude=AVERAGE({T}[Cell_lat])|0.0"])}
