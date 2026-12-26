"""Round 22: the register of monuments of Poland."""
import pandas as pd
from pages1 import ch
from pages2 import heat, wmap

K = {"Houses": "#C8452F", "Churches and shrines": "#3F6FB5", "Parks and gardens": "#5E9E3A", "Palaces and manors": "#E8A317", "Farm buildings": "#8C5A2B", "Public buildings and other": "#1FA3C4", "Cemeteries and tombs": "#7B5AA6", "Surroundings and walls": "#A9A08F", "Industry and transport": "#4F5B66",
     "Castles and forts": "#B5477D", "Towns and streets": "#E27A3F"}
CEN = dict(zip(("13th or before", "14th", "15th", "16th", "17th", "18th", "19th", "20th or after"), ("#7B5AA6", "#3F6FB5", "#1FA3C4", "#2E8B7A", "#7A9A2E", "#E8A317", "#E27A3F", "#C8452F")))
M = {"Brick": "#C8452F", "Stone": "#8794A0", "Wood": "#8C5A2B", "Timber frame": "#E8A317", "Concrete": "#3F6FB5", "Metal": "#7B5AA6", "Earth": "#7A9A2E"}
WOOD = {"Mostly brick and stone": "#E6A08E", "Wood, a fifth to a half": "#B98A4E", "Wood, a half or more": "#4E6B1F", "Timber frame, a fifth or more": "#3F6FB5"}
F = {"Roman Catholic": "#E8A317", "Protestant": "#3F6FB5", "First World War": "#C8452F", "Jewish": "#1FA3C4", "Greek Catholic": "#2E8B7A", "Second World War": "#8C5A2B", "Orthodox": "#7B5AA6"}
PER = dict(zip(("1 Before the war", "2 1946 to 1959", "3 1960s", "4 1970s", "5 1980s", "6 1990s", "7 2000s", "8 2010s", "9 2020 to 2026"), ("#7B5AA6", "#3F6FB5", "#1FA3C4", "#2E8B7A", "#7A9A2E", "#E8A317", "#E27A3F", "#C8452F", "#B5477D")))
STY = {"Gothic": "#3F6FB5", "Renaissance": "#2E8B7A", "Baroque": "#E8A317", "Classicist": "#1FA3C4", "Gothic Revival": "#7B5AA6", "Eclectic": "#B5477D", "Modernist": "#4F5B66", "Folk": "#8C5A2B", "Art Nouveau": "#7A9A2E", "Neoclassical": "#C8452F", "Renaissance Revival": "#E27A3F", "Baroque Revival": "#D9B44A"}
POL = [[14.0, 24.4], [48.9, 54.95]]
MON = ["Part", ["Monument"]]
L = dict(labels=False)
up = lambda c: ["c", c, "Ascending"]


def pages(clean):
    d = pd.read_csv(clean / "monuments.csv", keep_default_na=False, low_memory=False)
    voi = {v: ("#C8452F", "#E8A317", "#2E8B7A", "#3F6FB5", "#B5477D", "#7A9A2E", "#7B5AA6", "#1FA3C4")[i % 8] for i, v in enumerate(d[d.Part == "Monument"].Voivodeship.value_counts().index)}
    towns = list(d[d.Part == "Monument"].Town.value_counts().index[:12])
    return [
        dict(key="overview", tab="Map", kpi=["Monuments", "Churches", "Palaces and manor houses", "Town houses and dwellings", "Made of wood"], rows=[
            [1, [[1.25, wmap("One dot for each municipality, coloured by its most common kind of monument", "Leading_kind", {k: v for k, v in K.items()}, POL) | dict(filter=["Part", ["Municipality"]])],
                 [1, [ch("clusteredBarChart", "Kind", "Monuments", "Monuments by kind", filter=["Kind", list(K)], colors=["Kind", K], units=1), ch("clusteredBarChart", "Town", "Monuments", "Towns with the most monuments", filter=["Town", towns[:9]], colors=["Town", {t: list(K.values())[i % 11] for i, t in enumerate(towns)}], units=1)]]]]]),
        dict(key="centuries", tab="Centuries", title="When they were built", rows=[
            [1, [[1, ch("clusteredColumnChart", "Century", "Monuments", "Most are from the 19th century (century in which building began)", filter=["Century", list(CEN)], colors=["Century", CEN], units=1, sort=up("Century"))],
                 [1.2, ch("clusteredColumnChart", "Build_decade", "Monuments", "By decade, if the year is known: a peak around 1900, little after 1940", years=[1775, 1975], filter=MON, **L)]]],
            [1.25, [[1, heat("Kind", "Century", "Share of the kind", "Each kind by century: share of the monuments with a known century", [11, 8], filter=["Century", list(CEN)], also=["Kind", list(K)], size=10, first=205)]]]]),
        dict(key="materials", tab="Materials", title="Brick, wood and timber frame", rows=[
            [1, [[1.25, wmap("Where the wood is: municipalities by what their monuments are made of", "Wood_band", WOOD, POL) | dict(filter=["Wood_band", list(WOOD)])],
                 [0.85, ch("hundredPercentStackedBarChart", "Voivodeship", "Monuments", "Material by voivodeship, if known", series="Material", filter=["Material", list(M)], colors=["Material", M], **L)],
                 [0.7, ch("clusteredBarChart", "Building_style", "Monuments", "Building style, if the register names one", filter=["Building_style", list(STY)], colors=["Building_style", STY], units=1)]]]]),
        dict(key="cemeteries", tab="Cemeteries", title="Cemeteries tell who lived here", rows=[
            [1, [[1.6, heat("Voivodeship", "Cemetery", "Cemeteries", "Cemeteries in the register by kind and voivodeship", [16, 7], filter=["Cemetery", list(F)], size=9, first=130)],
                 [1, [ch("clusteredBarChart", "Cemetery", "Cemeteries", "Cemeteries by kind", filter=["Cemetery", list(F)], colors=["Cemetery", F], units=1),
                      ch("hundredPercentStackedColumnChart", "Entry_period", "Cemeteries", "Kinds of cemeteries by the time they were entered", series="Cemetery", filter=["Cemetery", list(F)], also=["Entry_period", list(PER)[1:]], colors=["Cemetery", F], sort=up("Entry_period"), **L)]]]]]),
        dict(key="register", tab="Register", title="How the register grew", rows=[
            [1, [[1.6, ch("columnChart", "Entry_year", "Monuments", "New monuments by year of entry (2026 to the end of September)", filter=MON, years=[1928, 2027], **L)], [1, ch("clusteredBarChart", "Voivodeship", "Monuments", "Monuments by voivodeship", filter=["Voivodeship", list(voi)], colors=["Voivodeship", voi], units=1)]]],
            [1, [[1, heat("Kind", "Entry_period", "Share of the entries", "What was protected when: share of the entries of the period", [11, 9], filter=["Entry_period", list(PER)], also=["Kind", list(K)], size=10, first=205)]]]]),
    ]


