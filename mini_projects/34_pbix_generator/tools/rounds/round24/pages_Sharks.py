"""Round 24: the sharks again, as big type posters."""
import importlib.util
from pathlib import Path

import pandas as pd
from pages1 import ch
from pages2 import heat

_s = importlib.util.spec_from_file_location("old_sharks", Path(__file__).resolve().parents[1] / "round20" / "pages_Sharks.py")
old = importlib.util.module_from_spec(_s)
_s.loader.exec_module(old)
RED, BONE, INK, TURQ = "#CB1B1E", "#F7EEDF", "#0F1B2D", "#2CC7BA"
SPOT = {"1 One": "#C9F5F0", "2 2 to 4": "#C9F5F0", "3 5 to 9": "#C9F5F0", "4 10 to 19": "#C9F5F0", "5 20 to 39": "#0B6F6C", "6 40 and more": INK}
PLACE, YEAR, DEPTH = old.PLACE, old.YEAR, old.DEPTH
text = lambda t, **k: dict(kind="text", text=t, **k)
FACE = "Impact"


def pages(clean):
    d = pd.read_csv(clean / "sharks.csv", low_memory=False)
    wide = list(d[d.Part == "Place"].groupby("Shark").Cell.nunique().nlargest(6).index)
    one = lambda c: {g: c for g in old.G}
    order = ["Great white shark", "Bull shark", "Tiger shark", "Spiny dogfish", "Greenland shark", "Velvet belly lanternshark", "Frilled shark", "Portuguese dogfish"]
    assert set(order) <= set(d[d.Part == "Depth"].Shark)
    return [
        dict(key="shark", tab="Kinds", title="Shark", free=[
            [190, 436, 580, 268, ch("clusteredBarChart", "Group", "Species", "", colors=["Group", one(BONE)], units=1) | dict(ink=BONE, muted=BONE)],
            [806, 574, 448, 120, text("Three in ten are catsharks. Of the famous\nhammerheads there are only ten kinds.\nCounted from 3,159,719 records of the oceans.", size=15, bold=True, ink=BONE)]]),
        dict(key="spots", tab="Hot spots", title="Kinds in one square", free=[
            [462, 180, 420, 72, text("The square of four degrees with Sydney on\nits coast. No other square has so many.", size=14, bold=True, ink=INK)],
            [896, 18, 360, 232, ch("clusteredBarChart", "Shark", "Squares of the sea", "The widest wanderers, in squares", filter=["Shark", wide], colors=["Shark", {k: INK for k in wide}], units=1) | dict(ink=INK, muted=INK)],
            [184, 256, 1076, 432, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Richness", title="", ranges=[[-180, 180], [-62, 82]], colors=SPOT, filter=PLACE, axes=False, legend=False)]]),
        dict(key="risk", tab="At risk", title="Eight in ten", free=[
            [196, 438, 480, 60, text("of the ten hammerheads are threatened: count the teeth.", size=14, bold=True, ink=INK)],
            [196, 506, 90, 96, dict(kind="kpi", m="Critical species", size=66, color=RED, font=FACE, label=False)],
            [288, 524, 390, 84, text("species of shark are critically endangered,\nthe last class before extinct in the wild.", size=14, ink=INK)],
            [706, 200, 546, 420, ch("clusteredBarChart", "Group", "Share threatened", "Share of the species in a threatened class", colors=["Group", one(RED)]) | dict(ink=INK, muted=INK, title_size=13)]]),
        dict(key="deep", tab="How deep", title="Deep", free=[
            [640, 24, 610, 300, ch("clusteredBarChart", "Depth_band", "Species", "Species recorded at each depth: most between 200 and 500 m", filter=DEPTH, colors=["Depth_band", {k: RED for k in old.DEEP}], sort=["c", "Depth_band", "Ascending"], units=1) | dict(ink=INK, muted=INK, title_size=13)],
            [640, 344, 610, 300, dict(heat("Shark", "Depth_band", "Share by depth", "Where eight sharks were recorded, share of the records", [8, 7], first=164, filter=["Shark", order], also=DEPTH, size=10), ink=INK, muted=INK, title_size=13)],
            [640, 654, 610, 50, text("The depth is sometimes that of the sea floor and not of the shark.", size=12, italic=True, ink=INK)]]),
        dict(key="half", tab="Ten years", title="Half in ten years", free=[
            [806, 40, 444, 90, text("of all dated records (49%) come\nfrom ten years, 2010 to 2019.", size=22, bold=True, ink=INK)],
            [806, 128, 444, 170, text("Electronic tags lift the count: one tagged\nshark can leave thousands of records.\nMore records do not mean more sharks.\nThe last years are still being filled in.", size=16, ink=INK)],
            [186, 372, 1066, 334, ch("columnChart", "Year_seen", "Records with a year", "Records of sharks by year, 1950 to 2026", filter=YEAR, series="Part", colors=["Part", {"Year": INK}], legend=False, years=[1950, 2026], labels=False) | dict(ink=INK, muted=INK, title_size=13)]]),
    ]


P = {"Sharks": dict(old.P["Sharks"], pages=pages, style="deep_type",
    m=old.P["Sharks"]["m"] + ['Critical species=CALCULATE(DISTINCTCOUNT({T}[Latin]), KEEPFILTERS({T}[Red_list] = "1 Critically endangered"))|0'])}
