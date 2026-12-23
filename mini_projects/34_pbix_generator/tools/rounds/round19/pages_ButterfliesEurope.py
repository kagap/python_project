"""Round 19: butterflies of Europe, counts of records in GBIF."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

L = dict(labels=False)
FA = {"Brush-footed": "#F27A0B", "Whites and yellows": "#F2C200", "Blues and coppers": "#2F8FE6", "Skippers": "#3EA83C", "Swallowtails": "#E0457F", "Metalmarks": "#8E5BE0"}
MC = ["#6FA8F5", "#8E5BE0", "#C05BD6", "#E0457F", "#F2C200", "#9ACB3A", "#3EA83C", "#1FA8A0", "#F27A0B", "#E2592B", "#B5482F", "#7C6BB0"]


def pages(clean):
    d = pd.read_csv(clean / "butterflies.csv", keep_default_na=False)
    c, y = d[d.Part == "Country"], d[d.Part == "Year"]
    top = list(c.groupby("Butterfly").Records_count.sum().nlargest(20).index)
    lands = [k for k in c.groupby("Country").Records_count.sum().nlargest(20).index if k != "Not clear"]
    real = ["Country", [k for k in sorted(c.Country.unique()) if k != "Not clear"]]
    order = list(c.groupby("Country").Records_count.sum().sort_values(ascending=False).index)
    cc = {k: MC[(i * 5 + 8) % 12] for i, k in enumerate(order)}                                    # every country keeps its colour
    mon = {f"{i + 1:02d} {m}": q for i, (m, q) in enumerate(zip(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], MC))}
    peak = ["Peak_month", sorted(q for q in c.Peak_month.unique() if q in mon)]
    return [
        dict(key="overview", tab="Meadow", kpi=["Records (million)", "Species", "Countries", "Share of the top ten species", "Share from the United Kingdom"], prec=["Records (million)"], rows=[
            [1, [[1.25, ch("barChart", "Butterfly", "Records", "The twenty most recorded butterflies, coloured by family", series="Family", colors=["Family", FA], filter=["Butterfly", top], units=1, **L)],
                 [1, [ch("clusteredBarChart", "Family", "Records", "Records by family", colors=["Family", FA]), ch("clusteredBarChart", "Family", "Species", "Species by family", units=1, colors=["Family", FA])]]]]]),
        dict(key="calendar", tab="Calendar", title="The flying year", rows=[
            [1, [[1.5, heat("Butterfly", "Month_name", "Share of its year", "When they fly: share of the records of each species by month", [20, 12], first=150, filter=["Butterfly", top], also=["Part", ["Month"]], size=9)], [1, [ch("columnChart", "Month_name", "Records by month", "All records by month: July is the peak", series="Family", colors=["Family", FA], filter=["Part", ["Month"]], **L), ch("clusteredColumnChart", "Peak_month", "Species", "Species by their busiest month", units=1, filter=peak, colors=["Peak_month", mon])]]]]]),
        dict(key="countries", tab="Countries", rows=[
            [1, [[1, ch("clusteredBarChart", "Country", "Records", "Records show where people count, not where butterflies live", units=1000, filter=["Country", lands], colors=["Country", cc])], [1, ch("clusteredBarChart", "Country", "Species with 10 records", "Species with ten records or more: the south is richer", units=1, filter=real, colors=["Country", cc])], [1.2, ch("hundredPercentStackedBarChart", "Country", "Records", "The families in each country", series="Family", colors=["Family", FA], filter=["Country", lands], sort=["c", "Country", "Ascending"], **L)]]]]),
        dict(key="years", tab="Years", rows=[
            [1, [[1, ch("columnChart", "Year_no", "Records by year", "Records by year: more counting, not more butterflies", series="Family", colors=["Family", FA], filter=["Part", ["Year"]], years=[1990, 2026], **L)]]],
            [1, [[1, ch("lineChart", "Year_no", "Painted Lady, share of the year", "The Painted Lady comes in waves from Africa: share of all records", filter=["Part", ["Year"]], years=[1990, 2026], **L)], [1, ch("lineChart", "Year_no", "Share of the year's records", "Three garden butterflies: share of all records", series="Butterfly", filter=["Butterfly", ["Peacock", "Small Tortoiseshell", "Red Admiral"]], also=["Part", ["Year"]], colors=["Butterfly", {"Peacock": "#E0457F", "Small Tortoiseshell": "#F27A0B", "Red Admiral": "#2F8FE6"}], years=[1990, 2026], **L)]]]]),
        dict(key="species", tab="Species", rows=[
            [1, [[1.5, rank(["Butterfly", "Latin_name", "Family", "Peak_month"], ["Records", "Countries"], "Records", "All the species, with the busiest month", filter=["Part", ["Country"]])], [1, rank(["Butterfly", "Family"], ["Countries with 10 records", "Records"], "Countries with 10 records", "The widest spread: countries with ten records or more", filter=["Part", ["Country"]])]]]]),
    ]


def part(p, more=""):
    return f'CALCULATE(SUM({{T}}[Records_count]), KEEPFILTERS({{T}}[Part] = "{p}"){more})'


P = {
    "ButterfliesEurope": dict(csv="butterflies.csv", pages=pages, title="Butterflies of Europe: 30 million records", style="wings", rows="Count rows", dims="Family,Butterfly,Latin_name,Country,Month_name,Peak_month,Part",
        about="Records of butterflies in Europe from 1990 to 2026 in GBIF, the open store of nature observations, only those under the licences CC0 and CC BY. A record is one report of a species at a place and time, not one butterfly. The numbers follow the people who count: the United Kingdom, France and Switzerland have large schemes and give most records, while Poland and the Balkans have few, so neither the countries nor the years should be read as numbers of butterflies. Later years are still filling up and 2026 is not over. Only species with 50 records or more in all years are here. The species are those of the GBIF name list, which keeps some older Latin names; English names come from GBIF and twelve were set by hand. The source was asked for counts only: a species by country, by month and by year are separate counts, so a choice of a country does not change the charts of months and years, and the other way round. Some records have no month or are dated by year only. A few records with an unclear country are left out of the country charts.",
        source="GBIF.org occurrence search (https://www.gbif.org), counts retrieved on 23 December 2026 through the GBIF API: families Papilionidae, Pieridae, Nymphalidae, Lycaenidae, Riodinidae and Hesperiidae, continent Europe, licences CC0 1.0 and CC BY 4.0. The records come from many data publishers, listed at GBIF. Prepared: counts by species joined into one table, family names in English, busiest month added.",
        m=["Records=" + part("Country") + "|#,0", "Records (million)=DIVIDE(" + part("Country") + ", 1000000)|0.0", "Species=CALCULATE(DISTINCTCOUNT({T}[Latin_name]), KEEPFILTERS({T}[Part] = \"Country\"))|#,0", "Countries=CALCULATE(DISTINCTCOUNT({T}[Country]), KEEPFILTERS({T}[Part] = \"Country\"), KEEPFILTERS({T}[Country] <> \"Not clear\"))|#,0",
           "Share of the top ten species=DIVIDE(SUMX(TOPN(10, CALCULATETABLE(VALUES({T}[Latin_name]), {T}[Part] = \"Country\"), " + part("Country") + ", DESC), " + part("Country") + "), " + part("Country") + ")|0%", "Share from the United Kingdom=DIVIDE(" + part("Country", ", {T}[Country] = \"United Kingdom\"") + ", " + part("Country") + ")|0%",
           "Records by month=" + part("Month") + "|#,0", "Share of its year=DIVIDE(" + part("Month") + ", " + part("Month", ", REMOVEFILTERS({T}[Month_name])") + ")|0%", "Records by year=" + part("Year") + "|#,0",
           "Painted Lady, share of the year=DIVIDE(" + part("Year", ", {T}[Latin_name] = \"Vanessa cardui\"") + ", " + part("Year") + ")|0.0%", "Share of the year's records=DIVIDE(" + part("Year") + ", " + part("Year", ", REMOVEFILTERS({T}[Butterfly])") + ")|0.0%",
           "Species with 10 records=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Part] = \"Country\"), KEEPFILTERS({T}[Records_count] >= 10))|#,0", "Countries with 10 records=CALCULATE(DISTINCTCOUNT({T}[Country]), KEEPFILTERS({T}[Part] = \"Country\"), KEEPFILTERS({T}[Records_count] >= 10), KEEPFILTERS({T}[Country] <> \"Not clear\"))|#,0"]),
}
