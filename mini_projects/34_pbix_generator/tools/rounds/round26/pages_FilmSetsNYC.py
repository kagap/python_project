"""Round 26: film permits of New York again, as a film set at night (data and texts of round 20)."""
import runpy
from pathlib import Path

import pandas as pd
from pages1 import ch

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round20" / "pages_FilmSetsNYC.py"))["P"]["FilmSetsNYC"]
INK, AMBER, GEL, RED = "#14161B", "#FFB347", "#4CC3D9", "#C9301A"
CLOTH = {"Television": RED, "Theatre": "#B9A77C", "Film": INK, "Commercial": "#16808F", "Still photos": "#7A5C99", "Web": "#D98A1E", "Documentary": "#6E7B2F", "Student": "#8A8F98", "Music video": "#B56576"}
BO = {"Manhattan": INK, "Brooklyn": RED, "Queens": "#16707E", "Bronx": "#6E7B2F", "Staten Island": "#7A5C99"}
NIGHT = {"Television": AMBER, "Film": "#F1EEE4", "Commercial": GEL}
SIX = ["Television", "Theatre", "Film", "Commercial", "Still photos", "Web"]
n = "Permits to shoot"


def pages(clean):
    d = pd.read_csv(clean / "film.csv", keep_default_na=False, dtype=str)
    s = d[d.Set_name.eq("Permit") & d.Permit_type.eq("Shooting")]; tv = s[s.Category.eq("Television")].Date.str[:7].value_counts()
    dis = d[d.Set_name.eq("Permit: district")]; di = list(dis.District.value_counts().index[:12]); db = dis.groupby("District").Borough.first()
    str_ = d[d.Set_name.eq("Permit: street")]; st = list(str_.Street.value_counts().index[:14]); owner = str_.groupby("Street").Borough.first()
    f = "{:,}".format
    num = dict(all=f(int(d.Set_name.eq("Permit").sum())), march=str(tv["2023-03"]), september=str(tv["2023-09"]), green=f(int(dis.District.value_counts()["Greenpoint, Williamsburg"])),
                                   midtown=f(int(dis.District.value_counts()["Midtown"])), six=f(int(s.Start_hour.eq("06h").sum())), shoots=f(len(s)))
    hours = [f"{h:02d}h" for h in range(24)]; long = ["1 Up to 12 hours", "2 12 to 16 hours", "3 16 to 24 hours", "4 1 to 3 days", "5 Over 3 days"]
    dark = dict(ink=INK, muted="#3B3F47")
    return [
        dict(key="set", tab="On set", num=num, free=[
            [592, 58, 620, 386, dict(ch("stackedAreaChart", "Month", "Permits", "Permits by month of the start, the six main purposes", series="Category", filter=["Category", SIX], colors=["Category", {k: CLOTH[k] for k in SIX}], labels=False), **dark)],
            [600, 516, 200, 118, dict(kind="kpi", m="Permits to shoot", size=50, color="#FFFFFF")],
            [830, 516, 200, 118, dict(kind="kpi", m="Television share", size=50, color=AMBER, prec=True)],
            [1060, 516, 200, 118, dict(kind="kpi", m="Brooklyn share", size=50, color=GEL, prec=True)]]),
        dict(key="strike", tab="The strike", free=[
            [40, 296, 1200, 364, dict(ch("lineChart", "Month", n, "Television stopped, advertising went on: permits to shoot by month", series="Category", filter=["Category", list(NIGHT)], colors=["Category", NIGHT], labels=False), title_size=14)]]),
        dict(key="places", tab="Places", free=[
            [170, 104, 490, 480, dict(ch("clusteredBarChart", "District", "Permits in the district", "Permits of all kinds, by district", filter=["District", di], colors=["District", {x: BO[db[x]] for x in di}], units=1), **dark)],
            [780, 232, 470, 410, ch("clusteredBarChart", "Borough", n, "Permits to shoot, by borough and purpose", series="Category", filter=["Category", list(NIGHT)], colors=["Category", NIGHT], units=1)]]),
        dict(key="streets", tab="Streets", free=[
            [88, 160, 606, 488, dict(ch("clusteredBarChart", "Street", "Permits on the street", "Permits on the street; Brooklyn is red, Queens is blue", filter=["Street", st], colors=["Street", {x: BO[owner[x]] for x in st}], units=1), **dark)],
            [804, 146, 420, 466, dict(ch("hundredPercentStackedBarChart", "Street", "Permits on the street", "The six main purposes on each street", series="Category", filter=["Street", st], also=["Category", SIX], colors=["Category", {k: CLOTH[k] for k in SIX}], sort=["m", "Permits on the street", "Descending"], labels=False), **dark)]]),
        dict(key="clock", tab="Call time", free=[
            [40, 70, 732, 576, dict(ch("clusteredColumnChart", "Start_hour", n, "Permits to shoot, by the hour when they start", filter=["Start_hour", hours], colors=["Start_hour", {h: AMBER if h in ("06h", "07h") else "#8D9BB5" for h in hours}], units=1), title_size=14)],
            [876, 332, 368, 308, ch("clusteredBarChart", "Length", n, "How long a permit to shoot lasts", filter=["Length", long], colors=["Length", {x: GEL for x in long}], units=1, sort=["c", "Length", "Ascending"])]]),
    ]


P = {"FilmSetsNYC": dict(OLD, pages=pages, style="gaffer", about=OLD["about"] + " The numbers written on the notices and lit by the lamps are totals that the filters do not change.")}
