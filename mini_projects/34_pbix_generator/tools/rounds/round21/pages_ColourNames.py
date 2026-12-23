"""Round 21: the colour names of the xkcd survey."""
import pandas as pd
from pages1 import ch
from pages2 import heat

BASIC = ["Green", "Blue", "Purple", "Pink", "Brown", "Red", "Orange", "Yellow", "Grey", "Black", "White"]
FAM = dict(zip(BASIC, ("#15b01a", "#0343df", "#7e1e9c", "#ff81c0", "#653700", "#e50000", "#f97306", "#ffe100", "#929591", "#000000", "#ffffff")))
GRP = {"Y chromosome: yes": "#0343df", "Y chromosome: no": "#c20078", "Colour-blind: yes": "#f97306", "Colour-blind: no": "#15b01a"}
SP = {"As in the dictionary": "#15b01a", "Another way": "#ff81c0"}
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "colours.csv", keep_default_na=False, low_memory=False)
    n = d[d.Part == "Name"].copy()
    for c in ("Answers_n", "People_n", "Peak_share", "Yes_n", "No_n"):
        n[c] = pd.to_numeric(n[c])
    n = n.set_index("Name")
    paint = lambda col, v: [col, {x: n.Hex[x] for x in v}]
    top = list(n.Answers_n.nlargest(20).index)
    big = n[n.People_n >= 2000]
    sure, vague = list(big.Peak_share.nlargest(16).index), list(big.Peak_share.nsmallest(16).index)
    r = (big.No_n / big.No_n.sum()) / (big.Yes_n / big.Yes_n.sum())
    no, yes = list(r.nlargest(14).index), list(r.nsmallest(14).index)
    lead = [x for x in d.Lead_name.unique() if x != "(all)"]
    ring = [x for x in d.Slice_name.unique() if x not in ("(all)", "other names")]
    words = list(d[d.Part == "Fuchsia"].Word)
    m = d[d.Part == "Modifier"]
    mods = list(m.assign(k=pd.to_numeric(m.Answers_n)).groupby("Modifier").k.sum().nlargest(11).index)
    spelt = [w for w in d[d.Part == "Spelling"].Word.unique()]
    return [
        dict(key="overview", tab="Palette", kpi=["Answers", "People", "Names in the report", "Share of the five top names", "Answers in plain words"], prec=["Share of the five top names", "Answers in plain words"], rows=[
            [1, [[1, dict(kind="map", cell="Cell", m=["Hue (degrees)", "Lightness (%)"], series="Lead_name", title="What people call each colour: every dot is painted in the leading name at that hue (across, red to red) and lightness (up); strong colours only", ranges=[[0, 360], [0, 100]], **{"colors": {x: n.Hex[x] for x in lead}})]]]]),
        dict(key="names", tab="Names", title="The words people used", rows=[
            [1, [[1, ch("clusteredBarChart", "Name", "Answers with a name", "The twenty most used names, each bar in its own colour", filter=["Name", top], colors=paint("Name", top), units=1)],
                 [1.35, [ch("clusteredColumnChart", "Family", "Answers with a name", "Names gathered in eleven families: two thirds are blue, green or purple", filter=["Family", BASIC], colors=["Family", FAM], units=1),
                         heat("Modifier", "Family", "Answers with the pair", "The word in front: light, dark, bright and the rest", [11, 9], filter=["Modifier", mods], first=80, size=10)]]]]]),
        dict(key="ring", tab="Rainbow", title="Around the ring of colours", rows=[
            [1.5, [[1, ch("hundredPercentStackedColumnChart", "Hue_slice", "Answers at the hue", "Names by hue in slices of 15 degrees, strong colours: green rules the widest part of the ring", series="Slice_name", filter=["Part", ["Slice"]], colors=["Slice_name", {**{x: n.Hex[x] for x in ring}, "other names": "#CFC8BA"}], sort=["c", "Hue_slice", "Ascending"], **L)]]],
            [1, [[1, ch("clusteredColumnChart", "Hue_slice", "Share of rare names", "Share of answers outside the 24 most common names: where the common names run out", filter=["Part", ["Slice"]], colors=["Hue_slice", {f"{q:03d}°": c for q, c in zip(range(0, 360, 15), ("#ff0000", "#ff4000", "#ff8000", "#ffbf00", "#f2f200", "#bfff00", "#80ff00", "#40ff00", "#00e600", "#00ff40", "#00ff80", "#00ffbf", "#00f2f2", "#00bfff", "#0080ff", "#0040ff", "#0000ff", "#4000ff", "#8000ff", "#bf00ff", "#ff00ff", "#ff00bf", "#ff0080", "#ff0040"))}], sort=["c", "Hue_slice", "Ascending"])]]]]),
        dict(key="agree", tab="Agreement", title="Names with and without agreement", rows=[
            [1, [[1, ch("clusteredBarChart", "Name", "Best agreement", "Most agreed: the share who say the word for its best colour", filter=["Name", sure], colors=paint("Name", sure))],
                 [1, ch("clusteredBarChart", "Name", "Best agreement", "Least agreed: known words, but people mean different colours", filter=["Name", vague], colors=paint("Name", vague))],
                 [1.5, dict(kind="map", cell="Cell", m=["Hue (degrees)", "Lightness (%)"], series="Agree_band", title="Share of the leading name by hue and lightness", ranges=[[0, 360], [0, 100]], colors={"1 Under 15%": "#7e1e9c", "2 15 to 25%": "#0343df", "3 25 to 35%": "#00b7a8", "4 35 to 50%": "#ffc512", "5 Over 50%": "#e50000"})]]]]),
        dict(key="people", tab="People", title="Who says what, and how it is spelt", rows=[
            [1.25, [[1, ch("clusteredBarChart", "Name", "Use without a Y chromosome", "Used more by people without a Y chromosome (times)", filter=["Name", no], colors=paint("Name", no))],
                    [1, ch("clusteredBarChart", "Name", "Use with a Y chromosome", "Used more by people with a Y chromosome (times)", filter=["Name", yes], colors=paint("Name", yes))],
                    [1, ch("clusteredBarChart", "Word", "Answers by spelling", "Fuchsia: only one in seven spells it right", filter=["Word", words], colors=["Word", {w: "#15b01a" if w == "fuchsia" else "#ed0dd9" for w in words}], also=["Part", ["Fuchsia"]], units=1)]]],
            [1, [[1, ch("clusteredBarChart", "Group_name", "In the leading family", "Answers in the leading colour family of that colour", filter=["Group_name", list(GRP)], colors=["Group_name", GRP])],
                 [1, ch("clusteredBarChart", "Group_name", "Plain words", "Answers that are one of eleven plain words", filter=["Group_name", list(GRP)], colors=["Group_name", GRP])],
                 [1, ch("hundredPercentStackedBarChart", "Word", "Answers by spelling", "Hard words: how they are spelt", series="Spelt", filter=["Word", spelt], also=["Part", ["Spelling"]], colors=["Spelt", SP], **L)]]]]),
    ]


