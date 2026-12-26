"""Round 22: cheese made in Europe."""
import pandas as pd
from pages1 import ch
from pages2 import heat

BAND = {"1 Under 10 kg": "#FFE08A", "2 10 to 20 kg": "#F2A900", "3 20 to 30 kg": "#E2711D", "4 30 to 50 kg": "#C0392B", "5 Over 50 kg": "#6C3483", "6 No figure": "#CFC7BC"}
FIRM = {"1 Fresh": "#5DADE2", "2 Soft": "#F7D774", "3 Medium soft": "#8DB600", "4 Medium hard": "#F2A900", "5 Hard": "#D2591E", "6 Extra hard": "#7B241C", "7 Not published": "#CFC7BC"}
MILK = {"1 Cows": "#F2A900", "2 Ewes": "#2E8B57", "3 Goats": "#7D3C98", "4 Mixed or buffalo": "#C0392B", "5 Not published": "#CFC7BC"}
BIG = {"Germany": "#3B2415", "France": "#1F6FB2", "Italy": "#2E8B57", "Netherlands": "#E2711D", "Denmark": "#C0392B", "Belgium": "#F2A900"}
L = dict(labels=False)
MONTHS = ["Ireland", "Germany", "France", "Italy", "Netherlands", "Poland", "Denmark", "Austria", "Switzerland", "Norway", "Greece", "Spain", "Bulgaria", "Turkey"]


def pages(clean):
    d = pd.read_csv(clean / "cheeseeurope.csv", keep_default_na=False, low_memory=False)
    now = d[d.Part.eq("Total") & d.Year_no.astype(str).eq("2024")].copy()
    now["v"] = now.Tonnes_k.astype(float)
    own = ["Country", {c: BAND[b] for c, b in zip(now.Country, now.Per_band)}]
    top = list(now.nlargest(16, "v").Country)
    now["p"] = now.v / now.People_n.astype(float)
    y24 = ["Year_no", [2024]]
    head = list(now.nlargest(20, "p").Country)
    a = d[d.Part.eq("Animal") & ~d.Milk_of.isin(["1 Cows", "5 Not published"])]
    other = list(a.assign(v=a.Tonnes_k.astype(float)).groupby("Country").v.sum().nlargest(10).index)
    fat = top
    pal = lambda names: ["Country", {c: own[1][c] for c in names}]
    return [
        dict(key="overview", tab="Cheese board", kpi=["Cheese made in 2024 (tonnes)", "Countries with a figure", "Kilos for each person", "Fresh cheese", "Cheese of cow's milk only"], prec=["Kilos for each person", "Fresh cheese", "Cheese of cow's milk only"], rows=[
            [1, [[1.35, dict(kind="map", cell="Dot", m=["Map x", "Map y"], series="Per_band", title="Kilos of cheese made for each person, 2024", ranges=[[-2600, 2560], [-2080, 2200]], colors=BAND)],
                 [1, ch("clusteredBarChart", "Country", "Kilos made per person", "Made, not eaten: Denmark makes 87 kg for each person", filter=["Country", head], colors=pal(head))]]]]),
        dict(key="kinds", tab="Kinds", title="From fresh to extra hard, 2024", rows=[
            [1, [[1.6, ch("hundredPercentStackedBarChart", "Country", "Cheese by firmness", "The sixteen largest makers: what kind of cheese", series="Firmness", filter=["Country", top], colors=["Firmness", FIRM], **L)],
                 [1, [ch("clusteredColumnChart", "Firmness", "Cheese by firmness", "Thousand tonnes: fresh cheese leads", colors=["Firmness", FIRM], filter=["Firmness", list(FIRM)], units=1, sort=["c", "Firmness", "Ascending"]), dict(kind="treemap", cat="Country", m="Cheese in 2024", title="Who makes it: thousand tonnes in 2024")]]]]]),
        dict(key="animals", tab="Animals", title="Cows, ewes, goats", rows=[
            [1, [[1.2, ch("hundredPercentStackedBarChart", "Country", "Cheese by animal", "Ten countries with the most cheese that is not of cow's milk only, 2024", series="Milk_of", filter=["Country", other], colors=["Milk_of", MILK], **L)],
                 [1, [ch("clusteredBarChart", "Country", "Pure ewe's cheese", "Only of ewe's milk, thousand tonnes in 2024", filter=["Country", list(a[a.Milk_of.eq("2 Ewes")].assign(v=lambda q: q.Tonnes_k.astype(float)).nlargest(6, "v").Country)], colors=["Country", {c: MILK["2 Ewes"] for c in now.Country}]),
                      ch("clusteredBarChart", "Country", "Pure goat's cheese", "Only of goat's milk, thousand tonnes in 2024", filter=["Country", list(a[a.Milk_of.eq("3 Goats")].assign(v=lambda q: q.Tonnes_k.astype(float)).nlargest(6, "v").Country)], colors=["Country", {c: MILK["3 Goats"] for c in now.Country}])]]]]]),
        dict(key="years", tab="Years", title="More cheese, year after year", rows=[
            [1, [[1.35, ch("lineChart", "Year_no", "Cheese made", "Six countries since 1960, thousand tonnes", series="Country", filter=["Country", list(BIG)], also=["Part", ["Total"]], colors=["Country", BIG], years=[1960, 2025], **L)],
                 [1, ch("clusteredBarChart", "Country", "Growth 2004 to 2024", "Change from 2004 to 2024: Cyprus makes five times as much", filter=["Country", list(now[now.Country.isin(d[d.Part.eq("Total") & d.Year_no.astype(str).eq("2004")].Country)].Country)], colors=own)]]]]),
        dict(key="recipe", tab="Dairy", title="Milk, fat and the seasons", rows=[
            [1.3, [[1, heat("Country", "Month_name", "Month against the average", "Cheese of cow's milk by month, 2023 to 2025: 100 is an average day; Ireland nearly stops in January", [14, 12], filter=["Part", ["Month"]], also=["Country", MONTHS], size=11, first=110)]]],
            [1, [[1, ch("clusteredColumnChart", "Country", "Fat in the cheese", "Grams of milk fat in 100 g of cheese, 2024 (colours as on the first page)", filter=["Country", fat], colors=pal(fat), sort=["m", "Fat in the cheese", "Descending"])], [1, ch("clusteredColumnChart", "Country", "Whole milk for a kilo", "Kilos of whole milk used for a kilo of cheese, 2024", filter=["Country", fat], colors=pal(fat), sort=["m", "Whole milk for a kilo", "Descending"])]]]]),
    ]


