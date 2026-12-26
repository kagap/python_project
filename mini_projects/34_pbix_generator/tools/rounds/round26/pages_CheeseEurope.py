"""Round 26: cheese made in Europe again, a still life on a slate board (data, measures and texts of round 22)."""
import runpy
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE / "round18")]
from pages1 import ch
from pages2 import heat

OLD = runpy.run_path(str(HERE / "round22" / "pages_CheeseEurope.py"))
old = OLD["P"]["CheeseEurope"]
CREAM, YELLOW, BROWN = "#F4F0E4", "#F4B731", "#3A2210"
KIND = dict(zip(OLD["FIRM"], ("#FAF6EA", "#F7DC8C", "#F2C23E", "#E8952B", "#B9651B", "#7A3E12", "#A39D91")))
BAND = {"1 Under 10 kg": "#7FB3C8", "2 10 to 20 kg": "#F6E7B8", "3 20 to 30 kg": "#F2B233", "4 30 to 50 kg": "#EE7F2D", "5 Over 50 kg": "#E5483A", "6 No figure": "#6E767B"}
BIG = {"Germany": "#F4B731", "France": "#8CC4DA", "Italy": "#A9C46C", "Netherlands": "#EE7F2D", "Poland": "#F4F0E4", "Turkey": "#E88FA0"}
MILK = {"1 Cows": "#F6C24C", "2 Ewes": "#8CC4DA", "3 Goats": "#FFFDF6", "4 Mixed or buffalo": "#E2703A", "5 Not published": "#8A8F92"}
MONTHS = ["Ireland", "Bulgaria", "Norway", "Croatia", "Switzerland", "Austria", "Greece", "Germany", "France", "Poland", "Turkey", "Italy", "Netherlands", "Denmark"]
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)
SL = dict(ink=CREAM, muted=CREAM, title_size=15, chart_size=14)
STILL = {"general": {"responsive": False}}
one = lambda c: dict(STILL, dataPoint={"fill": c})


