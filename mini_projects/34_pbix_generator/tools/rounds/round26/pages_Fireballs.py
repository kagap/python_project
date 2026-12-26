"""Round 26: the fireballs again, seen through burn holes. Measures and texts come from round 18."""
import runpy
from pathlib import Path

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round18" / "pages3.py"))["P"]["Fireballs"]
SOOT, RUST, PALE = "#24100A", "#8F2B0C", "#FFE3B0"
F = "Century Gothic"
BANDS = {"1 Up to 0.1 kt": "#B98A5A", "2 0.1 to 0.3 kt": "#D9701A", "3 0.3 to 1 kt": "#C8400E", "4 1 to 5 kt": "#7A1F0A", "5 Over 5 kt": "#1B0A06"}


def ch(kind, cat, m, title, **kw):
    return dict(kind=kind, cat=cat, m=m, title=title, title_font=F, **kw)


def text(t, size, ink, **kw):
    return dict(kind="text", text=t, size=size, ink=ink, font=F, **kw)


def kpi(m, size, color, align="left"):
    return dict(kind="kpi", m=m, size=size, color=color, font=F, label=False, align=align)


def pages(clean):
    dots = lambda x, y, title, **k: dict(kind="map", cell="Fireball", m=[x, y], series="Energy_band", colors=BANDS, title=title, title_font=F, **k)
    return [
        dict(key="sky", tab="Sky", free=[
            [112, 176, 900, 470, dots("Longitude", "Latitude", "Where 888 of them burst, by energy (kt = kilotons of TNT). Up is north, the middle is Greenwich", ranges=[[-180, 180], [-80, 80]], title_size=11)]]),
        dict(key="one", tab="The one", free=[
            [14, 20, 1080, 690, dict(dots("Year (time)", "Energy (kt TNT)", "", ranges=[[1988, 2027], [-20, 460]]), legend=False, ink=PALE, muted="#D9B48A")],
            [116, 224, 436, 226, dict(ch("clusteredColumnChart", "Energy_band", "Share of all the energy", "All the energy, shared by size of fireball", colors=["Energy_band", BANDS], sort=["c", "Energy_band", "Ascending"]), title_size=11)],
            [800, 48, 290, 110, kpi("The largest (kt)", 72, PALE)],
            [804, 160, 280, 200, text("kilotons of TNT over Russia\non 15 February 2013.\nThat is 37% of the energy of\nall 1,074 fireballs together,\nand 9 times the next one.", 13, "#F0C48A")]]),
        dict(key="depth", tab="Depth", free=[
            [84, 66, 610, 590, dict(dots("Speed (km/s)", "Height (km)", "Height of the burst (km) by speed (km a second)", ranges=[[8, 75], [0, 95]]), title_size=12)],
            [780, 176, 330, 90, text("The stronger the fireball, the deeper\nit gets. Fast ones burst high up.\nThe deepest of all came to 14 km.", 13, "#F0C48A")],
            [810, 338, 252, 290, dict(ch("clusteredBarChart", "Energy_band", "Average height of the burst (km)", "Average height (km)", colors=["Energy_band", BANDS], sort=["c", "Energy_band", "Ascending"]), title_size=11)]]),
        dict(key="years", tab="When", free=[
            [76, 196, 978, 238, dict(ch("columnChart", "Year", "Fireballs", "Fireballs reported in a year, by energy (2026 to 4 October)", series="Energy_band", colors=["Energy_band", BANDS], years=[1993, 2027], labels=False), title_size=12)],
            [186, 526, 808, 138, dict(ch("clusteredColumnChart", "Hour_utc", "Fireballs", "Fireballs by hour of the day, universal time", years=[-1, 24], labels=False), title_size=11)],
            [56, 122, 900, 30, text("About 36 a year since 2004, and no hour stands out. Before 1994 the list has only five.", 13, "#F0C48A")]]),
    ]


P = {"Fireballs": dict(OLD, pages=pages, style="scorch", m=OLD["m"] + ["The largest (kt)=MAX({T}[Impact_kt])|#,0", "Year (time)=AVERAGEX({T}, YEAR({T}[Date]) + (MONTH({T}[Date]) - 0.5) / 12)|0"])}