def s(col, part, *f):
    return f'CALCULATE(SUM({{T}}[{col}]), KEEPFILTERS({{T}}[Part] = "{part}")' + "".join(", " + x for x in f) + ")"


Y = lambda y: f"{{T}}[Year_no] = {y}"
P = {"CheeseEurope": dict(csv="cheeseeurope.csv", pages=pages, title="Cheese in Europe: 11.9 million tonnes a year", style="fromage", rows="Sum rows", dims="Country,Firmness,Milk_of,Month_name,Per_band,Year_no,Part",
    about="Cheese that the dairies of 29 countries of Europe, Turkey included, made: 11.9 million tonnes in 2024, processed cheese not included. The figures are weights of the product, sent by each country to Eurostat. They say how much is made, not how much is eaten: imports and exports are not here. Kilos for each person divide the cheese by the people of the country on 1 January 2024. There is no total for 2024 from Finland, Iceland, Luxembourg, Malta, Montenegro, North Macedonia and the United Kingdom, so they are grey on the map, like the neighbours that are not in these data. The colours of countries on other pages show the same kilos for each person. Countries keep some kinds secret when only a few dairies make them; the part missing from the total is shown as Not published, and for Ireland that is all of it. Cheese made of the milk of several animals is under Mixed or buffalo. Germany before 1991 is the figure given by the source, which does not say here what area it covers. The figures of Romania and Slovakia before 2000 were left out because the source gives both countries the same numbers for some years. The months count only cheese of cow's milk, from countries with all 36 months, and are corrected for the length of the month. Whole milk for a kilo leaves out skimmed milk and cream, which some dairies use as well, so it is not a recipe. The dots of the map only fill the shape of the country.",
    source="Eurostat, Milk collection and dairy products (apro_mk_pobta, apro_mk_colm) and population (demo_gind), https://ec.europa.eu/eurostat/databrowser/view/apro_mk_pobta/default/table, updated on 26 November and 23 December 2026, retrieved on 24 December 2026, reuse allowed with the source named (CC BY 4.0). Shapes of the countries: Natural Earth, public domain. Prepared: shares, kilos for each person, index of the months and the map of dots calculated; Eurostat is not responsible for them.",
    m=["Cheese made in 2024 (tonnes)=1000 * " + s("Tonnes_k", "Total", Y(2024)) + "|#,0", 'Countries with a figure=CALCULATE(DISTINCTCOUNT({T}[Country]), KEEPFILTERS({T}[Part] = "Total"), {T}[Year_no] = 2024)|0', "Kilos for each person=DIVIDE(1000000 * " + s("Tonnes_k", "Total", Y(2024)) + ", " + s("People_n", "Total", Y(2024)) + ")|0.0",
       "Fresh cheese=DIVIDE(" + s("Tonnes_k", "Firmness", 'KEEPFILTERS({T}[Firmness] = "1 Fresh")') + ", " + s("Tonnes_k", "Firmness") + ")|0.0%", "Cheese of cow's milk only=DIVIDE(" + s("Tonnes_k", "Animal", 'KEEPFILTERS({T}[Milk_of] = "1 Cows")') + ", " + s("Tonnes_k", "Animal") + ")|0.0%",
       "Kilos made per person=DIVIDE(1000000 * " + s("Tonnes_k", "Total", Y(2024)) + ", " + s("People_n", "Total", Y(2024)) + ")|0.0", "Cheese in 2024=" + s("Tonnes_k", "Total", Y(2024)) + "|#,0", "Cheese by firmness=" + s("Tonnes_k", "Firmness") + "|#,0", "Cheese by animal=" + s("Tonnes_k", "Animal") + "|#,0",
       "Pure ewe's cheese=" + s("Tonnes_k", "Animal", 'KEEPFILTERS({T}[Milk_of] = "2 Ewes")') + "|#,0.0", "Pure goat's cheese=" + s("Tonnes_k", "Animal", 'KEEPFILTERS({T}[Milk_of] = "3 Goats")') + "|#,0.0", "Cheese made=" + s("Tonnes_k", "Total") + "|#,0",
       "Growth 2004 to 2024=DIVIDE(" + s("Tonnes_k", "Total", Y(2024)) + ", " + s("Tonnes_k", "Total", Y(2004)) + ") - 1|+0%;-0%", 'Month against the average=CALCULATE(AVERAGE({T}[Index_no]), KEEPFILTERS({T}[Part] = "Month"))|0', "Fat in the cheese=100 * DIVIDE(" + s("Fat_k", "Recipe") + ", " + s("Tonnes_k", "Recipe") + ")|0.0",
       "Whole milk for a kilo=DIVIDE(" + s("Milk_k", "Recipe") + ", " + s("Tonnes_k", "Recipe") + ")|0.0", "Map x=AVERAGE({T}[Dot_x])|0", "Map y=AVERAGE({T}[Dot_y])|0"])}