def pages(clean):
    d = pd.read_csv(clean / "cheeseeurope.csv", keep_default_na=False, low_memory=False)
    d["t"] = pd.to_numeric(d.Tonnes_k); num = lambda q, c: pd.to_numeric(q[c])
    now = d[d.Part.eq("Total") & d.Year_no.astype(str).eq("2024")]
    per = (now.t * 1e6 / num(now, "People_n")).set_axis(now.Country).sort_values(ascending=False)
    kinds = d[d.Part.eq("Firmness")].groupby("Firmness").t.sum(); shares = [kinds[k] / kinds.sum() for k in KIND]
    an = d[d.Part.eq("Animal")]; milk = an.groupby("Milk_of").t.sum()
    other = list(an[~an.Milk_of.isin(["1 Cows", "5 Not published"])].groupby("Country").t.sum().nlargest(9).index)
    small = an[an.Milk_of.isin(["2 Ewes", "3 Goats"])].groupby("Country").t.sum().nlargest(6).index
    r = d[d.Part.eq("Recipe")]; whole = (num(r, "Milk_k") / r.t).set_axis(r.Country).sort_values(ascending=False)
    holes = list(now.set_index("Country").t.nlargest(11).index) + ["Czechia", "Sweden", "Croatia"]
    ends = list(whole.index[:5]) + list(whole.index[-5:])
    mo = d[d.Part.eq("Month") & d.Country.eq("Ireland")].set_index("Month_name").Index_no.astype(float)
    R = 206; rad = lambda k: R * (milk[k] / milk["1 Cows"]) ** .5; pct = lambda k: f"{milk[k] / milk.sum():.1%}"
    top = list(per.index[:12])
    return [
        dict(key="wheel", tab="The wheel", title="A third of it is fresh", art=dict(wheel=[344, 374, 244], shares=shares, names=["Fresh", "Soft", "Medium soft", "Medium hard", "Hard", "", ""], label_r=[.62, .62, .74, .62, .66, 0, 0], total=f"{now.t.sum() / 1000:.1f} million"), free=[
            [6, 36, 676, 676, dict(ch("donutChart", "Firmness", "Cheese by firmness", "", filter=["Firmness", list(KIND)], colors=["Firmness", KIND], sort=["c", "Firmness", "Ascending"]), legend=False, fx={"labels": {"show": False}, "slices": {"innerRadiusRatio": 93}, "centerValue": {"show": False}})],
            [704, 232, 410, 462, dict(ch("lineChart", "Year_no", "Cheese made", "The six largest makers of 2024, thousand tonnes", series="Country", filter=["Country", list(BIG)], also=["Part", ["Total"]], colors=["Country", BIG], years=[1960, 2025], labels=False), **SL)]]),
        dict(key="people", tab="Per head", title="87 kilos for each Dane", art=dict(kilos=f"{per['Denmark']:.0f}", legend=[(k[2:].replace("No figure", "No figure for 2024"), c) for k, c in BAND.items()]), free=[
            [22, 34, 690, 662, dict(kind="map", cell="Dot", m=["Map x", "Map y"], series="Per_band", title="", ranges=[[-2600, 2560], [-2080, 2200]], colors=BAND, axes=False, legend=False, ink=CREAM, fx={"bubbles": {"bubbleSize": -12}})],
            [722, 204, 392, 72, txt(f"This is cheese made, not eaten. All 29 countries together make {now.t.sum() * 1e6 / num(now, 'People_n').sum():.0f} kilos a person.", 16, ink=CREAM)],
            [720, 280, 394, 416, dict(ch("clusteredBarChart", "Country", "Kilos made per person", "Kilos made for each person, 2024", filter=["Country", top]), **SL, fx=one(YELLOW))]]),
        dict(key="holes", tab="The holes", title="Every hole is a country", art=dict(low=f"{whole.min():.1f}", high=f"{whole.max():.1f}"), free=[
            [62, 134, 684, 536, dict(kind="bubble", cat="Country", m=["Fat in the cheese", "Whole milk for a kilo", "Cheese in 2024"], title="", filter=["Country", holes], ranges=[[12, 37], [4.1, 8.7]], ink=BROWN, muted=BROWN, chart_size=13, fx={"bubbles": {"bubbleSize": -8}, "dataPoint": {"fill": "#C4731B"}, "categoryLabels": {"fontSize": 14}, "categoryAxis": {"titleFontSize": 14}, "valueAxis": {"titleFontSize": 14}})],
            [800, 176, 312, 400, dict(ch("clusteredBarChart", "Country", "Whole milk for a kilo", "The five highest and lowest", filter=["Country", ends]), **SL, fx=one(YELLOW))],
            [806, 574, 306, 62, txt("Bigger hole: more cheese made. Fat is in grams per 100 g of cheese. Skimmed milk and cream are not counted, so this is not a recipe.", 12, ink=CREAM)]]),
        dict(key="animals", tab="Animals", title="Cows, and a few others", art=dict(cow=[262, 404, R], cow_pct=pct("1 Cows"), others=[("mixed or buffalo", pct("4 Mixed or buffalo"), rad("4 Mixed or buffalo"), 216), ("only ewes", pct("2 Ewes"), rad("2 Ewes"), 384), ("only goats", pct("3 Goats"), rad("3 Goats"), 536)]), free=[
            [690, 32, 420, 392, dict(ch("hundredPercentStackedBarChart", "Country", "Cheese by animal", "Most cheese that is not only cow's", series="Milk_of", filter=["Country", other], colors=["Milk_of", MILK], labels=False), **SL)],
            [690, 432, 420, 258, dict(ch("clusteredBarChart", "Country", "Cheese by animal", "Only ewes, only goats: thousand tonnes", series="Milk_of", filter=["Country", list(small)], also=["Milk_of", ["2 Ewes", "3 Goats"]], colors=["Milk_of", MILK]), **SL)]]),
        dict(key="seasons", tab="Seasons", title="Ireland nearly skips January", art={}, free=[
            [34, 200, 398, 124, txt(f"100 is an average day. In January Irish dairies make {mo['01 Jan']:.0f}, in June {mo['06 Jun']:.0f}. No other country here swings like this.", 16, ink=BROWN)],
            [466, 30, 642, 278, dict(ch("clusteredColumnChart", "Month_name", "Month against the average", "Ireland: cheese by month, 100 = an average day, 2023 to 2025", filter=["Part", ["Month"]], also=["Country", ["Ireland"]], sort=["c", "Month_name", "Ascending"]), **SL, fx=one(YELLOW))],
            [34, 348, 1076, 348, dict(heat("Country", "Month_name", "Month against the average", "Cheese of cow's milk by month: 100 is an average day, 2023 to 2025", [12, 12], filter=["Part", ["Month"]], also=["Country", MONTHS], size=12, first=130), title_size=14)]]),
    ]


about = old["about"].replace("The colours of countries on other pages show the same kilos for each person. ", "")
about = about.replace("The dots of the map only fill the shape of the country.", "The dots of the map only fill the shape of the country. The wheel and the four rounds are drawn from the totals of 2024 and do not change with a filter.")
assert "colours of countries" not in about and "four rounds" in about
P = {"CheeseEurope": dict(old, pages=pages, style="cheese_board", about=about)}
UNUSED = ("Growth 2004 to 2024", "Pure ewe's cheese", "Pure goat's cheese", "Cheese made in 2024 (tonnes)", "Countries with a figure", "Kilos for each person", "Fresh cheese", "Cheese of cow's milk only")
P["CheeseEurope"]["m"] = [m for m in old["m"] if m.split("=")[0] not in UNUSED]
