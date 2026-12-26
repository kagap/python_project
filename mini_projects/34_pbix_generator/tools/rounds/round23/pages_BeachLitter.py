"""Round 23: litter on the beaches of the North-East Atlantic."""
import pandas as pd
from pages1 import ch

RED, BLUE, GREEN, YELL, ORANGE, TEAL, PINK, GREY, INK = "#D8342B", "#1F5FA8", "#1E8A5A", "#F4B81C", "#EE7623", "#14919B", "#E86A92", "#C9B48F", "#22303C"
BAND = {"Land": "#C8CDBB", "1 Up to 100": GREEN, "2 100 to 300": "#E0A100", "3 300 to 1,000": ORANGE, "4 Over 1,000": "#B3141F"}
SMALL = [("Caps and lids", 56, 330), ("Crisp and sweet packets, lolly sticks", 34, 560), ("Drink bottles", 318, 628), ("Cutlery, trays and straws", 560, 628), ("Shotgun cartridges", 806, 628), ("Cotton bud sticks", 978, 456), ("Toys and party poppers", 978, 262), ("Plastic shoes and sandals", 742, 118)]
KPI = {n: f"{n}: found" for n, _, _ in SMALL}


def pages(clean):
    d = pd.read_csv(clean / "litter.csv", low_memory=False, keep_default_na=False)
    i = d[(d.Part == "Item") & (d.Place == "Other beaches")]
    i = i.assign(Pieces=i.Pieces.astype(float)).groupby("Item").Pieces.sum().drop("All other kinds").nlargest(14)
    bits = [k for k in i.index if k.startswith("Plastic and foam")]
    cols = ["Item", {k: RED if k in bits else BLUE if any(q in k for q in ("String", "Rope", "net", "Oyster", "Tangled")) else TEAL for k in i.index}]
    big = d[(d.Part == "Survey")].Country.unique()
    since = lambda **k: k
    return [
        dict(key="overview", tab="Found", free=[
            [380, 268, 420, 170, dict(kind="kpi", m="Pieces on a typical 100 metres", size=118, color=RED, font="Arial Black", label=False)],
            *[[x + 10, y + 5, 138, 36, dict(kind="kpi", m=KPI[n], size=19, color=RED, font="Arial Black", label=False)] for n, x, y in SMALL]]),
        dict(key="kinds", tab="Top finds", free=[
            [58, 134, 740, 552, ch("clusteredBarChart", "Item", "Share of the pieces", "Share of all pieces, 2018 to 2023. Red: bits and pieces. Blue: fishing and string", filter=["Item", list(i.index)], colors=cols, title_size=13)],
            [884, 160, 236, 140, dict(kind="kpi", m="Plastic share", size=64, color=RED, font="Arial Black", label=False)]]),
        dict(key="edsvik", tab="Edsvik", free=[
            [66, 98, 720, 150, dict(kind="kpi", m="Edsvik in April 2022", size=112, color=RED, font="Arial Black", label=False)],
            [350, 350, 770, 326, ch("clusteredColumnChart", "Year_no", "Largest survey of the year", "Edsvik: pieces in the largest survey of each year. In 2023 the flood was gone", filter=["Beach", ["Edsvik"]], colors=["Year_no", {}], years=[2009, 2024], units=1, title_size=13)]]),
        dict(key="beaches", tab="Beaches", free=[
            [50, 40, 562, 640, dict(kind="map", cell="Dot", m=["Map x", "Map y"], series="Band", title="Each coloured dot is a beach: pieces on 100 metres, middle survey of 2018 to 2023", ranges=[[-1800, 1350], [-2100, 2000]], colors=BAND, axes=False, title_size=12)],
            [704, 208, 412, 366, ch("clusteredBarChart", "Country", "Pieces on a typical 100 metres", "Middle survey by country, 2018 to 2023", filter=["Country", [c for c in big if c not in ("Belgium", "(all)")]], colors=["Country", {"Ireland": GREEN, "Greenland": GREEN, "Germany": GREEN, "Iceland": GREEN, "Netherlands": "#E0A100", "Spain": "#E0A100", "Denmark": "#E0A100", "Portugal": "#E0A100", "Norway": ORANGE, "France": ORANGE, "United Kingdom": ORANGE, "Sweden": ORANGE, "Isle of Man": ORANGE}], units=1, title_size=13)]]),
        dict(key="bans", tab="Sticks", free=[
            [496, 54, 320, 128, dict(kind="kpi", m="Cotton bud sticks, change", size=74, color=RED, font="Arial Black", label=False)],
            [58, 284, 756, 400, ch("lineChart", "Year_no", "Pieces on the same beaches", "Pieces on 100 metres, average of the same 92 beaches", series="Item", filter=["Item", ["Cotton bud sticks", "Balloons", "Cutlery, trays and straws", "Drink bottles"]], colors=["Item", {"Cotton bud sticks": RED, "Balloons": BLUE, "Cutlery, trays and straws": "#D08A00", "Drink bottles": GREEN}], years=[2018, 2023], title_size=14)]]),
    ]


