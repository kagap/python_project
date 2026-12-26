"""Round 23: coffee, as Bauhaus shapes."""
import pandas as pd
from pages1 import ch

INK, CREAM, RED, BLUE, TAN = "#2B1710", "#F3E6CF", "#D4351C", "#1F4E9C", "#B9854F"
GROW = {"Brazil": RED, "Vietnam": "#E9A23B", "Colombia": BLUE, "Indonesia": "#2E8B6F", "Ethiopia": "#7A3E1D", "Uganda": "#6E8FC4", "All others": "#C9B798"}
PROD = {"Green beans": TAN, "Roasted or decaf": "#6B3A1E", "Instant and extracts": BLUE}
T = lambda text, size=13, **k: dict(kind="text", text=text, size=size, **k)


def pages(clean):
    d = pd.read_csv(clean / "coffee.csv", keep_default_na=False, low_memory=False)
    for c in ("Export_usd", "Export_t", "Food_t", "People"):
        d[c] = pd.to_numeric(d[c])
    t = d[(d.Part == "Trade") & (d.Year_no == 2024)]
    sell = list(t.groupby("Country").Export_usd.sum().nlargest(12).index)
    r = t[(t.Product == "Roasted or decaf") & (t.Export_t > 50000)]
    dear = list(r.Country)
    z = d[(d.Part == "Drink") & (d.Year_no >= 2022) & (d.Grows == "Grows none")].groupby("Country")[["Food_t", "People"]].sum()
    drink = list((z.Food_t / z.People)[z.People > 3e7].nlargest(14).index)
    return [
        dict(key="cup", tab="cup", free=[
            [125, 42, 660, 660, dict(ch("donutChart", "Grower", "Harvest 2024 (t)", "", colors=["Grower", GROW]), legend=False)],
            [375, 340, 160, 66, T("11.3 million\ntonnes in 2024", 14, ink="#FFFFFF", bold=True, align="center", card="#6B3A1E")],          # lies on the total that Desktop writes into the ring
            [806, 205, 330, 60, T("Of 11.3 million tonnes picked in 2024,\nBrazil grew 3.4 million.", 13, bold=True)],
            [806, 262, 230, 84, dict(kind="kpi", m="Countries that grow coffee", size=54, color=BLUE, label=False)],
            [806, 344, 190, 60, T("countries picked a\ntonne or more", 12)]]),
        dict(key="growers", tab="growers", free=[
            [124, 186, 786, 524, dict(ch("lineChart", "Year_no", "Harvest (t)", "Tonnes of green coffee a year, the six largest growers of 2024", series="Grower", filter=["Grower", list(GROW)[:6]], colors=["Grower", GROW], years=[1960, 2025], labels=False), title_size=13)],
            [935, 575, 330, 130, T("Same scale: the surface of the two\ncircles is the harvest of Vietnam.\nIt is second in the world since 1999.", 12, ink="#FFFFFF", bold=True)]]),
        dict(key="sellers", tab="sellers", free=[
            [130, 150, 610, 550, dict(ch("barChart", "Country", "Sold abroad 2024 ($)", "Coffee sold abroad in 2024, US dollars", series="Product", filter=["Country", sell], colors=["Product", PROD], labels=False), title_size=13)],
            [828, 348, 430, 70, T("A kilo of roasted coffee leaves\nSwitzerland for $35, Poland for $8", 17, ink="#FFFFFF", bold=True)],
            [810, 424, 455, 284, dict(ch("clusteredBarChart", "Country", "Roasted, $ a kilo 2024", "Roasted or decaf coffee, dollars a kilo sold, 2024", filter=["Country", dear]), ink="#FFFFFF", muted="#FFFFFF")]]),
        dict(key="price", tab="price", free=[
            [130, 300, 1130, 410, dict(ch("clusteredColumnChart", "Year_no", "Green beans, $ a kilo", "World exports of green coffee, US dollars a kilo, 1961 to 2024", years=[1960, 2025], labels=False), title_size=13)],
            [330, 188, 480, 80, T("The highest year since 1961, in dollars of the day.\nPrices are not corrected for inflation: $4.23 in 1977\nwas worth far more.", 12, ink="#FFFFFF", bold=True)]]),
        dict(key="drinkers", tab="drinkers", free=[
            [130, 320, 800, 390, dict(ch("clusteredColumnChart", "Country", "Coffee a person (kg)", "Coffee a person and year in kg, mean of 2022 to 2024: larger countries that grow none", filter=["Country", drink], sort=["m", "Coffee a person (kg)", "Descending"]), title_size=12, muted=INK)],
            [950, 330, 310, 130, T("Cups: a full surface is Sweden's\n11.4 kg a person and year.\nChina drinks little, but its import\nof green beans was 181,000 t in\n2024, three times that of 2020.", 12, bold=True)]]),
    ]


