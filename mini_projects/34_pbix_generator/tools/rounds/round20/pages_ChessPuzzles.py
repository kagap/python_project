"""Round 20: the chess puzzles of Lichess."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

PC = {"Queen": "#E8436E", "Rook": "#2EA8DF", "Knight": "#22B07D", "Pawn": "#F59E0B", "Bishop": "#6C63FF", "King": "#C44DDB"}
GO = {"Winning": "#2EA8DF", "Checkmate": "#E8436E", "Better position": "#22B07D", "Saving a draw": "#F59E0B", "Not given": "#94A3B8"}
PH = {"Opening": "#F59E0B", "Middlegame": "#22B07D", "Endgame": "#6C63FF"}
SIDE = {"White": "#E07B00", "Black": "#3B3561"}
RAIN = ["#E8436E", "#FF7A3D", "#F59E0B", "#A3B815", "#22B07D", "#0E9AA7", "#2EA8DF", "#4B7BEC", "#6C63FF", "#9B51E0", "#C44DDB", "#F368B0"]
many = lambda names: {n: RAIN[i % 12] for i, n in enumerate(names)}


def pages(clean):
    d = pd.read_csv(clean / "puzzles.csv", keep_default_na=False)
    t = d[d.Set_name.eq("Theme")].groupby(["Theme_group", "Theme"])[["N", "Rating_sum"]].sum().reset_index()
    t["r"] = t.Rating_sum / t.N
    mo = t[t.Theme_group.eq("Motif")].sort_values("N", ascending=False)
    top, hard = list(mo.Theme[:16]), list(mo[mo.N > 1000].sort_values("r", ascending=False).Theme[:16])
    mates = list(t[t.Theme_group.eq("Way to mate")].sort_values("N", ascending=False).Theme[:12])
    ops = list(d[d.Set_name.eq("Opening")].groupby("Opening").N.sum().nlargest(16).index)
    return [
        dict(key="overview", tab="Hot squares", kpi=["Puzzles", "Times played (bn)", "Average rating", "Checkmate share", "Endgame share"], prec=["Times played (bn)", "Checkmate share", "Endgame share"], rows=[
            [1, [[1.35, heat("Rank", "File", "First moves (thousands)", "Where the first move of the solution lands, in thousands: f7 is the hottest", [8, 8], first=80, size=15, filter=["Set_name", ["Square"]])],
                 [1, [ch("clusteredBarChart", "Piece", "Puzzles", "The piece that makes the first move", filter=["Set_name", ["Puzzle"]], colors=["Piece", PC], units=1), ch("clusteredBarChart", "Goal", "Puzzles", "What the solution wins", filter=["Goal", list(GO)], colors=["Goal", GO], units=1)]]]]]),
        dict(key="rating", tab="Difficulty", title="Easy and hard", rows=[
            [1.2, [[1, ch("columnChart", "Rating", "Puzzles", "Puzzles by rating: mates are easy, small gains are hard", series="Goal", filter=["Goal", list(GO)], colors=["Goal", GO], years=[300, 3100], labels=False)]]],
            [1, [[1, ch("clusteredColumnChart", "Moves_text", "Average rating", "Average rating by moves to find", filter=["Moves_text", ["1", "2", "3", "4", "5", "6 or more"]], colors=["Moves_text", many(["1", "2", "3", "4", "5", "6 or more"])], units=1)], [1, ch("clusteredColumnChart", "Piece", "Average rating", "A king move is the hardest to see", filter=["Piece", list(PC)], colors=["Piece", PC])], [0.8, ch("clusteredColumnChart", "Phase", "Average rating", "By phase of the game", filter=["Phase", list(PH)], colors=["Phase", PH])]]]]),
        dict(key="motifs", tab="Motifs", title="The tricks", rows=[
            [1, [[1, ch("clusteredBarChart", "Theme", "Puzzles with the theme", "The sixteen most common motifs", filter=["Theme", top], colors=["Theme", many(top)], units=1)], [1, ch("clusteredBarChart", "Theme", "Rating of the theme", "The sixteen hardest motifs by average rating", filter=["Theme", hard], colors=["Theme", many(hard)], units=1)]]]]),
        dict(key="mates", tab="Mates", title="Ways to give mate", rows=[
            [1, [[1.35, heat("Rank", "File", "Mates in one (thousands)", "Mate in one: the square where the move lands, in thousands", [8, 8], first=100, size=16, filter=["Set_name", ["Mate in one"]])],
                 [1, [ch("clusteredBarChart", "Theme", "Puzzles with the theme", "The twelve most common named mates", filter=["Theme", mates], colors=["Theme", many(mates)], units=1), ch("clusteredBarChart", "Piece", "Mates in one", "The queen gives six in ten mates in one", filter=["Set_name", ["Mate in one"]], colors=["Piece", PC], units=1)]]]]]),
        dict(key="openings", tab="Openings", title="The openings they come from", rows=[
            [1, [[1, ch("hundredPercentStackedBarChart", "Opening", "Puzzles from the opening", "Who has the winning move, White or Black, in the 16 most common", series="Solver", filter=["Opening", ops], colors=["Solver", SIDE])], [1.1, rank(["Opening"], ["Puzzles from the opening", "Rating of the opening", "White has the move"], "Puzzles from the opening", "Forty openings with the most puzzles", filter=["Set_name", ["Opening"]])]]]]),
    ]


on = lambda col, s: f'CALCULATE(SUM({{T}}[{col}]), KEEPFILTERS({{T}}[Set_name] = "{s}"))'
avg = lambda s: f'DIVIDE({on("Rating_sum", s)}, {on("N", s)})|#,0'
part = lambda c, v: f'DIVIDE(CALCULATE(SUM({{T}}[N]), KEEPFILTERS({{T}}[Set_name] = "Puzzle"), KEEPFILTERS({{T}}[{c}] = "{v}")), {on("N", "Puzzle")})|0.0%'
P = {"ChessPuzzles": dict(csv="puzzles.csv", pages=pages, title="Six million chess puzzles, and f7 is the hot square", style="endgame", rows="Count rows", dims="Set_name,Rating_band,Piece,Solver,Goal,Phase,Moves_text,Theme_group,Theme,Opening,Square",
    about="All 6,217,718 puzzles in the open database of Lichess, the free chess server. The puzzles are made by a computer from positions in real games, so they show where players of the site go wrong, not chess at its best. In a puzzle the opponent makes the first move and the solver answers; first move here means the first move of the solver. The rating of a puzzle works like the rating of a player: it goes up when people fail and down when they solve it, so it depends on who tries it. Times played is the number of attempts, successful or not. The report counts, it does not hold the positions: the data was added up by rating, piece, theme, opening and square before it was loaded, so the filters of one group do not cut the charts of another. The themes are tags of Lichess set by a program and by votes of players; a puzzle can have many, so they add up to more than all puzzles. The opening is known only for puzzles from an early part of the game, and only the forty most common are kept. Castling counts as a move of the king. On the board White starts at the bottom (ranks 1 and 2) and Black at the top.",
    source="Lichess puzzle database (database.lichess.org, lichess_db_puzzle.csv.zst), released into the public domain under Creative Commons CC0, retrieved on 23 December 2026. Prepared: counted by rating, theme, opening and square; the piece that moves was read from the position of each puzzle.",
    m=["Puzzles=" + on("N", "Puzzle") + "|#,0", "Times played (bn)=DIVIDE(" + on("Plays_sum", "Puzzle") + ", 1000000000)|0.0", "Average rating=" + avg("Puzzle"), "Checkmate share=" + part("Goal", "Checkmate"), "Endgame share=" + part("Phase", "Endgame"),
       "First moves=" + on("N", "Square") + "|#,0", "Mates in one=" + on("N", "Mate in one") + "|#,0", "First moves (thousands)=DIVIDE(" + on("N", "Square") + ", 1000)|#,0", "Mates in one (thousands)=DIVIDE(" + on("N", "Mate in one") + ", 1000)|#,0", "Puzzles with the theme=" + on("N", "Theme") + "|#,0", "Rating of the theme=" + avg("Theme"), "Puzzles from the opening=" + on("N", "Opening") + "|#,0", "Rating of the opening=" + avg("Opening"),
       'White has the move=DIVIDE(CALCULATE(SUM({T}[N]), KEEPFILTERS({T}[Set_name] = "Opening"), KEEPFILTERS({T}[Solver] = "White")), ' + on("N", "Opening") + ")|0.0%"])}
