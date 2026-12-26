"""Round 26: the emoji of Unicode again, as a laptop lid full of stickers (data, measures and texts of round 21). After gen.py run finish_fx.py: it sets the size of the letters in the charts."""
import runpy
from pathlib import Path

import pandas as pd
from pages1 import ch
from pages2 import rank

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round21" / "pages_EmojiWorld.py"))["P"]["EmojiWorld"]

INK, WHITE = "#251A35", "#FFFFFF"
GRP = {"Smileys & Emotion": "#FFC21A", "People & Body": "#FF7A2F", "Animals & Nature": "#2FB36D", "Food & Drink": "#F0384F", "Travel & Places": "#2F9BFF", "Activities": "#A56BF0", "Objects": "#8CA2B8", "Symbols": "#FF4FA0", "Flags": "#1CC2BC"}
TONE = {"1 Light": "#F7DECE", "2 Medium-light": "#F3D2A2", "3 Medium": "#D5AB88", "4 Medium-dark": "#AF7E57", "5 Dark": "#7C533E", "6 Two different tones": "#A56BF0"}
BUILT = {"A single character": "#FFC21A", "One with a skin tone": "#AF7E57", "Several joined into one": "#A56BF0", "Two letters make a flag": "#1CC2BC", "Keycap or region flag": "#FF4FA0"}
E, B = ["Part", ["Emoji"]], ["Form", ["Basic form"]]
PLAIN = dict(general=dict(responsive=False))
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)


def pages(clean):
    d = pd.read_csv(clean / "emoji.csv", keep_default_na=False, low_memory=False)
    b = d[d.Form.eq("Basic form")].astype({"Lookups_n": int, "Keywords_n": int})
    of = b.set_index("Label").Emoji_group
    words = list(d[d.Part.eq("Word")].astype({"Word_n": int}).groupby("Word").Word_n.sum().nlargest(16).index)
    sign = b.Emoji_group.isin(["Symbols", "Flags"])
    look, pict = list(b[sign].nlargest(11, "Lookups_n").Label), list(b[~sign].nlargest(17, "Lookups_n").Label)
    short = b[["Name_English", "Name_Polish", "Name_German", "Name_Spanish", "Name_French"]].apply(lambda c: c.str.len()).max(axis=1) <= 11
    langs = list(b[short & b.Emoji_group.isin(["Animals & Nature", "Food & Drink", "Travel & Places"])].nlargest(11, "Lookups_n").Name)
    grp = ["Emoji_group", GRP]
    return [
        dict(key="overview", tab="Smiley", title="3,963 emoji on one smiley", free=[
            [622, 42, 620, 620, dict(kind="map", cell="Label", m=["Smiley x", "Smiley y"], series="Emoji_group", title="", ranges=[[-104, 104], [-104, 104]], colors=GRP, filter=B, axes=False, legend=False, fx={"bubbles": {"bubbleSize": 6}})],
            [440, 212, 128, 48, dict(kind="kpi", m="Share with a skin tone", size=30, color=INK, font="Arial Black", align="center", label=False, prec=1)],
            [440, 256, 128, 46, txt("only add a\nskin tone", 11, bold=True, align="center")],
            [140, 350, 428, 326, dict(ch("clusteredBarChart", "Emoji_group", "Basic emoji", "Every dot is a basic emoji. This is the key.", filter=B, colors=grp, units=1), chart_size=12, title_size=14, fx=PLAIN)]]),
        dict(key="years", tab="Years", title="2015 brought the flags", free=[
            [142, 40, 842, 398, dict(ch("columnChart", "Year_added", "Basic emoji", "New basic emoji by the year of their Unicode version", series="Emoji_group", filter=B, colors=grp, years=[2009, 2027], labels=False), chart_size=12, title_size=16, fx=dict(valueAxis=dict(show=True, showAxisTitle=False)))],
            [140, 494, 484, 184, dict(ch("clusteredColumnChart", "Year_added", "Emoji", "Skin tones came in waves: emoji with a tone, by year", filter=["Form", ["With a skin tone"]], years=[2009, 2027], units=1), chart_size=11, title_size=13, fx=dict(PLAIN, dataPoint=dict(fill="#E0287F")))],
            [1054, 84, 160, 96, dict(kind="kpi", m="New basic emoji in 2026", size=66, color=INK, font="Arial Black", align="center", label=False)],
            [1054, 182, 160, 52, txt("new basic emoji\nin all of 2026", 12, bold=True, align="center")]]),
        dict(key="parts", tab="Pieces", title="How emoji are built", free=[
            [140, 302, 654, 376, dict(ch("columnChart", "Codes_n", "Emoji", "Emoji by the number of characters behind the picture", series="Built", filter=E, colors=["Built", BUILT], labels=False), chart_size=12, title_size=15, fx=dict(valueAxis=dict(show=True, showAxisTitle=False)))],
            [882, 338, 326, 286, dict(ch("clusteredBarChart", "Skin_tone", "Emoji", "Emoji with a skin tone", filter=["Skin_tone", list(TONE)], colors=["Skin_tone", TONE], units=1, sort=["c", "Skin_tone", "Ascending"]), chart_size=11, title_size=14, fx=PLAIN)]]),
        dict(key="words", tab="Words", title="Names and keywords", free=[
            [146, 42, 500, 556, dict(ch("barChart", "Word", "Emoji with the keyword", "The most common English keywords", series="Emoji_group", filter=["Word", words], colors=grp, labels=False), chart_size=12, title_size=16, fx=dict(valueAxis=dict(show=True, showAxisTitle=False), legend=dict(position="Right")))],
            [714, 274, 524, 306, rank(["Label", "Name_Polish", "Name_German", "Name_Spanish", "Name_French"], ["Keywords"], "Keywords", "One picture, five languages", filter=["Name", langs], size=11, title_size=15)],
            [418, 648, 820, 40, txt("On average a face or heart has 9.8 English keywords, a flag only 1.2.", 17, bold=True, align="center")]]),
        dict(key="lookups", tab="Look-ups", title="Emoji looked up on Wikipedia", free=[
            [530, 40, 378, 636, dict(ch("clusteredBarChart", "Label", "Look-ups", "Pictures most looked up", filter=["Label", pict], colors=["Label", {x: GRP[of[x]] for x in pict}], units=1), chart_size=11, title_size=16, fx=PLAIN)],
            [960, 252, 282, 426, dict(ch("clusteredBarChart", "Label", "Look-ups", "Symbols and flags", filter=["Label", look], colors=["Label", {x: GRP[of[x]] for x in look}], units=1), chart_size=11, title_size=15, fx=PLAIN)],
            [142, 552, 334, 124, txt("look-ups of the pizza emoji on\nEnglish Wikipedia in 60 days, in all.\nNo other emoji had more. The\nnew hairy creature is second.", 19.5, bold=True)]]),
    ]


P = {"EmojiWorld": dict(old, pages=pages, style="sticker_bomb", about=old["about"].replace("On the smiley only", "Colours show the group. On the smiley only") + " The stickers are drawn for this report. They are not the pictures of any phone maker.")}
