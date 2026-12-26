"""Round 23: public charging points in France, a circuit board."""
import pandas as pd
from pages1 import ch
from pages2 import wmap

BEST = {"A Under 50 kW": "#55B98B", "B 50 to 149 kW": "#F0A060", "C 150 kW or more": "#C6FF3D"}
CLASS = ["1 Up to 7.4 kW", "2 Up to 22 kW", "3 Up to 49 kW", "4 50 to 149 kW", "5 150 kW or more"]
FAST = '{T}[Power_class] IN {"4 50 to 149 kW", "5 150 kW or more"}'


def pages(clean):
    d = pd.read_csv(clean / "chargers.csv", low_memory=False, keep_default_na=False)
    top = list(d[d.Power_class == CLASS[4]].groupby("Operator").Points_n.sum().drop("Operators with under 100 points", errors="ignore").nlargest(12).index)
    return [
        dict(key="map", tab="Board", free=[
            [610, 20, 638, 680, wmap("Lime squares have a charger of 150 kW or more", "Cell_best", BEST, [[-5.4, 9.8], [41.2, 51.3]], axes=False, filter=["Cell_best", list(BEST)], title_size=15)],
            [196, 256, 312, 110, dict(kind="kpi", m="Charging points", size=64, color="#C6FF3D", font="Bahnschrift", align="center", label=False)],
            [200, 362, 304, 74, dict(kind="text", text="public charging points\nfor electric cars", size=16, bold=True, align="center")],
            [186, 580, 390, 110, dict(kind="text", text="Almost half of the squares of 15 km have\na point of 150 kW or more: 1,098 of 2,387.", size=15)]]),
        dict(key="power", tab="Power", free=[
            [172, 16, 380, 200, dict(kind="kpi", m="Power held by the fastest", size=128, color="#C6FF3D", font="Bahnschrift", label=False)],
            [540, 40, 370, 170, dict(kind="text", text="of all charging power sits in\n15% of the points: those with\n150 kW or more.", size=20, bold=True)],
            [184, 300, 1056, 396, ch("clusteredColumnChart", "Power_class", ["Share of the points", "Share of the power"], "Many slow points, few strong ones", filter=["Power_class", CLASS], title_size=16)]]),
        dict(key="plugs", tab="Plugs", free=[
            [530, 104, 716, 50, dict(kind="text", text="CHAdeMO, the Japanese plug, was on 31% of the fast points opened in 2020. In 2026: 5%.", size=14)],
            [530, 166, 716, 530, ch("lineChart", "Opened_year", ["Fast points with CCS", "Fast points with CHAdeMO", "All points with a household socket"], "Share of the points opened in the year", years=[2019, 2026], title_size=16, labels=False)]]),
        dict(key="networks", tab="Networks", free=[
            [272, 296, 200, 100, dict(kind="kpi", m="Share of Tesla in the fastest", size=66, color="#C6FF3D", font="Bahnschrift", align="center", label=False)],
            [272, 392, 200, 60, dict(kind="text", text="belong to Tesla", size=14, bold=True, align="center")],
            [184, 596, 400, 50, dict(kind="text", text="Points with 150 kW or more: 23,762.", size=15)],
            [626, 22, 620, 676, ch("clusteredBarChart", "Operator", "Points with 150 kW or more", "Points with 150 kW or more, by operator", filter=["Operator", top], units=1, title_size=16)]]),
    ]


N = "SUM({T}[Points_n])"
F = lambda c, extra=FAST: f"DIVIDE(CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({extra})), CALCULATE({N}, KEEPFILTERS({extra})))"
TOP = '{T}[Power_class] = "5 150 kW or more"'
P = {"ChargersFrance": dict(csv="chargers.csv", pages=pages, title="France, plugged in: 161,367 charging points", style="circuit", rows="Table rows", dims="Power_class,Operator,Cell_best,Opened_year",
    about="Public charging points for electric cars in France, as in the national file of 24 December 2026: 161,367 points. A point is one place where one car can charge; a station has one or more. Operators and towns send the file and nobody checks every line, so closed points can still be in it and new ones can be missing. The file had 175,130 rows. Many points come twice, from the operator and from a platform; one row is kept for each point number, from the file changed last. The 118 rows without a number are kept. The power is the highest power of the point. It is 0, missing or above 600 kW for 11,691 points; they count as points but not as power. Points of one station can share the same cable, so the sum of the power is more than what can be used at once. The map shows metropolitan France and points just over its borders in squares of about 15 km, and the colour is the strongest charger in the square; 833 points overseas or with a wrong position are not on the map. The year of opening is missing for almost half of the points, so the page Plugs shows only the points with a date from 2019. Points opened in those years and closed since are not in the file. Fast points on that page have 50 kW or more. One point can have more than one plug. Operators are the companies named in the file; a brand can use several operators, and spellings of a few large ones were joined. Operators with under 100 points are one group.",
    source="Base nationale des IRVE (consolidated file, schema 2.3.1, 24 December 2026), data.gouv.fr, https://www.data.gouv.fr/datasets/base-nationale-des-irve-data-gouv-infrastructures-de-recharge-pour-vehicules-electriques-donnees-statiques, retrieved on 24 December 2026, Licence Ouverte / Open Licence. Prepared: doubles removed, power put into classes, points added up by square, power, operator and year. No contact data were kept.",
    m=[f"Charging points={N}|#,0", f"Points with 150 kW or more=CALCULATE({N}, KEEPFILTERS({TOP}))|#,0", f"Share of the points=DIVIDE({N}, CALCULATE({N}, ALL({{T}}[Power_class])))|0%", "Share of the power=DIVIDE(SUM({T}[Kw]), CALCULATE(SUM({T}[Kw]), ALL({T}[Power_class])))|0%",
       f"Power held by the fastest=DIVIDE(CALCULATE(SUM({{T}}[Kw]), KEEPFILTERS({TOP})), SUM({{T}}[Kw]))|0%", f"Fast points with CCS={F('Ccs')}|0%", f"Fast points with CHAdeMO={F('Chademo')}|0%", f"All points with a household socket=DIVIDE(SUM({{T}}[Domestic]), {N})|0%",
       f'Share of Tesla in the fastest=DIVIDE(CALCULATE({N}, KEEPFILTERS({TOP}), {{T}}[Operator] = "Tesla"), CALCULATE({N}, KEEPFILTERS({TOP})))|0%', "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
