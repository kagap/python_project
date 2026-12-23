"""Round 19: sweets, biscuits and sweet drinks in Open Food Facts."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

KIND = {"Biscuits": "#F57C1F", "Chocolate": "#8A5A3C", "Cakes and pastries": "#D6409F", "Breakfast cereals": "#6BA32D", "Honey": "#EDB200", "Gummies and candies": "#E0244E", "Ice cream": "#1D7FD1", "Fizzy drinks": "#12A594", "Jams": "#8B46D6", "Chocolate spreads": "#5A3A2A", "Chewing gum": "#5FC3E4"}
SCORE = {"A": "#1E8F4E", "B": "#7AC142", "C": "#F2C200", "D": "#EF7D00", "E": "#E63E11"}
N = "Products"


def pages(clean):
    d = pd.read_csv(clean / "sweets.csv", keep_default_na=False, usecols=["Country", "Brand", "Known_n", "Sugar_g"])
    one = d[~d.Country.isin(["Several countries", "Not stated", "Other countries"])]
    k = one[one.Known_n == 1].Country.value_counts()
    lands = ["Country", list(k[k >= 1000].index)]
    hues = {c: list(KIND.values())[i % 9] for i, c in enumerate(d.Country.value_counts().index)}
    br = d[~d.Brand.isin(["Not stated", "Smaller brands"]) & (d.Sugar_g != "")].Brand.value_counts()
    brands = ["Brand", list(br[br >= 400].index)]
    score, kinds = ["Nutri_score", list(SCORE)], ["Kind", list(KIND)]
    bands = ["1 Up to 5 g", "2 5 to 20 g", "3 20 to 35 g", "4 35 to 50 g", "5 50 to 65 g", "6 Over 65 g"]
    adds = ["1 None", "2 1 or 2", "3 3 to 5", "4 6 to 10", "5 Over 10"]
    dye = ["Allura red (E129)", "Tartrazine (E102)", "Brilliant blue (E133)", "Sunset yellow (E110)"]
    return [
        dict(key="overview", tab="Counter", title="The counter", kpi=[N, "Median sugar (g per 100 g)", "Rated D or E", "Ultra-processed", "With a warning colour"], prec=["Median sugar (g per 100 g)", "Rated D or E", "Ultra-processed", "With a warning colour"], rows=[
            [1, [[1.2, ch("clusteredBarChart", "Kind", N, "Products by kind", units=1, colors=["Kind", KIND])],
                 [1, [ch("clusteredColumnChart", "Nutri_score", N, "Nutri-Score, where it is known: more than half are an E", filter=score, units=1, colors=["Nutri_score", SCORE], sort=["c", "Nutri_score", "Ascending"]), ch("clusteredBarChart", "Country", N, "Where they are sold", units=1, colors=["Country", hues])]]]]]),
        dict(key="score", tab="Nutri-Score", rows=[
            [1, [[1.5, ch("hundredPercentStackedBarChart", "Kind", N, "Nutri-Score by kind of product, where it is known", series="Nutri_score", filter=score, colors=["Nutri_score", SCORE], labels=False)], [1, ch("clusteredBarChart", "Kind", "Rated D or E", "Share rated D or E", colors=["Kind", KIND])]]]]),
        dict(key="sugar", tab="Sugar", rows=[
            [1, [[1, ch("clusteredBarChart", "Kind", "Median sugar (g per 100 g)", "Typical sugar in 100 g (median)", colors=["Kind", KIND])], [1.5, heat("Kind", "Sugar_band", "Share of the kind", "How the products of a kind spread over sugar in 100 g", [11, 6], filter=["Sugar_band", bands], size=9, first=130)]]],
            [0.9, [[1, rank(["Brand"], ["Median sugar (g per 100 g)", N], "Median sugar (g per 100 g)", "Brands with 400 products or more: the sweetest range", filter=brands)], [1.5, dict(kind="bubble", cat="Kind", m=["Median sugar (g per 100 g)", "Median energy (kcal)", N], title="Sugar (g) and energy (kcal) in 100 g; the size is the number of products")]]]]),
        dict(key="colours", tab="Colours", title="Where the sweets are bright", rows=[
            [1, [[1, ch("clusteredBarChart", "Country", "With a warning colour", "Share of products with one of the six colours that carry a warning in the EU", filter=lands, colors=["Country", hues])], [1.2, ch("clusteredBarChart", "Country", dye, "Four synthetic colours in six countries: share of products", filter=["Country", ["United States", "Canada", "India", "United Kingdom", "France", "Germany"]], labels=False)]]],
            [0.9, [[1, heat("Kind", "Country", "With a warning colour", "Share with a warning colour by kind and country", [11, 6], filter=["Country", ["United States", "Canada", "United Kingdom", "France", "Germany", "Spain"]], size=9, first=130)]]]]),
        dict(key="additives", tab="Additives", rows=[
            [1, [[1.2, ch("hundredPercentStackedBarChart", "Kind", N, "Number of additives by kind, where the ingredients are known", series="Additives_band", filter=["Additives_band", adds], colors=["Additives_band", dict(zip(adds, ["#1E8F4E", "#8CC63F", "#F2C200", "#EF7D00", "#E0244E"]))], labels=False)],
                 [1, [ch("clusteredBarChart", "Kind", "Average additives", "Average number of additives", colors=["Kind", KIND]), ch("clusteredBarChart", "Kind", "Ultra-processed", "Share ultra-processed (NOVA 4), where it is known", colors=["Kind", KIND])]]]]]),
    ]


R = "COUNTROWS({T})"
dyes = [f"{n}=DIVIDE(SUM({{T}}[{c}]), SUM({{T}}[Known_n]))|0.0%" for n, c in (("With a warning colour", "Six_n"), ("Allura red (E129)", "Allura_n"), ("Tartrazine (E102)", "Tartrazine_n"), ("Brilliant blue (E133)", "Blue_n"), ("Sunset yellow (E110)", "Sunset_n"))]
P = {"SweetsNutriScore": dict(csv="sweets.csv", pages=pages, title="Sweet tooth: sugar, colours and Nutri-Score", style="candyshop", rows="Products listed", dims="Kind,Nutri_score,Processing,Country,Brand,Sugar_band,Additives_band",
    about="Sweet products from Open Food Facts, a database that volunteers fill by scanning packages: 323,237 products in eleven kinds, from biscuits and chocolate to honey, breakfast cereals and fizzy drinks. The number of products says who scans and not who eats: France, where the project began, leads, and the United States came in large imports. Old and new versions of one product, and products no longer sold, may stand side by side. A product with several categories went to the first that fits, so a chocolate biscuit is a biscuit. A product sold in more than one country is shown under several countries. Shares use only the products for which the value is known: 250,494 have a Nutri-Score, 203,373 a NOVA group for processing, 276,140 a value for sugar and 191,962 a list of ingredients that could be read for additives. Values that cannot be true, such as over 100 g of sugar in 100 g, were removed; other typing errors remain, which is why sugar and energy are shown as medians. Sugar is rounded to half a gram and energy to 5 kcal, brands with fewer than 100 products and countries with fewer than 200 are joined, and the names of the products are left out to keep the report small. The Nutri-Score is the one computed by the project and is not always printed on the pack; its rules differ for drinks. A warning colour is one of six synthetic colours (E102, E104, E110, E122, E124, E129) for which European Union law asks for the text 'may have an adverse effect on activity and attention in children'. The report describes labels and is not advice about food.",
    source="Open Food Facts contributors, https://world.openfoodfacts.org, database under the Open Database License (ODbL) 1.0, contents under the Database Contents License, retrieved on 23 December 2026. Prepared: sweet categories selected and joined into eleven kinds, impossible values removed, bands added; this derived table is offered under the ODbL.",
    m=[f"Products={R}|#,0", "Median sugar (g per 100 g)=MEDIAN({T}[Sugar_g])|0.0", "Median energy (kcal)=MEDIAN({T}[Kcal])|0", f'Rated D or E=DIVIDE(CALCULATE({R}, KEEPFILTERS({{T}}[Nutri_score] IN {{"D", "E"}})), CALCULATE({R}, KEEPFILTERS({{T}}[Nutri_score] <> "Not known")))|0.0%',
       f'Ultra-processed=DIVIDE(CALCULATE({R}, KEEPFILTERS({{T}}[Processing] = "4 Ultra-processed")), CALCULATE({R}, KEEPFILTERS({{T}}[Processing] <> "Not known")))|0.0%', *dyes, "Average additives=AVERAGE({T}[Additives_count])|0.0", f'Share of the kind=DIVIDE({R}, CALCULATE({R}, REMOVEFILTERS({{T}}[Sugar_band]), {{T}}[Sugar_band] <> "Not known"))|0.0%'])}
