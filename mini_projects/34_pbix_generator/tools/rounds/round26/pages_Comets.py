"""Round 26: comets as an embroidered wall hanging."""
import runpy
import sys
from pathlib import Path

import pandas as pd
from pages1 import ch
from pages2 import rank

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parents[1] / "round18"), str(HERE.parents[3])]
from styles.tapestry_comet import BROWN, BUFF, FAM, GOLD, GREEN, INK, MADDER, NAVY, ROSE, TEAL, WOAD
old = runpy.run_path(str(HERE.parents[1] / "round22" / "pages_Comets.py"))
KIND = {"1 People": GOLD, "2 Sky survey or observatory": WOAD, "3 Spacecraft": MADDER, "4 Not named": "#8C7B66"}
WAY = {"With the planets": WOAD, "Against the planets": MADDER}
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "comets.csv", low_memory=False, keep_default_na=False)
    v = lambda c: pd.to_numeric(d[c], errors="coerce")
    ppl = list(d[d.Finder_kind.eq("1 People")].Finder.value_counts().index[:12])
    big, broken = [list(d.loc[v(c).nlargest(n).index].Comet) for c, n in (("Diameter_km", 12), ("Pieces_n", 9))]
    near = list(d.loc[v("Near_earth_au").nsmallest(14).index].Comet)
    known = sorted(x for x in d.Period_band.unique() if x[0].isdigit())
    suns = dict(zip(sorted(d.Sun_band.unique()), [MADDER, "#BC5A2C", GOLD, "#A98A33", GREEN, TEAL, "#3D7189", WOAD, NAVY]))
    asc = lambda c: ["c", c, "Ascending"]
    fam = ["Family", FAM]
    return [
        dict(key="star", tab="The star", free=[
            [296, 176, 950, 316, ch("clusteredBarChart", "Family", "Comets", "", colors=fam, units=1)]]),
        dict(key="paths", tab="Paths", free=[
            [474, 108, 768, 484, dict(kind="map", cell="Dot", m=["Direction of the orbit", "Tilt of the orbit"], series="Family", title="", ranges=[[0, 360], [0, 180]], colors=FAM, legend=False)],
            [16, 452, 438, 174, ch("hundredPercentStackedBarChart", "Finder_kind", "Comets", "Which way they go, by kind of finder", series="Way", colors=["Way", WAY], sort=asc("Finder_kind"), title_size=12, **L)]]),
        dict(key="finders", tab="Finders", free=[
            [26, 218, 850, 408, ch("columnChart", "Year_no", "Comets with a year", "Comets by year since 1980. The fall of the red after 2008 comes from the file, not from the sky", series="Finder_kind", colors=["Finder_kind", KIND], years=[1980, 2026], filter=["Finder_kind", list(KIND)], title_size=12, **L)],
            [930, 194, 284, 414, ch("clusteredBarChart", "Finder", "Comets", "People with the most", filter=["Finder", ppl], colors=["Finder", {k: GOLD for k in ppl}], units=1, title_size=12)]]),
        dict(key="sun", tab="The Sun", free=[
            [430, 138, 820, 252, ch("clusteredColumnChart", "Sun_band", "Comets", "Closest distance to the Sun (1 is the distance of the Earth)", colors=["Sun_band", suns], sort=asc("Sun_band"), units=1, title_size=12)],
            [430, 392, 820, 158, ch("clusteredColumnChart", "Period_band", "Comets", "Years for one trip around the Sun, if known", filter=["Period_band", known], colors=["Period_band", {k: BROWN for k in known}], sort=asc("Period_band"), units=1, title_size=12)]]),
        dict(key="wonders", tab="Wonders", free=[
            [48, 212, 474, 396, ch("clusteredBarChart", "Comet", "Diameter (km)", "The largest of the 103 with a known size (km)", filter=["Comet", big], colors=["Comet", {k: WOAD for k in big}], title_size=12)],
            [578, 222, 294, 386, ch("clusteredBarChart", "Comet", "Pieces", "Broken into the most pieces", filter=["Comet", broken], colors=["Comet", {k: MADDER for k in broken}], units=1, title_size=12)],
            [926, 216, 312, 392, rank(["Comet"], ["Gap (thousand km)"], "Gap (thousand km)", "Paths nearest to the path of the Earth", asc=True, filter=["Comet", near], size=12, title_size=12)]]),
    ]


o = old["P"]["Comets"]
P = {"Comets": dict(o, pages=pages, style="tapestry_comet", m=o["m"] + ["Gap (thousand km)=MIN({T}[Near_earth_au]) * 149597.8707|#,0"])}
