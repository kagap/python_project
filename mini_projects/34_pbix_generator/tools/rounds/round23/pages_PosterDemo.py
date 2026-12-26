import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round22"))
import pages_WasteEurope as w
from pages1 import ch


def pages(clean):
    old = w.pages(clean); mp = old[0]["rows"][0][1][0][1]; best = old[0]["rows"][0][1][1][1][0]; line = old[1]["rows"][0][1][0][1]; pts = old[1]["rows"][0][1][1][1]
    return [
        dict(key="overview", tab="Poster", free=[
            [50, 230, 420, 170, dict(kind="kpi", m="Recycled in the EU", size=96, color="#FFFFFF", font="Bahnschrift", label=False)],
            [56, 400, 380, 90, dict(kind="text", text="of the town waste of the EU\nis recycled or composted", size=18, ink="#FFFFFF", bold=True)],
            [600, 100, 540, 440, dict(mp, title="", axes=False)],
            [600, 560, 180, 110, dict(kind="kpi", m="Waste a person, EU (kg)", size=40, color="#E4572E")],
            [790, 560, 180, 110, dict(kind="kpi", m="Landfilled a person, EU (kg)", size=40)],
            [980, 560, 180, 110, dict(kind="kpi", m="Food waste a person, EU (kg)", size=40, color="#1F7A8C")]]),
        dict(key="recycling", tab="Who learned", free=[
            [30, 180, 330, 500, dict(pts, title="Points gained, 2004 to 2024", ink="#FFFFFF", title_size=11)],
            [410, 90, 720, 600, dict(line, title="Recycled share of town waste", title_size=20)]]),
    ]


P = {"PosterDemo": dict(w.P["WasteEurope"], pages=pages, style="poster_demo")}
