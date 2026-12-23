"""Round 20: sharks of the world, counts of OBIS records."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank, wmap

L = dict(labels=False)
G = {"Carpet sharks": "#4CB8FF", "Catsharks": "#FF5D73", "Dogfish and lanternsharks": "#FFC83D", "Hammerheads": "#34E0C2", "Horn, cow and angel sharks": "#B78CFF", "Houndsharks": "#FF8A3D", "Mackerel sharks": "#A6E84B", "Requiem sharks": "#FF86C8"}
RICH = {"1 One": "#2F6E9E", "2 2 to 4": "#4CB8FF", "3 5 to 9": "#34E0C2", "4 10 to 19": "#A6E84B", "5 20 to 39": "#FFC83D", "6 40 and more": "#FF5D73"}
RED = {"1 Critically endangered": "#FF5D73", "2 Endangered": "#FF8A3D", "3 Vulnerable": "#FFC83D", "4 No threatened class given": "#3E86AD"}
DEEP = {"1 0 to 20 m": "#8FF0E0", "2 20 to 50 m": "#34E0C2", "3 50 to 100 m": "#4CB8FF", "4 100 to 200 m": "#7F9BFF", "5 200 to 500 m": "#B78CFF", "6 500 to 1,000 m": "#FF86C8", "7 Over 1,000 m": "#FF5D73"}
WARM = {"1 Under 5 C": "#B78CFF", "2 5 to 10 C": "#4CB8FF", "3 10 to 15 C": "#34E0C2", "4 15 to 20 C": "#A6E84B", "5 20 to 25 C": "#FFC83D", "6 Over 25 C": "#FF5D73"}
STAR = {"Great white shark": "#FF5D73", "Whale shark": "#4CB8FF", "Tiger shark": "#FFC83D", "Basking shark": "#A6E84B", "Greenland shark": "#B78CFF", "Great hammerhead": "#FF86C8"}
PLACE, YEAR, DEPTH, WATER = (["Part", [q]] for q in ("Place", "Year", "Depth", "Water"))


def pages(clean):
    d = pd.read_csv(clean / "sharks.csv", low_memory=False)
    p = d[d.Part == "Place"]
    n = p.groupby("Shark").N_count.sum().sort_values(ascending=False)
    grp = p.drop_duplicates("Shark").set_index("Shark").Group.map(G).to_dict()
    pick = lambda s: ["Shark", {k: grp[k] for k in s}]
    top = list(n.index[:15])
    wide = list(p.groupby("Shark").Cell.nunique().nlargest(9).index)
    cr = list(p[p.Red_list.str[0] == "1"].groupby("Shark").N_count.sum().index)
    dd = d[d.Part == "Depth"]
    order = ["Whale shark", "Great white shark", "Bull shark", "Tiger shark", "Great hammerhead", "Blue shark", "Shortfin mako", "Basking shark", "Spiny dogfish", "Greenland shark", "Kitefin shark", "Velvet belly lanternshark", "Frilled shark", "Portuguese dogfish"]
    assert set(order) <= set(dd.Shark)
    return [
        dict(key="overview", tab="Hot spots", kpi=["Records", "Species", "Threatened species", "Most species in one square", "First year"], rows=[
            [1, [[2.1, wmap("How many kinds of shark were recorded in each square of four degrees: the hot spots are off Australia", "Richness", RICH, ranges=[[-180, 180], [-65, 82]], filter=PLACE)], [1, [ch("clusteredBarChart", "Group", "Species", "Species by group", colors=["Group", G], units=1), ch("clusteredBarChart", "Group", "Records", "Records by group", colors=["Group", G], units=1000)]]]]]),
        dict(key="stars", tab="Famous sharks", rows=[
            [1, [[2.1, wmap("Six famous sharks: where each one was recorded (where dots overlap, one hides the others)", "Shark", STAR, ranges=[[-180, 180], [-65, 82]], filter=["Shark", list(STAR)], also=PLACE)],
                 [1, [ch("clusteredBarChart", "Shark", "Records", "The fifteen most recorded", filter=["Shark", top], colors=pick(top), units=1000), ch("clusteredBarChart", "Shark", "Squares of the sea", "The widest wanderers: in how many squares", filter=["Shark", wide], colors=pick(wide), units=1)]]]]]),
        dict(key="depth", tab="How deep", title="How deep and how warm", rows=[
            [1.25, [[1.5, heat("Shark", "Depth_band", "Share by depth", "Share of the records by depth given (for sharks of the open sea often that of the sea floor)", [14, 7], first=170, filter=["Shark", order], also=DEPTH, size=9)], [1, ch("clusteredColumnChart", "Depth_band", "Species", "Species recorded at each depth: most between 200 and 500 m", filter=DEPTH, colors=["Depth_band", DEEP], sort=["c", "Depth_band", "Ascending"], units=1)]]],
            [1, [[1.5, ch("hundredPercentStackedBarChart", "Group", "Records by water", "The water they like: records by surface temperature", series="Water_band", filter=WATER, colors=["Water_band", WARM], **L)], [1, ch("hundredPercentStackedBarChart", "Group", "Records by depth", "Records by depth", series="Depth_band", filter=DEPTH, colors=["Depth_band", DEEP], **L)]]]]),
        dict(key="risk", tab="At risk", title="Sharks at risk", rows=[
            [1, [[1.4, rank(["Shark", "Latin", "Group"], ["Records", "Squares of the sea", "Last year"], "Records", "The 33 critically endangered species, the rarest records first", asc=True, filter=["Shark", cr])],
                 [1, [ch("clusteredBarChart", "Group", "Share threatened", "Share of the species in a threatened class", colors=["Group", G]), ch("barChart", "Group", "Species", "Species by class", series="Red_list", colors=["Red_list", RED], **L)]]]]]),
        dict(key="time", tab="Years", rows=[
            [1.1, [[1, ch("columnChart", "Year_seen", "Records with a year", "Records by year since 1950, by group", series="Group", filter=YEAR, colors=["Group", G], years=[1950, 2026], **L)]]],
            [1, [[1, ch("hundredPercentStackedColumnChart", "Decade", "Records with a year", "The mix of each decade", series="Group", filter=YEAR, colors=["Group", G], years=[1950, 2020], **L)], [1, ch("columnChart", "Decade", "Species", "Species recorded in each decade", filter=YEAR, years=[1900, 2020], units=1)]]]]),
    ]


R = '{T}[Part] = "Place"'
part = lambda q: f'CALCULATE(SUM({{T}}[N_count]), KEEPFILTERS({{T}}[Part] = "{q}"))'
P = {"Sharks": dict(csv="sharks.csv", pages=pages, title="Sharks: 3.2 million records of 525 species", style="reefshark", rows="Count rows", dims="Group,Shark,Latin,Red_list,Richness,Depth_band,Water_band,Part",
    about="Records of 525 species of sharks in OBIS, the Ocean Biodiversity Information System of UNESCO: catches of research ships and fishing boats, sightings of divers, museum specimens and signals of electronic tags. A record is not a shark: one tagged animal can give thousands of records, and 98% of those of the bull shark come from machines. The map shows where people looked as much as where sharks live; Australia, Europe and North America are studied far better than Africa or the open sea. Rays and skates are not here. The report uses only counts, in four separate sets: by square of the sea (3,159,719), by year (3,058,816, those with a date), by depth (1,883,223, those with a depth under 5,000 m) and by surface temperature of the water. The sets cannot be crossed: a choice of year does not change the map. The depth is what the record gives and is sometimes the depth of the sea floor and not of the shark. Classes of threat are those of the IUCN Red List as OBIS gives them; species with no class of threat include safe ones, ones near to it and ones not assessed, and the class can be older than the newest Red List. English names of about 140 species were added for this report, the others keep the Latin name; the eight groups join families and orders. A few squares lie on land because of rounded or wrong positions.",
    source="OBIS (2026) Ocean Biodiversity Information System, Intergovernmental Oceanographic Commission of UNESCO, obis.org, API v3 (checklist, statistics by year and environment, occurrence grid), taxon Selachii, retrieved on 23 December 2026. The records come from 947 datasets of many providers, each with its own licence (CC0, CC BY or CC BY-NC); only counts are used here. Prepared: English names, groups, squares of four degrees, bands of depth and temperature.",
    m=["Records=" + part("Place") + "|#,0", "Records with a year=" + part("Year") + "|#,0", "Records by depth=" + part("Depth") + "|#,0", "Records by water=" + part("Water") + "|#,0", "Species=DISTINCTCOUNT({T}[Latin])|0",
       'Threatened species=CALCULATE(DISTINCTCOUNT({T}[Latin]), KEEPFILTERS({T}[Red_list] IN {"1 Critically endangered", "2 Endangered", "3 Vulnerable"}))|0',
       'Share threatened=DIVIDE(CALCULATE(DISTINCTCOUNT({T}[Latin]), KEEPFILTERS({T}[Red_list] IN {"1 Critically endangered", "2 Endangered", "3 Vulnerable"})), DISTINCTCOUNT({T}[Latin]))|0%',
       f"Squares of the sea=CALCULATE(DISTINCTCOUNT({{T}}[Cell]), KEEPFILTERS({R}))|#,0", f"Most species in one square=MAXX(CALCULATETABLE(VALUES({{T}}[Cell]), KEEPFILTERS({R})), CALCULATE(DISTINCTCOUNT({{T}}[Latin])))|0",
       "First year=CALCULATE(MIN({T}[Year_seen]), {T}[Year_seen] > 0)|0", "Last year=MAX({T}[Year_seen])|0", 'Share by depth=DIVIDE(' + part("Depth") + ', CALCULATE(SUM({T}[N_count]), {T}[Part] = "Depth", ALL({T}[Depth_band])))|0%',
       "Longitude=AVERAGE({T}[Cell_lon])|0.0", "Latitude=AVERAGE({T}[Cell_lat])|0.0"])}
