"""Round 26: lottery balls again, as a television game show of the 1970s (data and measures of round 19). After gen.py run finish_fx.py."""
import math
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE / "round18")]
from pages1 import ch
from pages2 import heat, rank

OLD = runpy.run_path(str(HERE / "round19" / "pages_LotteryBalls.py"))
BROWN, COCOA, RUST, ORANGE, MUSTARD, CREAM, TEAL, OLIVE, PINK = "#3B1A10", "#5C2A17", "#B83A1B", "#EC6A1E", "#F4B02C", "#FFF0D2", "#1F7F7B", "#7F8E2C", "#D9596B"
NOW, PB, MM, PC, MC, SUMS, TENS = (OLD[k] for k in ("NOW", "PB", "MM", "PC", "MC", "SUMS", "TENS"))
TENC = dict(zip(TENS, [RUST, ORANGE, MUSTARD, OLIVE, TEAL, PINK, "#8A5A3A", "#A9825A"]))
SUMC = dict(zip(SUMS, [TEAL, OLIVE, MUSTARD, ORANGE, RUST, PINK]))
TENS_L = list(TENC)
GAME = {"Powerball": ORANGE, "Mega Millions": TEAL}
L = dict(labels=False)
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)
num = lambda b: f"#{b:02d}"
PER = 50                                                                      # draws for one ball in the tubes
# places on the page
DRUM = dict(cx=890, cy=398, r=258)
R0, R1 = 48, 3.05                                                             # the wheel: radius of 0 and of one time drawn
WHEEL = dict(cx=330, cy=392, r=262)
TOP = 8                                                                       # Power BI leaves this strip free above the points
PAD = dict(left=0, right=0, top=0, bottom=0)


def data(clean):
    d = pd.read_csv(clean / "lotto.csv", keep_default_na=False)
    return d, d[d.Draw_flag.eq(1)]


def flight(n):
    """Places from left to right for the balls in the drum: the height is the times drawn, so only x is free; the balls push each other apart."""
    k = sorted(n); y = np.array([(n[b] - 104) * SCALE for b in k]); half = np.sqrt(np.maximum(0, (DRUM["r"] - 24) ** 2 - y ** 2)); best, gap = None, 0
    for seed in range(30):
        g = np.random.default_rng(seed); x = g.uniform(-half, half)
        for i in range(700):
            dx = x[:, None] - x[None]; r = np.hypot(dx, y[:, None] - y[None]); np.fill_diagonal(r, 999); push = np.clip(38.5 - r, 0, None) * np.where(dx == 0, 1, np.sign(dx))
            x = np.clip(x + push.sum(1) * .3 + g.normal(0, 6 * max(0, 1 - i / 500), len(x)), -half, half)
        r = np.hypot(x[:, None] - x[None], y[:, None] - y[None]); np.fill_diagonal(r, 999)
        if r.min() > gap:
            best, gap = x.copy(), r.min()
    return {b: int(round(v)) for b, v in zip(k, best)}, gap


SCALE = 9.4                                                                   # pixels for one time drawn


