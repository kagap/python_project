"""Round 19: sweets, biscuits, ice cream and sweet drinks from Open Food Facts. python -I prep_sweets.py RAW OUT"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])
# the first kind that fits wins: a chocolate biscuit is a biscuit, a chocolate ice cream an ice cream
KINDS = [("Chewing gum", {"chewing gums"}), ("Fizzy drinks", {"sodas"}), ("Ice cream", {"ice creams and sorbets", "ice creams", "sorbets"}), ("Chocolate spreads", {"chocolate spreads", "hazelnut spreads", "cocoa and hazelnuts spreads"}),
         ("Honey", {"honeys"}), ("Jams", {"jams", "fruit jams", "marmalades"}), ("Breakfast cereals", {"breakfast cereals"}), ("Biscuits", {"biscuits"}), ("Cakes and pastries", {"cakes", "pastries"}),
         ("Chocolate", {"chocolates", "chocolate candies", "candy chocolate bars"}), ("Gummies and candies", {"candies", "gummi candies"})]
DYES = {"Allura_n": "E129", "Tartrazine_n": "E102", "Blue_n": "E133", "Sunset_n": "E110"}
SIX = r"\b(?:E102|E104|E110|E122|E124|E129)\b"                      # the colours that need a warning on the label in the EU

d = pd.read_csv(RAW / "sweets/sweets.csv", low_memory=False, dtype={"code": str}).drop_duplicates("code")
cats = d.categories_en.fillna("").str.lower().str.split(",").map(lambda q: {c.strip() for c in q})
kind = cats.map(lambda q: next((k for k, w in KINDS if q & w), None))
print("kept", kind.notna().sum(), "of", len(d))
d, kind = d[kind.notna()], kind[kind.notna()]
num = lambda c, hi: d[c].where((d[c] >= 0) & (d[c] <= hi))
sugar, fat, sat, prot, salt, kcal = (num(c, h) for c, h in (("sugars_100g", 100), ("fat_100g", 100), ("saturated-fat_100g", 100), ("proteins_100g", 100), ("salt_100g", 20), ("energy-kcal_100g", 900)))
bad = (sugar.fillna(0) + fat.fillna(0) + prot.fillna(0) > 105) | (sat > fat + 0.5)
print("impossible", bad.sum(), "out of range", {c: int(((d[c] < 0) | (d[c] > h)).sum()) for c, h in (("sugars_100g", 100), ("fat_100g", 100), ("energy-kcal_100g", 900), ("salt_100g", 20))})
sugar, fat, sat, prot, salt, kcal = (v.mask(bad) for v in (sugar, fat, sat, prot, salt, kcal))
add = d.additives_en.fillna("")
known = d.additives_n.notna()
one = d.countries_en.fillna("").str.split(",").map(lambda q: [c.strip() for c in q if c.strip() and c.strip() != "World"])
lab = d.labels_en.fillna("")
brand = d.brands.fillna("").str.split(",").str[0].str.strip()
key = brand.str.lower().str.replace(r"[^\w]+", " ", regex=True).str.strip()
brand = brand.groupby(key).transform(lambda q: q.value_counts().index[0])
n_add = d.additives_n.where(d.additives_n <= 60)
x = pd.DataFrame({"Product_code": d.code, "Product": d.product_name.fillna("").str.replace(r"\s+", " ", regex=True).str.strip().str.slice(0, 60).replace("", "Not named"), "Brand": brand.replace("", "Not stated"), "Kind": kind,
                  "Country": one.map(lambda q: q[0] if len(q) == 1 else "Several countries" if q else "Not stated"), "Nutri_score": d.nutriscore_grade.where(d.nutriscore_grade.isin(list("abcde")), "").str.upper().replace("", "Not known"),
                  "Processing": d.nova_group.map({1: "1 Not processed", 2: "2 Kitchen ingredients", 3: "3 Processed", 4: "4 Ultra-processed"}).fillna("Not known"),
                  "Sugar_g": sugar.round(1), "Kcal": kcal.round(0), "Fat_g": fat.round(1), "Saturated_g": sat.round(1), "Salt_g": salt.round(2), "Protein_g": prot.round(1), "Additives_count": n_add})
x["Sugar_band"] = pd.cut(x.Sugar_g, [-1, 5, 20, 35, 50, 65, 100], labels=["1 Up to 5 g", "2 5 to 20 g", "3 20 to 35 g", "4 35 to 50 g", "5 50 to 65 g", "6 Over 65 g"]).astype(object).fillna("Not known")
x["Additives_band"] = pd.cut(x.Additives_count, [-1, 0, 2, 5, 10, 99], labels=["1 None", "2 1 or 2", "3 3 to 5", "4 6 to 10", "5 Over 10"]).astype(object).fillna("Not known")
x["Label_kind"] = np.select([lab.str.contains("Organic|Biolog", regex=True), lab.str.contains("Vegan"), lab.str.contains("Vegetarian"), lab.str.contains("Fair ?trade", case=False, regex=True)], ["Organic", "Vegan", "Vegetarian", "Fair trade"], "None of these")
x["Known_n"] = known.astype(int)
for c, e in DYES.items():
    x[c] = add.str.contains(rf"\b{e}\b", regex=True).astype(int)
x["Six_n"] = add.str.contains(SIX, regex=True).astype(int)
assert (x.Six_n <= x.Known_n).all()
for c in ("Kind", "Nutri_score", "Processing", "Country", "Sugar_band", "Additives_band", "Label_kind", "Brand"):
    print(c, x[c].value_counts().head(16).to_dict())
g = x.groupby("Kind")
print(g[["Sugar_g", "Kcal", "Additives_count"]].agg(["median", "mean", "count"]).round(1).to_string())
k = x[x.Known_n == 1].groupby("Country")
print(pd.concat([k.size(), k[["Six_n", *DYES]].mean().round(3)], axis=1).nlargest(16, 0).to_string())
print(x[x.Known_n == 1].groupby("Kind")[["Six_n", *DYES]].mean().round(3).to_string())
# the report holds one row a product; without the names, and with rounded values and rare names joined, the model stays small enough for Power BI Desktop
x = x.drop(columns=["Product_code", "Product", "Fat_g", "Saturated_g", "Salt_g", "Protein_g", "Label_kind"])
x["Sugar_g"], x["Kcal"] = (x.Sugar_g * 2).round() / 2, (x.Kcal / 5).round() * 5
for c, least, other in (("Brand", 100, "Smaller brands"), ("Country", 200, "Other countries")):
    x[c] = x[c].where(x.groupby(c)[c].transform("size") >= least, other)
x = x.sort_values(["Kind", "Country", "Brand", "Nutri_score", "Processing", "Additives_count", "Sugar_g", "Kcal"])
x.to_csv(OUT / "sweets.csv", index=False, encoding="utf-8", lineterminator="\n")
print(x.shape, list(x.columns), (OUT / "sweets.csv").stat().st_size / 1e6)