def s(c, part, *f):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}")' + "".join(", KEEPFILTERS(" + x + ")" for x in f) + ")"


Y24, GREEN, ROAST, LATE = "{T}[Year_no] = 2024", '{T}[Product] = "Green beans"', '{T}[Product] = "Roasted or decaf"', "{T}[Year_no] >= 2022"
P = {"CoffeeWorld": dict(csv="coffee.csv", pages=pages, title="Coffee: who grows it, who sells it, who drinks it", style="cafe_bauhaus", rows="Rows of data", dims="Country,Product,Grower,Part,Year_no",
    about="Coffee in the statistics of the Food and Agriculture Organization of the United Nations (FAO). Harvest: tonnes of green coffee by country, 1961 to 2024. Trade: exports and imports of green beans, of roasted or decaffeinated coffee and of instant coffee and extracts, 1961 to 2024, in tonnes and US dollars of the year, not corrected for inflation. Drinking: the coffee that FAO counts as food in its food balance sheets, divided by the people of the country, 2010 to 2024. That is what is left after harvest, trade and stocks, not cups counted at the table; it is uncertain for small countries, trade hubs and countries that grow coffee. The chart of drinkers therefore shows only countries with over 10 million people that grow no coffee, as the mean of three years. Many harvests are estimates of FAO. In 2024 the world total holds 151,734 tonnes for which FAO shows no country; they are in All others. Nicaragua is listed until 2023 and has no row for 2024. Exports count coffee that was imported before, roasted and sold again, so the sum of all exports is larger than the harvest. Ethiopia includes Eritrea until 1992. China is mainland China. A price a kilo is value divided by weight, so it also mixes qualities: capsules and coffee without caffeine are in the same group as plain roasted coffee.",
    source="FAO. 2026. FAOSTAT: Crops and livestock products; Trade: Crops and livestock products; Food Balances. Accessed on 24 December 2026. https://www.fao.org/faostat Licence: CC-BY-4.0. Prepared: coffee rows kept, groups of countries left out, some country names shortened, value divided by weight and food by people. FAO does not endorse this report.",
    m=[f"Harvest (t)={s('Harvest_t', 'Grow')}|#,0", f"Harvest 2024 (t)={s('Harvest_t', 'Grow', Y24)}|#,0", 'Countries that grow coffee=CALCULATE(DISTINCTCOUNT({T}[Country]), KEEPFILTERS({T}[Part] = "Grow"), KEEPFILTERS({T}[Year_no] = 2024), KEEPFILTERS({T}[Harvest_t] > 0), KEEPFILTERS({T}[Country] <> "Not listed by country"))|0',
       f"Sold abroad ($)={s('Export_usd', 'Trade')}|#,0", f"Bought abroad ($)={s('Import_usd', 'Trade')}|#,0", f"Sold abroad 2024 ($)={s('Export_usd', 'Trade', Y24)}|#,0",
       f"Roasted, $ a kilo 2024=DIVIDE({s('Export_usd', 'Trade', Y24, ROAST)}, {s('Export_t', 'Trade', Y24, ROAST)} * 1000)|0.0", f"Green beans, $ a kilo=DIVIDE({s('Export_usd', 'World trade', GREEN)}, {s('Export_t', 'World trade', GREEN)} * 1000)|0.00",
       f"Coffee a person (kg)=DIVIDE({s('Food_t', 'Drink', LATE)} * 1000, {s('People', 'Drink', LATE)})|0.0"])}
