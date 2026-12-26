"""Round 23: honey bees of the USA."""
import math

import pandas as pd
from pages1 import ch

INK, HONEY, AMBER, CORAL, WHITE, CREAM = "#17120B", "#F9B700", "#DE8A00", "#F0452F", "#FFFFFF", "#FFF7DF"
AT = {"North Dakota": (-100.5, 47.5), "California": (-119.8, 37), "Montana": (-109.5, 47), "South Dakota": (-100.2, 44.4), "Minnesota": (-94.3, 46), "Michigan": (-85, 44.3), "Florida": (-82, 28.3), "Louisiana": (-92.4, 31), "Idaho": (-114.5, 44), "New York": (-75.5, 43), "Oregon": (-120.5, 44), "Mississippi": (-89.7, 32.7), "Georgia": (-83.4, 32.7),
      "Texas": (-99, 31.4), "Iowa": (-93.5, 42), "Washington": (-120.5, 47.5), "Wisconsin": (-89.8, 44.5), "Pennsylvania": (-77.6, 40.9), "Ohio": (-82.8, 40.3), "North Carolina": (-79.2, 35.6)}          # rough middles of the states, put in by hand


def cells(h):
    """Hexagons with the area of the honey, pushed apart until none overlaps."""
    c = [[n, 60 + (AT[n][0] + 122) * 16.8, 660 - (AT[n][1] - 27.5) * 25.5, 28.5 * math.sqrt(v / 1e6), v / 1e6] for n, v in h.items() if n in AT]
    for _ in range(3000):
        for i, a in enumerate(c):
            for b in c[i + 1:]:
                dx, dy = b[1] - a[1], b[2] - a[2]
                q = math.hypot(dx, dy) or 1
                need = (a[3] + b[3]) * .96 + 3
                if q < need:
                    u, m = (need - q) / q * .5, a[3] + b[3]
                    a[1] -= dx * u * b[3] / m * 2; a[2] -= dy * u * b[3] / m * 2; b[1] += dx * u * a[3] / m * 2; b[2] += dy * u * a[3] / m * 2
            a[1], a[2] = min(925 - a[3], max(20 + a[3], a[1])), min(712 - a[3] * .87, max(124 + a[3] * .87, a[2]))
    return c


def pages(clean):
    d = pd.read_csv(clean / "bees.csv", low_memory=False, keep_default_na=False)
    h = d[(d.Part == "Honey") & (d.Year_no == 2025) & (d.Area == "State")].set_index("State").Honey_lb.astype(float)
    cs = cells(h)
    best = list(d[(d.Part == "Honey") & (d.Year_no == 2025) & (d.Area == "State")].set_index("State").Yield_lb.astype(float).nlargest(8).index)
    print(best)
    nd = next(c for c in cs if c[0] == "North Dakota")
    years = [y for y in range(2015, 2026) if y != 2019]
    light = dict(ink="#FFF1C9", muted="#E8D5A2")
    return [
        dict(key="overview", tab="Losses", free=[
            [62, 290, 620, 130, dict(kind="kpi", m="Hives lost in 2025", size=88, color=INK, font="Arial Black", label=False, align="center")],
            [784, 76, 300, 280, ch("clusteredColumnChart", "Year_no", ["Hives lost", "Hives added"], "Lost and added by year (no full 2019)", filter=["Year_no", years], years=[2014, 2026], labels=False, title_size=12)],
            [690, 540, 200, 62, dict(kind="kpi", m="Hives added in 2025", size=26, color=WHITE, font="Arial Black", label=False, align="center")]]),
        dict(key="trip", tab="The trip", free=[
            [290, 126, 540, 490, ch("lineChart", "Season", "Average number of hives", "Hives in the state at the start of the quarter, average of 2016 to 2025", series="State", filter=["State", ["California", "North Dakota", "Texas", "Florida"]], also=["Part", ["Hives"]], colors=["State", {"California": HONEY, "North Dakota": "#FF6B57", "Texas": "#B9A67F", "Florida": "#FFFFFF"}], sort=["c", "Season", "Ascending"], units=1, labels=False, title_size=13, **light)],
            [22, 84, 200, 50, dict(kind="kpi", m="California in January", size=24, color=INK, font="Arial Black", label=False, align="center")],
            [22, 544, 200, 50, dict(kind="kpi", m="North Dakota in July", size=24, color=WHITE, font="Arial Black", label=False, align="center")]]),
        dict(key="mites", tab="Mites", free=[
            [436, 98, 540, 480, ch("lineChart", "Year_no", "Hives affected (%)", "Hives affected from April to June, % of all (no survey in 2019)", series="Stressor", filter=["Area", ["United States"]], also=["Season", ["Q2 April"]], colors=["Stressor", {"Varroa mites": CORAL, "Other pests and parasites": INK, "Pesticides": AMBER, "Diseases": "#8C7B5B", "Other causes": "#CDBB90", "Unknown cause": "#E3D7B8"}], years=[2015, 2026], labels=False, title_size=13)],
            [36, 116, 260, 96, dict(kind="kpi", m="Varroa in spring 2026", size=54, color=HONEY, font="Arial Black", label=False, align="center")],
            [80, 506, 220, 74, dict(kind="kpi", m="Varroa in spring 2018", size=40, color=WHITE, font="Arial Black", label=False, align="center")]]),
        dict(key="honey", tab="Honey", free=[
            [50, 180, 740, 440, ch("clusteredColumnChart", "Year_no", "Honey, million pounds", "Honey made in the USA, million pounds, 1993 to 2025", filter=["Area", ["United States"]], also=["Part", ["Honey"]], series="Area", colors=["Area", {"United States": INK}], years=[1992, 2026], labels=False, legend=False, title_size=14, muted=INK)],
            [990, 130, 220, 74, dict(kind="kpi", m="Price of a pound", size=40, color=CORAL, font="Arial Black", label=False, align="center")],
            [815, 540, 180, 62, dict(kind="kpi", m="Pounds a hive", size=36, color=WHITE, font="Arial Black", label=False, align="center")]]),
        dict(key="states", tab="States", cells=cs, free=[
            [nd[1] - 110, nd[2] - 62, 220, 84, dict(kind="kpi", m="North Dakota, share", size=48, color=WHITE, font="Arial Black", label=False, align="center")],
            [990, 106, 206, 240, ch("clusteredBarChart", "State", "Honey a hive (pounds)", "Pounds of honey a hive, 2025", filter=["State", best], also=["Year_no", [2025]], colors=["State", {b: CORAL if b == "North Dakota" else AMBER for b in best}], units=1, title_size=11)]]),
    ]


