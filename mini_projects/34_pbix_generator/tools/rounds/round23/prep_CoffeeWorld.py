"""Round 23: the clean table of coffee. python -I prep_CoffeeWorld.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "CoffeeWorld", Path(sys.argv[2])
NAME = {"Ethiopia PDR": "Ethiopia", "Viet Nam": "Vietnam", "United States of America": "United States", "United Kingdom of Great Britain and Northern Ireland": "United Kingdom", "Netherlands (Kingdom of the)": "Netherlands", "Lao People's Democratic Republic": "Laos",
        "China, mainland": "China", "China, Taiwan Province of": "Taiwan", "China, Hong Kong SAR": "Hong Kong", "China, Macao SAR": "Macao", "United Republic of Tanzania": "Tanzania", "Democratic Republic of the Congo": "DR Congo", "Russian Federation": "Russia", "Republic of Korea": "South Korea",
        "Democratic People's Republic of Korea": "North Korea", "Venezuela (Bolivarian Republic of)": "Venezuela", "Bolivia (Plurinational State of)": "Bolivia", "Iran (Islamic Republic of)": "Iran", "Syrian Arab Republic": "Syria", "Republic of Moldova": "Moldova", "Côte d'Ivoire": "Ivory Coast", "Türkiye": "Turkey", "Central African Republic": "Central African Rep."}


def read(f):
    d = pd.read_csv(RAW / f"{f}_coffee.csv", low_memory=False, encoding="utf-8")
    code = d["Area Code"]
    d = d[((code < 5000) & (code != 351) & ~d.Area.str.contains("intra-trade")) | (code == 5000)].copy()
    d["Country"] = d.Area.replace(NAME)
    return d


p = read("Production_Crops_Livestock").pivot_table(index=["Country", "Year"], columns="Element", values="Value").reset_index()
w = p[p.Country == "World"].set_index("Year")
p = p[p.Country != "World"]
gap = (w[["Area harvested", "Production"]] - p.groupby("Year")[["Area harvested", "Production"]].sum()).round(0)
gap = gap[gap.Production > 1].reset_index().assign(Country="Not listed by country")          # FAO counts it in the world total but publishes no row for the country
print("gap", gap.tail(3))
p = pd.concat([p, gap])
grow = pd.DataFrame({"Part": "Grow", "Country": p.Country, "Year_no": p.Year, "Harvest_t": p.Production, "Area_ha": p["Area harvested"]})
big = ["Brazil", "Vietnam", "Colombia", "Indonesia", "Ethiopia", "Uganda"]
grow["Grower"] = grow.Country.where(grow.Country.isin(big), "All others")
t = read("Trade_CropsLivestock")
KIND = {"Coffee, green": "Green beans", "Coffee, decaffeinated or roasted": "Roasted or decaf", "Coffee extracts": "Instant and extracts"}
t = t[t.Item.isin(KIND)].pivot_table(index=["Country", "Year", "Item"], columns="Element", values="Value").reset_index()
trade = pd.DataFrame({"Part": (t.Country == "World").map({True: "World trade", False: "Trade"}), "Country": t.Country, "Year_no": t.Year, "Product": t.Item.map(KIND), "Export_t": t["Export quantity"], "Export_usd": t["Export value"] * 1000, "Import_t": t["Import quantity"], "Import_usd": t["Import value"] * 1000})
f = read("FoodBalanceSheets")
f = f[((f.Item == "Coffee and products") & (f.Element == "Food")) | (f.Item == "Population")].pivot_table(index=["Country", "Year"], columns="Item", values="Value").reset_index().dropna()
drink = pd.DataFrame({"Part": (f.Country == "World").map({True: "World drink", False: "Drink"}), "Country": f.Country, "Year_no": f.Year, "Food_t": f["Coffee and products"] * 1000, "People": (f.Population * 1000).round()})
own = set(p[p.Year.ge(2010) & p.Production.gt(0)].Country)
drink["Grows"] = drink.Country.isin(own).map({True: "Grows coffee", False: "Grows none"})
o = pd.concat([grow, trade, drink])
for k in ("Grower", "Product", "Grows"):
    o[k] = o[k].fillna("(all)")
for k in ("Harvest_t", "Area_ha", "Export_t", "Import_t", "Export_usd", "Import_usd", "Food_t", "People"):
    o[k] = o[k].round().astype("Int64")
o["Period"] = o.Year_no.map(lambda y: "2022 to 2024" if y >= 2022 else "Earlier")
o.to_csv(CLEAN / "coffee.csv", index=False)
print(o.groupby("Part").size())
z = drink[(drink.Part == "Drink") & (drink.Year_no >= 2022)].groupby(["Country", "Grows"])[["Food_t", "People"]].sum().reset_index()
z["kg"] = z.Food_t / z.People * 1000
z = z[z.People > 3e7]
print(z[z.Grows == "Grows none"].nlargest(24, "kg"), z[z.Grows != "Grows none"].nlargest(9, "kg"), z[z.Country.isin(["China", "India", "Hong Kong"])])
q = trade[(trade.Part == "Trade") & (trade.Year_no == 2024)].groupby("Country").Export_usd.sum()
print(q.nlargest(14) / 1e9, q.sum() / 1e9)
