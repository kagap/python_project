"""Round 24: the lighthouses again, in total night (data and measures of round 18)."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round18"))
import pandas as pd
import pages2 as old
from pages1 import ch
from pages2 import heat, rank, wmap

DARK, GOLD = "#1A1204", "#FFC93C"
ERAS = ["1 Before 1800", "2 1800 to 1849", "3 1850 to 1899", "4 1900 to 1949", "5 1950 to 1999", "6 Since 2000"]
BANDS = ["1 Up to 10 km", "2 10 to 20 km", "3 20 to 30 km", "4 30 to 40 km", "5 Over 40 km"]
one = lambda col, vals, c: [col, {str(v): c for v in vals}]
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)


def pages(clean):
    d = pd.read_csv(clean / "lights.csv")
    dated = d[d.Built_year.notna()]
    top = list(dated.Country.value_counts().index[:12])
    first = lambda c, n, asc=False: ["Lighthouse", list(d.sort_values(c, ascending=asc).Lighthouse[:n])]
    tall = first("Tower_m", 10)
    beam = dict(ink=DARK, muted=DARK)
    return [
        dict(key="coast", tab="Coasts", free=[
            [165, 10, 1100, 590, dict(wmap("", "Cell_band", {"1 One light": "#3F86D9", "2 2 to 4": "#35C7B0", "3 5 to 14": "#FF9A3D", "4 15 or more": "#FF3B2F"}), axes=False, legend=False)],
            [860, 606, 110, 84, dict(kind="kpi", m="Countries", size=40, color=GOLD, font="Segoe UI Light", label_size=12)]]),
        dict(key="built", tab="Built", free=[
            [540, 246, 720, 328, dict(ch("clusteredColumnChart", "Decade", "Lighthouses", "", years=[1750, 2025], labels=False), **beam)],
            [800, 14, 460, 200, rank(["Lighthouse", "Country"], ["Year built"], "Year built", "The oldest", asc=True, size=12, filter=first("Built_year", 5, True))],
            [190, 570, 340, 130, txt("Lighthouses built\nin each decade since 1750.\nThe busiest: the 1900s, with 494.\nThe year is known for 6,452.", 16)]]),
        dict(key="reach", tab="Reach", free=[
            [560, 26, 690, 300, dict(ch("clusteredColumnChart", "Light_band", "Average light height (m)", "Average height of the lamp above the sea (m), by range", filter=["Light_band", BANDS], colors=one("Light_band", BANDS, DARK)), **beam)],
            [760, 474, 490, 226, rank(["Lighthouse", "Country"], ["Range (km)", "Light above the sea (m)"], "Range (km)", "The longest range: all in Brazil", size=11, filter=first("Range_km", 6))],
            [190, 630, 480, 60, txt("8.6 metres for lamps seen up to 10 km away,\n71 metres for those seen beyond 40 km.", 16)]]),
        dict(key="nations", tab="Nations", free=[
            [190, 240, 720, 462, heat("Country", "Era", "Lighthouses", "Lighthouses by the time they were built", [12, 6], first=140, filter=["Country", top], also=["Era", ERAS], size=13)],
            [935, 240, 320, 462, dict(ch("clusteredBarChart", "Country", "Average range (km)", "How far they shine on average (km)", filter=["Country", top], colors=one("Country", top, GOLD)))]]),
        dict(key="giants", tab="Giants", free=[
            [640, 70, 615, 392, dict(ch("clusteredBarChart", "Lighthouse", "Tower (m)", "The tallest towers (m)", filter=tall, colors=one("Lighthouse", tall[1], DARK)), **beam)],
            [190, 90, 250, 50, txt("Alexandria, long gone,\nstill tops the list.", 14)],
            [190, 490, 480, 212, rank(["Lighthouse", "Country"], ["Light above the sea (m)", "Tower (m)"], "Light above the sea (m)", "The highest above the sea", size=12, filter=first("Focal_m", 5))]]),
    ]


P = {"Lighthouses": dict(old.P["Lighthouses"], pages=pages, style="light_beam",
    about=old.P["Lighthouses"]["about"] + " The list also holds lights that are gone, such as the ancient one of Alexandria, and buildings that carry a light, such as a hotel in Travemünde.")}
