"""Round 26: waste in Europe as a collage of torn packaging (the measures come from round 22)."""
import runpy
from pathlib import Path

import pandas as pd
from pages1 import ch

R = Path(__file__).resolve().parents[1]
OLD = runpy.run_path(str(R / "round22" / "pages_WasteEurope.py"))["P"]["WasteEurope"]
INK, RED, NAVY, BLUE, GREEN, YELLOW, CREAM = "#22160C", "#C62F1D", "#143C86", "#2C7FC4", "#1D6B45", "#F4B51E", "#FFF6E0"
E = "EU (27 countries)"
BAND = {"1 Under 15%": "#8A1208", "2 15 to 30%": "#E0452B", "3 30 to 45%": "#FFF3D2", "4 45 to 55%": "#3C8BD0", "5 55% or more": "#12357C", "6 No recent number": "#B4854C"}
TRT = {"1 Recycled": NAVY, "2 Composted or digested": GREEN, "3 Burnt": "#D6391F", "4 Landfilled or dumped": INK}
MAT = {"Paper and cardboard": "#A8652E", "Plastic": "#D6391F", "Glass": GREEN, "Wood": YELLOW, "Metal": "#5C6B78"}
FOOD = {"1 Homes": "#D6391F", "2 Restaurants and canteens": YELLOW, "3 Shops": "#2C7FC4", "4 Food factories": "#5B2E6B", "5 Farms and fishing": GREEN}
ROAD = {"Germany": INK, "Slovenia": BLUE, "Lithuania": "#C62F1D", "Italy": GREEN, "Poland": "#7A2E86", "Romania": "#FFF6E0"}
t = lambda text, size, ink=INK, **q: dict(kind="text", text=text, size=size, ink=ink, **q)
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "waste.csv", low_memory=False, keep_default_na=False)
    n = d[d.Newest.eq("Yes") & d.Area.isin(["EU country", "Other country"])]
    val = lambda q, c: q.assign(V=pd.to_numeric(q[c]))
    r = val(n[n.Part.eq("Recycling rate")], "Rate")
    ends = list(r.nlargest(6, "V").Country) + list(r[r.Area.eq("EU country")].nsmallest(6, "V").Country)
    lf = list(val(n[n.Part.eq("Treated") & n.Treatment.eq("4 Landfilled or dumped")], "Kg").nlargest(14, "V").Country)
    a = val(d[d.Part.eq("Recycling rate") & d.Area.eq("EU country")], "Rate").pivot_table(index="Country", columns="Year_no", values="V")
    up = list((a["2024"] - a["2004"]).nlargest(9).index)
    fd = list(val(n[n.Part.eq("Food") & n.Food_source.eq("All sources")], "Kg").nlargest(15, "V").Country)
    split = ["Food_source", list(FOOD)]
    band = dict(zip(r.Country, r.Band))
    return [
        dict(key="overview", tab="The box", free=[
            [50, 112, 608, 596, dict(kind="map", cell="Dot", m=["Map x", "Map y"], series="Band", title="", ranges=[[-1900, 2060], [-1840, 2270]], colors=BAND, axes=False)],
            [762, 418, 486, 282, ch("clusteredColumnChart", "Country", "Recycling rate now", "The six best in the data and the six lowest in the EU", filter=["Country", ends], colors=["Country", {c: NAVY if band[c][0] in "45" else RED for c in ends}], sort=["m", "Recycling rate now", "Descending"], title_size=13)],
            [1062, 198, 212, 180, t("of town waste in the EU\nwas recycled or composted\nin 2024. In 2000 it was 27%.\n\nThe map shows the newest\nrate of each country.", 13, bold=True)]]),
        dict(key="treatment", tab="Landfill", free=[
            [44, 232, 846, 460, ch("columnChart", "Year_no", "Kg a person treated", "What the EU does with town waste, kg a person (no landfill number for 2023)", series="Treatment", filter=["Country", [E]], colors=["Treatment", TRT], years=[1994, 2025], title_size=13, **L)],
            [950, 226, 296, 466, ch("clusteredBarChart", "Country", "Landfilled now (kg a person)", "Who buries most, kg a person", filter=["Country", lf], colors=["Country", {c: INK for c in lf}], units=1, title_size=13)]]),
        dict(key="recycling", tab="Climbers", free=[
            [40, 346, 1200, 350, ch("lineChart", "Year_no", "Recycling rate", "Recycled share of town waste (Poland changed its counting in 2023)", series="Country", filter=["Country", list(ROAD)], colors=["Country", ROAD], years=[2000, 2024], title_size=13, **L)],
            [456, 38, 464, 256, ch("clusteredBarChart", "Country", "Points gained since 2004", "Percentage points gained, 2004 to 2024", filter=["Country", up], units=1, colors=["Country", {c: RED if c == "Lithuania" else GREEN for c in up}], title_size=13)],
            [956, 192, 290, 130, t("Latvia and Slovakia climbed\nalmost as far. Germany was\nalready at 56% in 2004.\nRomania stands still at 12%.", 16, bold=True)]]),
        dict(key="packaging", tab="Wrappers", free=[
            [490, 246, 752, 446, ch("columnChart", "Year_no", "Packaging waste (kg a person)", "Packaging waste in the EU, kg a person", series="Material", filter=["Country", [E]], colors=["Material", MAT], years=[2004, 2025], title_size=13, **L)],
            [36, 282, 386, 268, ch("clusteredBarChart", "Material", "Packaging recycled in the EU", "How much of it is recycled", filter=["Material", list(MAT)], colors=["Material", MAT], title_size=13)],
            [26, 588, 290, 110, t("Plastic is recycled half as often\nas paper: 42% against 86%.\nWood does no better: 39%.", 15, bold=True)]]),
        dict(key="food", tab="Leftovers", free=[
            [62, 138, 516, 516, ch("donutChart", "Food_source", "Food waste in the EU (kg a person)", "", filter=split, colors=["Food_source", FOOD], legend=False, units=1)],
            [690, 202, 552, 500, ch("barChart", "Country", "Food waste (kg a person)", "Food waste by source, kg a person", series="Food_source", filter=["Country", fd], also=split, colors=["Food_source", FOOD], title_size=13, **L)],
            [674, 90, 262, 66, t("for each person in the EU, 2024.\nHomes waste more than all\nthe others together: 69 kg.", 13, bold=True)]]),
    ]


Q = lambda c, v: f'KEEPFILTERS({{T}}[{c}] = "{v}")'
P = {"WasteEurope": dict(OLD, pages=pages, style="junk_collage", m=OLD["m"] + [
    f"Landfilled now (kg a person)=CALCULATE(SUM({{T}}[Kg]), {Q('Part', 'Treated')}, {Q('Newest', 'Yes')}, {Q('Treatment', '4 Landfilled or dumped')})|#,0",
    f"Packaging recycled in the EU=CALCULATE(SUM({{T}}[Rate]), {Q('Part', 'Packaging recycled')}, {Q('Newest', 'Yes')}, {{T}}[Country] = \"{E}\")|0%"],
    about=OLD["about"].replace("page Treatment", "page Landfill").replace("and is grey", "and has the colour of the cardboard on the map, like all land without a recent number") + " The large printed numbers are for the whole EU, or for Lithuania on the page Climbers, and do not change with a filter.")}
