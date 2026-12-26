"""Round 24: the wrecks around Ireland again, as a side-scan sonar record. Data, measures and texts come from round 21."""
import importlib.util
import sys
from pathlib import Path

import pandas as pd

spec = importlib.util.spec_from_file_location("old_shipwrecks", Path(__file__).resolve().parents[1] / "round21" / "pages_Shipwrecks.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
from pages1 import ch
from pages2 import heat, wmap

PALE, AMBER, HOT, COPPER = "#FFE9B4", "#F5A62F", "#FFF6D8", "#B8662C"
WAR1, WAR2 = "2 1914 to 1918", "4 1939 to 1945"
ERA = {"1 Before 1914": COPPER, WAR1: HOT, "3 1919 to 1938": COPPER, WAR2: "#FF9A1F", "5 U-boats sunk after the war": "#FFD36B", "6 Since 1946": COPPER, "7 Year not known": "#8F4C20"}
T = lambda text, size=12, ink=PALE, **k: dict(kind="text", title="", text=text, size=size, ink=ink, card="none", **k)
Q = lambda it, **k: dict(it, card="none", ink=PALE, muted="#E2B777", **k)


def pages(clean):
    d = pd.read_csv(clean / "shipwrecks.csv", low_memory=False, keep_default_na=False)
    worst = list(d[d.Day_lost.ne("Not known")].Day_lost.value_counts().index[:7])
    names = list(d[d.Name.ne("No name known")].Name.value_counts().index[:14])
    dec = [x for x in sorted(d.Decade.unique()) if "1750s" <= x <= "1940s" and x[:2] in ("17", "18", "19")]
    cargo = [c for c in old.CARGO if c not in ("Oil", "Manure and guano")]
    one = lambda keys, first: {k: (HOT if i == 0 else AMBER) if first else AMBER for i, k in enumerate(keys)}
    return [
        dict(key="floor", tab="Sea floor", free=[
            [140, 18, 776, 686, Q(wmap("", "Cell_period", ERA, ranges=[[-25, -5], [46.5, 57.5]], filter=["Cell_period", list(ERA)]), axes=False, legend=False)],
            [1044, 24, 232, 226, T("Ireland is the empty shape\non the right. The wrecks\nlie around it.\n \nThe register holds 17,981\nrecords, but only 3,564\nhave a position. A dot is a\nsquare of about 6 km.", 12)]]),
        dict(key="storms", tab="Storms", title="Winter and storms", free=[
            [24, 256, 890, 446, Q(heat("Decade", "Month_lost", "Wrecks", "Wrecks by decade and month", [18, 12], first=70, size=9, filter=["Month_lost", list(old.MONTH)], also=["Decade", dec]))],
            [28, 170, 480, 66, T("52% of the wrecks with a known month\nwere lost from November to February.", 13)],
            [1044, 122, 232, 110, T("wrecks in one day,\n9 February 1861, most\nof them near Dublin\nand Wicklow.", 12)],
            [1034, 300, 240, 400, Q(ch("clusteredBarChart", "Day_lost", "Wrecks", "The worst days", filter=["Day_lost", worst], colors=["Day_lost", {w: HOT if w == "9 February 1861" else AMBER for w in worst}], units=1))]]),
        dict(key="war", tab="1917", title="1917, the worst year", free=[
            [24, 290, 890, 412, Q(ch("columnChart", "Year_lost", "Wrecks", "Wrecks by year, 1913 to 1947 (yellow at the end: U-boats sunk after the war)", series="Period", filter=["Period", list(ERA)[1:5]], colors=["Period", {**ERA, "3 1919 to 1938": COPPER}], years=[1912, 1948], labels=False), legend=False)],
            [28, 186, 420, 66, T("the worst year of the whole register:\n577 wrecks, 100 of them in April", 13)],
            [1044, 24, 232, 260, T("The year in which\nGermany let its U-boats\nsink ships without\nwarning.\n \nAfter 1945 the Allies sank\nsurrendered U-boats off\nthe north coast.", 12)],
            [1044, 420, 232, 90, dict(kind="kpi", title="", m="Lost in the two war periods", size=54, color=AMBER, font="Consolas", label=False, card="none")],
            [1044, 510, 232, 90, T("wrecks from the years\n1914 to 1918\nand 1939 to 1945", 12)]]),
        dict(key="steam", tab="To steam", title="From sail to steam", free=[
            [24, 108, 890, 270, Q(ch("hundredPercentStackedColumnChart", "Decade", "Wrecks", "Share of sailing ships and of steam and motor ships, for wrecks of these two groups", series="Ship_group", filter=["Ship_group", ["Sailing ships", "Steam and motor ships"]], also=["Decade", dec], colors=["Ship_group", {"Sailing ships": AMBER, "Steam and motor ships": HOT}], sort=["c", "Decade", "Ascending"], labels=False))],
            [1044, 98, 232, 66, T("is the most common name\nof a lost ship: 158 times", 12)],
            [1034, 176, 240, 526, Q(ch("clusteredBarChart", "Name", "Wrecks", "Wrecks by name", filter=["Name", names], colors=["Name", one(names, True)], units=1))]]),
        dict(key="voyage", tab="Last voyage", title="The last voyage", free=[
            [24, 128, 430, 574, Q(ch("clusteredBarChart", "Cargo", "Wrecks", "What was on board, when the text tells it", filter=["Cargo", cargo], colors=["Cargo", one(cargo, True)], units=1))],
            [474, 400, 440, 302, Q(ch("clusteredBarChart", "Cause", "Wrecks", "What happened, when the text tells it", filter=["Cause", list(old.CAUSE)], colors=["Cause", one(list(old.CAUSE), True)], units=1))],
            [1044, 98, 232, 210, T("was the cargo of 321 of the\n999 wrecks for which the\nregister names one.\n \nWhere the text tells what\nhappened, two in three\nships ran aground.", 12)]]),
    ]


p = old.P["Shipwrecks"]
about = p["about"].replace("The page Voyages uses", "The page Last voyage uses").replace("has the colour of the period with the most wrecks in it.", "has the colour of the period with the most wrecks in it: pale for 1914 to 1918, orange for 1939 to 1945 and yellow for U-boats sunk later, copper for all other years.")
assert about != p["about"] and "Last voyage" in about and "pale for" in about
P = {"Shipwrecks": dict(p, pages=pages, style="sonar_scan", about=about + " The wrecks drawn in the background are not real ones: they are an illustration.",
                        m=p["m"] + ['Lost in the two war periods=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Period] IN {"2 1914 to 1918", "4 1939 to 1945"}))|#,0'])}
