"""Round 21: wild orchids of Europe, counts of GBIF records."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

GEN = {"Marsh orchids": "#B5179E", "Orchis": "#7B2CBF", "Bee orchids": "#E8710A", "Helleborines": "#2A9D6F", "Twayblades": "#8DB600", "Pyramidal orchids": "#F0569B", "Fragrant orchids": "#D62839", "White helleborines": "#F2B705", "Butterfly orchids": "#1EA7C5", "Lizard orchids": "#4361EE", "Other genera": "#9A8FA6"}
MC = ["#5B8DEF", "#7A6FE0", "#3FB6C9", "#2A9D6F", "#8DB600", "#F2B705", "#E8710A", "#D62839", "#B5179E", "#7B2CBF", "#4361EE", "#5C6B8A"]
MO = {f"{i + 1:02d} {m}": c for i, (m, c) in enumerate(zip("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), MC))}
RICH = {"1 One": "#C9BBD6", "2 2 to 5": "#8FC7E8", "3 6 to 15": "#3FA796", "4 16 to 25": "#F2B705", "5 26 to 35": "#E8710A", "6 36 or more": "#C2185B"}
BEE = {"1 One kind": "#8FC7E8", "2 2 kinds": "#3FA796", "3 3 to 4 kinds": "#F2B705", "4 5 to 7 kinds": "#E8710A", "5 8 or more": "#8E1B5A"}
PAL = ["#E8710A", "#B5179E", "#2A9D6F", "#4361EE", "#F2B705", "#D62839", "#1EA7C5", "#7B2CBF", "#8DB600", "#F0569B", "#5C4B6B", "#A0693A"]
GC, GM, GY, SC, SM, SY, SP, SQ, LA = (["Part", [q]] for q in ("Genus, country", "Genus, month", "Genus, year", "Species, country", "Species, month", "Species, year", "Species", "Square", "Latitude"))
L = dict(labels=False)
EUROPE = [[-26, 46], [34, 72]]


def day(cols, m, bar, title, **k):
    """A rank with a second filter."""
    also = k.pop("also")
    return dict(rank(cols, m, bar, title, **k), also=also)


def pages(clean):
    d = pd.read_csv(clean / "orchids.csv", keep_default_na=False, low_memory=False)
    part = lambda p: d[d.Part == p[1][0]]
    s = part(SP).copy()
    s["Middle_day"] = s.Middle_day.astype(int)
    c = part(GC).groupby("Country").N_count.sum().drop("Not clear", errors="ignore").sort_values(ascending=False)
    lands = list(c.index[:16])
    cc = {k: PAL[i % 12] for i, k in enumerate(lands)}
    big = s[s.N_count >= 5000].sort_values("Middle_day")
    early, late = list(big.Species[:12]), list(big.Species[-12:])
    top = list(s.sort_values("N_count", ascending=False).Species[:24])
    bee = s[s.Genus.eq("Bee orchids")].sort_values("N_count", ascending=False)
    bees, bc = list(bee.Species[:14]), {k: PAL[i % 12] for i, k in enumerate(bee.Species[:14])}
    la = part(LA)
    n = la[la.Species.ne("All orchids")].groupby("Species").Lat_band.nunique()
    want = [x for x in top if n.get(x, 0) >= 5][:5]
    lc = {"All orchids": "#5C4B6B", **dict(zip(want, PAL))}
    g = ["Genus", GEN]
    return [
        dict(key="overview", tab="Meadow", kpi=["Records (million)", "Species with 500 records", "Countries", "Share from France", "Share of May and June"], prec=["Records (million)"], rows=[
            [1, [[1.35, dict(kind="map", cell="Square", m=["Longitude", "Latitude"], series="Species_band", title="How many kinds of orchids were recorded: a dot is a square of one degree", ranges=EUROPE, filter=SQ, colors=RICH)],
                 [1, [ch("clusteredBarChart", "Genus", "Records", "Records by genus", filter=GC, colors=g, units=1000), ch("columnChart", "Month_name", "Records by month", "The season of each genus", series="Genus", filter=GM, colors=g, **L)]]]]]),
        dict(key="calendar", tab="Calendar", title="The flowering calendar", rows=[
            [1, [[1.45, heat("Species", "Month_name", "Share of its year", "Each month's share of the records of a species: the 24 most recorded", [24, 12], first=170, filter=["Species", top], also=SM, size=9)],
                 [1, [day(["Species", "Median_date"], ["Middle day of the year"], "Middle day of the year", "The first of the year, by the middle date (species with 5,000 records or more)", filter=["Species", early], also=SP, asc=True),
                      day(["Species", "Median_date"], ["Middle day of the year"], "Middle day of the year", "The last of the year (species with 5,000 records or more)", filter=["Species", late], also=SP)]]]]]),
        dict(key="north", tab="North", title="From south to north", rows=[
            [1, [[1.35, dict(kind="bubble", cat="Species", m=["Average latitude", "Middle day of the year", "Records of the species"], series="Genus", title="The 40 most recorded species: right = recorded further north, high = found later in the year (day 152 = 1 June)", filter=["Species", list(s.sort_values("N_count", ascending=False).Species[:40])], also=SP)],
                 [1, [ch("lineChart", "Lat_band", "Middle day of the year", "Spring moves north: middle day by latitude (44 to 48 N has the Alps)", series="Species", filter=["Species", list(lc)], also=LA, colors=["Species", lc], sort=["c", "Lat_band", "Ascending"], **L),
                      ch("clusteredBarChart", "Species", "Squares with the species", "The most widespread: squares of one degree with three records or more", filter=["Species", list(s.sort_values("Squares_n", key=lambda q: q.astype(int), ascending=False).Species[:12])], also=SP, colors=["Species", {r.Species: GEN[r.Genus] for r in s.itertuples()}], units=1)]]]]]),
        dict(key="bees", tab="Bee orchids", title="Bee orchids: flowers dressed as insects", rows=[
            [1, [[1.2, dict(kind="map", cell="Square", m=["Longitude", "Latitude"], series="Bee_band", title="Kinds of bee orchids (Ophrys) in each square of one degree", ranges=EUROPE, filter=["Bee_band", list(BEE)], also=SQ, colors=BEE)],
                 [1, [ch("clusteredBarChart", "Species", "Records of the species", "The bee orchids by records", filter=["Species", bees], also=SP, colors=["Species", bc], units=1),
                      heat("Species", "Month_name", "Share of its year", "When they are found", [9, 6], first=140, filter=["Species", bees[:9]], also=["Month_name", ["02 Feb", "03 Mar", "04 Apr", "05 May", "06 Jun", "07 Jul"]], size=9)]]]]]),
        dict(key="countries", tab="Countries", title="Countries and years", rows=[
            [1.15, [[1, ch("clusteredBarChart", "Country", "Records", "Records show where people look and share their data", filter=["Country", lands], also=GC, colors=["Country", cc], units=1000)],
                    [1.2, ch("hundredPercentStackedBarChart", "Country", "Records", "The mix of genera in each country", series="Genus", filter=["Country", lands], also=GC, colors=g, **L)]]],
            [1, [[1, ch("columnChart", "Year_no", "Records by year", "Records in each year", series="Genus", filter=GY, colors=g, years=[1990, 2026], **L)]]]]),
    ]


def part(p, more=""):
    return f'CALCULATE(SUM({{T}}[N_count]), KEEPFILTERS({{T}}[Part] = "{p}"){more})'


Y, M, Q = part("Genus, country"), part("Genus, month"), part("Species, month")
P = {"OrchidsEurope": dict(csv="orchids.csv", pages=pages, title="Wild orchids of Europe: 4.5 million records", style="orchid", rows="Count rows", dims="Genus,Species,Latin,Country,Month_name,Peak_month,Lat_band,Species_band,Part",
    about="Records of wild orchids (the family Orchidaceae) in Europe from 1990 to 2026 in GBIF, the open store of nature observations, only those under the licences CC0 and CC BY. A record is one report of a species at a place and time, not one plant, and reports that a species was looked for and not found are left out. The numbers follow the people who look and the countries that share: half of the records come from France, so neither the countries nor the years should be read as numbers of orchids, and countries whose records carry other licences look poorer than they are. A few garden plants and wrong places may remain. The groups are genera under short names: marsh orchids Dactylorhiza, bee orchids Ophrys, helleborines Epipactis, white helleborines Cephalanthera, twayblades Neottia, pyramidal orchids Anacamptis, fragrant orchids Gymnadenia, butterfly orchids Platanthera, lizard orchids Himantoglossum, and Orchis. The report shows one by one the 102 species with 500 records or more; the names of species follow GBIF, which joins many of the small kinds of bee orchids that other authors keep apart. The months and the middle day of the year (the day by which half of the records of a species were made) say when orchids are found, mostly in flower, but some are also recorded by their leaves or fruits. For them two kinds of dates are left out: 1 January, which often stands for a year without a day, and one large French data set in which day and month are exchanged in many records. On the maps a dot is a square of one degree of latitude and longitude, about 111 km high and 35 to 90 km wide, on purpose: exact places of rare orchids are not shown. A species counts in a square from three records. Average latitude is the average over the records, so it also leans towards the countries with the most records. The source was asked for counts only, and species by country, by month and by year are separate counts, so a choice of a month does not change the charts of countries, and the other way round. English names come from GBIF, 14 were set by hand, and a species without one keeps its Latin name.", source="GBIF.org occurrence search (https://www.gbif.org), counts retrieved on 23 December 2026 through the GBIF API: family Orchidaceae, continent Europe, years 1990 to 2026, status present, licences CC0 1.0 and CC BY 4.0, without living collections. The records come from many data publishers, listed at GBIF. Prepared: counts joined into one table, English names, squares of one degree, middle day of the year.",
    m=[f"Records={Y}|#,0", "Records by year=" + part("Genus, year") + "|#,0", f"Records (million)=DIVIDE({Y}, 1000000)|0.0", 'Species with 500 records=CALCULATE(DISTINCTCOUNT({T}[Latin]), KEEPFILTERS({T}[Part] = "Species"))|0',
       'Countries=CALCULATE(DISTINCTCOUNT({T}[Country]), KEEPFILTERS({T}[Part] = "Genus, country"), KEEPFILTERS({T}[Country] <> "Not clear"))|0', "Share from France=DIVIDE(" + part("Genus, country", ', KEEPFILTERS({T}[Country] = "France")') + f", {Y})|0%",
       f"Records by month={M}|#,0", "Share of May and June=DIVIDE(" + part("Genus, month", ', KEEPFILTERS({T}[Month_name] IN {"05 May", "06 Jun"})') + f", {M})|0%", "Records of the species=" + part("Species") + "|#,0",
       f"Share of its year=DIVIDE({Q}, " + part("Species, month", ", REMOVEFILTERS({T}[Month_name])") + ")|0%", "Middle day of the year=AVERAGE({T}[Middle_day])|0", "Average latitude=AVERAGE({T}[Mean_lat])|0.0", "Squares with the species=SUM({T}[Squares_n])|#,0",
       "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"])}
