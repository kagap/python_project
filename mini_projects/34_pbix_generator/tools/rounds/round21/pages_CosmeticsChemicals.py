"""Round 21: chemicals reported in cosmetics (California)."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

PIC = {"1 Makeup": "#E5257F", "2 Nails": "#FF7A2F", "3 Skin care": "#F2B705", "4 Bath": "#17A7C4", "5 Sun": "#8CBF26", "6 Hair care": "#7A4FD0", "7 Hair colour": "#8B4A2B", "8 Other": "#5C6B8A"}
GROUP = {k[2:]: v for k, v in PIC.items() if k != "8 Other"} | {"Fragrance": "#C77DFF", "Personal care": "#2A9D6F", "Teeth and mouth": "#3E7BFA", "Tattoos": "#3A3A4A", "Shaving": "#00B8A9", "Baby": "#FF9EB5"}
CHEM = {"Vitamin A forms": "#F2B705", "Crystalline silica": "#FF7A2F", "Cocamide DEA": "#7A4FD0", "Carbon black": "#3A3A4A", "Talc": "#17A7C4", "Mica": "#8CBF26", "BHA": "#E5257F", "Trade secret": "#8B4A2B", "Triethanolamine": "#2A9D6F", "Mineral oils": "#3E7BFA"}
MANY = {"1 One": "#F2B705", "2 Two": "#FF7A2F", "3 Three": "#E5257F", "4 Four or more": "#7A4FD0"}
L = dict(labels=False)
Y = [2008, 2021]


def pages(clean):
    d = pd.read_csv(clean / "cosmetics.csv", keep_default_na=False, dtype=str)
    u = lambda c, q=d: q.groupby(c).Product_id.nunique().sort_values(ascending=False)
    chem, brands, kinds = u("Chemical"), list(u("Brand").index[:16]), list(u("Kind").index[:18])
    many = [c for c in chem.index if chem[c] >= 100]
    kc = d.groupby("Kind").Product_group.agg(lambda s: s.value_counts().index[0])
    colour = ["Product_group", GROUP]
    gone = {"Titanium dioxide": "#5C6B8A", **{k: CHEM[k] for k in ("Cocamide DEA", "BHA", "Vitamin A forms")}, "Estragole": "#00B8A9"}
    return [
        dict(key="overview", tab="Mirror", kpi=["Products", "Brands", "Reported chemicals", "With titanium dioxide", "Reported as discontinued"], prec=["With titanium dioxide", "Reported as discontinued"], rows=[
            [1, [[1.9, dict(kind="map", cell="Dot", m=["Lipstick x", "Lipstick y"], series="Picture", title="Every dot is 20 products: almost half of the lipstick is makeup. A report is not a warning about a product", ranges=[[-12, 134], [-33, 33]], colors=PIC)],
                 [1, ch("clusteredBarChart", "Product_group", "Products", "Products by group", colors=colour, units=1)]]]]),
        dict(key="chemicals", tab="Chemicals", title="What was reported", rows=[
            [1, [[1.25, ch("clusteredBarChart", "Chemical", "Products", "Apart from titanium dioxide: chemicals reported for 300 products or more", filter=["Chemical", list(CHEM)], colors=["Chemical", CHEM], units=1)],
                 [1, ch("clusteredBarChart", "Product_group", "With titanium dioxide", "Share of products that list titanium dioxide, a white pigment", colors=colour)]]],
            [1.05, [[1, heat("Product_group", "Chemical", "Share of the group", "Every group has its own chemicals: share of its products that list the chemical", [13, 10], first=120, size=10, filter=["Chemical", list(CHEM)])]]]]),
        dict(key="shelf", tab="Shelf", title="Kinds of products", rows=[
            [1, [[1.2, ch("clusteredBarChart", "Kind", "Products", "The eighteen kinds with the most products", filter=["Kind", kinds], colors=["Kind", {k: GROUP[kc[k]] for k in kinds}], units=1)],
                 [1, [ch("clusteredColumnChart", "How_many", "Products", "Almost nine products in ten have one reported chemical", colors=["How_many", MANY], units=1), ch("hundredPercentStackedBarChart", "Product_group", "Products", "Number of reported chemicals by group", series="How_many", colors=["How_many", MANY], **L)]]]]]),
        dict(key="brands", tab="Brands", title="Brands with the most products", rows=[
            [1, [[1, ch("barChart", "Brand", "Products", "The most products in the file: a long bar is not a sign of danger", series="Product_group", filter=["Brand", brands], colors=colour, **L)],
                 [1, rank(["Brand"], ["Products", "Kinds of products", "Reported chemicals", "Reported as discontinued"], "Products", "Brands in numbers")]]]]),
        dict(key="years", tab="Years", title="Reports, removals and exits", rows=[
            [1, [[1.4, ch("columnChart", "Report_year", "Products", "Products by year of the first report (2009 from June, 2020 to June)", series="Product_group", colors=colour, years=Y, **L)],
                 [1, ch("clusteredColumnChart", "Stop_year", "Products", "Products reported as discontinued, 2005 to 2020", series="On_sale", colors=["On_sale", {"Reported as discontinued": "#17A7C4"}], years=[2005, 2021], filter=["On_sale", ["Reported as discontinued"]], **L)]]],
            [1, [[1.4, ch("columnChart", "Removed_year", "Products with a chemical removed", "Products with a chemical removed, by year: cocamide DEA peaks in 2013", series="Chemical", filter=["Chemical", list(gone)], colors=["Chemical", gone], years=Y, **L)],
                 [1, ch("clusteredBarChart", "Chemical", "Share removed later", "Share of products where the chemical was removed later", filter=["Chemical", many], colors=["Chemical", {c: (CHEM | gone).get(c, "#2A9D6F") for c in many}])]]]]),
    ]


D = "DISTINCTCOUNT({T}[Product_id])"
OUT = D.join(("CALCULATE(", ', KEEPFILTERS({T}[Status] = "Removed"))'))
P = {"CosmeticsChemicals": dict(csv="cosmetics.csv", pages=pages, title="What is in the lipstick? Chemicals reported in cosmetics", style="lipstick", rows="Report rows", dims="Product_group,Kind,Chemical,Brand,Product,How_many,Status,On_sale,Report_year,Removed_year,Stop_year,Picture",
    about="",
    source="Chemicals in Cosmetics, California Safe Cosmetics Program, California Department of Public Health, https://data.chhs.ca.gov/dataset/chemicals-in-cosmetics, retrieved on 23 December 2026, licence Creative Commons Attribution (on data.ca.gov). Prepared: 114,635 rows joined into products, spellings of chemicals and brands joined, shares and the picture calculated.",
    m=[f"Products={D}|#,0", 'Brands=CALCULATE(DISTINCTCOUNT({T}[Brand]), KEEPFILTERS({T}[Brand] <> "Not given"))|#,0', 'Reported chemicals=CALCULATE(DISTINCTCOUNT({T}[Chemical]), KEEPFILTERS({T}[Chemical] <> "Trade secret"))|#,0', f"With titanium dioxide=DIVIDE(CALCULATE({D}, KEEPFILTERS({{T}}[Titanium] = 1)), {D})|0.0%",
       f"Reported as discontinued=DIVIDE(CALCULATE({D}, KEEPFILTERS({{T}}[On_sale] = \"Reported as discontinued\")), {D})|0.0%", f"Share of the group=DIVIDE({D}, CALCULATE({D}, REMOVEFILTERS({{T}}[Chemical])))|0.0%", "Kinds of products=DISTINCTCOUNT({T}[Kind])|0",
       f"Products with a chemical removed={OUT}|#,0", f"Share removed later=DIVIDE({OUT}, {D})|0.0%", "Lipstick x=AVERAGE({T}[Dot_x])|0", "Lipstick y=AVERAGE({T}[Dot_y])|0"])}
P["CosmeticsChemicals"]["about"] = ("Companies that sell cosmetics in California must tell the state which products contain an ingredient that is known or suspected to cause cancer, birth defects or other harm to reproduction. This report counts the 36,972 products in that public file, each product once, first reported from 17 June 2009 to 23 June 2020. The file has no newer reports. "
    "An entry does not mean that a product is unsafe, that it breaks a rule or that it is above a limit. The file has no amounts, and some chemicals are listed for a certain form only, for example titanium dioxide as fine dust in the air. A brand with many entries may simply sell many products or report with care, and a missing brand proves nothing: only companies with cosmetic sales of one million dollars or more must report, and the programme says that some do not. "
    "Spellings and forms of the same chemical were joined; vitamin A forms are retinol and its esters. Trade secret means that the company reported a chemical but asked to keep its name hidden. A product with several shades counts once. A product listed in two groups counts in the first one; in the chart of kinds it counts in each kind. "
    "A chemical counts as removed when all its entries for the product have a removal date; the file does not say why, and such products stay in the totals. Dates of removal with an impossible year are left out of the chart by year. Reported as discontinued is what companies told the state, so many products without a date may also be gone. Letters lost in the source are shown as a question mark.")
