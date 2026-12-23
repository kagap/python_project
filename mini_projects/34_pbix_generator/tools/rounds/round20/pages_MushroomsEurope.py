"""Round 20: mushrooms of Europe, counts of GBIF records."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

L = dict(labels=False)
G = {"Boletes": "#B5651D", "Brittlegills and milkcaps": "#E63946", "Chanterelles and kin": "#F4A300", "Earthfans and tooth fungi": "#2A9D6F", "Fire brackets and crusts": "#8E4FD0", "Gilled mushrooms": "#E0558F", "Jelly fungi": "#2F86C9", "Other orders": "#9AA0A6", "Polypores": "#17A6A0"}
K = {"1 Loved in the kitchen": "#2A9D6F", "2 Poisonous": "#E63946"}
MC = ["#5B8DEF", "#7A6FE0", "#3FB6C9", "#2A9D6F", "#8CBF3F", "#C9C92B", "#F2C230", "#F4A300", "#E4572E", "#C62F3B", "#8E4FD0", "#4C6FB1"]
MO = {f"{i + 1:02d} {m}": c for i, (m, c) in enumerate(zip("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), MC))}
GM, GY, SC, SM, SY = (["Part", [q]] for q in ("Group, month", "Group, year", "Species, country", "Species, month", "Species, year"))
BASKET = {"Penny bun": "#B5651D", "Chanterelle": "#F4A300", "Parasol": "#8E4FD0", "Fly agaric": "#E63946", "Oyster mushroom": "#2F86C9"}


def pages(clean):
    d = pd.read_csv(clean / "mushrooms.csv", keep_default_na=False)
    s, sy, y = d[d.Part == SC[1][0]], d[d.Part == SY[1][0]], d[d.Part == GY[1][0]]
    n = sy.groupby("Mushroom").N_count.sum().sort_values(ascending=False)
    grp = s.drop_duplicates("Mushroom").set_index("Mushroom").Group.map(G).to_dict()
    top = list(n.index[:18])
    c = y.groupby("Country").N_count.sum().drop("Not clear", errors="ignore").sort_values(ascending=False)
    lands, cc = list(c.index[:16]), {k: MC[(i * 5 + 8) % 12] for i, k in enumerate(c.index)}
    kit = sy[sy.Kitchen.str[0].isin(["1", "2"])].groupby(["Mushroom", "Kitchen"]).N_count.sum().reset_index()
    fam = list(kit.Mushroom)
    cal = list(dict.fromkeys(top[:12] + ["Penny bun", "Chanterelle", "Parasol", "Death cap", "Oyster mushroom", "Turkeytail", "Jelly ear", "Velvet shank"]))
    cal = [q for q in cal if q in set(n.index)][:20]
    years = [1990, 2026]
    return [
        dict(key="overview", tab="Forest", kpi=["Records (million)", "Countries", "Share from August to October", "Share of gilled mushrooms", "Share since 2015"], prec=["Records (million)", "Share since 2015"], rows=[
            [1, [[1.25, ch("clusteredBarChart", "Mushroom", "Records of species", "The eighteen most recorded, coloured by group", filter=["Mushroom", top], also=SY, colors=["Mushroom", {k: grp[k] for k in top}], units=1)],
                 [1, [ch("clusteredBarChart", "Group", "Records", "Records by group", filter=GY, colors=["Group", G], units=1000), ch("clusteredColumnChart", "Month_name", "Records by month", "Records by month: September is the peak", filter=GM, colors=["Month_name", MO], **L)]]]]]),
        dict(key="calendar", tab="Calendar", title="The mushroom year", rows=[
            [1, [[1.5, heat("Mushroom", "Month_name", "Share of its year", "When they are found: each month's share of the records of a species", [len(cal), 12], first=160, filter=["Mushroom", cal], also=SM, size=9)],
                 [1, [ch("hundredPercentStackedColumnChart", "Month_name", "Records by month", "The mix of each month: crusts and brackets in winter, gills in autumn", series="Group", filter=GM, colors=["Group", G], **L), ch("clusteredColumnChart", "Peak_month", "Species shown", "The 600 most recorded species by their best month", filter=SM, colors=["Peak_month", MO], units=1)]]]]]),
        dict(key="countries", tab="Countries", rows=[
            [1, [[1, ch("clusteredBarChart", "Country", "Records", "Records show where people look", filter=["Country", lands], also=GY, colors=["Country", cc], units=1000)],
                 [1.5, [heat("Country", "Month_name", "Share of the year here", "The season starts in the north and ends in the south and west: share of the records by month", [12, 12], first=110, filter=["Country", lands[:12]], also=GM, size=9), ch("hundredPercentStackedBarChart", "Country", "Records", "The groups in each country", series="Group", filter=["Country", lands[:12]], also=GY, colors=["Group", G], **L)]]]]]),
        dict(key="kitchen", tab="Basket", title="The basket: loved and poisonous", rows=[
            [1.25, [[1.15, ch("barChart", "Mushroom", "Records of species", "Eight loved in the kitchen and eight poisonous ones", series="Kitchen", filter=["Mushroom", fam], also=SY, colors=["Kitchen", K], **L)], [1, ch("lineChart", "Month_name", "Share of its year", "Month by month: share of the records of each species", series="Mushroom", filter=["Mushroom", list(BASKET)], also=SM, colors=["Mushroom", BASKET], sort=["c", "Month_name", "Ascending"], **L)]]],
            [1, [[1, ch("lineChart", "Year_no", "Records of species", "Fly agaric against the penny bun, records by year", series="Mushroom", filter=["Mushroom", ["Fly agaric", "Penny bun", "Death cap"]], also=SY, colors=["Mushroom", {"Fly agaric": "#E63946", "Penny bun": "#B5651D", "Death cap": "#8CBF3F"}], years=years, **L)], [1, rank(["Mushroom", "Latin", "Peak_month"], ["Records in countries", "Countries of the species"], "Records in countries", "The sixteen in numbers", filter=["Mushroom", fam], also=SC)]]]]),
        dict(key="years", tab="Years", rows=[
            [1.1, [[1, ch("columnChart", "Year_no", "Records", "Records by year: more counting, not more mushrooms", series="Group", filter=GY, colors=["Group", G], years=years, **L)]]],
            [1, [[1, ch("hundredPercentStackedColumnChart", "Year_no", "Records", "The mix of each year", series="Group", filter=GY, colors=["Group", G], years=years, **L)], [1, rank(["Mushroom", "Latin", "Group"], ["Records of species", "Records since 2020"], "Records of species", "The 600 species", filter=SY)]]]]),
    ]


def part(p, more=""):
    return f'CALCULATE(SUM({{T}}[N_count]), KEEPFILTERS({{T}}[Part] = "{p}"){more})'


Y, M, Q = part("Group, year"), part("Group, month"), part("Species, month")
P = {"MushroomsEurope": dict(csv="mushrooms.csv", pages=pages, title="Mushrooms of Europe: 9 million records", style="toadstool", rows="Count rows", dims="Group,Mushroom,Latin,Kitchen,Country,Month_name,Peak_month,Part",
    about="Records of mushrooms and their relatives (the class Agaricomycetes: gilled mushrooms, boletes, brackets, crusts, jelly fungi) in Europe from 1990 to 2026 in GBIF, the open store of nature observations, only those under the licences CC0 and CC BY. A record is one report of a species at a place and time, not one mushroom. The numbers follow the people who look: Scandinavia and the other countries with large open databases give most records, so neither the countries nor the years should be read as numbers of mushrooms, and countries whose records carry other licences look poorer than they are. The 54 countries include a few territories. In Italy, Latvia and Lithuania a few big surveys decide which month looks best. Later years are still filling up. The groups are orders of the class under English names; the smaller orders are together under other orders. GBIF holds names of about 10,500 species for this selection; one by one the report shows the 600 most recorded. The source was asked for counts only: a species by country, by month and by year are separate counts, so a choice of a month does not change the charts of countries and species, and the other way round. Records without a month are missing from the monthly charts. English names come from GBIF and some 70 were set by hand; a species without one keeps its Latin name. The basket compares sixteen well-known species and is not a guide: never eat a mushroom because of a chart, some of the poisonous ones look like the loved ones.",
    source="GBIF.org occurrence search (https://www.gbif.org), counts retrieved on 23 December 2026 through the GBIF API: class Agaricomycetes, continent Europe, years 1990 to 2026, licences CC0 1.0 and CC BY 4.0. The records come from many data publishers, listed at GBIF. Prepared: counts joined into one table, groups and countries in English, busiest month added.",
    m=[f"Records={Y}|#,0", f"Records (million)=DIVIDE({Y}, 1000000)|0.0", 'Countries=CALCULATE(DISTINCTCOUNT({T}[Country]), KEEPFILTERS({T}[Part] = "Group, year"), KEEPFILTERS({T}[Country] <> "Not clear"))|0', f"Records by month={M}|#,0",
       'Share from August to October=DIVIDE(' + part("Group, month", ', KEEPFILTERS({T}[Month_name] IN {"08 Aug", "09 Sep", "10 Oct"})') + f", {M})|0%", "Share of gilled mushrooms=DIVIDE(" + part("Group, year", ', KEEPFILTERS({T}[Group] = "Gilled mushrooms")') + f", {Y})|0%", "Share since 2015=DIVIDE(" + part("Group, year", ", KEEPFILTERS({T}[Year_no] >= 2015)") + f", {Y})|0.0%",
       "Records of species=" + part("Species, year") + "|#,0", "Records since 2020=" + part("Species, year", ", KEEPFILTERS({T}[Year_no] >= 2020)") + "|#,0", "Records in countries=" + part("Species, country") + "|#,0", 'Species shown=CALCULATE(DISTINCTCOUNT({T}[Latin]), KEEPFILTERS({T}[Latin] <> "Not in this row"))|#,0',
       'Countries of the species=CALCULATE(DISTINCTCOUNT({T}[Country]), KEEPFILTERS({T}[Part] = "Species, country"), KEEPFILTERS({T}[Country] <> "Not clear"))|0', f"Share of its year=DIVIDE({Q}, " + part("Species, month", ", REMOVEFILTERS({T}[Month_name])") + ")|0%", f"Share of the year here=DIVIDE({M}, " + part("Group, month", ", REMOVEFILTERS({T}[Month_name])") + ")|0%"])}
