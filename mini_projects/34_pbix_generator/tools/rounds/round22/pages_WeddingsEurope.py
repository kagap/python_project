"""Round 22: marriages and divorces in Europe."""
import pandas as pd
from pages1 import ch
from pages2 import heat

R = {"Centre": "#5B7FDB", "East and Balkans": "#2FA39A", "North": "#E5B800", "South": "#F0793A", "West": "#D62F6B"}          # the order of the style, which the bubbles take
A = dict(zip(("1 Under 20", "2 20 to 24", "3 25 to 29", "4 30 to 34", "5 35 to 39", "6 40 and older"), ("#D62F6B", "#F0793A", "#E5B800", "#5FA845", "#2FA39A", "#5B7FDB")))
D = dict(zip(("1 Under 5 years", "2 5 to 9", "3 10 to 14", "4 15 to 19", "5 20 and more"), ("#D62F6B", "#F0793A", "#E5B800", "#2FA39A", "#5B7FDB")))
LINE = {"Poland": "#D62F6B", "Sweden": "#E5B800", "Germany": "#4A2140", "Italy": "#2FA39A", "Hungary": "#F0793A", "Spain": "#9B59C4", "Portugal": "#5FA845", "Türkiye": "#3BA7D9", "Bulgaria": "#8C6A5B", "Latvia": "#8C6A5B", "Iceland": "#5B7FDB", "Greece": "#3BA7D9"}
YEARS = [1965, 1970, 1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2022, 2023, 2024]
CY, LA, EU, AG = ["Part", ["Country and year"]], ["Part", ["Latest"]], ["Part", ["European Union"]], ["Part", ["First marriages by age"]]
L = dict(labels=False)
up = lambda c: ["c", c, "Ascending"]