s = lambda c, p, x="": f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{p}"){x})'
YES, NO = 'CALCULATE(SUM({T}[Yes_n]), REMOVEFILTERS({T}), {T}[Part] IN {"Name", "Other answer"})', 'CALCULATE(SUM({T}[No_n]), REMOVEFILTERS({T}), {T}[Part] IN {"Name", "Other answer"})'
A = 'CALCULATE(SUM({T}[Answers_n]), REMOVEFILTERS({T}), {T}[Part] = "Everything")'
PLAIN = ", ".join(f'"{x.lower()}"' for x in BASIC)
P = {"ColourNames": dict(csv="colours.csv", pages=pages, title="What 140,000 people call the colours", style="crayon", rows="Count rows", dims="Name,Family,Words,Lead_name,Agree_band,Hue_slice,Slice_name,Modifier,Word,Spelt,Group_name,Part",
    about="In 2010 the web comic xkcd showed people random screen colours and asked them to type a name. The report uses 3,251,447 answers by 139,687 people. 5,353 people with a high spam score in the data were left out: most of what they typed was not a colour. The text was free, so only names on the cleaned list of the author of the survey are shown, and only if at least 100 people gave them: 860 names. Rude names on that list were removed. The other answers count in the totals but are not shown; they are 11.9% of all. Gray counts as grey, blue-green as blue green, and common misspellings were joined with the word that was meant. Every colour of the screen was equally likely, so a common name is a name for many colours, not a favourite one. For the agreement, the colours were cut into 4,096 small cubes; the best agreement of a name is its share of all answers in the cube where it is strongest, among names given by at least 2,000 people. The maps show strong colours only, with a saturation of 50% or more. A family is the last plain colour word in a name; names without one, such as teal, go to the plain word most used for the same colours. Bars are painted with the colour that the survey found for the name. The survey asked about the Y chromosome and colour blindness; people answered for themselves and some did not answer. The people were readers of a comic, mostly English speakers, on their own screens, so they do not stand for everybody. The spelling charts count the most common wrong forms only, and some of them are words of other languages.", source="xkcd Color Survey by Randall Munroe, 2010: raw answers https://xkcd.com/color/colorsurvey.tar.gz, posted by the author for anyone who wants to analyse the results further (https://blog.xkcd.com/2010/05/03/color-survey-results/); no licence is named for this file. List of names and colours https://xkcd.com/color/rgb.txt, licence CC0 1.0. Retrieved on 23 December 2026. Prepared: names cleaned and joined, families, hue, lightness and agreement calculated, only totals kept.",
    m=[f"Answers={s('Answers_n', 'Everything')}|#,0", f"People={s('People_n', 'Everything')}|#,0", 'Names in the report=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Part] = "Name"))|#,0', f"Answers with a name={s('Answers_n', 'Name')}|#,0",
       'Share of the five top names=DIVIDE(CALCULATE(SUM({T}[Answers_n]), {T}[Part] = "Name", {T}[Name] IN {"green", "blue", "purple", "pink", "brown"}), ' + A + ")|0.0%", "Answers in plain words=DIVIDE(CALCULATE(SUM({T}[Answers_n]), {T}[Part] = \"Name\", {T}[Name] IN {" + PLAIN + "}), " + A + ")|0.0%",
       'Hue (degrees)=AVERAGE({T}[Hue])|0', 'Lightness (%)=AVERAGE({T}[Light])|0', f"Answers with the pair={s('Answers_n', 'Modifier')}|#,0", f"Answers at the hue={s('Answers_n', 'Slice')}|#,0",
       f"Share of rare names=DIVIDE(CALCULATE(SUM({{T}}[Answers_n]), KEEPFILTERS({{T}}[Part] = \"Slice\"), KEEPFILTERS({{T}}[Slice_name] = \"other names\")), {s('Answers_n', 'Slice')})|0%",
       'Best agreement=CALCULATE(MAX({T}[Peak_share]), KEEPFILTERS({T}[Part] = "Name"))|0.0%',
       f"Use without a Y chromosome=DIVIDE(DIVIDE({s('No_n', 'Name')}, {NO}), DIVIDE({s('Yes_n', 'Name')}, {YES}))|0.0", f"Use with a Y chromosome=DIVIDE(DIVIDE({s('Yes_n', 'Name')}, {YES}), DIVIDE({s('No_n', 'Name')}, {NO}))|0.0",
       'Answers by spelling=CALCULATE(SUM({T}[Answers_n]), KEEPFILTERS({T}[Part] IN {"Spelling", "Fuchsia"}))|#,0', f"In the leading family=DIVIDE({s('Hits_n', 'Group')}, {s('Answers_n', 'Group')})|0.0%", f"Plain words=DIVIDE({s('Plain_n', 'Group')}, {s('Answers_n', 'Group')})|0.0%"])}