K = lambda c: f"KEEPFILTERS({c})"
Y = "{T}[Year_no] >= 2018"
found = lambda n: f'DIVIDE(CALCULATE(SUM({{T}}[Found_n]), {{T}}[Part] = "Item", {{T}}[Item] = "{n}"), CALCULATE(SUM({{T}}[Surveys_n]), {{T}}[Part] = "Item", {{T}}[Item] = "{n}"))'
O = 'CALCULATE(SUM({T}[Pieces]), KEEPFILTERS({T}[Part] = "Item"), KEEPFILTERS({T}[Place] = "Other beaches")'
SB = lambda n, y: f'CALCULATE(SUM({{T}}[Per_100m]), {{T}}[Part] = "Same beaches", {{T}}[Item] = "{n}", {{T}}[Year_no] = {y})'
P = {"BeachLitter": dict(csv="litter.csv", pages=pages, title="What the sea left behind", style="message_bottle", rows="Rows of data", date="Survey_date", dims="Country,Sea,Year_no,Item,Material,Place,Band,Part",
    about="Litter that people counted on beaches of the North-East Atlantic, from Greenland to Madeira, in the monitoring of OSPAR. A survey is one walk over a fixed stretch of 100 metres, several times a year on most beaches. The table holds 4,768 surveys from 2010 to October 2023; the pages use the 2,825 surveys of 201 beaches from 2018 to 2023, unless a title says otherwise. "
          "The typical beach is the median, the middle survey: 218 pieces. The European threshold for a coast in good state is 20 pieces; about 95 of 100 surveys found more. The threshold is meant for the median of a whole coast, not for one survey. The percentages on the first page say in how many surveys a thing turned up at least once. Shopping bags, bottles and so on follow the list of OSPAR, so some kinds are mixed: cutlery includes trays and straws, and toys include party poppers. "
          "Edsvik in Sweden is a special case. Its counts reach 216,271 pieces, but they are estimates: notes from 2016 to 2020 say that small pieces were counted in strips of 1 to 10 metres and multiplied. No note explains the count of 2022. The page Top finds leaves Edsvik out, because it holds 34% of all pieces since 2018. "
          "The page Sticks follows the 92 beaches that were surveyed in each year from 2018 to 2023. Many kinds of litter fell in 2021, not only the banned ones, so the ban is not proven as the cause. Beaches are chosen by the countries and are not a random sample; people and methods differ, so countries are compared with care. Wax, oil and remarks are left out. The map leaves out 34 beaches in Greenland, Svalbard, the Azores and Madeira.",
    source="OSPAR Commission, Marine Litter Beach Monitoring, 100 metre surveys 2015 to 2023 and the snapshot of 16 February 2016 for earlier years, ODIMS, https://odims.ospar.org, retrieved on 24 December 2026. Licence: Creative Commons Zero (CC0), as the data policy of ODIMS says. EU threshold as given in the OSPAR file on the Quality Status Report 2023. Map: Natural Earth 1:50m, public domain. Prepared: yearly files put together, repeated surveys removed, kinds that were later split in two joined again, kinds named in plain words, positions of beaches turned into a map.",
    m=['Pieces on a typical 100 metres=CALCULATE(MEDIAN({T}[Pieces]), KEEPFILTERS({T}[Part] = "Survey"), KEEPFILTERS({T}[Year_no] >= 2018))|#,0', *[f"{KPI[n]}={found(n)}|0%" for n, _, _ in SMALL],
       f"Share of the pieces=DIVIDE({O}), {O}, REMOVEFILTERS({{T}}[Item])))|0.0%", f'Plastic share=DIVIDE({O}, {{T}}[Material] = "Plastic"), {O}))|0%',
       'Edsvik in April 2022=CALCULATE(MAX({T}[Pieces]), {T}[Part] = "Survey", {T}[Beach] = "Edsvik", {T}[Year_no] = 2022)|#,0', 'Largest survey of the year=CALCULATE(MAX({T}[Pieces]), KEEPFILTERS({T}[Part] = "Survey"))|#,0',
       'Pieces on the same beaches=CALCULATE(SUM({T}[Per_100m]), KEEPFILTERS({T}[Part] = "Same beaches"))|#,0.0', f"Cotton bud sticks, change=DIVIDE({SB('Cotton bud sticks', 2023)}, {SB('Cotton bud sticks', 2018)}) - 1|0%", "Map x=AVERAGE({T}[Map_e])|0", "Map y=AVERAGE({T}[Map_n])|0"])}
