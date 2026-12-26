"""Round 26: El Nino and La Nina again, as a woven blanket. Measures and source come from round 22."""
import runpy
from pathlib import Path

import pandas as pd
from pages1 import ch
from pages2 import heat

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round22" / "pages_ElNino.py"))["P"]["ElNino"]
RED, PLUM, GOLD, WOOL, SKY, INDIGO, BROWN = "#A81E2D", "#561230", "#F4B036", "#F5EAD0", "#8CC8DD", "#17315F", "#2B1613"
F = "Trebuchet MS"
BAND = {"1 Strong cold, -1.5 or less": "#123C8C", "2 Cold, -1.5 to -1": "#2A78B5", "3 Cool, -1 to -0.5": "#8CC8DD", "4 Near normal": "#CFB985", "5 Warm, 0.5 to 1": "#F4B036", "6 Very warm, 1 to 1.5": "#E97B2C", "7 Hot, 1.5 to 2": "#CF3A2C", "8 Very hot, 2 or more": "#7D0D2B"}
RACE = {"1972-73": "#6F93D6", "1982-83": "#4FC1C9", "1997-98": "#C79BE0", "2015-16": "#F5EAD0", "2023-24": "#93C36B", "2026 so far": "#FF6A3D"}
REG = {"Nino 1+2 (coast of Peru)": "#A81E2D", "Nino 3 (east)": "#6B3A12", "Nino 3.4 (middle)": "#17315F", "Nino 4 (west)": "#0B625F"}
HOT = {"2 Moderate": "#F2A071", "3 Strong": "#F4B036", "4 Very strong": "#FFF6DF"}
COLD = {"2 Moderate": "#5FA9DC", "3 Strong": "#A5DBEE", "4 Very strong": "#FFFFFF"}
PH = {"El Nino": "#CF3A2C", "La Nina": "#2A78B5", "Neutral": "#C9B384"}
PH_DARK = {"El Nino": "#F0663A", "La Nina": "#6DB9E3", "Neutral": "#8A5A66"}
light = dict(ink=WOOL, muted=WOOL, title_font=F)
dark = dict(ink=BROWN, muted=BROWN, title_font=F)
text = lambda t, size, ink, **k: dict(kind="text", text=t, size=size, ink=ink, font=F, **k)


