"""Round 20: the Lichess puzzles -> puzzles.csv, counted by rating, theme, opening and square. python -I prep_ChessPuzzles.py RAW_DIR CLEAN_DIR (pyarrow unpacks the .zst; about two minutes)"""
import re, sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path
import pandas as pd

PIECE = dict(p="Pawn", n="Knight", b="Bishop", r="Rook", q="Queen", k="King")
PHASE, GOAL = {"opening": "Opening", "middlegame": "Middlegame", "endgame": "Endgame"}, {"mate": "Checkmate", "crushing": "Winning", "advantage": "Better position", "equality": "Saving a draw"}


def at(fen, sq):
    """The piece on a square of a FEN."""
    row, x = fen.split(" ", 1)[0].split("/")[8 - int(sq[1])], ord(sq[0]) - 97
    for ch in row:
        if ch.isdigit():
            x -= int(ch)
            if x < 0:
                return ""
        else:
            if x == 0:
                return ch
            x -= 1
    return ""


def count(block):
    A = defaultdict(lambda: [0, 0, 0, 0])
    for line in block.decode("utf-8").split("\n"):
        f = line.rstrip("\r").split(",")
        if len(f) < 9 or f[0] == "PuzzleId":
            continue
        fen, mv, rating, pop, plays, themes, op = f[1], f[2].split(" "), int(f[3]), int(f[5]), int(f[6]), f[7].split(" "), f[9] if len(f) > 9 else ""
        side = "Black" if " w " in fen else "White"                        # the first move is the opponent's, the solver answers
        band, n = rating // 100 * 100, len(mv) // 2
        phase = next((PHASE[t] for t in themes if t in PHASE), "Not given"); goal = next((GOAL[t] for t in themes if t in GOAL), "Not given")
        a = mv[1]; pc = PIECE.get(at(fen, a[:2]).lower(), "?")
        keys = [("Puzzle", band, side, pc, min(n, 6), phase, goal, "", "", ""), ("Square", 0, side, pc, 0, "", goal, "", "", a[2:4])]
        if goal == "Checkmate" and n == 1:
            keys.append(("Mate in one", 0, side, pc, 0, "", goal, "", "", a[2:4]))
        keys += [("Theme", band, "", "", 0, "", "", t, "", "") for t in set(themes) if t]
        if op:
            keys.append(("Opening", band, side, "", 0, "", "", "", op.split(" ")[0], ""))
        for k in keys:
            v = A[k]; v[0] += 1; v[1] += rating; v[2] += pop; v[3] += plays
    return dict(A)


def blocks(path, size=24 << 20):
    import pyarrow as pa
    rest = b""
    with pa.CompressedInputStream(pa.OSFile(str(path)), "zstd") as s:
        while b := s.read(size):
            b = rest + b
            i = b.rfind(b"\n") + 1
            rest = b[i:]
            yield b[:i]
    if rest:
        yield rest


LEN = {"oneMove", "short", "long", "veryLong"}
FROM = {"master", "masterVsMaster", "superGM"}
WORDS = {"xRayAttack": "X-ray attack", "enPassant": "En passant", "queensideAttack": "Queenside attack", "kingsideAttack": "Kingside attack", "attackingF2F7": "Attacking f2 or f7", "superGM": "Super grandmaster game", "queenRookEndgame": "Queen and rook endgame", "swallowstailMate": "Swallow's tail mate",
         "doubleBishopMate": "Double bishop mate", "anastasiaMate": "Anastasia's mate", "bodenMate": "Boden's mate", "arabianMate": "Arabian mate", "dovetailMate": "Dovetail mate", "hookMate": "Hook mate", "morphysMate": "Morphy's mate", "pillsburysMate": "Pillsbury's mate", "backRankMate": "Back rank mate", "smotheredMate": "Smothered mate"}


