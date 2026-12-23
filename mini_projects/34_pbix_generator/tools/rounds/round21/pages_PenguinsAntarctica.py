"""Round 21: the penguin colonies of Antarctica."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

SP = {"Adélie": "#1F6FD0", "Chinstrap": "#E4572E", "Emperor": "#7A3DB8", "Gentoo": "#F2A100", "King": "#00937B", "Macaroni": "#D6337F"}
WHO = {**SP, "Two species or more": "#12B5B0", "(Coast)": "#C2D2DE"}
TREND = {"1 Lost more than half": "#D7263D", "2 Fell 10 to 50%": "#F58A4B", "3 Changed under 10%": "#93A6B5", "4 Grew 10 to 100%": "#4FB3E8", "5 More than doubled": "#1657B8"}
AREA = {"Antarctic Peninsula": "#E4572E", "Islands off the Peninsula": "#F2A100", "Ross Sea (Victoria Land)": "#1F6FD0", "East Antarctica": "#7A3DB8", "West Antarctica": "#00937B"}
METHOD = {"On the ground": "#1F6FD0", "Aircraft": "#E4572E", "Satellite": "#7A3DB8", "Ship": "#F2A100", "Photo from the ground": "#12B5B0", "Drone": "#D6337F", "Not known": "#93A6B5"}
KIND = {"Nests": "#1F6FD0", "Chicks": "#F2A100", "Adults": "#D6337F"}
ACC = {"1 Most exact": "#1657B8", "2 Good": "#4FB3E8", "3 Fair": "#F2C14E", "4 Rough": "#F58A4B", "5 Order of magnitude": "#D7263D"}
L = dict(labels=False)
ONE = lambda c: ["Colony", [c]]


def pages(clean):
    d = pd.read_csv(clean / "penguins.csv", keep_default_na=False, low_memory=False)
    t = d[d.Part.eq("Trend")].assign(c=lambda x: pd.to_numeric(x.Change_n))
    big = t[~t.Colony_species.isin(["Biscoe Point, Gentoo", "Brown Station, Gentoo"])].sort_values("c")
    low, high = list(big.Colony_species[:12]), list(big.Colony_species[-12:])
    paint = {r.Colony_species: SP[r.Species] for r in t.itertuples()}
    main = ["Adélie", "Chinstrap", "Gentoo"]
    line = lambda c, title, **k: ch("lineChart", "Season_start", "Nests in the season", title, series="Species", filter=ONE(c), also=["Part", ["Series"]], colors=["Species", SP], **{**L, **k})
    return [
        dict(key="overview", tab="Continent", kpi=["Places with penguins", "Counts", "Adélie colonies", "Emperor colonies", "Nests at Cape Adare in 2018"], prec=[], rows=[
            [1, [[1.35, dict(kind="map", cell="Cell", m=["Across (km)", "Up (km)"], series="Who", title="Penguins live on the edge: every place with a colony, the South Pole is in the middle (km)", ranges=[[-3600, 3600], [-2700, 2700]], colors=WHO, filter=["Part", ["Site", "Coast"]])],
                 [1, [ch("clusteredBarChart", "Species", "Colonies", "Colonies by species", filter=["Part", ["Colony"]], colors=["Species", SP], units=1), ch("columnChart", "Area", "Colonies", "Colonies by part of Antarctica and species", series="Species", filter=["Part", ["Colony"]], colors=["Species", SP], **L)]]]]]),
        dict(key="peninsula", tab="Peninsula", title="The crowded Peninsula", rows=[
            [1, [[1.25, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Who", title="Around the Antarctic Peninsula: a dot for each place with a colony", ranges=[[-70, -43], [-69, -60]], colors=WHO, filter=["Part", ["Site", "Coast near"]])],
                 [1, [heat("Region", "Species", "Colonies", "Colonies by region and species", [21, 6], filter=["Part", ["Colony"]], size=8, first=200)]]]]]),
        dict(key="change", tab="Change", title="Who wins and who loses", rows=[
            [1, [[1, ch("hundredPercentStackedBarChart", "Species", "Watched colonies", "Colonies watched for 15 years or more: how the nests changed", series="Trend", filter=["Species", main], also=["Part", ["Trend"]], colors=["Trend", TREND], **L)],
                 [1, heat("Species", "Area", "Watched colonies that grew", "Watched colonies where nests grew by over 10%", [3, 4], filter=["Species", main], also=["Part", ["Trend"]], size=11, first=90)]]],
            [1.5, [[1, ch("clusteredBarChart", "Colony_species", "Change of nests", "The deepest falls: last three counted seasons against the first three", filter=["Colony_species", low], colors=["Colony_species", paint], sort=["m", "Change of nests", "Ascending"])],
                   [1, ch("clusteredBarChart", "Colony_species", "Change of nests", "The strongest growth (two gentoo colonies that began near zero are left out)", filter=["Colony_species", high], colors=["Colony_species", paint], sort=["m", "Change of nests", "Descending"])]]]]),
        dict(key="watch", tab="Long watch", title="Colonies watched for decades: nests in the season", rows=[
            [1, [[1, line("Biscoe Point", "Biscoe Point: gentoos took over from Adélies", years=[1983, 2013])], [1, line("Litchfield Island", "Litchfield Island: the last Adélie nests were gone by 2007", years=[1978, 2009])], [1, line("Llano Point", "Llano Point: Adélies fell, gentoos rose, chinstraps nearly vanished", years=[1976, 2016])]]],
            [1, [[1, line("Petermann Island", "Petermann Island: the same exchange", years=[1981, 2021])], [1, line("Cape Adare", "Cape Adare in the Ross Sea: Adélies doubled", years=[1982, 2019])], [1, line("Point Geologie", "Point Geologie: emperors and Adélies side by side", years=[1978, 2018])]]]]),
        dict(key="counting", tab="Counting", title="How to count a penguin", rows=[
            [1, [[1.2, ch("columnChart", "Decade", "Counts", "Counts by decade and method", series="Method", filter=["Part", ["All counts"]], colors=["Method", METHOD], sort=["c", "Decade", "Ascending"], **L)], [1, ch("hundredPercentStackedBarChart", "Method", "Counts", "How exact each method is: class 1 is the best, 5 the roughest", series="Accuracy", filter=["Accuracy", list(ACC)], also=["Part", ["All counts"]], colors=["Accuracy", ACC], **L)]]],
            [1.1, [[1.2, rank(["Colony", "Species", "Accuracy"], ["Latest nests", "Counted in"], "Latest nests", "The largest colonies: nests at the latest count", filter=["Part", ["Latest"]])], [1, ch("columnChart", "Month_counted", "Counts", "Counts by month, where it is known: nests first, chicks later", series="Kind", filter=["Part", ["All counts"]], also=["Month_counted", ["1 Jul to Sep", "2 Oct", "3 Nov", "4 Dec", "5 Jan", "6 Feb", "7 Mar"]], colors=["Kind", KIND], sort=["c", "Month_counted", "Ascending"], **L)]]]]),
    ]


PT = lambda p: f'KEEPFILTERS({{T}}[Part] = "{p}")'
C = lambda p, *f: f'CALCULATE(COUNTROWS({{T}}), {", ".join([PT(p), *f])})'
Q = lambda c, v: f'KEEPFILTERS({{T}}[{c}] = "{v}")'
P = {"PenguinsAntarctica": dict(csv="penguins.csv", pages=pages, title="Penguins of Antarctica: 716 places, six species", style="iceberg", rows="Table rows", dims="Species,Area,Region,Colony,Kind,Method,Accuracy,Decade,Trend,Season_start,Part",
    about="", source="",
    m=[f"Places with penguins={C('Site')}|#,0", f"Counts={C('All counts')}|#,0", f"Colonies={C('Colony')}|#,0", f"Adélie colonies={C('Colony', Q('Species', 'Adélie'))}|0", f"Emperor colonies={C('Colony', Q('Species', 'Emperor'))}|0",
       f"Nests at Cape Adare in 2018=CALCULATE(MAX({{T}}[Nests_n]), {PT('Series')}, {Q('Colony', 'Cape Adare')}, KEEPFILTERS({{T}}[Season_start] = 2018))|#,0",
       f"Nests in the season=IF({C('Series')} = 1, CALCULATE(MAX({{T}}[Nests_n]), {PT('Series')}))|#,0", f"Latest nests=IF({C('Latest')} = 1, CALCULATE(MAX({{T}}[Latest_n]), {PT('Latest')}))|#,0", f"Counted in=IF({C('Latest')} = 1, CALCULATE(MAX({{T}}[Latest_season]), {PT('Latest')}))|0",
       f"Watched colonies={C('Trend')}|0", f"Watched colonies that grew=IF({C('Trend')} > 0, FORMAT({C('Trend', 'KEEPFILTERS({T}[Change_n] > 0.1)')} + 0, \"0\") & \" of \" & FORMAT({C('Trend')}, \"0\"))|@", f"Change of nests=IF({C('Trend')} = 1, CALCULATE(MAX({{T}}[Change_n]), {PT('Trend')}))|+0%;-0%;0%",
       "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0", "Across (km)=AVERAGE({T}[X])|#,0", "Up (km)=AVERAGE({T}[Y])|#,0"])}
P["PenguinsAntarctica"]["about"] = ("Counts of six species of penguins at breeding places south of 60 degrees south: 4,768 records of counts from the season of 1892 to February 2022 (160 of them found no birds, 18 have no number), collected from papers, reports and expeditions by the Antarctic Penguin Biogeography Project. There are 716 places where penguins were found at least once, and 906 colonies, when each species at a place counts as one. Nests, chicks and adult birds are three different counts and are never added together here. Nests of different years are not added either, so there is no total for the continent. A nest stands for a breeding pair. "
    "A season runs over the new year and carries the year in which it began: a count of January 2015 belongs to 2014. For 1,386 counts only the year is known, and it is used as given, so it can be one season off. If a colony was counted more than once in a season, the most exact count is used, and the median if several are equally exact. "
    "The pages Change and Long watch use only nests. A watched colony has 8 counted seasons or more over at least 15 years, and 100 nests or more at the start or the end; counts of the roughest class are left out of Change. The change compares the average of the last three counted seasons with the first three, and these years differ between colonies. There are 91 watched colonies. All but two lie on the Peninsula, on its islands or in the Ross Sea, so they do not speak for all colonies: the huge Adélie colonies on Heroina Island and Beagle Island, for example, were counted too seldom. "
    "The newest seasons have few counts. The word for exactness classes 1 and 5 follows the source, the words for 2 to 4 are ours. The dots of the coast only help to find the way. The change of a colony does not say why it changed.")
P["PenguinsAntarctica"]["source"] = ("Che-Castaldo, Humphries, Lynch and Van de Putte (2023), Antarctic Penguin Biogeography Project: Database of abundance and distribution for the Adélie, chinstrap, gentoo, emperor, macaroni, and king penguin south of 60 S, version 2.3, SCAR-AntOBIS, https://doi.org/10.48361/zftxkr, found through GBIF.org, retrieved on 23 December 2026, licence CC BY 4.0. Coast: Natural Earth, public domain. Prepared: seasons, one number for a colony and season, trends, areas and positions around the pole.")
