"""Round 24: the dinosaurs again, in layers of rock (data and measures of round 19)."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / r) for r in ("round18",)]
import importlib.util
import pandas as pd
from pages1 import ch

s = importlib.util.spec_from_file_location("old_dinosaurs", Path(__file__).resolve().parents[1] / "round19" / "pages_Dinosaurs.py")   # it has the name of this file
old = importlib.util.module_from_spec(s); s.loader.exec_module(old)

BONE, SOIL, RUST = "#F1E4C6", "#2A1B12", "#8E3E1F"
GROUP = {"1 Theropods": "#B5482A", "2 Long-necks": "#E0A33A", "3 Ornithopods": "#F1E4C6", "4 Other or uncertain": "#93826C", "5 Armoured": "#5F7885", "6 Horned": "#62C4B0", "7 Dome-heads": "#6A2A1A"}
ON_BONE = dict(GROUP, **{"3 Ornithopods": "#7C5A33", "6 Horned": "#1F7A6E", "2 Long-necks": "#C27F1C"})
PERIOD = {"1 Triassic": "#8CB9C9", "2 Jurassic": "#F0B23E", "3 Cretaceous": "#E8663A"}
one = lambda col, vals, c: [col, {v: c for v in vals}]
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)
light = dict(ink=BONE, muted=BONE)


def pages(clean):
    d = pd.read_csv(clean / "dinosaurs.csv", keep_default_na=False)
    n = d[d.Genus_flag == 1]
    top = lambda e, k: list(n[n.Evidence == e].Dinosaur.value_counts().index[:k])
    bones, feet, eggs = top("Bones and teeth", 12), top("Footprints", 8), top("Eggs and other traces", 7)
    group = n.groupby("Dinosaur").Group.first()
    states = [v for v in d.State_name.value_counts().index if v != "Not known"][:7]
    down = ["c", "Age_band", "Descending"]
    return [
        dict(key="depth", tab="Depth", free=[
            [150, 126, 990, 594, dict(ch("clusteredBarChart", "Age_band", "Finds", "", sort=down, units=1, colors=one("Age_band", old.AGES, BONE)), axes=False, **light)],
            [925, 18, 110, 84, dict(kind="kpi", m="Sites", size=28, color=RUST, label_size=12)],
            [1045, 18, 95, 84, dict(kind="kpi", m="Countries", size=28, color=RUST, label_size=12)]]),
        dict(key="where", tab="Where", free=[
            [24, 140, 310, 300, dict(ch("clusteredBarChart", "State_name", "Finds", "States and provinces, finds", filter=["State_name", states], units=1, colors=one("State_name", states, BONE)), **light)],
            [345, 136, 795, 424, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Period", title="", ranges=[[-180, 180], [-70, 82]], colors=PERIOD, axes=False, legend=False, **light)]]),
        dict(key="who", tab="Who", free=[
            [28, 132, 742, 526, dict(ch("hundredPercentStackedBarChart", "Age_band", "Finds", "Share of the finds by group, in millions of years ago", series="Group", sort=down, labels=False, colors=["Group", GROUP]), title_size=12, **light)],
            [28, 94, 740, 32, txt("87% of the finds of horned dinosaurs are younger than 80 million years.", 14, ink=BONE)]]),
        dict(key="names", tab="Names", free=[
            [28, 292, 640, 392, dict(ch("clusteredBarChart", "Dinosaur", "Finds of bones", "Names most often given to bones and teeth, finds", filter=["Dinosaur", bones], units=1, colors=["Dinosaur", {b: ON_BONE[group[b]] for b in bones}]), title_size=13)],
            [700, 292, 430, 270, dict(ch("clusteredBarChart", "Group", "Named genera", "Named genera by group, same colours", units=1, colors=["Group", ON_BONE]), title_size=13)],
            [700, 580, 180, 90, dict(kind="kpi", m="Share named to genus", size=44, color=RUST, label=False, prec=True)],
            [835, 602, 295, 80, txt("of all finds carry the name\nof a genus.", 14)]]),
        dict(key="tracks", tab="Tracks", free=[
            [28, 92, 600, 232, dict(ch("clusteredBarChart", "Dinosaur", "Finds", "Footprints: the most common kinds of track, finds", filter=["Evidence", ["Footprints"]], also=["Dinosaur", feet], units=1, colors=one("Dinosaur", feet, "#5B2417")))],
            [28, 356, 620, 336, dict(ch("clusteredBarChart", "Dinosaur", "Finds", "Eggs: the most common kinds of egg, finds", filter=["Evidence", ["Eggs and other traces"]], also=["Dinosaur", eggs], units=1, colors=one("Dinosaur", eggs, "#F0B23E")), **light)],
            [700, 436, 430, 60, txt("Tracks and eggs have names of their own.\nWho left them is rarely known.", 15, ink=BONE)]]),
    ]


P = {"Dinosaurs": dict(old.P["Dinosaurs"], pages=pages, style="strata")}
