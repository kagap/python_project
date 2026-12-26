"""Round 22: waste and recycling in Europe."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

BAND = {"1 Under 15%": "#C0392B", "2 15 to 30%": "#F0843C", "3 30 to 45%": "#F2C230", "4 45 to 55%": "#7CC36A", "5 55% or more": "#1F8A45", "6 No recent number": "#C9D3CE"}
TRT = {"1 Recycled": "#2F80ED", "2 Composted or digested": "#2E9E4F", "3 Burnt": "#F2B705", "4 Landfilled or dumped": "#8C5A2B"}
MAT = {"Paper and cardboard": "#2F80ED", "Plastic": "#F2B705", "Glass": "#2E9E4F", "Wood": "#8C5A2B", "Metal": "#7D8A97"}
FOOD = {"1 Homes": "#E5533D", "2 Restaurants and canteens": "#F2B705", "3 Shops": "#2F80ED", "4 Food factories": "#7D4FC4", "5 Farms and fishing": "#2E9E4F"}
E = "EU (27 countries)"
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "waste.csv", low_memory=False, keep_default_na=False)
    n = d[d.Newest.eq("Yes")]
    num = lambda s: pd.to_numeric(s)
    r = n[n.Part.eq("Recycling rate") & n.Area.ne("EU total")].assign(Rate=lambda x: num(x.Rate))
    colour = lambda names: ["Country", {c: BAND[b] for c, b in zip(r.Country, r.Band) if c in names}]
    top = list(r.nlargest(17, "Rate").Country)
    low = list(r.nsmallest(17, "Rate").Country)
    eu = sorted(d[d.Area.eq("EU country")].Country.unique())
    g = n[n.Part.eq("Thrown away") & n.Area.ne("EU total")].assign(Kg=lambda x: num(x.Kg))
    big = list(g.nlargest(18, "Kg").Country)
    lines = ["Germany", "Slovenia", "Lithuania", "Italy", "Poland", "Romania"]
    LC = dict(zip(lines, ("#1F8A45", "#2F80ED", "#7D4FC4", "#17A2A2", "#E5533D", "#8C5A2B")))
    pp = n[n.Part.eq("Packaging") & n.Material.eq("Plastic") & n.Area.eq("EU country")].assign(Kg=lambda x: num(x.Kg)).nlargest(14, "Kg").Country
    ev = [f for f in ["Germany", "France", "Italy", "Spain", "Poland", "Netherlands", "Belgium", "Sweden", "Austria", "Czechia", "Portugal", "Greece", "Finland", "Denmark"]]
    fd = n[n.Part.eq("Food") & n.Food_source.eq("All sources") & n.Area.ne("EU total")].assign(Kg=lambda x: num(x.Kg))
    fd_all = list(fd.nlargest(18, "Kg").Country)
    split = ["Food_source", list(FOOD)]
    return [
        dict(key="overview", tab="Map", kpi=["Waste a person, EU (kg)", "Recycled in the EU", "Landfilled a person, EU (kg)", "Packaging a person, EU (kg)", "Food waste a person, EU (kg)"], prec=["Recycled in the EU"], rows=[
            [1, [[1.25, dict(kind="map", cell="Dot", m=["Map x", "Map y"], series="Band", title="The share of town waste that is recycled or composted, newest year", ranges=[[-2500, 2100], [-2050, 2300]], colors=BAND)],
                 [1, [ch("clusteredBarChart", "Country", "Recycling rate now", "The best: Germany recycles more than two thirds", filter=["Country", top[:12]], colors=colour(top)), ch("clusteredBarChart", "Country", "Recycling rate now", "The lowest: Kosovo and North Macedonia report 0%", filter=["Country", low[:12]], colors=colour(low))]]]]]),
        dict(key="recycling", tab="Recycling", title="Who learned to recycle", rows=[
            [1, [[1.15, ch("lineChart", "Year_no", "Recycling rate", "Six different roads: recycled share of town waste (Poland changed its counting in 2023)", series="Country", filter=["Country", lines], colors=["Country", LC], years=[2000, 2024], **L)],
                 [1, ch("clusteredBarChart", "Country", "Points gained since 2004", "Percentage points gained from 2004 to 2024", filter=["Country", eu], units=1, colors=["Country", {c: BAND[b] for c, b in zip(r.Country, r.Band)}])]]]]),
        dict(key="treatment", tab="Treatment", title="Where the rubbish goes", rows=[
            [1, [[1, ch("columnChart", "Year_no", "Kg a person treated", "The EU: landfill shrinks, everything else grows (kg a person, 2023 not complete)", series="Treatment", filter=["Country", [E]], colors=["Treatment", TRT], years=[1994, 2025], **L)]]],
            [1.15, [[1.5, ch("hundredPercentStackedColumnChart", "Country", "Kg a person treated now", "What happens to town waste, newest year", series="Treatment", filter=["Area", ["EU country"]], colors=["Treatment", TRT], **L)], [1, ch("clusteredBarChart", "Country", "Kg a person thrown away now", "Most town waste: kg a person", filter=["Country", big[:12]], colors=colour(big), units=1)]]]]),
        dict(key="packaging", tab="Packaging", title="Boxes, bottles and wrappers", rows=[
            [1, [[1.2, ch("columnChart", "Year_no", "Packaging waste (kg a person)", "Packaging waste in the EU, kg a person", series="Material", filter=["Country", [E]], colors=["Material", MAT], years=[2004, 2025], **L)], [1, ch("lineChart", "Year_no", "Packaging recycled", "Recycled share of packaging in the EU: plastic stays far behind paper", series="Material", filter=["Country", [E]], colors=["Material", MAT], years=[2005, 2024], **L)]]],
            [1.15, [[1.35, heat("Country", "Material", "Packaging recycled now", "Recycled share of packaging, newest year (over 100% can happen, see About)", [14, 5], filter=["Country", ev], also=["Material", list(MAT)], size=9, first=100)], [1, ch("clusteredBarChart", "Country", "Plastic packaging (kg a person)", "Most plastic packaging: kg a person", filter=["Country", list(pp)[:12]], colors=["Country", dict.fromkeys(pp, MAT["Plastic"])], units=1)]]]]),
        dict(key="food", tab="Food", title="Food in the bin", rows=[
            [1, [[1.35, ch("barChart", "Country", "Food waste (kg a person)", "Food waste by source, kg a person: Cyprus and Denmark lead", series="Food_source", filter=["Country", fd_all], also=split, colors=["Food_source", FOOD], **L)],
                 [1, [ch("clusteredBarChart", "Food_source", "Food waste in the EU (kg a person)", "In the EU, more than half comes from homes: kg a person", filter=split, colors=["Food_source", FOOD], units=1),
                      ch("clusteredBarChart", "Country", "Food waste at home (kg a person)", "Food thrown away at home, kg a person", filter=["Country", list(n[n.Part.eq("Food") & n.Food_source.eq("1 Homes") & n.Area.ne("EU total")].assign(Kg=lambda x: num(x.Kg)).nlargest(8, "Kg").Country)], units=1)]]]]]),
    ]


Q = lambda c, v: f'KEEPFILTERS({{T}}[{c}] = "{v}")'
s = lambda col, *f: f"CALCULATE(SUM({{T}}[{col}]), " + ", ".join(f) + ")"
NOW, EUQ = Q("Newest", "Yes"), f'{{T}}[Country] = "{E}"'
P = {"WasteEurope": dict(csv="waste.csv", pages=pages, title="Europe's bins: half recycled, one fifth buried", style="recycle", rows="Data rows", dims="Country,Area,Treatment,Material,Food_source,Band,Year_no,Newest,Note,Part",
    about="How much waste the people of Europe make, and what happens to it. Town waste (municipal waste) is what homes throw away, with similar waste from shops, offices and schools; waste from industry and building is not in it. In 2024 it was 513 kg a person in the EU: 253 kg were recycled or composted and 106 kg were landfilled. The recycling rate counts material recycling, composting and digestion together, as a share of the waste made. Newest means 2024, or 2023 or 2022 where a country has not sent 2024 yet: Albania, North Macedonia, Romania and Serbia for town waste, Bulgaria, Hungary and Romania for packaging, Bulgaria, Germany and Romania for food. Turkey has no rate after 2021 and is grey. Countries report to Eurostat themselves and do not count alike, so small differences mean little. Many numbers are estimates or have a break in the series; the column Note on the page Details shows it. Poland changed its counting for 2023, and its rate fell from 40.9% to 27.6% in one year. The EU landfill number for 2023 is missing, so that year has no column on the page Treatment. A packaging rate can be over 100% when a country reports more recycling than waste; the table does not say why. The rules of counting for packaging changed around 2020, so rates before and after are not fully comparable. Food waste includes parts that cannot be eaten, such as bones and peel, and the table starts in 2020. The map is made of dots of 54 km and is not a statement about borders.",
    source="Eurostat, tables env_wasmun, cei_wm011, env_waspac, cei_wm020 and env_wasfw, https://ec.europa.eu/eurostat/databrowser, retrieved on 24 December 2026; reuse is authorised provided the source is acknowledged. Map: Natural Earth 1:50m, naturalearthdata.com, public domain. Prepared: tables put into one, names of countries and materials written out, newest year marked, dots of the map calculated.",
    m=[f"Waste a person, EU (kg)={s('Kg', Q('Part', 'Thrown away'), NOW, EUQ)}|#,0", f"Recycled in the EU={s('Rate', Q('Part', 'Recycling rate'), NOW, EUQ)}|0.0%", f"Landfilled a person, EU (kg)={s('Kg', Q('Part', 'Treated'), NOW, EUQ, '{T}[Treatment] = ' + chr(34) + '4 Landfilled or dumped' + chr(34))}|#,0",
       f"Packaging a person, EU (kg)={s('Kg', Q('Part', 'Packaging'), NOW, EUQ, '{T}[Material] = ' + chr(34) + 'All packaging' + chr(34))}|#,0", f"Food waste a person, EU (kg)={s('Kg', Q('Part', 'Food'), NOW, EUQ, '{T}[Food_source] = ' + chr(34) + 'All sources' + chr(34))}|#,0",
       f"Recycling rate now={s('Rate', Q('Part', 'Recycling rate'), NOW)}|0%", f"Recycling rate={s('Rate', Q('Part', 'Recycling rate'))}|0%",
       "Points gained since 2004=VAR a = " + s("Rate", Q("Part", "Recycling rate"), "{T}[Year_no] = 2004") + " VAR b = " + s("Rate", Q("Part", "Recycling rate"), "{T}[Year_no] = 2024") + " RETURN IF(NOT ISBLANK(a) && NOT ISBLANK(b), 100 * (b - a))|0",
       f"Kg a person treated={s('Kg', Q('Part', 'Treated'))}|#,0", f"Kg a person treated now={s('Kg', Q('Part', 'Treated'), NOW)}|#,0", f"Kg a person thrown away now={s('Kg', Q('Part', 'Thrown away'), NOW)}|#,0",
       f"Packaging waste (kg a person)={s('Kg', Q('Part', 'Packaging'), 'KEEPFILTERS({T}[Material] <> ' + chr(34) + 'All packaging' + chr(34) + ')')}|0.0", f"Packaging recycled={s('Rate', Q('Part', 'Packaging recycled'), 'KEEPFILTERS({T}[Material] <> ' + chr(34) + 'All packaging' + chr(34) + ')')}|0%", f"Packaging recycled now={s('Rate', Q('Part', 'Packaging recycled'), NOW)}|0%",
       f"Plastic packaging (kg a person)={s('Kg', Q('Part', 'Packaging'), NOW, Q('Material', 'Plastic'))}|0.0", f"Food waste (kg a person)={s('Kg', Q('Part', 'Food'), NOW)}|#,0", f"Food waste in the EU (kg a person)={s('Kg', Q('Part', 'Food'), NOW, EUQ)}|#,0", f"Food waste at home (kg a person)={s('Kg', Q('Part', 'Food'), NOW, Q('Food_source', '1 Homes'))}|#,0",
       "Map x=AVERAGE({T}[Dot_x])|0", "Map y=AVERAGE({T}[Dot_y])|0"])}