def main():
    raw, clean = Path(sys.argv[1]) / "ChessPuzzles", Path(sys.argv[2])
    T = defaultdict(lambda: [0, 0, 0, 0])
    with Pool(6) as pool:
        for r in pool.imap_unordered(count, blocks(raw / "puzzles.csv.zst")):
            for k, v in r.items():
                w = T[k]
                for i in range(4):
                    w[i] += v[i]
    d = pd.DataFrame([(*k, *v) for k, v in T.items()], columns=["Set_name", "Rating", "Solver", "Piece", "Moves", "Phase", "Goal", "Theme_key", "Opening", "Square", "N", "Rating_sum", "Popularity_sum", "Plays_sum"])
    words = lambda t: WORDS.get(t) or re.sub(r"(?<=[a-z])(?=[A-Z0-9])", " ", t).capitalize()
    d["Theme"] = d.Theme_key.map(lambda t: words(t) if t else "")

    def group(t):
        if not t: return ""
        if re.fullmatch(r"mateIn\d", t) or t in LEN: return "Length"
        if t.endswith("Mate") or t in ("mate",): return "Way to mate" if t != "mate" else "Goal"
        if t in PHASE: return "Phase"
        if t in GOAL: return "Goal"
        if t.endswith("Endgame"): return "Endgame"
        if t in FROM: return "Players"
        return "Motif"
    d["Theme_group"] = d.Theme_key.map(group)
    top = d[d.Set_name.eq("Opening")].groupby("Opening").N.sum().nlargest(40).index
    d = d[~d.Set_name.eq("Opening") | d.Opening.isin(top)].copy()
    d["Opening"] = d.Opening.str.replace("_", " ").replace({"Kings Gambit Accepted": "King's Gambit Accepted", "Kings Gambit Declined": "King's Gambit Declined", "Queens Gambit Declined": "Queen's Gambit Declined", "Queens Gambit Accepted": "Queen's Gambit Accepted", "Queens Pawn Game": "Queen's Pawn Game", "Kings Pawn Game": "King's Pawn Game",
                    "Petrovs Defense": "Petrov's Defense", "Bishops Opening": "Bishop's Opening", "Kings Indian Defense": "King's Indian Defense", "Queens Indian Defense": "Queen's Indian Defense", "Kings Indian Attack": "King's Indian Attack", "Birds Opening": "Bird's Opening", "Alekhines Defense": "Alekhine's Defense", "Vant Kruijs Opening": "Van 't Kruijs Opening"})
    d["File"], d["Rank"] = d.Square.str[:1], d.Square.str[1:].map(lambda r: " " * int(r) + f"rank {r}" if r else "")          # the spaces in front put rank 8 on top
    d["Moves_text"] = d.Moves.map(lambda n: "" if n == 0 else "6 or more" if n == 6 else str(n))
    d["Rating_band"] = d.Rating.map(lambda r: "" if r == 0 else "1 Under 1000" if r < 1000 else "2 1000 to 1399" if r < 1400 else "3 1400 to 1799" if r < 1800 else "4 1800 to 2199" if r < 2200 else "5 2200 to 2599" if r < 2600 else "6 2600 or more")
    d["Rating"] = d.Rating.replace(0, pd.NA)
    d.drop(columns=["Moves"]).to_csv(clean / "puzzles.csv", index=False, encoding="utf-8")
    p = d[d.Set_name.eq("Puzzle")]; n = p.N.sum()
    print("rows", len(d), "puzzles", n, "plays", p.Plays_sum.sum(), "avg rating", p.Rating_sum.sum() / n, "popularity", p.Popularity_sum.sum() / n)
    for c in ("Solver", "Piece", "Moves_text", "Phase", "Goal", "Rating_band"):
        g = p.groupby(c)[["N", "Rating_sum"]].sum(); print(((g.N / n * 100).round(2)).to_dict(), (g.Rating_sum / g.N).round(0).to_dict())
    t = d[d.Set_name.eq("Theme")].groupby(["Theme_group", "Theme"])[["N", "Rating_sum", "Popularity_sum", "Plays_sum"]].sum(); t["r"] = (t.Rating_sum / t.N).round(0); t["pop"] = (t.Popularity_sum / t.N).round(1); print(t[["N", "r", "pop"]].to_string())
    o = d[d.Set_name.eq("Opening")].groupby("Opening")[["N", "Rating_sum"]].sum(); o["r"] = o.Rating_sum / o.N; o["w"] = d[d.Set_name.eq("Opening") & d.Solver.eq("White")].groupby("Opening").N.sum() / o.N; print(o.sort_values("N").round(2).to_string())
    for s in ("Square", "Mate in one"):
        q = d[d.Set_name.eq(s)]; print(s, q.N.sum(), q.groupby("Square").N.sum().nlargest(6).to_dict(), q.groupby("Piece").N.sum().to_dict()); print(q.pivot_table(index="Rank", columns="File", values="N", aggfunc="sum").to_string())
    print(p.groupby("Rating").N.sum().to_dict())


if __name__ == "__main__":
    main()
