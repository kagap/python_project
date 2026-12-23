"""Round 20: the puzzle database of Lichess (CC0, about 311 MB). python fetch_ChessPuzzles.py RAW_DIR"""
import shutil, sys, urllib.request
from pathlib import Path
out = Path(sys.argv[1]) / "ChessPuzzles"; out.mkdir(parents=True, exist_ok=True)
q = urllib.request.Request("https://database.lichess.org/lichess_db_puzzle.csv.zst", headers={"User-Agent": "data-portfolio/1.0"})
with urllib.request.urlopen(q, timeout=300) as r, open(out / "puzzles.csv.zst", "wb") as f:
    shutil.copyfileobj(r, f, 1 << 20)
