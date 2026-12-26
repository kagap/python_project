"""Round 26: the colour names again, as a fan of paint cards (data, measures and texts of round 21)."""
import colorsys
import runpy; from pathlib import Path
import pandas as pd
from pages1 import ch
old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round21" / "pages_ColourNames.py"))["P"]["ColourNames"]
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)
BASIC = ["Green", "Blue", "Purple", "Pink", "Brown", "Red", "Orange", "Yellow", "Grey", "Black", "White"]


def hue(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    x = colorsys.rgb_to_hsv(r, g, b)
    return (1 if x[1] < 0.12 else 0, (x[0] + 0.03) % 1)


def pages(clean):
    d = pd.read_csv(clean / "colours.csv", keep_default_na=False, low_memory=False)
    for c in ("Answers_n", "People_n", "Peak_share", "Yes_n", "No_n"):
        d[c] = pd.to_numeric(d[c])
    n = d[d.Part == "Name"].set_index("Name")
    all_ = d[d.Part == "Everything"].iloc[0]
    show = lambda x: "#D9D9D6" if x == "white" else n.Hex[x]          # white bars would vanish on white
    paint = lambda v: ["Name", {x: show(x) for x in v}]
    top = list(n.Answers_n.nlargest(18).index)
    big = n[n.People_n >= 2000]
    sure, vague = list(big.Peak_share.nlargest(12).index), list(big.Peak_share.nsmallest(12).index)
    rest = d[d.Part.isin(["Name", "Other answer"])]
    r = (big.No_n / rest.No_n.sum()) / (big.Yes_n / rest.Yes_n.sum())
    no, yes = list(r.nlargest(12).index), list(r.nsmallest(12).index)
    dots = d[d.Part == "Dot"].Lead_name.value_counts()
    print("dots by leading name:", dots.head(5).to_dict(), dots.sum())
    f = d[d.Part == "Fuchsia"].sort_values("Answers_n", ascending=False)
    words = list(f.Word)
    hard = sorted(d[d.Part == "Spelling"].Word.unique())
    sort = lambda v: sorted(v, key=lambda x: hue(n.Hex[x]))
    cards = lambda v, small: [[n.Hex[x], x, small(x)] for x in v]
    hx = lambda x: n.Hex[x]
    k = dict(chart_size=12, title_size=14)
    bar = lambda col, m, title, vals, colors, **q: dict(ch("clusteredBarChart", col, m, title, filter=[col, vals], colors=colors, **q), **k)
    tint = lambda i: ["#ED0DD9", "#F03FDF", "#ED0DD9", "#F36FE5", "#F58CEA", "#F7A3EE", "#F8B4F1", "#FAC5F4", "#FBD3F7"][i]
    return [
        dict(key="fan", tab="The fan", title="What colour is this?", line=f"{int(all_.People_n):,} people typed {int(all_.Answers_n):,} answers in all.", fan=cards(sort(top), hx), free=[
            [716, 176, 380, 516, bar("Name", "Answers with a name", "The 14 most used names, answers", top[:14], paint(top[:14]), units=1)]]),
        dict(key="map", tab="Map", title="Green is the widest word", line=f"It leads at {dots['green']} of the {dots.sum():,} strong colours on the map.", fan=cards(sort(dots.index[:20]), lambda x: ""), free=[
            [30, 116, 800, 534, dict(kind="map", cell="Cell", m=["Hue (degrees)", "Lightness (%)"], series="Lead_name", title="", ranges=[[0, 360], [0, 100]], colors={x: n.Hex[x] for x in dots.index}, axes=False, legend=False, fx={"bubbles": {"bubbleSize": 1}})],
            [40, 654, 800, 52, txt("Across: the hue, from red round to red. Up: from dark to light. Each dot has the colour of the word\nthat most people typed there.", 12)]]),
        dict(key="agree", tab="Agree", title="Names with and without agreement", fan=cards([x.lower() for x in BASIC if x != "White"], hx), free=[
            [470, 160, 310, 530, bar("Name", "Best agreement", "Most agreed", sure, paint(sure))],
            [796, 262, 310, 428, bar("Name", "Best agreement", "Least agreed of the known names", vague[:10], paint(vague[:10]), sort=["m", "Best agreement", "Ascending"])],
            [34, 520, 420, 160, txt("Show people the best black and 87 in 100\ntype black. For the best leaf green, 2 in 100\ntype leaf green. Known names were typed\nby at least 2,000 people.", 14)]]),
        dict(key="who", tab="Who", title="Who says what", fan=cards(yes[:4][::-1] + no[:4], lambda x: ""), free=[
            [24, 150, 356, 540, bar("Name", "Use with a Y chromosome", "With a Y chromosome: times as often", yes, paint(yes))],
            [736, 280, 372, 410, bar("Name", "Use without a Y chromosome", "Without one: times as often", no, paint(no))]]),
        dict(key="fuchsia", tab="Fuchsia", title="One in seven spells fuchsia right", fan=[[tint(i) if w != "fuchsia" else "#C20078", w, ""] for i, w in enumerate(words)], free=[
            [640, 160, 440, 250, bar("Word", "Answers by spelling", "Answers by spelling", words, ["Word", {w: "#C20078" if w == "fuchsia" else "#F08AE4" for w in words}], also=["Part", ["Fuchsia"]], units=1)],
            [640, 424, 600, 272, dict(ch("hundredPercentStackedBarChart", "Word", "Answers by spelling", "Ten hard words: share spelt as in the dictionary", series="Spelt", filter=["Word", hard], also=["Part", ["Spelling"]], colors=["Spelt", {"As in the dictionary": "#029386", "Another way": "#F08AE4"}], labels=False), **k)]]),
    ]


P = {"ColourNames": dict(old, pages=pages, style="swatch_fan")}
