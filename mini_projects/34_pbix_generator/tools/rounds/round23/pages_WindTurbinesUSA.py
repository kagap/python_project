"""Round 23: wind turbines of the USA."""
import pandas as pd
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from pages1 import ch
from styles.big_sky import DOT, KM, MAP

L = dict(labels=False, legend=False)
NIGHT, DAWN = "#E6ECFA", "#3E3355"


def pages(clean):
    d = pd.read_csv(clean / "WindTurbinesUSA.csv", low_memory=False)
    top = list(d.groupby("State").Turbines_n.sum().nlargest(8).index)
    makers = ["GE", "Vestas", "Siemens Gamesa", "Mitsubishi", "Nordex", "Suzlon"]
    return [
        dict(key="height", tab="Height", free=[
            [36, 158, 620, 222, ch("lineChart", "Year_no", "Average height (m)", "Average height of the new turbines on land, metres to the tip of the blade", series="Site", filter=["Site", ["On land"]], colors=["Site", {"On land": "#FFFFFF"}], years=[2001, 2025], ink=DAWN, title_size=12, **L)],
            [690, 36, 200, 100, dict(kind="kpi", m="Turbines", size=36, color="#FFFFFF", font="Segoe UI Light", ink=DAWN, label_size=12)],
            [900, 36, 180, 100, dict(kind="kpi", m="Power (GW)", size=36, color="#FFFFFF", font="Segoe UI Light", ink=DAWN, label_size=12)],
            [1090, 40, 180, 90, dict(kind="text", text="Drawn to scale:\nhub, rotor and tip", size=12, ink=DAWN)]]),
        dict(key="where", tab="Where", free=[
            [*MAP, dict(kind="map", cell="Cell", m=["East", "North"], series="Turbines_nearby", title="", colors=DOT, ranges=KM, filter=["Turbines_nearby", list(DOT)], axes=False, legend=False)],
            [36, 172, 320, 320, ch("clusteredBarChart", "State", "Turbines", "Turbines by state, the first eight", filter=["State", top], colors=["State", {s: "#E4572E" if s == "Texas" else "#0F4C86" for s in top}], units=1, ink="#0B2C4A")],
            [36, 500, 320, 60, dict(kind="text", text="Texas has three times as many\nturbines as Iowa, the next state.", size=13, ink="#0B2C4A")]]),
        dict(key="feet", tab="500 feet", free=[
            [40, 262, 700, 30, dict(kind="text", text="Turbines by height to the tip, in steps of 10 feet: one in five is 490 to 500 feet tall", size=13, bold=True, ink="#FFE9D6")],
            [40, 300, 1200, 345, ch("columnChart", "Feet_to", "Turbines", "", series="Height_group", filter=["Height_group", ["500 feet or less", "Over 500 feet"]], colors=["Height_group", {"500 feet or less": "#3A1D4F", "Over 500 feet": "#FFF1D6"}], years=[90, 830], ink="#1E0F2A", title_size=13, **L)],
            [760, 30, 480, 250, ch("lineChart", "Year_no", "Share over 500 feet", "Share of the new turbines that are taller than 500 feet", series="Site", filter=["Site", ["On land"]], colors=["Site", {"On land": "#FFD166"}], years=[2010, 2025], ink="#FFE9D6", title_size=12, **L)],
            [40, 140, 640, 80, dict(kind="text", text="For years builders stopped at 500 feet, which is 152 metres.\nIn 2020 one new turbine in six was taller. In 2024 it was 78 in 100.", size=15, ink="#FFE9D6")]]),
        dict(key="night", tab="Boom", free=[
            [36, 150, 810, 495, ch("columnChart", "Year_no", "Power (GW)", "Gigawatts by the year a project started: 2020 was the best; blue = turbines rebuilt with new parts since then", series="Rebuilt", filter=["Rebuilt", ["As first built", "Rebuilt with new parts"]], colors=["Rebuilt", {"As first built": "#FFD166", "Rebuilt with new parts": "#6FA8FF"}], years=[1998, 2026], ink=NIGHT, title_size=13, **L)],
            [890, 150, 350, 100, dict(kind="kpi", m="Rebuilt turbines", size=48, color="#6FA8FF", font="Segoe UI Light", ink=NIGHT, label_size=13)],
            [890, 262, 350, 230, ch("clusteredBarChart", "Maker", "Turbines", "Who made them: GE leads", filter=["Maker", makers], colors=["Maker", {m: "#FFD166" if m == "GE" else "#8FA3CF" for m in makers}], units=1, ink=NIGHT)]]),
    ]


T = "SUM({T}[Turbines_n])"
P = {"WindTurbinesUSA": dict(csv="WindTurbinesUSA.csv", pages=pages, title="Wind turbines of the USA", style="big_sky", rows="Sum rows", dims="Project,State,County,Site,Maker,Model,Rebuilt,Height_group,Turbines_nearby,Year_no",
    about="Every wind turbine in version 9.1 of the U.S. Wind Turbine Database: 77,839 turbines with 159.6 gigawatts, 129 of them at sea. The data are a snapshot of 28 September 2026: turbines that were taken down are not in it, so the early years show only what still stands. The year is the year the project started to work; 842 turbines have none. For 5,056 turbines the power is not known, for 5,500 the height is not known, most of them very old or very new, so 2025 and 2026 are not complete. Height is measured from the ground to the tip of a blade that points up. Averages by year count turbines on land with a known height. The drawn turbines use the average hub, rotor and tip of 2001, 2008, 2016 and 2024 on land; the last one is the type used at Vineyard Wind, 247.5 metres. 500 feet are 152.4 metres. US rules treat a structure above 499 feet as an obstruction to flying, a likely reason for the line at 500 feet; the data themselves do not give a reason. Rebuilt means that big parts such as blades were changed after the start; the turbine keeps its first year. The map shows the 48 states, in squares of 30 km; Alaska, Hawaii, Puerto Rico and Guam are counted but not drawn. GE includes GE Vernova; Siemens Gamesa includes Siemens and Gamesa.",
    source="United States Wind Turbine Database V9.1 (28 September 2026): U.S. Geological Survey, American Clean Power Association and Lawrence Berkeley National Laboratory, https://doi.org/10.5066/F7TX3DN0, retrieved on 24 December 2026. Use constraints in the metadata: none; USGS data are in the U.S. public domain. State outlines: U.S. Census Bureau, 2023. Prepared: turbines added up by project, model, height and map square, state names written out, makers joined.",
    m=[f"Turbines={T}|#,0", "Power (GW)=DIVIDE(SUM({T}[MW_n]), 1000)|#,0.0", "Average height (m)=DIVIDE(SUM({T}[Height_sum]), SUM({T}[Height_n]))|0.0",
       'Share over 500 feet=DIVIDE(CALCULATE(SUM({T}[Height_n]), KEEPFILTERS({T}[Height_group] = "Over 500 feet")) + 0, SUM({T}[Height_n]))|0%',
       'Rebuilt turbines=CALCULATE(SUM({T}[Turbines_n]), KEEPFILTERS({T}[Rebuilt] = "Rebuilt with new parts"))|#,0', "East=AVERAGE({T}[X_km])|0", "North=AVERAGE({T}[Y_km])|0"])}