def pages(clean):
    d = pd.read_csv(clean / "weddings.csv", keep_default_na=False, na_values=[""], low_memory=False)
    l = d[d.Part == "Latest"].set_index("Country")
    reg = lambda n: ["Country", {c: R[l.Region[c]] for c in n}]
    top = lambda m, k=99: list(l[m].dropna().sort_values(ascending=False).index[:k])
    half = lambda m, n: (lambda s: list(s.index[:n]) + list(s.index[-n:]))(l[m].dropna().sort_values(ascending=False))
    cy = d[d.Part == "Country and year"]
    full = [c for c in l.index if cy[(cy.Country == c) & cy.Year_no.isin(YEARS)].Marriage_rate.notna().sum() >= 12]
    ages = sorted(set(d[(d.Part == AG[1][0]) & (d.Year_no == 2023)].Country))
    dur = sorted(set(d[(d.Part == "Divorces by duration") & (d.Year_no == 2023)].Country))
    ln = lambda *n: ["Country", {k: LINE[k] for k in n}]
    return [
        dict(key="overview", tab="Weddings", kpi=["EU marriages per 1,000", "EU rate in 1964", "EU divorces per 1,000", "EU births outside marriage (%)", "Countries"], rows=[
            [1, [[1.7, dict(kind="bubble", cat="Country", m=["West to east", "South to north", "Marriages per 1,000, latest"], series="Rate_band", title="Marriages per 1,000 people, latest year: the countries set out like a map", filter=LA, also=["Rate_band", ["1 Under 3.5", "2 3.5 to 3.9", "3 4.0 to 4.9", "4 5.0 to 5.9", "5 6.0 and more"]], ranges=[[-1, 17.5], [-0.8, 8.6]])],
                 [1, ch("clusteredBarChart", "Country", "Marriages per 1,000, latest", "The most and the fewest weddings, coloured by region", filter=LA, also=["Country", half("Marriage_rate", 10)], colors=reg(half("Marriage_rate", 10)))]]]]),
        dict(key="time", tab="60 years", title="Sixty years of weddings", rows=[
            [1, [[1, ch("lineChart", "Year_no", ["EU marriages per 1,000 by year", "EU divorces per 1,000 by year"], "European Union: weddings halved, divorces doubled", filter=EU, years=[1964, 2024], sort=up("Year_no"), **L)],
                 [1, ch("lineChart", "Year_no", "Marriages per 1,000", "Marriages per 1,000 people: the jump in Sweden is the year 1989", series="Country", filter=CY, also=["Country", ["Poland", "Sweden", "Hungary", "Italy", "Portugal"]], colors=ln("Poland", "Sweden", "Hungary", "Italy", "Portugal"), years=[1960, 2024], sort=up("Year_no"), **L)]]],
            [1.5, [[1, heat("Country", "Year_label", "Marriages per 1,000", "Marriages per 1,000 people by country and year", [15, 15], filter=["Year_label", [f"Y{y}" for y in YEARS]], also=["Country", ["Bulgaria", "Czechia", "Estonia", "Finland", "Germany", "Greece", "Hungary", "Italy", "Latvia", "Poland", "Portugal", "Romania", "Spain", "Sweden", "Switzerland"]], size=8, first=110)]]]]),
        dict(key="ages", tab="Ages", title="Age at the first marriage", rows=[
            [1, [[1, ch("clusteredBarChart", "Country", "Age of brides, latest", "Mean age of women at their first marriage, by region", filter=LA, also=["Country", half("Bride_age", 11)], colors=reg(top("Bride_age")))],
                 [1.25, [ch("hundredPercentStackedColumnChart", "Year_no", "First marriages", "Poland: women who marry for the first time, by age", series="Age_group", filter=AG, also=["Country", ["Poland"]], colors=["Age_group", A], years=[1992, 2025], **L),
                         ch("lineChart", "Year_no", "Mean age of brides", "Mean age of women at their first marriage", series="Country", filter=CY, also=["Country", ["Poland", "Sweden", "Hungary", "Italy", "Portugal", "Türkiye"]], colors=ln("Poland", "Sweden", "Hungary", "Italy", "Portugal", "Türkiye"), years=[1990, 2024], sort=up("Year_no"), **L)]]]]]),
        dict(key="divorces", tab="Divorces", rows=[
            [1, [[1, ch("clusteredBarChart", "Country", "Divorces per 1,000, latest", "Divorces per 1,000 people, latest year", filter=LA, also=["Country", half("Divorce_rate", 11)], colors=reg(top("Divorce_rate")))],
                 [1.25, [ch("hundredPercentStackedBarChart", "Country", "Divorces", "How long the marriage had lasted, divorces of 2023", series="Duration", filter=["Part", ["Divorces by duration"]], also=["Country", [c for c in dur if c in ("Portugal", "Bulgaria", "Spain", "Poland", "Greece", "Czechia", "Netherlands", "Austria", "Sweden", "Türkiye", "Georgia")]], colors=["Duration", D], **L),
                         ch("clusteredColumnChart", "Years_married", "Divorces in 2023 by year of marriage", "24 countries in 2023: divorces by years married, first 30 years", filter=["Part", ["Divorces by single year"]], years=[0, 30], **L)]]]]]),
        dict(key="children", tab="Children", title="Children without a wedding", rows=[
            [1, [[1, ch("clusteredBarChart", "Country", "Births outside marriage, latest", "Births outside marriage, latest year (% of all births)", filter=LA, also=["Country", half("Outside_pct", 11)], colors=reg(top("Outside_pct")))],
                 [1.25, [ch("lineChart", "Year_no", "Births outside marriage", "Births outside marriage (%): Hungary turned back", series="Country", filter=CY, also=["Country", ["Poland", "Sweden", "Hungary", "Italy", "Portugal", "Iceland"]], colors=ln("Poland", "Sweden", "Hungary", "Italy", "Portugal", "Iceland"), years=[1960, 2024], sort=up("Year_no"), **L),
                         dict(kind="bubble", cat="Country", m=["Age of brides, latest", "Births outside marriage, latest"], series="Region", title="Later weddings, more births outside marriage: a dot for each country", filter=LA, also=["Country", [c for c in l.index if l.Bride_age[c] > 0 and l.Outside_pct[c] > 0]])]]]]]),
    ]