Q = '{T}[Part] = "Monument"'
C = lambda *f: "CALCULATE(SUM({T}[Monuments_n]), KEEPFILTERS(" + Q + ")" + "".join(f", KEEPFILTERS({k})" for k in f) + ")"
P = {"MonumentsPoland": dict(csv="monuments.csv", pages=pages, title="Monuments of Poland: 81,279 in the register", style="kamienica", rows="Sum rows", dims="Kind,Monument_type,Voivodeship,Century,Material,Building_style,Cemetery,Entry_period,Town,Part",
    about="Everything that stands in the Polish register of immovable monuments, in the file of the National Institute of Cultural Heritage of 2 October 2026: 81,279 entries. One entry can be a single building, a wall, a park or a whole town layout, and a manor can have separate entries for the house, the park and the barn, so the number of entries is not a number of buildings. Monuments that are only in the lists of municipalities, movable objects and archaeological sites are not here. The register gives 546 functions; the author joined them into 11 kinds with word rules and translated the most common ones. The century is the one in which building began, read from the date text of the register: a building from 1890 to 1905 counts as 19th, the year 1900 is 19th too. For 6,630 entries no century is given. The decades use only entries with one year or a span of up to ten years, and round years such as 1900 and 1910 are often estimates. The material is missing or unclear for 22,302 entries, the building style for most of them. The date of entry is the one in the file; two entries with the year 1900 are treated as unknown. The maps have one dot for each municipality with monuments, town and countryside together, not the place of a monument; 0.6 percent of the entries are in municipalities without a position. No names, streets or house numbers are shown.",
    source="Rejestr zabytków nieruchomych (register of immovable monuments), Narodowy Instytut Dziedzictwa, https://dane.gov.pl/pl/dataset/1130, licence CC BY 4.0, file of 2 October 2026, retrieved on 24 December 2026. Positions of municipalities: Wikidata, CC0. Prepared: kinds, English names, centuries, decades and periods added; names, streets, house numbers and document numbers removed.",
    m=[f"Monuments={C()}|#,0", "Churches=" + C('{T}[Monument_type] = "Church"') + "|#,0", "Palaces and manor houses=" + C('{T}[Monument_type] IN {"Palace", "Manor house"}') + "|#,0", "Town houses and dwellings=" + C('{T}[Monument_type] IN {"Town house", "Dwelling house"}') + "|#,0",
       "Made of wood=" + C('{T}[Material] = "Wood"') + "|#,0", "Cemeteries=" + C('{T}[Cemetery] <> "Not a cemetery of these kinds"') + "|#,0",
       f"Share of the kind=DIVIDE({C()}, CALCULATE(SUM({{T}}[Monuments_n]), REMOVEFILTERS({{T}}[Century]), {Q}, {{T}}[Century] <> \"Not known\"))|0%",
       f"Share of the entries=DIVIDE({C()}, CALCULATE(SUM({{T}}[Monuments_n]), REMOVEFILTERS({{T}}[Kind]), {Q}))|0%",
       "Longitude=AVERAGE({T}[Cell_lon])|0.0", "Latitude=AVERAGE({T}[Cell_lat])|0.0"])}
