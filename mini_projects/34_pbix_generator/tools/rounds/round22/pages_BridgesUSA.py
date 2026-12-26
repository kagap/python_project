"""Round 22: the bridges of the USA."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

COND = {"1 Good": "#2E9B62", "2 Fair": "#F2BE3A", "3 Poor": "#C63C25"}
BAND = {"1 Under 2% poor": "#2E9B62", "2 2 to 5%": "#9CBF3B", "3 5 to 10%": "#F2BE3A", "4 10 to 20%": "#E8782F", "5 20% or more": "#B3142B", "6 Fewer than 10 bridges": "#B9B6C6"}
MAT = {"Concrete": "#5F87B8", "Steel": "#C63C25", "Prestressed concrete": "#1C7C8C", "Wood": "#A8682E", "Stone or brick": "#7A4FA3", "Aluminium, iron or other": "#A5A3B2"}
OWN = {"County": "#E2A21B", "State highways": "#3566B0", "City": "#7A4FA3", "Town": "#2E9B62", "Federal": "#1C7C8C", "Toll road": "#E07BA8", "Railroad": "#C63C25", "Other": "#A5A3B2"}
TRAF = {"1 Under 100": "#9CBF3B", "2 100 to 999": "#2E9B62", "3 1,000 to 9,999": "#1C7C8C", "4 10,000 to 49,999": "#3566B0", "5 50,000 to 99,999": "#7A4FA3", "6 100,000 or more": "#C2417C"}
CROSS = {"Water": "#3566B0", "Road": "#5F5D73", "Railway": "#E2A21B", "Water and road or rail": "#1C7C8C", "Road and railway": "#8A6B4F", "Footpath": "#2E9B62", "Other": "#A5A3B2"}
STATUS = {"Open": "#2E9B62", "Open with a remark": "#9CBF3B", "Weight limit": "#F2BE3A", "Other limit": "#E8782F", "Closed": "#B3142B"}
SIZE = dict(zip("1 Up to 10 m,2 10 to 25 m,3 25 to 50 m,4 50 to 100 m,5 100 to 500 m,6 Over 500 m".split(","), ("#9CBF3B", "#2E9B62", "#1C7C8C", "#3566B0", "#7A4FA3", "#C2417C")))
BUILT = ["1890s or before", *[f"{y}s" for y in range(1900, 2030, 10)]]
OLD = ["#5B2A86"] * 3 + ["#7A4FA3"] * 3 + ["#3566B0"] * 3 + ["#1C7C8C"] * 2 + ["#2E9B62"] * 2 + ["#9CBF3B"]
DESIGN = {"Beams or girders": "#C63C25", "Culvert": "#3566B0", "Slab": "#5F87B8", "Box beams": "#1C7C8C", "Tee beams": "#2E9B62", "Channel beams": "#9CBF3B", "Truss": "#E8782F", "Arch": "#7A4FA3", "Frame": "#E07BA8", "Movable": "#E2A21B", "Suspension or cable-stayed": "#B3142B", "Other": "#A5A3B2"}
L = dict(labels=False)
B, U = ["Part", ["Build"]], ["Part", ["Use"]]
SH = "Share in poor condition"


def pages(clean):
    d = pd.read_csv(clean / "bridges.csv", low_memory=False, keep_default_na=False)
    d = d[d.Part == "Build"].astype({"Bridges_n": int})
    g = d.groupby("State").Bridges_n.sum()
    s = (d[d.Condition == "3 Poor"].groupby("State").Bridges_n.sum() / g)[g >= 500].sort_values()
    ends = [*s.index[::-1][:10], *s.index[:5][::-1]]
    shade = lambda v: "#B3142B" if v >= .15 else "#E8782F" if v >= .1 else "#F2BE3A" if v >= .05 else "#9CBF3B" if v >= .02 else "#2E9B62"
    big = list(g.nlargest(10).index)
    hues = ["#B3142B", "#C63C25", "#E8782F", "#E2A21B", "#9CBF3B", "#2E9B62", "#1C7C8C", "#3566B0", "#7A4FA3", "#C2417C"]
    rec = lambda n: ["Record_list", [n]]
    return [
        dict(key="overview", tab="Map", kpi=["Bridges", "In poor condition", SH, "50 years or older", "Closed to traffic"], prec=[], rows=[
            [1, [[1.75, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="Share of bridges in poor condition, in each square of half a degree", ranges=[[-125, -66], [24, 50]], colors=BAND, filter=["Part", ["Map"]])],
                 [1, [ch("clusteredBarChart", "State", SH, "Share in poor condition: the ten worst and the five best states", filter=["State", ends], colors=["State", {n: shade(s[n]) for n in ends}])]]]]]),
        dict(key="age", tab="Age", title="Half of the bridges are from before 1980", rows=[
            [1, [[1, ch("columnChart", "Built", "Bridges", "Bridges in use today by the decade they were built, and their condition", series="Condition", filter=B, colors=["Condition", COND], sort=["c", "Built", "Ascending"], **L)]]],
            [1, [[1, ch("clusteredColumnChart", "Built", SH, "Share in poor condition by the decade they were built", filter=B, colors=["Built", dict(zip(BUILT, OLD))], sort=["c", "Built", "Ascending"])], [1, ch("clusteredBarChart", "State", "Bridges", "States with the most bridges", filter=["State", big], colors=["State", dict(zip(big, hues))], units=1)]]]]),
        dict(key="build", tab="Materials", title="From stone and steel to concrete", rows=[
            [1, [[1.35, ch("hundredPercentStackedColumnChart", "Built", "Bridges", "Share of the materials by the decade they were built", series="Material", filter=B, colors=["Material", MAT], sort=["c", "Built", "Ascending"], **L)], [1, ch("clusteredBarChart", "Material", SH, "Share in poor condition by material", filter=B, colors=["Material", MAT])]]],
            [1, [[1, ch("clusteredBarChart", "Design", "Bridges", "Bridges by design: nearly one in four is a culvert", filter=B, colors=["Design", DESIGN], units=1)], [1, ch("clusteredBarChart", "Design", SH, "Share in poor condition by design: trusses are the weak ones", filter=B, colors=["Design", DESIGN])]]]]),
        dict(key="use", tab="Use", title="Who owns them and who drives there", rows=[
            [1, [[1, ch("clusteredColumnChart", "Traffic_band", SH, "Vehicles a day: quiet bridges are in the worst condition", filter=U, colors=["Traffic_band", TRAF], sort=["c", "Traffic_band", "Ascending"])], [1, ch("hundredPercentStackedBarChart", "Owner", "Bridges", "Condition by owner", series="Condition", filter=U, colors=["Condition", COND], **L)]]],
            [1, [[1, ch("clusteredBarChart", "Owner", "Bridges", "Bridges by owner", filter=U, colors=["Owner", OWN], units=1)], [1, ch("donutChart", "Crosses", "Bridges", "What is under the bridge: mostly water", filter=U, colors=["Crosses", CROSS])], [1, ch("clusteredBarChart", "Status", "Bridges", "One in ten has a weight limit", filter=U, colors=["Status", STATUS], units=1)]]]]),
        dict(key="giants", tab="Giants", title="The longest and the oldest", rows=[
            [1.75, [[1, rank(["Bridge"], ["Longest span (m)", "Year built"], "Longest span (m)", "The longest spans of hanging bridges", filter=rec("Longest span"), size=9)],
                 [1, rank(["Bridge"], ["Length (m)", "Year built"], "Length (m)", "The longest bridges", filter=rec("Longest bridge"), size=9)],
                 [1, rank(["Bridge"], ["Year built", "Length (m)"], "Year built", "The oldest of stone or brick", filter=rec("Oldest"), asc=True, size=9)]]],
            [1, [[1, ch("clusteredColumnChart", "Size_band", "Bridges", "The typical bridge is short: bridges by length", filter=U, colors=["Size_band", SIZE], units=1, sort=["c", "Size_band", "Ascending"])], [1, ch("hundredPercentStackedColumnChart", "Size_band", "Bridges", "Condition by length", series="Condition", filter=U, colors=["Condition", COND], sort=["c", "Size_band", "Ascending"])]]]]),
    ]


one = lambda c, x="": f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "Build"){x})'
use = lambda x: f'CALCULATE(SUM({{T}}[Bridges_n]), KEEPFILTERS({{T}}[Part] = "Use"){x})'
tot = lambda x="": f'IF(HASONEVALUE({{T}}[Part]), CALCULATE(SUM({{T}}[Bridges_n]){x}), {one("Bridges_n", x)})'
POOR = ', KEEPFILTERS({T}[Condition] = "3 Poor")'
P = {"BridgesUSA": dict(csv="bridges.csv", pages=pages, title="America's 624,193 road bridges", style="suspension", rows="Table rows", dims="State,Built,Condition,Material,Design,Owner,Crosses,Traffic_band,Status,Size_band,Part",
    about="All 624,193 bridges on public roads in the USA, with Puerto Rico and the US Virgin Islands, in the National Bridge Inventory as of 20 June 2025. A bridge here is longer than about 6 metres (20 feet); large culverts, which carry water under a road, count as bridges and are nearly a quarter of the list. A bridge with two decks or two separate roadways can be two records, and a bridge between two states can be listed by both. The condition comes from inspectors: it is poor when the deck, the upper part, the supports or the culvert gets 4 or less out of 9. Poor does not mean unsafe: 19,602 bridges in poor condition are open without a limit. Only bridges that still exist are listed, so the old ones are those that lasted, and the list says nothing about how many were built in a decade. The oldest years are what the owners wrote down, and some are guesses. Fifty years or older means built in 1975 or before. The traffic is an average day from counts or estimates of different years, with some clear errors, so it is used only in broad groups. The map has a dot for each square of half a degree in the 48 joined states; squares with fewer than 10 bridges are grey, and bridges without a good position are left out. The state bars leave out areas with fewer than 500 bridges. The table of spans shows only suspension and cable-stayed bridges; the names of the giants were added by hand, the figures are those of the inventory, and roadways side by side are shown once.",
    source="National Bridge Inventory, Federal Highway Administration, in the National Transportation Atlas Database of the Bureau of Transportation Statistics, US Department of Transportation, https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer, retrieved on 24 December 2026; licence as stated: a work of the United States government, not protected by any US copyrights, available for unrestricted public use. Prepared: codes written out and joined into groups, bridges added up by group and by square.",
    m=[f"Bridges={tot()}|#,0", f"In poor condition={tot(POOR)}|#,0", f"{SH}=DIVIDE({tot(POOR)}, {tot()})|0.0%", f"50 years or older=DIVIDE({one('Bridges_n', ', KEEPFILTERS({T}[Age] = ' + chr(34) + '50 years or older' + chr(34) + ')')}, {one('Bridges_n')})|0.0%", f"Closed to traffic={use(', KEEPFILTERS({T}[Status] = ' + chr(34) + 'Closed' + chr(34) + ')')}|#,0",
       "Longest span (m)=MAX({T}[Metres_n])|#,0", "Length (m)=MAX({T}[Metres_n])|#,0", "Year built=MIN({T}[Year_n])|0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