def pages(clean):
    d, f = data(clean)
    pb = d[d.Set_name.eq(PB[1][0])].Number.value_counts().sort_index().to_dict(); hi, lo = max(pb, key=pb.get), min(pb, key=pb.get)
    now = f[f.Rules.eq(NOW[1][0])]; band = now.Sum_band.value_counts(); stack = [int(band[s]) for s in SUMS]
    rr = DRUM["r"]; x0, y0 = DRUM["cx"] - rr, DRUM["cy"] - rr                     # the chart covers the whole drum
    span = rr / SCALE
    sums = now.sort_values("Sum_white"); ends = list(sums.Drawn.head(3)) + list(sums.Drawn.tail(3))
    mm = list(d[d.Set_name.eq(MM[1][0])].Ball.value_counts().index[:8])
    red = d[d.Set_name.eq(PC[1][0])].Number.value_counts(); wr = WHEEL["r"]
    ink = dict(ink=CREAM, muted="#F3D2A2")
    return [
        dict(key="drum", tab="Drum", title="No lucky number", art=dict(DRUM, balls=[(DRUM["cx"] + int(PLACES[4 * b - 4:4 * b]), DRUM["cy"] - (v - 104) * SCALE, TENC[TENS_L[min(b // 10, 7)]], b) for b, v in pb.items()], chance_y=DRUM["cy"] - (sum(pb.values()) / 69 - 104) * SCALE, two=[(hi, pb[hi], "times, the most"), (lo, pb[lo], "times, the fewest")]), free=[
            [x0, y0 - TOP, 2 * rr, 2 * rr + TOP, dict(kind="map", cell="Ball", m=["Place in the drum", "Times drawn"], series="Tens", title="", ranges=[[-rr, rr], [104 - span, 104 + span]], colors=TENC, filter=PB, axes=False, legend=False,
                                    fx=dict(bubbles=dict(bubbleSize=100), markers=dict(transparency=78), fillPoint=dict(transparency=78), padding=PAD))],
            [34, 478, 486, 60, txt("Powerball, white balls since October 2015. The higher a ball flies, the more often it was drawn. The dashed line is chance: 105 times. Gaps like these are just what luck does.", 12, ink=CREAM)],
            [34, 538, 486, 132, dict(ch("clusteredColumnChart", "Ball", "Times drawn", "Mega Millions has other leaders", filter=["Ball", mm], also=MM, colors=["Ball", dict.fromkeys(mm, MUSTARD)], sort=["m", "Times drawn", "Descending"], units=1), title_size=12, chart_size=12, fx=dict(general=dict(responsive=False)), **ink)]]),
        dict(key="sums", tab="Sums", title="Seven in ten land in the middle", art=dict(xs=[82 + i * 136 for i in range(6)], cols=list(SUMC.values()), labs=["under 100", "100 to 129", "130 to 159", "160 to 189", "190 to 219", "220 or more"], n=stack, top=172, floor=662, half=27, count=14), free=[
            [14, 176 - TOP, 816, 486 + TOP, dict(kind="map", cell="Ball", m=["Tube", "Ball in the tube"], series="Sum_band", title="", ranges=[[.5, 6.5], [0, 13.5]], colors=SUMC, filter=["Ball", [num(i) for i in range(1, 14)]], also=NOW, axes=False, legend=False,
                                     fx=dict(bubbles=dict(bubbleSize=100), markers=dict(transparency=70), fillPoint=dict(transparency=70), padding=PAD))],
            [984, 104, 284, 72, txt("Add up the five white balls. One ball in a tube is 50 draws. All draws under today's ranges.", 12)],
            [984, 296, 284, 220, dict(ch("clusteredColumnChart", "Odd_text", "Draws", "How many of the five are odd", filter=NOW, colors=["Odd_text", {f"{i} odd": MUSTARD if i in (2, 3) else "#C9824A" for i in range(6)}], units=1), title_size=13, chart_size=12, **ink)],
            [984, 526, 284, 184, dict(rank(["Drawn"], ["Average sum"], "Average sum", "Lowest and highest sums", filter=["Drawn", ends], size=11), title_size=13, card=CREAM)]]),
        dict(key="wheel", tab="Wheel", title="Round we go", art=dict(WHEEL, chance_r=R0 + R1 * sum(red) / 26, tx=700, lx=0, ly=0, cols=RAMP), free=[]),
        dict(key="pairs", tab="Pairs", title="Neighbours", art=dict(big=f"{f.Pair.mean():.0%}", five=["07", "23", "24", "41", "58"]), free=[]),
        dict(key="years", tab="Years", title="Luck takes turns", art=dict(board=[36, 120, 1208, 306], low=[36, 500, 1208, 206]), free=[]),
    ]


RAMP = ["#FFF3C9", "#FFE79A", "#FFD766", "#FBC23B", "#F7A92C", "#F48F25", "#F0741F", "#E65A22", "#E2486A", "#E88CA0", "#8FC9C0", "#3FA39C"]


def with_rest(clean):
    p = {q["key"]: q for q in pages(clean)}; wx, wy, wr = WHEEL["cx"], WHEEL["cy"], WHEEL["r"]; ink = dict(ink=CREAM, muted="#F3D2A2")
    d, f = data(clean)
    p["wheel"]["art"].update(tx=700, lx=940, ly=690)
    edge = lambda q: (lambda v: list(v.index[:4]) + list(v.index[-4:]))(d[d.Set_name.eq(q[1][0])].Ball.value_counts())
    e1, e2 = edge(PC), edge(MC)
    p["wheel"]["free"] = [
        [wx - wr, wy - wr - TOP, 2 * wr, 2 * wr + TOP, dict(kind="map", cell="Ball", m=["Wheel x", "Wheel y"], series="Year_text", title="", ranges=[[-wr / R1, wr / R1]] * 2, filter=PC, axes=False, legend=False,
                                            fx=dict(bubbles=dict(bubbleSize=12), padding=PAD))],
        [886, 196, 380, 214, dict(ch("clusteredBarChart", "Ball", "Times drawn", "Red Powerball: four ahead, four behind", filter=["Ball", e1], also=PC, colors=["Ball", dict.fromkeys(e1, RUST)], units=1), title_size=14, chart_size=12)],
        [886, 414, 380, 214, dict(ch("clusteredBarChart", "Ball", "Times drawn", "Gold Mega Ball: four ahead, four behind", filter=["Ball", e2], also=MC, colors=["Ball", dict.fromkeys(e2, COCOA)], units=1), title_size=14, chart_size=12)],
        [886, 632, 380, 46, txt("On the wheel: the red Powerball. A dot is the count at the end of a year. The dashed ring is chance: 56 times.", 11)]]
    p["pairs"]["free"] = [
        [812, 108, 420, 170, txt("of all draws hold two numbers in a row, like 23 and 24. It looks rare and is not: with five balls of 69, chance alone gives 27 in 100.", 20, ink=CREAM, bold=True)],
        [36, 410, 780, 296, dict(ch("lineChart", "Year", "Draws with neighbours", "Share of draws with neighbours by year", series="Game", years=[2002, 2026], colors=["Game", GAME], **L), title_size=15, chart_size=13)],
        [846, 410, 400, 296, dict(ch("clusteredBarChart", "Set_name", "Draws with neighbours", "More numbers in the drum, fewer neighbours", filter=["Set_name", ["Mega Millions, white, older", "Mega Millions, white, today", "Powerball, white, older", "Powerball, white, today"]],
                                      colors=["Set_name", {"Mega Millions, white, older": TEAL, "Mega Millions, white, today": TEAL, "Powerball, white, older": ORANGE, "Powerball, white, today": ORANGE}]), title_size=14, chart_size=12)]]
    p["years"]["free"] = [
        [58, 142, 1164, 306, dict(heat("Tens_band", "Year_text", "Against chance", "Powerball, white balls: 1.00 is what chance would give", [7, 12], first=120, filter=PB, size=16), title_size=15)],
        [50, 508, 780, 192, dict(ch("columnChart", "Year", "Draws", "Draws a year: Powerball got a third day in 2021", series="Game", years=[2002, 2026], colors=["Game", GAME], **L), title_size=14, chart_size=12)],
        [856, 520, 370, 174, txt("Above 1.00 a group of numbers came more often than chance, below it less often. 60 to 69 began warm and stands at 0.92 in 2026. A warm year says nothing about the next one. 2015 is only its last three months.", 14)]]
    return [p[k] for k in ("drum", "sums", "wheel", "pairs", "years")]


def places():
    d, _ = data(Path(CLEAN)); n = d[d.Set_name.eq(PB[1][0])].Number.value_counts().to_dict(); x, gap = flight(n); return "".join(f"{x[b]:+04d}" for b in range(1, 70)), gap


CLEAN = next((a for a in sys.argv[1:] if Path(a, "lotto.csv").exists()), str(Path(__file__).parent))
PLACES, GAP = places()
BASE = OLD["P"]["LotteryBalls"]
CUM = 'VAR y = MAX({T}[Year_text]) VAR r = ' + f'{R0 / R1:.4f}' + ' + CALCULATE(COUNTROWS({T}), REMOVEFILTERS({T}[Year_text]), {T}[Year_text] <= y) VAR a = (MAX({T}[Number]) - 0.5) * 2 * PI() / 26 RETURN IF(COUNTROWS({T}) > 0, r * '
P = {"LotteryBalls": dict(BASE, pages=with_rest, style="game_show", about=BASE["about"] + " How to read the pictures: in the drum the height of a ball is the times drawn and its place from left to right means nothing. In the tubes one ball is 50 draws, rounded. On the wheel each dot is the count of a red ball at the end of a year in which it was drawn. The glossy balls are painted under the live points and stand for all draws.", m=BASE["m"] + [
    f'Place in the drum=VALUE(MID("{PLACES}", 4 * MAX({{T}}[Number]) - 3, 4))|0',
    "Tube=VALUE(LEFT(MAX({T}[Sum_band]), 1))|0",
    f"Ball in the tube=VAR i = MAX({{T}}[Number]) VAR n = CALCULATE([Draws], REMOVEFILTERS({{T}}[Ball], {{T}}[Number], {{T}}[Tens], {{T}}[Tens_band])) RETURN IF(n >= i * {PER} - {PER // 2}, i - 0.5)|0",
    f"Wheel x={CUM}SIN(a))|0.0", f"Wheel y={CUM}COS(a))|0.0"])}
