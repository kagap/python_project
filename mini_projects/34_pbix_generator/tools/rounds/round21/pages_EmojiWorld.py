"""Round 21: the emoji of Unicode."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

GRP = {"Smileys & Emotion": "#FFB800", "People & Body": "#F26B21", "Animals & Nature": "#3DA35D", "Food & Drink": "#E63946", "Travel & Places": "#1E88E5", "Activities": "#8E44AD", "Objects": "#8D6E63", "Symbols": "#EC4899", "Flags": "#14A3A8"}
TONE = {"1 Light": "#F7DECE", "2 Medium-light": "#F3D2A2", "3 Medium": "#D5AB88", "4 Medium-dark": "#AF7E57", "5 Dark": "#7C533E", "6 Two different tones": "#8E44AD"}
FORM = {"Basic form": "#FFB800", "With a skin tone": "#AF7E57"}
BUILT = {"A single character": "#FFB800", "One with a skin tone": "#AF7E57", "Several joined into one": "#8E44AD", "Two letters make a flag": "#14A3A8", "Keycap or region flag": "#EC4899"}
L = dict(labels=False)
E, B = ["Part", ["Emoji"]], ["Form", ["Basic form"]]


def pages(clean):
    d = pd.read_csv(clean / "emoji.csv", keep_default_na=False, low_memory=False)
    b = d[d.Form.eq("Basic form")].astype({"Lookups_n": int, "Keywords_n": int})
    of = b.set_index("Label").Emoji_group
    w = d[d.Part.eq("Word")].astype({"Word_n": int})
    words = list(w.groupby("Word").Word_n.sum().nlargest(20).index)
    look = list(b[b.Emoji_group.isin(["Symbols", "Flags"])].nlargest(18, "Lookups_n").Label)
    pict = list(b[~b.Emoji_group.isin(["Symbols", "Flags"])].nlargest(18, "Lookups_n").Label)
    sub = d[d.Part.eq("Emoji")].Subgroup.value_counts()
    subs = list(b[~b.Emoji_group.eq("Flags")].Subgroup.value_counts().index[:16])
    of_sub = b.drop_duplicates("Subgroup").set_index("Subgroup").Emoji_group
    langs = list(b[b.Emoji_group.isin(["Smileys & Emotion", "Animals & Nature", "Food & Drink"])].nlargest(9, "Lookups_n").Name)
    grp = ["Emoji_group", GRP]
    return [
        dict(key="overview", tab="Smiley", kpi=["Emoji", "Basic emoji", "Share with a skin tone", "Flags", "New basic emoji in 2026"], prec=["Share with a skin tone"], rows=[
            [1, [[1, dict(kind="map", cell="Label", m=["Smiley x", "Smiley y"], series="Emoji_group", title="Every dot is one of the 1,923 basic emoji: point at it to see which one", ranges=[[-120, 120], [-104, 104]], colors=GRP, filter=B)],
                 [1, [ch("barChart", "Emoji_group", "Emoji", "Six of ten emoji are people and hands, mostly because of skin tones", series="Form", filter=E, colors=["Form", FORM], **L), ch("clusteredBarChart", "Emoji_group", "Basic emoji", "Basic emoji by group, without skin tones", filter=B, colors=grp, units=1)]]]]]),
        dict(key="years", tab="Years", title="How the set grew", rows=[
            [1, [[1.35, ch("columnChart", "Year_added", "Emoji", "Emoji by the year of their Unicode version", series="Form", filter=E, colors=["Form", FORM], years=[2009, 2027], **L)], [1, ch("columnChart", "Year_added", "Basic emoji", "Basic emoji only: 2015 brought the flags", series="Emoji_group", filter=B, colors=grp, years=[2009, 2027], **L)]]],
            [1, [[1, heat("Emoji_group", "Year_added", "Basic emoji", "New basic emoji by group and year: hardly any since 2024", [9, 14], filter=B, size=10, first=150)]]]]),
        dict(key="parts", tab="Building blocks", title="How emoji are built", rows=[
            [1, [[1, ch("clusteredBarChart", "Built", "Emoji", "Most emoji are put together from parts", filter=E, colors=["Built", BUILT], units=1)], [1, ch("clusteredColumnChart", "Skin_tone", "Emoji", "Emoji with a skin tone", filter=["Skin_tone", list(TONE)], colors=["Skin_tone", TONE], units=1, sort=["c", "Skin_tone", "Ascending"])]]],
            [1, [[1, ch("columnChart", "Codes_n", "Emoji", "Characters behind one emoji: up to ten for one picture", series="Built", filter=E, colors=["Built", BUILT], **L)], [1, ch("clusteredBarChart", "Subgroup", "Basic emoji", "The largest families of basic emoji, flags left out", filter=["Subgroup", subs], also=B, colors=["Subgroup", {s: GRP[of_sub[s]] for s in subs}], units=1)]]]]),
        dict(key="words", tab="Words", title="Names and keywords", rows=[
            [1, [[1, ch("barChart", "Word", "Emoji with the keyword", "The most common English keywords", series="Emoji_group", filter=["Word", words], colors=grp, **L)],
                 [1.9, [rank(["Label", "Name_Polish", "Name_German", "Name_Spanish", "Name_French"], ["Keywords"], "Keywords", "One emoji, five languages", filter=["Name", langs], size=9),
                        ch("clusteredColumnChart", "Emoji_group", "Keywords in English", "English keywords on an average emoji", filter=B, colors=grp)]]]]]),
        dict(key="lookups", tab="Look-ups", title="Emoji looked up on Wikipedia", rows=[
            [1, [[1, ch("clusteredBarChart", "Label", "Look-ups", "Symbols and flags most looked up in 60 days", filter=["Label", look], colors=["Label", {x: GRP[of[x]] for x in look}], units=1)],
                 [1, ch("clusteredBarChart", "Label", "Look-ups", "The other emoji: pizza had two busy weeks", filter=["Label", pict], colors=["Label", {x: GRP[of[x]] for x in pict}], units=1)],
                 [0.8, [ch("clusteredBarChart", "Emoji_group", "Look-ups per emoji", "Look-ups per basic emoji", filter=B, colors=grp), ch("clusteredColumnChart", "Year_added", "Look-ups per emoji", "By year added: one hairy creature lifts 2025", filter=B, years=[2009, 2027], **L)]]]]]),
    ]


NOTICE = """Permission is hereby granted, free of charge, to any person obtaining a copy of data files and any associated documentation (the "Data Files") or software and any associated documentation (the "Software") to deal in the Data Files or Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, and/or sell copies of the Data Files or Software, and to permit persons to whom the Data Files or Software are furnished to do so, provided that either (a) this copyright and permission notice appear with all copies of the Data Files or Software, or (b) this copyright and permission notice appear in associated Documentation. THE DATA FILES AND SOFTWARE ARE PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT OF THIRD PARTY RIGHTS. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR HOLDERS INCLUDED IN THIS NOTICE BE LIABLE FOR ANY CLAIM, OR ANY SPECIAL INDIRECT OR CONSEQUENTIAL DAMAGES, OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THE DATA FILES OR SOFTWARE. Except as contained in this notice, the name of a copyright holder shall not be used in advertising or otherwise to promote the sale, use or other dealings in these Data Files or Software without prior written authorization of the copyright holder."""          # the Unicode License V3 asks that this notice goes with the data
E1 = lambda x, extra="": f'CALCULATE({x}, KEEPFILTERS({{T}}[Part] = "Emoji"){extra})'
BB = ', KEEPFILTERS({T}[Form] = "Basic form")'
P = {"EmojiWorld": dict(csv="emoji.csv", pages=pages, title="Emoji: 3,963 little pictures", style="smiley", rows="Rows of the table", dims="Picture,Name_English,Emoji_group,Subgroup,Version,Built,Skin_tone,Form,Name_Polish,Name_German,Word,Part",
    about="Every emoji that Unicode recommends for keyboards in version 18.0 of September 2026: 3,963 of them. 2,040 are the same picture with a skin tone, so 1,923 basic emoji remain; hair colours and the single skin tones are not counted. The group and family are those of Unicode. The year is the year of the Unicode or Emoji version that a character belongs to. 2010 is Unicode 6.0, but many of those signs are older, and Japanese phones used such pictures years before. New emoji take a year or more to reach phones and computers, so the newest ones may look like an empty box on your screen. An emoji can be made of several characters: a flag is two letters, a family is people joined by an invisible sign, and some signs carry one more invisible character that asks for the colour picture. The keywords are the English ones of Unicode, which help people to find an emoji. The names in Polish, German, Spanish and French come from the same source. On the smiley only the slice of a group has a meaning, not the place of a dot in it. The files do not say how often each emoji is used. Look-ups are something else: how often people opened the English Wikipedia with the emoji itself as the title, for example from a search, from 24 October to 22 December 2026. These are small numbers, and one link somewhere can lift them: 1,309 of the 1,761 look-ups of the pizza came from 10 to 20 November. They show curiosity, not use, and readers who came to the article under its normal name are not counted. The keycaps # and * cannot be looked up in this way.",
    source="Unicode emoji files, version 18.0, https://www.unicode.org/Public/emoji/latest/, dates of versions from Unicode Technical Standard 51, and Unicode CLDR 49, https://www.unicode.org/Public/cldr/49/, Copyright 1991-2026 Unicode, Inc., Unicode License V3 (https://www.unicode.org/license.txt). Page views: English Wikipedia, Wikimedia Foundation, analytics datasets under Creative Commons CC0 (https://dumps.wikimedia.org/legal.html). All retrieved on 23 December 2026. Prepared: skin tones, parts and keywords counted, the picture of dots calculated. Unicode License V3: " + NOTICE,
    m=["Emoji=" + E1("COUNTROWS({T})") + "|#,0", "Basic emoji=" + E1("COUNTROWS({T})", BB) + "|#,0", "Share with a skin tone=DIVIDE(" + E1("COUNTROWS({T})", ', KEEPFILTERS({T}[Form] = "With a skin tone")') + ", " + E1("COUNTROWS({T})") + ")|0.0%",
       "Flags=" + E1("COUNTROWS({T})", ', KEEPFILTERS({T}[Emoji_group] = "Flags")') + "|#,0", "New basic emoji in 2026=" + E1("COUNTROWS({T})", BB + ", KEEPFILTERS({T}[Year_added] = 2026)") + "|0",
       "Smiley x=AVERAGE({T}[Dot_x])|0", "Smiley y=AVERAGE({T}[Dot_y])|0", "Emoji with the keyword=SUM({T}[Word_n])|#,0", "Keywords=SUM({T}[Keywords_n])|#,0", "Keywords in English=" + E1("AVERAGE({T}[Keywords_n])", BB) + "|0.0",
       "Look-ups=SUM({T}[Lookups_n])|#,0", "Look-ups per emoji=DIVIDE(SUM({T}[Lookups_n]), " + E1("COUNTROWS({T})", BB) + ")|#,0.0"])}