V = lambda c, *f: f"CALCULATE(SUM({{T}}[{c}])" + "".join(", " + x for x in f) + ")"
US, PART = '{T}[State] = "United States"', lambda p: f'{{T}}[Part] = "{p}"'
KP, KU = lambda p: f"KEEPFILTERS({PART(p)})", f"KEEPFILTERS({US})"
AVG = lambda s, q: f'CALCULATE(AVERAGE({{T}}[Hives]), {{T}}[State] = "{s}", {{T}}[Season] = "{q}", {{T}}[Year_no] >= 2016, {{T}}[Year_no] <= 2025)'
VAR = lambda y: f'DIVIDE({V("Affected_pct", US, "{T}[Year_no] = " + str(y), "{T}[Season] = " + chr(34) + "Q2 April" + chr(34), "{T}[Stressor] = " + chr(34) + "Varroa mites" + chr(34))}, 100)'
Y25 = "{T}[Year_no] = 2025"
P = {"HoneyBeesUSA": dict(csv="bees.csv", pages=pages, title="Honey bees: half lost, half remade", style="honeycomb", rows="Rows of data", date="Quarter_first_day", dims="State,Area,Season,Year_no,Stressor,Part",
    about="Hives (colonies) of honey bees in the United States. The numbers of hives, losses and stress come from the quarterly survey of beekeepers with five hives or more, January 2015 to June 2026; hives of smaller beekeepers are missing. The honey comes from the yearly Honey report, 1993 to 2025. "
          "In 2025 beekeepers lost 1,305,540 hives and added 1,453,600. The losses are compared with the 2,639,300 hives of 1 January 2025: 49%. The same sum gives 47% to 63% for the other years since 2015. This is not the chance that one hive dies, because a hive made in spring can be lost in autumn of the same year. On 1 January 2026 there were 2,805,370 hives, 6% more. In April to June 2019 nothing was surveyed, so 2019 is left out of the chart by year. "
          "The latest quarters are first estimates and are often revised. The page The trip shows the average number of hives in a state at the start of a quarter, 2016 to 2025; hives move between states, and the almond trees and the summer on the plains are the known reason, not a column in the data. Varroa is a mite that lives on bees; the page Mites shows the spring quarter, April to June, of each year; one hive can have more than one kind of stress, so the lines do not add up to 100%. "
          "Honey counts what beekeepers harvested, and a hive that made honey in two states is counted in both. A pound is 0.45 kg. Prices are not adjusted for inflation. For 2025 only 20 states are published one by one; the rest are one group, which is not drawn on the page States but is part of the total.",
    source="USDA National Agricultural Statistics Service. Honey, yearly reports of 1995 to 2026, https://esmis.nal.usda.gov/publication/honey. Honey Bee Colonies, reports of 2016 to 2026, https://esmis.nal.usda.gov/publication/honey-bee-colonies, taken from the DataHub copy https://datahub.io/core/us-honey-bee-colonies, whose national numbers for 2025 and 2026 were checked against the report of 2026. Retrieved on 24 December 2026. Licence: work of the US government, public domain (stated by DataHub). Prepared: tables read from the text reports, the newest report used for each year, cents turned into dollars.",
    m=[f"Hives lost={V('Lost', KP('Hives'), KU)}|#,0", f"Hives added={V('Added', KP('Hives'), KU)}|#,0", f"Hives lost in 2025={V('Lost', US, Y25)}|#,0", f"Hives added in 2025={V('Added', US, Y25)}|#,0",
       f"Average number of hives=CALCULATE(AVERAGE({{T}}[Hives]), {KP('Hives')}, KEEPFILTERS({{T}}[Year_no] >= 2016), KEEPFILTERS({{T}}[Year_no] <= 2025))|#,0", f"California in January={AVG('California', 'Q1 January')}|#,0", f"North Dakota in July={AVG('North Dakota', 'Q3 July')}|#,0",
       f"Hives affected (%)=CALCULATE(AVERAGE({{T}}[Affected_pct]), {KP('Stress')})|0.0", f"Varroa in spring 2026={VAR(2026)}|0%", f"Varroa in spring 2018={VAR(2018)}|0%",
       f"Honey, million pounds=DIVIDE({V('Honey_lb', KP('Honey'), KU)}, 1000000)|#,0", f"Honey a hive (pounds)={V('Yield_lb', KP('Honey'))}|0", f"Price of a pound={V('Price_usd', US, Y25)}|$0.00", f"Pounds a hive={V('Yield_lb', US, Y25)}|0", f"North Dakota, share=DIVIDE({V('Honey_lb', '{T}[State] = ' + chr(34) + 'North Dakota' + chr(34), Y25)}, {V('Honey_lb', US, Y25)})|0%"])}
