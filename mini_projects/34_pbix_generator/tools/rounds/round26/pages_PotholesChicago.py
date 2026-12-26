"""Round 26: the potholes of Chicago again, in pavement chalk (data and measures of round 22)."""
import runpy
import sys
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "round18")]
from pages1 import ch

OLD = runpy.run_path(str(R / "round22" / "pages_PotholesChicago.py"))
WHITE, PINK, YELLOW, BLUE, GREEN, ORANGE, LILAC = "#F6F2E8", "#F99BBF", "#FBE36B", "#86CDF4", "#9FE096", "#FFAE6E", "#C9A8F0"
M12 = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
MONTH = dict(zip(M12, [BLUE] * 2 + [GREEN] * 3 + [YELLOW] * 3 + [ORANGE] * 3 + [BLUE]))
BAND = dict(zip(OLD["BAND"], (LILAC, BLUE, GREEN, YELLOW, PINK)))
SIZE = dict(zip(OLD["SIZE"], (BLUE, BLUE, BLUE, BLUE, PINK, PINK)))
JOB, WINTER, FULL = ["Part", ["Job"]], ["Winter", list(OLD["WINTER"])], OLD["FULL"]
up = lambda c: ["c", c, "Ascending"]
txt = lambda t, size=12, **k: dict(kind="text", text=t, size=size, **k)


def pages(clean):
    d = pd.read_csv(clean / "potholes.csv", low_memory=False, keep_default_na=False)
    j = d[(d.Part == "Job") & (d.Area != "Not given")]
    j = j.assign(p=j.Potholes_n.astype(float), w=j.Wait_days.astype(float))
    a = j.groupby("Area").agg(p=("p", "sum"), w=("w", "median"))
    k = (a.p / d[d.Part == "Area"].set_index("Area").Sqkm.astype(float)).sort_values()
    slow, hi, lo = a.w.sort_values(), list(k.index[-9:]), list(k.index[:8])
    late, soon = list(slow.index[-8:]), list(slow.index[:8])
    road = list(d[d.Part == "Job"].assign(p=lambda q: q.Potholes_n.astype(float)).groupby("Street").p.sum().nlargest(12).index)
    return [
        dict(key="city", tab="City", title="2.8 million potholes", free=[
            [606, 190, 506, 520, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="Potholes in every square of about 600 metres", ranges=[[-87.95, -87.51], [41.64, 42.03]], colors=BAND, filter=["Cell_band", list(BAND)], axes=False, title_size=12)],
            [128, 352, 372, 236, dict(ch("clusteredColumnChart", "Year_no", "Potholes patched", "Potholes filled by year (2019 from late February)", filter=JOB, colors=["Year_no", {str(y): YELLOW for y in range(2019, 2027)}], units=1000, years=[2018, 2027]), title_size=12)]]),
        dict(key="march", tab="March", title="March and the frost", free=[
            [39, 118, 683, 364, dict(ch("clusteredColumnChart", "Month_name", "Potholes patched", "Potholes filled by month, 2020 to 2026", filter=JOB, also=FULL, units=1, colors=["Month_name", MONTH], sort=up("Month_name")), axes=False, title_size=12)],
            [39, 552, 683, 156, dict(ch("clusteredColumnChart", "Month_name", "Freeze and thaw days in a month", "Days with frost and thaw in an average month", filter=["Part", ["Weather month"]], colors=["Month_name", dict.fromkeys(M12, WHITE)], sort=up("Month_name")), axes=False, title_size=12)],
            [758, 206, 332, 380, dict(kind="bubble", cat="Winter", m=["Freeze and thaw days", "Potholes January to June"], title="Days with frost and thaw, potholes until June", filter=WINTER, ranges=[[35, 85], [100000, 380000]], title_size=12)],
            [752, 612, 350, 76, txt("Eight winters are few, and 2021/22 does not fit well: this does not prove the cause.", 12)]]),
        dict(key="areas", tab="Areas", title="Streets full of holes", free=[
            [26, 140, 548, 566, dict(ch("clusteredBarChart", "Area", "Potholes per square km", "Potholes per square km: the 9 highest and 8 lowest of 77 areas", filter=["Area", hi + lo], colors=["Area", {**dict.fromkeys(hi, YELLOW), **dict.fromkeys(lo, BLUE)}], units=1), title_size=12)],
            [606, 242, 480, 444, dict(kind="treemap", cat="Area", m="Potholes patched", title="Potholes filled: the 8 areas with the most", also=["Area", list(a.p.nlargest(8).index)], title_size=12)]]),
        dict(key="streets", tab="Streets", title="Long streets, many holes", free=[
            [26, 142, 618, 564, dict(ch("clusteredBarChart", "Street", "Potholes patched", "The 12 streets with the most potholes filled", filter=["Street", road], colors=["Street", {**dict.fromkeys(road, WHITE), road[0]: YELLOW}], units=1), title_size=12)],
            [690, 106, 404, 186, dict(ch("clusteredColumnChart", "Size_band", "Repair jobs", "Jobs by the number of potholes", filter=JOB, colors=["Size_band", SIZE], units=1, sort=up("Size_band")), title_size=12)],
            [766, 396, 252, 226, dict(ch("clusteredColumnChart", "Size_band", "Potholes patched", "Potholes filled by these jobs", filter=JOB, colors=["Size_band", SIZE], units=1000, sort=up("Size_band")), axes=False, title_size=12)]]),
        dict(key="waiting", tab="Waiting", title="How long a pothole waits", free=[
            [26, 372, 732, 336, dict(ch("clusteredColumnChart", "Month_name", "Median days to repair", "Median days from request to repair, by the month of the repair", filter=JOB, colors=["Month_name", {**dict.fromkeys(M12, GREEN), "11 Nov": PINK}], sort=up("Month_name")), title_size=12)],
            [40, 142, 200, 74, dict(kind="kpi", m="Median days to repair", size=44, color=WHITE, label=False, prec=1)],
            [40, 220, 330, 76, txt("days is the median of all jobs. In the months of frost the crews are quick.", 12)],
            [790, 26, 322, 680, dict(ch("clusteredBarChart", "Area", "Median days to repair", "Median days: 8 slowest, 8 fastest areas", filter=["Area", late + soon], colors=["Area", {**dict.fromkeys(late, LILAC), **dict.fromkeys(soon, GREEN)}]), title_size=12)]]),
    ]


P = {"PotholesChicago": dict(OLD["P"]["PotholesChicago"], pages=pages, style="street_chalk")}
P["PotholesChicago"]["about"] = P["PotholesChicago"]["about"].replace("Longer streets", "A big job fills more than 20 holes: 36,277 of the 247,480 jobs, 15%, filled 49% of all holes. Longer streets")