def pages(clean):
    d = pd.read_csv(clean / "elnino.csv", low_memory=False, keep_default_na=False)
    s, e, w = (d[d.Part == p].copy() for p in ("Season", "Episode", "Week"))
    s["v"], e["v"], e["r"], w["v"] = s.Oni.astype(float), e.Oni.astype(float), e.Roni.astype(float), w.Anom.astype(float)
    e["a"] = e.v.abs()
    top = lambda p, n: e[e.Phase.eq(p)].nlargest(n, "a")
    hot, cold = top("El Nino", 12), top("La Nina", 12)
    shade = lambda t, pal: ["Episode", {r.Episode: pal[r.Strength] for r in t.itertuples()}]
    last, rec = s.iloc[-1], s[s.Year_no.astype(int) < 2026].v.max()
    race = d[d.Part == "Race"].assign(v=lambda q: q.Oni.astype(float), n=lambda q: q.Step_no.astype(int)).pivot(index="n", columns="Racer", values="v").dropna(subset=["2026 so far"])
    ahead = [n for n in race.index if race.loc[n].idxmax() == "2026 so far"]
    now = w[w.Racer.eq("2026 so far")]
    peru = now[now.Region.str.contains("Peru")].v.max()
    soi = s[s.Soi.ne("")].assign(p=lambda q: q.Soi.astype(float))
    en, ln = soi[soi.Phase.eq("El Nino")].p, soi[soi.Phase.eq("La Nina")].p
    years = s.groupby(s.Year_no.astype(int)).v.mean().round(3).tolist()
    order = list(e[e.Phase.eq("El Nino")].nlargest(4, "r").Episode)
    print("ElNino", dict(last=(last.Cell, last.v), record=rec, hot=len(e[e.Phase.eq("El Nino")]), cold=len(e[e.Phase.eq("La Nina")]), ahead=ahead, peru=peru, now=now[now.Week_no.astype(int) == 50][["Region", "v"]].values.tolist(), en=((en < 0).sum(), len(en)), ln=((ln > 0).sum(), len(ln)), rel=order, years=len(years)))
    assert (last.v, rec, peru, len(years)) == (2.73, 2.59, 6.4, 77) and ahead == [6, 7, 8, 9, 10] and order[3] == "El Nino 2026 so far"
    assert ((en < 0).sum(), len(en), (ln > 0).sum(), len(ln)) == (203, 221, 200, 208)
    ep, sea = ["Part", ["Episode"]], ["Part", ["Season"]]
    since82 = [x for x in d[d.Part == "Region month"].Episode.unique() if x.startswith("El Nino")]
    return [
        dict(key="cloth", tab="Cloth", years=years, facts=dict(big="+2.73°"), free=[
            [604, 32, 330, 170, text("The Pacific in autumn 2026,\nin degrees C from normal.\nIt is the highest of all\n922 seasons since 1950.\nThe old record was 2.59.", 17, WOOL, bold=True)],
            [58, 238, 1212, 388, dict(ch("columnChart", "Year_no", "Seasons", "77 years as threads: how many of the seasons of each year were cold (blue), near normal (sand) or warm (red)", series="Band", filter=sea, colors=["Band", BAND], years=[1949, 2027], labels=False), title_size=13, **dark)]]),
        dict(key="strong", tab="Strongest", facts=dict(hot="23 HOT", cold="20 COLD"), free=[
            [424, 34, 300, 90, text("El Ninos in all since 1950.\nPale bars peaked at 2 or more,\nyellow at 1.5, pink under that.", 14, WOOL)],
            [60, 146, 670, 474, dict(ch("clusteredBarChart", "Episode", "Peak index", "The twelve strongest El Ninos: peak, degrees C above normal", filter=["Episode", list(hot.Episode)], also=ep, colors=shade(hot, HOT)), title_size=13, **light)],
            [858, 124, 400, 48, text("La Ninas in all. The deepest began in 1973.", 14, WOOL)],
            [858, 236, 404, 384, dict(ch("clusteredBarChart", "Episode", "Peak index", "The twelve strongest La Ninas: degrees C", filter=["Episode", list(cold.Episode)], also=ep, colors=shade(cold, COLD), sort=["m", "Peak index", "Ascending"]), title_size=13, **light)]]),
        dict(key="race", tab="Race", facts=dict(head="AHEAD SINCE JUNE"), free=[
            [58, 142, 800, 488, dict(ch("lineChart", "Step_no", "Index in the race", "Six big El Ninos month by month: 1 = January of the first year, 18 = June of the next", series="Racer", filter=["Part", ["Race"]], colors=["Racer", RACE], years=[1, 18], sort=["c", "Step_no", "Ascending"], labels=False), title_size=13, **light)],
            [884, 146, 380, 150, text("But the whole tropics are warmer now.\nThe relative index takes that out.\nThere 2026 is only fourth so far.", 16, WOOL)],
            [894, 318, 364, 300, dict(ch("clusteredBarChart", "Episode", ["Peak index", "Peak of the relative index"], "Peak: old index and relative index", filter=["Episode", list(hot.Episode[:6])], also=ep), title_size=12, **dark)]]),
        dict(key="coast", tab="Coast", facts=dict(big="+6.4° AT PERU"), free=[
            [78, 196, 612, 420, dict(heat("Episode", "Region", "Hottest month", "No two are alike: hottest month of each El Nino, degrees C", [len(since82), 4], filter=["Part", ["Region month"]], also=["Episode", since82], size=11, first=140), title_size=13, card=WOOL, **dark)],
            [726, 172, 540, 92, text("The hottest week so far, early in December 2026.\nPeru's peak is about four times that of the west.\nThe table on the left counts 2026 to October only.", 15, BROWN, bold=True)],
            [726, 268, 530, 358, dict(ch("lineChart", "Week_no", "Weekly anomaly", "2026 week by week in four parts of the Pacific", series="Region", filter=["Part", ["Week"]], also=["Racer", ["2026 so far"]], colors=["Region", REG], years=[1, 53], sort=["c", "Week_no", "Ascending"], labels=False), title_size=13, **dark)]]),
        dict(key="air", tab="Air", free=[
            [62, 240, 446, 100, text("In 203 of all 221 El Nino seasons the air pressure\nindex was below zero. In 200 of 208 La Nina\nseasons since 1951 it was above.", 15, WOOL)],
            [58, 350, 444, 278, dict(ch("hundredPercentStackedColumnChart", "Season", "Seasons", "Episodes are rarest from March to May (04 MAM)", series="Phase", filter=sea, colors=["Phase", PH_DARK], sort=["c", "Season", "Ascending"], labels=False), title_size=12, **light)],
            [556, 48, 670, 548, dict(kind="map", cell="Cell", m=["Ocean index", "Air pressure index"], series="Phase", colors=PH, title="Each dot is a season. Across: ocean index. Up: air pressure index (Tahiti against Darwin)", filter=sea, ranges=[[-2.5, 3], [-4, 4]], title_size=13, **dark)]]),
    ]


ABOUT = OLD["about"].replace("The colours, strength names", "On the left edge of the cloth each row is a year, 1950 on top, in the colour of its average index; it is drawn and does not follow filters, and the same is true of the big woven numbers. The colours, strength names")
P = {"ElNino": dict(OLD, pages=pages, style="thermal_fabric", about=ABOUT)}
