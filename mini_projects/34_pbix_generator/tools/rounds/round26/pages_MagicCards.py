"""Round 26: Magic cards again, as a spell book (data, measures and texts of round 20). After gen.py run finish_fx.py: it sets the size of the letters in the charts."""
import runpy; from pathlib import Path
from pages1 import ch
from pages2 import heat
import pandas as pd
mod = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round20" / "pages_MagicCards.py"))
old, CG, FIVE, BANDS, ABIL = mod["P"]["MagicCards"], mod["CG"], mod["FIVE"], mod["BANDS"], mod["ABIL"]

INK, WHITE, WINE = "#2A1B2E", "#FFFFFF", "#A32638"
RAR = {"1 Common": "#8A8F9C", "2 Uncommon": "#3E9C98", "3 Rare": "#E0A526", "4 Mythic": "#C8342F"}
FOLK = ["Goblin", "Druid", "Zombie", "Elf", "Vampire", "Soldier", "Wizard", "Knight", "Beast", "Dragon", "Warrior", "Bird", "Human"]
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)
colour = ["Colour_group", CG]


def pages(clean):
    d = pd.read_csv(clean / "magic.csv", keep_default_na=False, dtype=str)
    two = [x for x in d[d.Set_name.eq("Card")].Colours.unique() if x.count("+") == 1]
    many = list(d[d.Set_name.eq("Word: creature type")].assign(N=lambda q: q.N.astype(int)).groupby("Word").N.sum().nlargest(8).index)
    return [
        dict(key="cover", tab="Cover", title="Cover", free=[
            [102, 70, 580, 580, dict(kind="map", cell="Dot", m=["Wheel x", "Wheel y"], series="Colour_group", title="", ranges=[[-165, 165], [-177, 153]], colors=CG, axes=False, legend=False)],
            [760, 304, 322, 330, dict(ch("clusteredBarChart", "Colour_group", "Cards", "Five colours, almost equal", colors=colour, units=1), chart_size=12, title_size=15)],
            [752, 222, 340, 66, txt("A dot is ten cards. Mixed colours lie\nbetween their colours, cards without\na colour lie below.", 13, ink="#F6E3AE", align="center")]]),
        dict(key="pairs", tab="Pairs", title="Pairs", free=[
            [62, 222, 650, 404, dict(ch("clusteredColumnChart", "Colours", "Cards", "Cards with exactly these two colours", filter=["Colours", two], colors=["Colours", {q: "#C8962A" for q in two}], sort=["c", "Colours", "Ascending"], units=1), chart_size=11, title_size=14)],
            [754, 282, 330, 316, dict(ch("hundredPercentStackedBarChart", "Colour_group", "Cards", "The more colours, the rarer", series="Rarity", filter=["Rarity", list(RAR)], colors=["Rarity", RAR], labels=False), chart_size=11, title_size=14)],
            [758, 602, 326, 60, txt("Of all cards with three or more colours,\n35% are mythic. With one colour: 4.5%.", 12, italic=True)]]),
        dict(key="flight", tab="Flight", title="Flight", free=[
            [44, 206, 500, 424, dict(ch("clusteredColumnChart", "Colour_group", "Share of creatures", "Share of creatures that can fly", filter=["Word", ["Flying"]], also=["Colour_group", FIVE], colors=["Colour_group", {**CG, "3 Black": "#A79BC4"}]), ink=WHITE, muted=WHITE, chart_size=13, title_size=15)],
            [588, 280, 490, 312, dict(heat("Word", "Colour_group", "Share of creatures", "Other abilities: share of the creatures", [10, 5], first=108, size=12, filter=["Word", [a for a in ABIL if a != "Flying"]]), also=["Colour_group", FIVE], title_size=14)]]),
        dict(key="cost", tab="Cost", title="Cost", free=[
            [58, 236, 640, 420, dict(ch("columnChart", "Mana_band", "Cards", "", series="Colour_group", filter=["Mana_band", BANDS], colors=colour, labels=False), legend=False, chart_size=13, fx=dict(totals=dict(show=True, labelDisplayUnits=1, fontSize=12, color=INK)))],
            [68, 664, 620, 44, txt("Mana value of the cards, without lands. The colours are those of the cover.", 12, italic=True, align="center")],
            [782, 192, 320, 106, txt("Of all cards that are not lands, 7,889\ncost three mana. The dearest one, Draco,\ncosts 16, and 111 cost nothing.", 13)],
            [766, 306, 348, 350, dict(ch("clusteredColumnChart", "Rarity", "Average mana value", "Rarer cards cost more: average", filter=["Rarity", list(RAR)], colors=["Rarity", RAR]), chart_size=11, title_size=14)]]),
        dict(key="folk", tab="Folk", title="Folk", free=[
            [160, 142, 586, 566, dict(ch("hundredPercentStackedBarChart", "Word", "Creatures of the type", "The colours of thirteen kinds of creatures", series="Colour_group", filter=["Word", FOLK], colors=colour, labels=False), chart_size=12, title_size=14)],
            [804, 24, 306, 84, txt("4,591 creatures are human,\nmore than the next four\nkinds together.", 14, bold=True, ink=WINE)],
            [800, 124, 310, 580, dict(ch("clusteredBarChart", "Word", "Creatures of the type", "The eight most common kinds", filter=["Word", many], colors=["Word", {w: WINE if w == "Human" else "#C8962A" for w in many}], units=1), chart_size=12, title_size=14)]]),
    ]


P = {"MagicCards": dict(old, pages=pages, style="grimoire")}
