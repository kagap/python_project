"""Round 23: large solar farms of the USA."""
import pandas as pd
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from pages1 import ch
from styles.sunburst import BROWN, KM, MAP, MUSTARD, ORANGE, RUST, SIZE

L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "SolarFarmsUSA.csv")
    st = list(d.groupby("State").MW_n.sum().nlargest(8).index)
    big = list(d.nlargest(10, "MW_n").Farm)
    return [
        dict(key="boom", tab="Boom", free=[
            [500, 34, 615, 652, ch("columnChart", "Year_no", "Power (GW)", "New solar power by year, gigawatts, coloured by the size of the farm (2025 is not complete)", series="Size", colors=["Size", SIZE], years=[2006, 2025], title_size=13, **L)],
            [40, 500, 220, 90, dict(kind="kpi", m="Solar farms", size=40, color=RUST, label_size=12)],
            [260, 500, 220, 90, dict(kind="kpi", m="Power (GW)", size=40, color=RUST, label_size=12)],
            [40, 602, 430, 90, dict(kind="text", text="More than a fifth of all the solar farm power\nin the country started in 2024 alone.", size=14)]]),
        dict(key="giants", tab="Giants", free=[
            [40, 30, 500, 110, dict(kind="text", text="Almost three farms in four are small, up to 5 megawatts.\nTogether they give a tenth of the power.", size=16)],
            [600, 30, 515, 300, ch("clusteredBarChart", "Size", ["Share of farms", "Share of power"], "Share of the farms and of the power, by size", sort=["c", "Size", "Ascending"], title_size=13)],
            [600, 350, 515, 345, ch("clusteredBarChart", "Farm", "Power (MW)", "The ten largest, megawatts: Gemini in Nevada leads", filter=["Farm", big], colors=["Farm", {f: ORANGE if f == big[0] else BROWN for f in big}], units=1, title_size=13)]]),
        dict(key="states", tab="States", free=[
            [*MAP, dict(kind="map", cell="Cell", m=["East", "North"], series="Biggest_here", title="", colors=SIZE, ranges=KM, filter=["Biggest_here", list(SIZE)], axes=False, legend=False)],
            [885, 30, 240, 300, ch("clusteredBarChart", "State", "Solar farms", "Farms in the eight states with the most power: Texas needs 187, California 893", filter=["State", st], colors=["State", {s: ORANGE if s in ("Texas", "California") else BROWN for s in st}], units=1, title_size=11)]]),
        dict(key="tracking", tab="Tracking", free=[
            [36, 164, 690, 530, ch("hundredPercentStackedColumnChart", "Year_no", "Power (GW)", "New power by year, where the kind of panel is known: rows that follow the sun against fixed rows", series="Panels", filter=["Panels", ["Follow the sun", "Fixed"]], colors=["Panels", {"Follow the sun": ORANGE, "Fixed": BROWN}], years=[2010, 2024], title_size=13, **L)],
            [760, 506, 355, 120, ch("clusteredBarChart", "Panels", "Megawatts on a square km", "Fixed rows need less land: MW on a square km", filter=["Panels", ["Follow the sun", "Fixed"]], colors=["Panels", {"Follow the sun": ORANGE, "Fixed": BROWN}])],
            [760, 634, 365, 60, dict(kind="text", text="On 174 farms animals graze between the rows.", size=12)]]),
    ]


N = "SUM({T}[MW_n])"
P = {"SolarFarmsUSA": dict(csv="SolarFarmsUSA.csv", pages=pages, title="Large solar farms of the USA", style="sunburst", rows="Solar farms", dims="Farm,State,County,Size,Panels,Grazing,Ground,Biggest_here,Year_no",
    about="The 6,611 solar sites of the U.S. Large-Scale Solar Photovoltaic Database, version 4.0 of April 2026: 131.6 gigawatts. The database takes sites from the official list of power plants, with panels of at least 1 megawatt; most stand on the ground, and 407 are only on roofs. Panels on the roofs of homes are not here. Power is given as alternating current (AC), what the farm can send to the grid. The year is the year the farm started to work. The data end in 2025, and that year is not complete: the source is one to two years behind. The makers of the data also say that some sites are missing. Follow the sun means that the rows turn during the day on one or two axes. For 284 sites with 12.9 gigawatts, among them all of 2025, the kind is not known, and 23 sites have both kinds; they are left out of the page Tracking. Power on a square kilometre is the power of all the farms divided by the area of their panel fields, drawn from pictures taken from the air, with the gaps between the rows. It also depends on the age of the panels. Animals graze on 174 farms; 279 sites stand on old landfills or other polluted ground. The map shows the 48 states; a dot is a square of 30 km with the colour of its largest farm. Alaska and Hawaii are counted but not drawn.",
    source="United States Large-Scale Solar Photovoltaic Database v4.0 (April 2026): U.S. Geological Survey and Lawrence Berkeley National Laboratory, https://doi.org/10.5066/P9IA3TUS, retrieved on 24 December 2026. Use constraints in the metadata: none; USGS data are in the U.S. public domain. State outlines: U.S. Census Bureau, 2023. Prepared: sizes grouped, kinds of panels joined, state names written out, places put into map squares.",
    m=[f"Power (GW)=DIVIDE({N}, 1000)|#,0.0", f"Power (MW)={N}|#,0", "Share of farms=DIVIDE(COUNTROWS({T}), CALCULATE(COUNTROWS({T}), ALL({T})))|0%", f"Share of power=DIVIDE({N}, CALCULATE({N}, ALL({{T}})))|0%",
       "Area (square km)=SUM({T}[Km2_n])|#,0.00", f"Megawatts on a square km=DIVIDE({N}, SUM({{T}}[Km2_n]))|0.0", "East=AVERAGE({T}[X_km])|0", "North=AVERAGE({T}[Y_km])|0"])}
