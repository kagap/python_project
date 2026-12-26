"""Round 26: the bridges of the USA again, built from a constructor set. Measures and texts come from round 22."""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round18"))
from pages1 import ch

import pandas as pd

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round22" / "pages_BridgesUSA.py"))
o, SH, B, U, rec, tot = old["P"]["BridgesUSA"], old["SH"], old["B"], old["U"], lambda n: ["Record_list", [n]], old["tot"]
RED, GREEN, BRASS, CREAM, NAVY, INK, GREY = "#CC2A1D", "#1B6B42", "#DDA63A", "#FFF6DF", "#1A2E55", "#1C2529", "#7C8A90"
BIG = "Arial Black"
COND = {"1 Good": GREEN, "2 Fair": "#F0B32E", "3 Poor": RED}
BAND = {"1 Under 2% poor": "#4FBF85", "2 2 to 5%": "#B5D65C", "3 5 to 10%": "#F8D04A", "4 10 to 20%": "#F58A3C", "5 20% or more": "#FF4A38", "6 Fewer than 10 bridges": "#7486A8"}
MAT = {"Concrete": "#8FA3AB", "Steel": RED, "Prestressed concrete": NAVY, "Wood": "#A8682E", "Stone or brick": BRASS, "Aluminium, iron or other": GREEN}
kpi = lambda m, size, color, **k: dict(kind="kpi", m=m, size=size, color=color, font=BIG, label=False, **k)
txt = lambda t, size, ink, **k: dict(kind="text", text=t, size=size, ink=ink, **k)
QUIET = "1 Under 100"


def pages(clean):
    d = pd.read_csv(clean / "bridges.csv", low_memory=False, keep_default_na=False)
    n = d[d.Part == "Build"].astype({"Bridges_n": int})
    g = n.groupby("State").Bridges_n.sum()
    s = (n[n.Condition == "3 Poor"].groupby("State").Bridges_n.sum() / g)[g >= 500].sort_values()
    worst, best = list(s.index[::-1][:10]), list(s.index[:5])
    longest = list(d[d.Record_list == "Longest bridge"].astype({"Metres_n": float}).nlargest(10, "Metres_n").Bridge)
    spans = list(d[d.Record_list == "Longest span"].astype({"Metres_n": float}).nlargest(10, "Metres_n").Bridge)
    return [
        dict(key="age", tab="Age", title="Half of the bridges are from before 1980", free=[
            [1000, 38, 244, 66, kpi("Bridges", 36, INK, align="center")],
            [1000, 104, 244, 48, txt("road bridges in the set, 2025", 12, INK, bold=True, align="center")],
            [122, 166, 1146, 430, ch("columnChart", "Built", "Bridges", "Bridges in use today, by the decade they were built and their condition", series="Condition", filter=B, colors=["Condition", COND], sort=["c", "Built", "Ascending"], labels=False, ink=INK, title_size=14)]]),
        dict(key="map", tab="Map", title="Loose in Iowa, tight in Nevada", free=[
            [152, 36, 782, 444, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="Share of bridges in poor condition, in squares of half a degree", ranges=[[-125, -66], [24, 50]], colors=BAND, filter=["Part", ["Map"]], axes=False, ink="#FFFFFF", title_size=12)],
            [972, 14, 296, 694, ch("clusteredBarChart", "State", SH, "Poor condition: ten worst, five best", filter=["State", worst + best], colors=["State", {**{x: RED for x in worst}, **{x: GREEN for x in best}}], ink=INK, title_size=12)],
            [716, 520, 236, 104, txt("Poor bridges in 100:\n19 in Iowa, 1 in Nevada.\nPuerto Rico counts as a state.", 12, INK, bold=True)]]),
        dict(key="parts", tab="Parts", title="The truss is the weak part", free=[
            [142, 120, 610, 400, ch("hundredPercentStackedColumnChart", "Built", "Bridges", "What they are made of, by the decade they were built", series="Material", filter=B, colors=["Material", MAT], sort=["c", "Built", "Ascending"], labels=False, ink=INK, title_size=13)],
            [784, 120, 474, 400, ch("clusteredBarChart", "Design", SH, "Share in poor condition, by design", filter=B, colors=["Design", {x: RED if x == "Truss" else GREY for x in old["DESIGN"]}], ink=INK, title_size=13)],
            [146, 566, 180, 110, kpi("Trusses in poor condition", 62, RED)],
            [334, 582, 200, 110, txt("of the truss bridges\nare in poor condition,\nagainst 7% of all\nthe bridges", 12, INK, bold=True)]]),
        dict(key="traffic", tab="Traffic", title="Quiet roads, tired bridges", free=[
            [122, 14, 1146, 372, ch("clusteredColumnChart", "Traffic_band", SH, "Share in poor condition, by vehicles a day", filter=U, colors=["Traffic_band", {x: RED if x == QUIET else "#E2694F" if x[0] == "2" else NAVY for x in old["TRAF"]}], sort=["c", "Traffic_band", "Ascending"], ink=INK, title_size=13)],
            [154, 484, 512, 206, ch("clusteredBarChart", "Owner", SH, "Share in poor condition, by owner", filter=U, colors=["Owner", {x: RED if x == "Railroad" else GREEN for x in old["OWN"]}], ink=INK, title_size=12)],
            [740, 484, 498, 206, ch("clusteredBarChart", "Status", "Bridges", "One bridge in ten has a weight limit", filter=U, colors=["Status", {x: BRASS if x == "Weight limit" else RED if x == "Closed" else GREEN for x in old["STATUS"]}], units=1, ink=INK, title_size=12)]]),
        dict(key="giants", tab="Giants", title="The longest bridges", free=[
            [134, 14, 300, 108, kpi("Longest bridge (km)", 74, BRASS)],
            [134, 122, 290, 90, txt("kilometres: the causeway over\nLake Pontchartrain, Louisiana,\nthe longest bridge in the set", 12, "#FFFFFF", bold=True)],
            [126, 290, 620, 420, ch("clusteredBarChart", "Bridge", "Length (m)", "The ten longest bridges, in metres", filter=["Bridge", longest], colors=["Bridge", {x: BRASS if x == longest[0] else "#E8553F" for x in longest}], units=1, ink="#FFFFFF", title_size=15)],
            [764, 290, 504, 420, ch("clusteredBarChart", "Bridge", "Longest span (m)", "The ten longest spans of hanging bridges, in metres", filter=["Bridge", spans], colors=["Bridge", {x: "#5DBE8B" for x in spans}], units=1, ink="#FFFFFF", title_size=13)]]),
    ]


TR = ', KEEPFILTERS({T}[Design] = "Truss")'
P = {"BridgesUSA": dict(o, pages=pages, style="steel_truss", about=o["about"].replace("10 bridges are grey", "10 bridges are blue-grey").replace("The state bars leave out areas with fewer than 500 bridges. The table of spans shows only", "The state bars show the ten highest and the five lowest shares among areas with at least 500 bridges. The chart of spans shows only"), m=o["m"] + [
    f"Trusses in poor condition=DIVIDE({old['one']('Bridges_n', TR + old['POOR'])}, {old['one']('Bridges_n', TR)})|0%",
    'Longest bridge (km)=CALCULATE(MAX({T}[Metres_n]), KEEPFILTERS({T}[Record_list] = "Longest bridge")) / 1000|0.0'])}
