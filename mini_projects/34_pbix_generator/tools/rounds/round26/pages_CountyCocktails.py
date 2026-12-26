"""Round 26: the drinks of a Maryland county again, printed on a folded bar menu (data and measures of round 22)."""
import runpy
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE / "round18")]
from pages1 import ch
from pages2 import heat

OLD = runpy.run_path(str(HERE / "round22" / "pages_CountyCocktails.py"))
CREAM, COPPER, GOLD, WINE, SAGE, PALE = "#F8EBD8", "#EE9A64", "#E9B44C", "#D2536A", "#7FB79F", "#CFE3D2"
Y17, Y19, Y26 = "2017, five months", "2019, five months", "2026, five months"
YR = {Y17: SAGE, Y19: CREAM, Y26: COPPER}
DR = {"Beer": GOLD, "Wine": WINE, "Spirits": PALE, "Ready cocktails": "#FF6A4A", "Soft drinks and ice": SAGE, "Kegs": "#C98A4E"}
BOT, MON19 = OLD["BOT"], OLD["MON19"]
txt = lambda t, size=12, **k: dict(kind="text", text=t, size=size, **k)
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "cocktails.csv", low_memory=False, keep_default_na=False)
    f = d[d.Part.eq("Sales")].assign(n=lambda x: pd.to_numeric(x.Cases_n))
    by = lambda col, q=f: q.pivot_table(index=col, columns="Compare", values="n", aggfunc="sum").fillna(0)
    drink, kind, brand = by("Drink"), by("Kind"), by("Brand", f[f.Drink.eq("Beer")])
    lev = sorted(((k, drink.loc[k, Y26] / drink.loc[k, Y19]) for k in ("Spirits", "Beer", "Wine", "Kegs")), key=lambda q: q[0])          # the chart below puts them in this order
    beers = [b for b in brand[Y26].nlargest(12).index if b not in ("Other brands", "White Claw", "Smirnoff", "Truly", "Twisted Tea")][:8]
    rc = [b for b in by("Brand", f[f.Drink.eq("Ready cocktails")])[Y26].nlargest(7).index if b != "Other brands"][:5]
    whole = by("Brand")
    rose = f[f.Kind.eq("Rose") & f.Year_no.astype(str).eq("2019")].groupby("Month_name").n.sum()
    month = {"05 May": "May", "06 Jun": "June", "04 Apr": "April", "07 Jul": "July", "03 Mar": "March"}[rose.idxmax()]
    kinds = ["Tequila and mezcal", "Liqueur", "Gin", "Vodka", "Whiskey", "Rum and cachaca", "Cognac and brandy"]
    c1, c2, c4 = [520, 150, 732, 526], [184, 496, 700, 184], [184, 50, 662, 398]
    canned = kind.loc["Canned cocktails"]
    return [
        dict(key="cans", tab="Cans", title="The cocktail moved into a can", art=dict(chart=c1, centres=[662.6, 877.9, 1093.3], n=[canned[y] for y in YR], half=57, floor=647.5, rim=166), free=[
            [*c1, dict(ch("clusteredColumnChart", "Compare", "Cases, same five months", "", filter=["Compare", list(YR)], also=["Kind", ["Canned cocktails"]], colors=["Compare", dict.fromkeys(YR, "#FF9466")], units=1, sort=["c", "Compare", "Ascending"]))],
            [176, 352, 314, 88, txt(f"All canned cocktails sold in one county, in cases: {canned[Y19]:,.0f} in five months of 2019, {canned[Y26]:,.0f} in the same months of 2026.", 12, italic=True)],
            [176, 440, 314, 236, dict(ch("clusteredBarChart", "Brand", "Cases in 2026", "What is in the fridge, 2026 cases", filter=["Brand", rc], also=["Drink", ["Ready cocktails"]], colors=["Brand", dict.fromkeys(rc, "#FF9466")], units=1), title_size=12)]]),
        dict(key="glasses", tab="Glasses", title="Four glasses, none as full", art=dict(levels=lev, centres=[294, 451, 609, 767]), free=[
            [*c2, dict(ch("clusteredColumnChart", "Drink", "Change since 2019", "Change from 2019 to 2026, same five months", filter=["Drink", [k for k, _ in lev]], colors=["Drink", DR]), title_size=12)],
            [178, 190, 700, 44, txt("The dashed line is 2019. The drink stands as high as the cases of 2026, in all. A keg is not a glass, but it lost the most.", 12, italic=True)],
            [936, 44, 318, 316, dict(ch("clusteredBarChart", "Drink", "Cases, same five months", "Cases, 2019 and 2026", series="Compare", filter=["Compare", [Y19, Y26]], also=["Drink", ["Beer", "Wine", "Spirits", "Kegs"]], colors=["Compare", YR], **L), title_size=12)],
            [936, 388, 318, 288, dict(ch("hundredPercentStackedBarChart", "Drink", "Cases in 2026", "Who hands it over, 2026", series="Channel", filter=["Drink", ["Beer", "Wine", "Spirits", "Ready cocktails"]], colors=["Channel", {"County stores": COPPER, "Restaurants and shops": SAGE}], **L), title_size=12)]]),
        dict(key="beer", tab="Beer", title="Modelo pours past Corona", art=dict(full=250000, pair=[(b, whole.loc[b, Y26], whole.loc[b, Y19]) for b in ("Modelo", "Corona")]), free=[
            [560, 44, 694, 430, dict(ch("clusteredBarChart", "Brand", "Cases, same five months", "The big beers: cases in the same five months of 2019 and 2026", series="Compare", filter=["Brand", beers], also=["Compare", [Y19, Y26]], colors=["Compare", YR], units=1), title_size=13)],
            [560, 500, 400, 180, dict(ch("clusteredBarChart", "Compare", "Cases, same five months", "Hard seltzer and tea, sold as beer", filter=["Compare", list(YR)], also=["Kind", ["Hard seltzer and tea"]], colors=["Compare", YR], units=1, sort=["c", "Compare", "Ascending"]), title_size=12)],
            [986, 516, 268, 150, txt("The glasses on the left show the 2026 cases of all goods of the brand. A full glass is 250,000 cases. The line is the level of 2019.", 12, italic=True)]]),
        dict(key="spirits", tab="Spirits", title="Big bottles out, minis in", art=dict(centres=[281 + 98 * i for i in range(6)], tone=["#8C4B2B"] * 6, tequila=f"{kind.loc['Tequila and mezcal', Y26] / kind.loc['Tequila and mezcal', Y19] - 1:+.0%}"), free=[
            [*c4, dict(ch("clusteredColumnChart", "Bottle", "Cases, same five months", "Cases of spirits by size of the bottle, five months each", series="Compare", filter=["Bottle", BOT], also=["Drink", ["Spirits"]], colors=["Compare", YR], sort=["c", "Bottle", "Ascending"], **L), title_size=13)],
            [896, 206, 344, 474, dict(ch("clusteredBarChart", "Kind", "Change since 2019", "Change from 2019 to 2026 by kind", filter=["Kind", kinds], colors=["Kind", {**dict.fromkeys(kinds, SAGE), "Tequila and mezcal": COPPER}]), title_size=12)]]),
        dict(key="year", tab="Year", title="The year in the glass", art=dict(month=month), free=[
            [180, 40, 712, 350, dict(heat("Kind", "Month_name", "Against an average month of 2019", "The year 2019 by kind: 100% is an average month, January to November", [12, 11], filter=["Kind", ["Rose", "Sauvignon blanc", "Bottled mixes", "Sparkling", "Cider", "Hard seltzer and tea", "Tequila and mezcal", "Gin", "Whiskey", "Vodka", "Liqueur", "Cognac and brandy"]], also=["Month_name", MON19], size=9, first=140), title_size=12)],
            [928, 236, 208, 160, txt(f"In {month} 2019 it sold {rose.max() / rose.mean():.0%} of its average month, in May {rose['05 May'] / rose.mean():.0%}. December is missing in that year.", 12, italic=True)],
            [180, 420, 1074, 262, dict(ch("columnChart", "Month_label", "Cases in county stores", "Cases in county stores, all months in the data: December 2017 and March 2020 stand out", series="Drink", filter=["Drink", [k for k in DR if k != "Kegs"]], also=["Part", ["Sales"]], colors=["Drink", DR], sort=["c", "Month_label", "Ascending"], **L), title_size=12)]]),
    ]


P = {"CountyCocktails": dict(OLD["P"]["CountyCocktails"], pages=pages, style="bar_menu")}
