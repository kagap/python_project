"""Round 20: Magic cards by colour."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

CG = {"1 White": "#E9B949", "2 Blue": "#2F80ED", "3 Black": "#3D3350", "4 Red": "#E5383B", "5 Green": "#2E9E4F", "6 Two colours": "#9B5DE5", "7 Three or more": "#F15BB5", "8 Colourless": "#8D99AE"}
FIVE = list(CG)[:5]
TY = {"Creature": "#2E9E4F", "Instant": "#2F80ED", "Sorcery": "#E5383B", "Enchantment": "#E9B949", "Artifact": "#8D99AE", "Land": "#A0693A", "Planeswalker": "#9B5DE5", "Battle": "#F15BB5"}
RAR = {"1 Common": "#8D99AE", "2 Uncommon": "#17A2A2", "3 Rare": "#E9A820", "4 Mythic": "#E5532D", "5 Special": "#9B5DE5"}
ABIL = ["Flying", "Trample", "Vigilance", "Haste", "Reach", "Flash", "Menace", "First strike", "Lifelink", "Deathtouch", "Defender"]
BANDS = ["0", "1", "2", "3", "4", "5", "6", "7 or more"]
PAL = ["#E9B949", "#2F80ED", "#8E3B8A", "#E5383B", "#2E9E4F", "#17A2A2", "#F15BB5", "#FF7F3F", "#6C63FF", "#A0693A"]


def pages(clean):
    d = pd.read_csv(clean / "magic.csv", keep_default_na=False, dtype=str)
    c, s = d[d.Set_name.eq("Card")], d[d.Set_name.eq("Word: creature type")]
    v = c.Colours.value_counts()
    two, three = [x for x in v.index if x.count("+") == 1], [x for x in v.index if x.count("+") == 2]
    kinds = list(s.assign(N=s.N.astype(int)).groupby("Word").N.sum().nlargest(18).index)
    art = list(c[c.Artist.ne("Not named")].Artist.value_counts().index[:16])
    colour = ["Colour_group", CG]
    spells = ["Mana_band", BANDS]
    return [
        dict(key="overview", tab="Wheel", kpi=["Cards", "Creature share", "Two-colour cards", "Average mana value", "Artists"], prec=["Creature share", "Average mana value"], rows=[
            [1, [[1.45, dict(kind="map", cell="Dot", m=["Wheel x", "Wheel y"], series="Colour_group", title="Every dot is ten cards: five colours on a ring, mixed colours between them, colourless below", ranges=[[-205, 205], [-164, 140]], colors=CG)],
                 [1, [ch("clusteredBarChart", "Colour_group", "Cards", "The five colours are almost equal", colors=colour, units=1), ch("clusteredBarChart", "Card_type", "Cards", "More than half of all cards are creatures", filter=["Card_type", list(TY)], colors=["Card_type", TY], units=1)]]]]]),
        dict(key="mixes", tab="Mixes", title="Mixed colours", rows=[
            [1, [[1, ch("clusteredBarChart", "Colours", "Cards", "The ten pairs of colours", filter=["Colours", two], colors=["Colours", dict(zip(two, PAL))], units=1)], [1, ch("clusteredBarChart", "Colours", "Cards", "The ten sets of three colours", filter=["Colours", three], colors=["Colours", dict(zip(three, PAL))], units=1)]]],
            [0.85, [[1, heat("Colour_group", "Card_type", "Share of the colour", "What each colour is made of: share of its cards by type", [8, 9], first=140, size=13)]]]]),
        dict(key="cost", tab="Cost", title="What cards cost", rows=[
            [1.15, [[1.7, ch("columnChart", "Mana_band", "Cards", "Cards by mana value, without lands: three is the most common", series="Colour_group", filter=spells, colors=colour, labels=False)], [1, ch("clusteredBarChart", "Colour_group", "Average mana value", "Average mana value without lands", colors=colour)]]],
            [1, [[1, heat("Card_type", "Mana_band", "Cards", "Type and mana value", [8, 8], first=140, size=13, filter=spells)]]]]),
        dict(key="creatures", tab="Creatures", title="Creatures and their colours", rows=[
            [1, [[1, ch("barChart", "Word", "Creatures of the type", "The eighteen most common creature types", series="Colour_group", filter=["Word", kinds], colors=colour, labels=False)],
                 [1.1, [dict(heat("Word", "Colour_group", "Share of creatures", "Abilities by colour: share of the creatures that have it", [11, 5], first=110, size=10, filter=["Word", ABIL]), also=["Colour_group", FIVE]),
                        ch("clusteredColumnChart", "Colour_group", ["Average power", "Average toughness"], "Attack and defence: average power and toughness", filter=["Colour_group", FIVE])]]]]]),
        dict(key="artists", tab="Artists", title="Artists and rarity", rows=[
            [1, [[1.15, ch("barChart", "Artist", "Cards", "The sixteen artists with the most cards", series="Colour_group", filter=["Artist", art], colors=colour, labels=False)],
                 [1, [ch("hundredPercentStackedBarChart", "Colour_group", "Cards", "Rarity by colour", series="Rarity", colors=["Rarity", RAR], labels=False), ch("clusteredColumnChart", "Rarity", "Average mana value", "Rarer cards cost more mana", colors=["Rarity", RAR])]]]]]),
    ]


card = lambda extra="": f'CALCULATE(SUM({{T}}[N]), KEEPFILTERS({{T}}[Set_name] = "Card"){extra})'
P = {"MagicCards": dict(csv="magic.csv", pages=pages, title="Magic cards: 32,605 cards in five colours", style="spellbook", rows="Card rows", dims="Colour_group,Colours,Card_type,Mana_band,Rarity,Legendary,Artist,Word,Set_name,Card",
    about="This report is unofficial Fan Content permitted under the Fan Content Policy. Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. ©Wizards of the Coast LLC. It counts each different Magic: The Gathering card once (32,605), however often it was printed, and only cards on the list of Vintage, the widest tournament format, with the banned and restricted ones; tokens, most joke cards and cards that exist only in the computer game are left out. The colour is the colour identity: every colour in the cost and in the symbols of the card, so a land that makes green mana counts as green. A card with two sides is described by its front, and a card with several types counts under the first of: creature, land, planeswalker, battle, instant, sorcery, artifact, enchantment. The averages of mana value leave out lands, and those of power and toughness leave out values such as X or *. Rarity and artist are those of the printing that the source shows for the card, not of the first one. The source file does not say when a card first appeared, so there are no years here. On the wheel a dot stands for up to ten cards and only the place of a group has a meaning, not that of a dot inside it. There are no card pictures, rules texts or prices.",
    source="Scryfall bulk data, file Oracle Cards of 23 December 2026 (scryfall.com/docs/api/bulk-data), unofficial Fan Content under the Wizards of the Coast Fan Content Policy. Prepared: colour groups, types, mana bands, creature types and abilities counted, places on the wheel calculated.",
    m=["Cards=" + card() + "|#,0", "Creature share=DIVIDE(" + card(', KEEPFILTERS({T}[Card_type] = "Creature")') + ", " + card() + ")|0.0%", "Two-colour cards=" + card(", KEEPFILTERS({T}[Colour_count] = 2)") + "|#,0",
       'Average mana value=CALCULATE(AVERAGE({T}[Mana_value]), KEEPFILTERS({T}[Set_name] = "Card"), KEEPFILTERS({T}[Card_type] <> "Land"))|0.00', 'Artists=CALCULATE(DISTINCTCOUNT({T}[Artist]), KEEPFILTERS({T}[Set_name] = "Card"), KEEPFILTERS({T}[Artist] <> "Not named"))|#,0',
       "Wheel x=AVERAGE({T}[Dot_x])|0", "Wheel y=AVERAGE({T}[Dot_y])|0", "Share of the colour=DIVIDE(" + card() + ", " + card(", REMOVEFILTERS({T}[Card_type])") + ")|0%",
       'Creatures of the type=CALCULATE(SUM({T}[N]), KEEPFILTERS({T}[Set_name] = "Word: creature type"))|#,0', 'Creatures with the ability=CALCULATE(SUM({T}[N]), KEEPFILTERS({T}[Set_name] = "Word: ability"))|#,0',
       'Share of creatures=DIVIDE(CALCULATE(SUM({T}[N]), KEEPFILTERS({T}[Set_name] = "Word: ability")), CALCULATE(SUM({T}[N]), REMOVEFILTERS({T}[Word]), {T}[Set_name] = "Card", {T}[Card_type] = "Creature"))|0.0%',
       "Average power=AVERAGE({T}[Power])|0.00", "Average toughness=AVERAGE({T}[Toughness])|0.00"])}