Z = lambda c, part, *f: f'CALCULATE(AVERAGE({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}")' + "".join(f", {k}" for k in f) + ")"
S = lambda c, part, *f: f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}")' + "".join(f", {k}" for k in f) + ")"
E = lambda c, y: Z(c, "European Union", f"{{T}}[Year_no] = {y}")
P = {"WeddingsEurope": dict(csv="weddings.csv", pages=pages, title="Weddings in Europe: half as many as in 1964", style="weddingcake", rows="Count rows", dims="Country,Region,Rate_band,Age_group,Duration,Who,Year_no,Part",
    about="Marriages, divorces and births outside marriage in 40 countries: the European Union, the EFTA countries and the candidate countries, from 1960 to 2024. The rates are events in a year per 1,000 people of all ages. A country counts the events that it registers, so weddings of its people abroad are missing and those of visitors can be included. Latest means the last year each country has given, not before 2019: most are 2024, but Belgium and France give marriages for 2023, Ireland, Denmark, Ukraine, Montenegro and North Macedonia for 2021, Iceland and Norway for 2020 and Cyprus for 2019. Other numbers of a country can be from another year. The averages of the European Union are for its 27 countries of today; the numbers for 2020 to 2024 are estimates of Eurostat. 2020 and 2021 were the years of the pandemic and many weddings were put off. Germany includes the former GDR in all years, France is without its overseas departments where only those numbers exist. Some series have breaks: births outside marriage fall by a quarter to a half in the Netherlands in 2022 and in Greece in 2023, which may come from the way of counting. Ages are for first marriages only. The duration of marriages is for divorces of 2023 in the countries that report it. The regions were chosen by the author. The first picture sets the countries out on a simple grid made by the author; it is not an exact map. The chart by years married ends at 30 years.",
    source="Eurostat, https://ec.europa.eu/eurostat, data sets demo_nind, demo_ndivind, demo_nsinagec, demo_ndivdur and demo_find, retrieved on 24 December 2026. Eurostat allows reuse for commercial or non-commercial purposes if the source is named; countries outside the EU, EFTA and the candidates are left out because their data have limits. Prepared: latest years picked, age groups and durations joined, regions added. Eurostat is not responsible for these changes.",
    m=[f"EU marriages per 1,000={E('Marriage_rate', 2024)}|0.0", f"EU rate in 1964={E('Marriage_rate', 1964)}|0.0", f"EU divorces per 1,000={E('Divorce_rate', 2024)}|0.0", f"EU births outside marriage (%)={E('Outside_pct', 2024)}|0.0", 'Countries=CALCULATE(DISTINCTCOUNT({T}[Country]), KEEPFILTERS({T}[Part] = "Latest"))|0',
       f"Marriages per 1,000, latest={Z('Marriage_rate', 'Latest')}|0.0", f"Divorces per 1,000, latest={Z('Divorce_rate', 'Latest')}|0.0", f"Births outside marriage, latest={Z('Outside_pct', 'Latest')}|0.0", f"Age of brides, latest={Z('Bride_age', 'Latest')}|0.0",
       f"EU marriages per 1,000 by year={Z('Marriage_rate', 'European Union')}|0.0", f"EU divorces per 1,000 by year={Z('Divorce_rate', 'European Union')}|0.0",
       f"Marriages per 1,000={Z('Marriage_rate', 'Country and year')}|0.0", f"Mean age of brides={Z('Bride_age', 'Country and year')}|0.0", f"Births outside marriage={Z('Outside_pct', 'Country and year')}|0.0",
       "First marriages=" + S("First_n", "First marriages by age", 'KEEPFILTERS({T}[Who] = "Women")') + "|#,0", "Divorces=" + S("Divorced_n", "Divorces by duration", "KEEPFILTERS({T}[Year_no] = 2023)") + "|#,0", "Divorces in 2023 by year of marriage=" + S("Divorced_n", "Divorces by single year", "KEEPFILTERS({T}[Year_no] = 2023)") + "|#,0",
       "West to east=AVERAGE({T}[Grid_x])|0", "South to north=AVERAGE({T}[Grid_y])|0"])}
