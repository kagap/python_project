"""Round 26: food hygiene in the UK as a chip-shop wall (the measures come from round 18)."""
import runpy
from pathlib import Path

import pandas as pd
from pages1 import ch

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round18" / "pages4.py"))["P"]["FoodHygiene"]
INK, GREEN, RED, YOLK = "#12302C", "#0E5A4F", "#D3302A", "#F2B22C"
SHORT = {"Takeaway/sandwich shop": "Takeaways", "Retailers - other": "Small shops", "Restaurant/Cafe/Canteen": "Cafes, diners", "Pub/bar/nightclub": "Pubs, bars", "Retailers - supermarkets/hypermarkets": "Supermarkets", "Mobile caterer": "Food vans",
         "Hotel/bed & breakfast/guest house": "Hotels", "Hospitals/Childcare/Caring Premises": "Care, hospitals", "School/college/university": "Schools"}
MARK = {"5": GREEN, "4": "#5AA98E", "3": "#A9D8C2", "2": YOLK, "1": "#EE7B3A", "0": RED}
PART = {"Rest of England": "Rest of England", "London and around": "London and around", "Wales": "Wales", "Northern Ireland": "Northern Ireland"}
t = lambda text, size, ink=INK, **q: dict(kind="text", text=text, size=size, ink=ink, **q)
k = lambda m, size, color, **q: dict(kind="kpi", m=m, size=size, color=color, font="Arial Black", label=False, prec=True, **q)
R = ["Rating", list("012345")]


def pages(clean):
    d = pd.read_csv(clean / "hygiene.csv", keep_default_na=False)
    d["Place_kind"] = d.Business_type.map(SHORT).fillna("(another kind)")          # short names for the labels on the box of chips
    d.to_csv(clean / "hygiene26.csv", index=False)
    g = d.groupby("Authority")[["Bad_count", "Rated_count"]].sum()
    g = g[g.Rated_count >= 500]
    worst = list((g.Bad_count / g.Rated_count).nlargest(12).index)
    c = d[~d.Chain.isin(["(not a listed chain)", "Wetherspoon"])].groupby("Chain").Rated_count.sum()          # most pubs of that chain trade under their own names
    big = list(c.nlargest(14).index)
    years = ["Year", list(range(2016, 2027))]
    return [
        dict(key="overview", tab="Chips", free=[
            [548, 84, 692, 441, ch("clusteredColumnChart", "Place_kind", "Rated 0, 1 or 2", "Share of places rated 0, 1 or 2, by kind", filter=["Place_kind", list(SHORT.values())], colors=["Place_kind", {v: YOLK for v in SHORT.values()}], title_size=13, sort=["m", "Rated 0, 1 or 2", "Descending"])],
            [40, 372, 460, 84, t("Inspectors give 5 for very good hygiene\nand 0 when urgent work is needed. Takeaways\nget 0, 1 or 2 fourteen times as often as schools.", 15, bold=True)],
            [40, 492, 440, 74, dict(k("Places", 50, GREEN), prec=False)], [42, 566, 440, 34, t("places to eat or buy food in the UK", 15)],
            [40, 612, 200, 50, k("Rated 0, 1 or 2", 30, RED)], [142, 624, 320, 34, t("of the rated ones got 0, 1 or 2", 15)]]),
        dict(key="ratings", tab="The plate", free=[
            [122, 170, 500, 500, ch("donutChart", "Rating", "Places", "", filter=R, colors=["Rating", MARK], legend=False, units=1)],
            [776, 208, 440, 112, k("Top rating", 76, GREEN)], [780, 320, 440, 60, t("of the rated places have the best mark, a 5.\nOnly 976 in all have a 0.", 15)],
            [770, 400, 480, 250, ch("clusteredColumnChart", "Year", "Rated places", "The mark on the door is mostly new: year of the last rating", filter=years, colors=["Year", {}], units=1, title_size=12, labels=False)]]),
        dict(key="councils", tab="Councils", free=[
            [64, 188, 800, 330, ch("clusteredBarChart", "Authority", "Rated 0, 1 or 2", "Share rated 0, 1 or 2: the 12 highest of 321 councils with 500 rated places or more", filter=["Authority", worst], title_size=13)],
            [976, 330, 280, 250, t("In Newham and Ealing\nabout one place in seven\nhas a 0, 1 or 2.\n\nIn Bassetlaw it is one\nin 500.", 16, bold=True)],
            [56, 602, 930, 108, ch("clusteredBarChart", "Part", "Rated 0, 1 or 2", "", filter=["Part", list(PART)], ink="#FFFFFF")],
            [1010, 628, 214, 60, t("The same share by part\nof the country", 14, "#FFFFFF", bold=True)]]),
        dict(key="chains", tab="Chains", free=[
            [330, 300, 740, 330, ch("clusteredColumnChart", "Chain", "Without the top mark", "", filter=["Chain", big], sort=["m", "Without the top mark", "Descending"])],
            [460, 226, 480, 60, t("Share of branches without a 5:\nthe 14 chains with the most rated places", 13, bold=True, align="center")],
            [36, 214, 230, 200, t("All listed chains do\nbetter than the average\nplace, but not equally.", 14, bold=True)],
            [1060, 90, 200, 70, k("Without the top mark", 36, RED)], [1062, 156, 200, 60, t("of all rated places have\nno 5", 13)]]),
        dict(key="why", tab="Faults", free=[
            [84, 222, 722, 408, ch("clusteredColumnChart", "Rating", ["Food handling (points)", "Building and cleanliness (points)", "Management (points)"], "Average penalty points by rating: 0 points is the best", filter=R, title_size=14, sort=["c", "Rating", "Ascending"])],
            [1040, 214, 220, 190, t("In places with a 0 or 1,\nthe management loses\nthe most points:\nrecords, training and\ncontrol of risks.", 14, bold=True)],
            [872, 420, 390, 280, ch("clusteredBarChart", "Place_kind", "Management (points)", "Points lost for management, by kind", filter=["Place_kind", list(SHORT.values())], title_size=12)]]),
    ]


P = {"FoodHygiene": dict(OLD, csv="hygiene26.csv", pages=pages, style="diner_tiles", m=OLD["m"] + ["Without the top mark=1 - DIVIDE(SUM({T}[Top_count]), SUM({T}[Rated_count]))|0.0%"],
                         about=OLD["about"] + " On the first page some kinds have short names: small shops are the source's 'Retailers - other', food vans are its mobile caterers. Five smaller kinds are not in that chart.")}
