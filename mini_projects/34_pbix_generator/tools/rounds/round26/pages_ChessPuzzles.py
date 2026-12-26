"""Round 26: the chess puzzles of Lichess as op art (measures and texts of round 20)."""
import runpy
import sys
from pathlib import Path

import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "round18")]
from pages1 import ch

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round20" / "pages_ChessPuzzles.py"))["P"]["ChessPuzzles"]
INK, ACID, W = "#0A0A0A", "#B4FF00", "#FFFFFF"
GOAL = {"Checkmate": ACID, "Winning": W, "Better position": "#808080"}
PIECE = {"Queen": ACID, "Rook": INK, "Knight": "#5A5A5A", "Bishop": "#9A9A9A", "Pawn": "#CFCFCF"}
MOVES = ["1", "2", "3", "4", "5", "6 or more"]
text = lambda s, size=14, **k: dict(kind="text", text=s, size=size, **k)
kpi = lambda m, size, **k: dict(kind="kpi", m=m, size=size, **k)
one = lambda names, lit, rest: {n: lit if n == names[0] else rest for n in names}


def pages(clean):
    d = pd.read_csv(clean / "puzzles.csv", keep_default_na=False)
    s = lambda *f: int(d[pd.concat([d[c].eq(v) for c, v in f], axis=1).all(axis=1)].N.sum())
    t = d[d.Set_name.eq("Theme") & d.Theme_group.isin(["Motif", "Way to mate"])].groupby(["Theme_group", "Theme"])[["N", "Rating_sum"]].sum().reset_index()
    t["r"] = t.Rating_sum / t.N
    mo = t[t.Theme_group.eq("Motif") & t.N.gt(1000)]
    hard, common = list(mo.nlargest(14, "r").Theme), list(mo.nlargest(9, "N").Theme)
    mates = list(t[t.Theme_group.eq("Way to mate")].nlargest(12, "N").Theme)
    ops = list(d[d.Set_name.eq("Opening")].groupby("Opening").N.sum().nlargest(16).index)
    goal = d[d.Set_name.eq("Puzzle")].groupby("Goal")[["N", "Rating_sum"]].sum()
    goal = goal.Rating_sum / goal.N
    white = d[d.Set_name.eq("Opening") & d.Solver.eq("White")].groupby("Opening").N.sum() / d[d.Set_name.eq("Opening")].groupby("Opening").N.sum()
    # every number that is written on the pages
    assert (s(("Set_name", "Puzzle")), s(("Set_name", "Square"), ("Square", "f7"))) == (6217718, 203931)
    assert [round(goal[g]) for g in GOAL] == [1061, 1654, 1660 + (round(goal["Better position"]) - 1660)] and round(goal["Better position"]) == 1661
    assert hard[0] == "Castling" and common[0] == "Fork" and mates[0] == "Back rank mate"
    assert int(mo[mo.Theme.eq("Castling")].N.iloc[0]) == 2528 and int(mo[mo.Theme.eq("Fork")].N.iloc[0]) == 798143
    assert round(100 * s(("Set_name", "Mate in one"), ("Piece", "Queen")) / s(("Set_name", "Mate in one"))) == 61 and s(("Set_name", "Mate in one"), ("Piece", "King")) == 64
    assert white[ops].idxmax() == "King's Gambit Accepted" and round(100 * white["King's Gambit Accepted"]) == 69 and white[ops].idxmin() == "Russian Game" and round(100 * white["Russian Game"]) == 42
    return [
        dict(key="overview", tab="f7", title="f7 is the hot square", free=[
            [128, 600, 505, 116, text("There are 6,217,718 puzzles in all. In 203,931\nof them the solution starts with a move to f7,\nthe weak spot beside the black king. The bigger\nthe dot, the more first moves land there.", 15, ink=W)],
            [667, 23, 595, 600, dict(kind="bubble", cat="Square", m=["Column", "Row", "First moves"], series="Dot", title="", ranges=[[0.4, 8.6], [0.4, 8.6]], ink="#FFFFFF00", muted="#3A3A3A", filter=["Set_name", ["Square"]], axes=False, legend=False)],
            [684, 640, 280, 70, kpi("Puzzles", 28, muted="#3A3A3A")],
            [966, 640, 280, 70, kpi("Times played (bn)", 28, prec=1, muted="#3A3A3A")]]),
        dict(key="rating", tab="Hard", title="Easy and hard", free=[
            [130, 250, 470, 74, text("The rating works like the rating of a player. The average\nin all puzzles: checkmate 1,061, a winning advantage\n1,654, a better position 1,661.", 13, ink=W)],
            [128, 336, 716, 376, ch("columnChart", "Rating", "Puzzles", "Puzzles by rating and by what the solution wins", series="Goal", filter=["Goal", list(GOAL)], colors=["Goal", GOAL], years=[300, 3100], labels=False, ink=W, muted=W)],
            [872, 352, 390, 360, ch("clusteredColumnChart", "Moves_text", "Average rating", "Average rating by moves to find", filter=["Moves_text", MOVES], colors=["Moves_text", one(MOVES, ACID, W)], units=1, ink=W, muted=W)]]),
        dict(key="motifs", tab="Trick", title="The tricks", free=[
            [130, 126, 560, 588, ch("clusteredBarChart", "Theme", "Rating of the theme", "The fourteen hardest motifs: average rating", filter=["Theme", hard], colors=["Theme", one(hard, ACID, INK)], units=1)],
            [800, 312, 462, 396, ch("clusteredBarChart", "Theme", "Puzzles with the theme", "The nine most common: the fork leads", filter=["Theme", common], colors=["Theme", one(common, ACID, W)], units=1, ink=W, muted=W)]]),
        dict(key="mates", tab="Mate", title="Ways to give mate", free=[
            [180, 85, 550, 560, ch("donutChart", "Piece", "Mates in one", "", filter=["Piece", list(PIECE)], colors=["Piece", PIECE])],
            [858, 112, 400, 74, text("of all mates in one are given by the queen.\nThe ring shows which piece makes the last move.\nThe king does it only 64 times.", 13)],
            [858, 184, 400, 526, ch("clusteredBarChart", "Theme", "Puzzles with the theme", "The twelve most common named mates", filter=["Theme", mates], colors=["Theme", one(mates, ACID, INK)], units=1)]]),
        dict(key="openings", tab="Start", title="The openings they come from", free=[
            [130, 116, 720, 596, ch("hundredPercentStackedBarChart", "Opening", "Puzzles from the opening", "The side that finds the solution, in the 16 openings with the most puzzles", series="Solver", filter=["Opening", ops], colors=["Solver", {"White": W, "Black": INK}], sort=["m", "Puzzles from the opening", "Descending"], muted=INK)],
            [880, 346, 390, 366, ch("clusteredBarChart", "Opening", "Puzzles from the opening", "Puzzles from the eight most common", filter=["Opening", ops[:8]], colors=["Opening", one(ops, ACID, W)], units=1, ink=W, muted=W)]]),
    ]


P = {"ChessPuzzles": dict(OLD, csv="puzzles_op.csv", pages=pages, style="check_op", m=OLD["m"] + ["Column=AVERAGE({T}[Column_no])|0", "Row=AVERAGE({T}[Row_no])|0"])}
