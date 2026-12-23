"""Round 21: Chemicals in Cosmetics (California) -> cosmetics.csv, one row for each product, chemical and kind of product. python -I prep_CosmeticsChemicals.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "CosmeticsChemicals", Path(sys.argv[2])
d = pd.read_csv(RAW / "cscpopendata.csv", keep_default_na=False, dtype=str)
d = d.apply(lambda c: c.str.strip())
# different spellings and forms of one chemical are joined; everything else keeps the name of the source
JOIN = {"Titanium dioxide": ["Titanium dioxide", "Titanium dioxide (airborne, unbound particles of respirable size)"],
        "Vitamin A forms": ["Retinol/retinyl esters, when in daily dosages in excess of 10,000 IU, or 3,000 retinol equivalents.", "Retinyl palmitate", "Vitamin A palmitate", "Retinol", "Vitamin A", "Retinyl acetate", "Retinol palmitate", "Acetic acid, retinyl ester"],
        "Cocamide DEA": ["Cocamide diethanolamine", "Cocamide DEA", "Cocamide diethanolamine (DEA)"], "Carbon black": ["Carbon black", "Carbon black (airborne, unbound particles of respirable size)", "Carbon-black extracts"],
        "Talc": ["Talc", "Cosmetic talc", "Talc (powder)"], "Crystalline silica": ["Silica, crystalline (airborne particles of respirable size)", "Quartz"], "Mineral oils": ["Mineral oils, untreated and mildly treated"],
        "BHA": ["Butylated hydroxyanisole"], "Trade secret": ["Trade Secret"], "Formaldehyde": ["Formaldehyde (gas)", "Formaldehyde", "Formaldehyde solution"],
        "Coffee": ["Coffee", "Coffea arabica extract", "Coffee extract", "Coffee bean extract", "Extract of coffee bean"], "Aloe vera leaf extract": ["Aloe vera, whole leaf extract", "Aloe vera, non-decolorized whole leaf extract"],
        "Coal tar": ["Coal tars", "Coal Tar", "Coal tar solution", "Coal tar extract", "Distillates (coal tar)"], "Lauramide DEA": ["Lauramide DEA", "Lauramide diethanolamine"]}
back = {v: k for k, l in JOIN.items() for v in l}
print("names not in the file:", set(back) - set(d.ChemicalName))
GROUP = {"Makeup Products (non-permanent)": "Makeup", "Nail Products": "Nails", "Skin Care Products": "Skin care", "Bath Products": "Bath", "Sun-Related Products": "Sun", "Hair Care Products (non-coloring)": "Hair care", "Hair Coloring Products": "Hair colour",
         "Fragrances": "Fragrance", "Personal Care Products": "Personal care", "Oral Hygiene Products": "Teeth and mouth", "Tattoos and Permanent Makeup": "Tattoos", "Shaving Products": "Shaving", "Baby Products": "Baby"}
PICTURE = ["Makeup", "Nails", "Skin care", "Bath", "Sun", "Hair care", "Hair colour", "Other"]
# some letters were already lost in the source (U+FFFD): an apostrophe where it is clear, else a question mark inside a word and nothing at its end
clean = lambda s: s.str.replace("\ufffds\\b", "'s", regex=True).str.replace("\\b([LlDd])\ufffd(?=[AEIOUaeiou])", r"\1'", regex=True).str.replace("(?<=\\w)\ufffd(?=\\w)", "?", regex=True).str.replace("\ufffd", "").str.split().str.join(" ")
date = lambda s: pd.to_datetime(s, format="%m/%d/%Y", errors="coerce")

d["Product_id"] = d.CDPHId.astype(int)
d["Chemical"] = d.ChemicalName.map(back).fillna(d.ChemicalName)
d["Kind"] = d.SubCategory.str.replace(r"\s*\((making a cosmetic claim|coloring|excluding[^)]*)\)", "", regex=True).str.strip()
d["Product"] = clean(d.ProductName)
b = clean(d.BrandName)
best = b.groupby(b.str.casefold()).agg(lambda s: s.value_counts().index[0])          # one spelling for a brand: the commonest
d["Brand"] = b.str.casefold().map(best).replace("", "Not given")
d["gone"], d["left"] = date(d.ChemicalDateRemoved), d.DiscontinuedDate.ne("")
d["rem"] = d.ChemicalDateRemoved.ne("")

one = d.groupby("Product_id").agg(Product_group=("PrimaryCategory", "first"), Product=("Product", "first"), Brand=("Brand", "first"), first=("InitialDateReported", lambda s: date(s).min()), stop=("DiscontinuedDate", "first"), Chemicals_in_product=("Chemical", "nunique"))
one["Product_group"] = one.Product_group.map(GROUP)
assert one.Product_group.notna().all()
one["Report_year"] = one["first"].dt.year
one["On_sale"] = one.stop.ne("").map({True: "Reported as discontinued", False: "No end reported"})
one["Stop_year"] = date(one.stop).dt.year.astype("Int64")
one["How_many"] = one.Chemicals_in_product.map(lambda n: "1 One" if n == 1 else "2 Two" if n == 2 else "3 Three" if n == 3 else "4 Four or more")
one["Picture"] = one.Product_group.where(one.Product_group.isin(PICTURE), "Other").map({g: f"{i + 1} {g}" for i, g in enumerate(PICTURE)})

# the picture: a dot for every 20 products; the dots fill a lipstick from the top, one group after another
STEP, cells = 20, []
half = lambda y: 17 if y > 66 else 22 if y > 34 else 27                                # half of the width: bullet, golden ring, tube
row, y = 0, 132.0
need = sum(-(-n // STEP) for n in one.Picture.value_counts())
while len(cells) < need:
    h = half(y)
    if not (62 < y <= 66 or 30 < y <= 34):                                             # gaps between the parts
        x = -h + (row % 2) * 0.8
        while x <= h:
            if y <= 112 + (x + 17) * 20 / 34 or y <= 66:                                # the slanted tip
                cells.append((round(x, 2), round(y, 2)))
            x += 1.6
    y, row = y - 1.75, row + 1
print("dots", need, "lowest", y)
one = one.sort_values(["Picture", "Report_year"], kind="stable")
k = one.groupby("Picture").cumcount() // STEP
name = one.Picture + " " + (k + 1).astype(str)
order = {n: i for i, n in enumerate(dict.fromkeys(name))}
one["Dot"], one["Dot_x"], one["Dot_y"] = name, name.map(lambda n: cells[order[n]][1]), name.map(lambda n: cells[order[n]][0])          # lying on its side, the tip to the right

g = d.groupby(["Product_id", "Chemical"]).agg(Removed=("rem", "all"), gone=("gone", "max"))
g["Removed_year"] = g.gone.dt.year.where(g.Removed & g.gone.dt.year.between(2009, 2020)).astype("Int64")     # 2000, 2103 and 2104 are typing errors
print("removed, year not usable", (g.Removed & g.Removed_year.isna()).sum())
g["Status"] = g.Removed.map({True: "Removed", False: "Listed"})
t = d[["Product_id", "Chemical", "Kind"]].drop_duplicates().merge(g[["Status", "Removed_year"]].reset_index(), on=["Product_id", "Chemical"]).merge(one.drop(columns=["first", "stop"]).reset_index(), on="Product_id")
t["Titanium"] = t.Chemical.eq("Titanium dioxide").astype(int)
t.to_csv(CLEAN / "cosmetics.csv", index=False)

print(len(t), t.nunique().to_dict())
u = lambda c, q=t: q.groupby(c).Product_id.nunique().sort_values(ascending=False)
print(u("Product_group").to_dict(), u("Picture").to_dict(), u("How_many").to_dict(), u("On_sale").to_dict(), sep="\n")
print(u("Chemical").head(26).to_string()); print(u("Kind").head(22).to_string()); print(u("Brand").head(20).to_string())
print("titanium share", (u("Product_group", t[t.Titanium == 1]) / u("Product_group")).round(3).to_dict(), t[t.Titanium == 1].Product_id.nunique() / t.Product_id.nunique())
r = t[t.Status == "Removed"]; a = pd.DataFrame({"r": u("Chemical", r), "n": u("Chemical")}).dropna(); a["s"] = a.r / a.n; print("removed products", r.Product_id.nunique()); print(a[a.n >= 50].sort_values("s", ascending=False).head(14).to_string())
print(r.drop_duplicates(["Product_id", "Chemical"]).groupby("Removed_year").Product_id.nunique().to_dict()); print(r[r.Chemical == "Cocamide DEA"].groupby("Removed_year").Product_id.nunique().to_dict())
x = t[t.Titanium == 0]; print((x.groupby(["Product_group", "Chemical"]).Product_id.nunique().unstack(fill_value=0)[u("Chemical").index[1:13]].div(u("Product_group"), axis=0) * 100).round(1).to_string())
print(u("Report_year").sort_index().to_dict()); s = one.On_sale.str.startswith("Rep").groupby(one.Report_year).mean(); print(s.round(3).to_dict()); print(one[one.On_sale.str.startswith("Rep")].Stop_year.value_counts().sort_index().to_dict())
print(sorted(x for x in t.Brand.unique() if any(ord(c) > 127 or c == "?" for c in x))[:40]); print(t[t.Brand == "Not given"].Product_id.nunique())
