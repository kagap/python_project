"""Add to the counted puzzles the place of each square on the board (for a chart) and the mark of the hottest one: python prep_ChessPuzzles.py CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

c = Path(sys.argv[1])
d = pd.read_csv(c / "puzzles.csv", keep_default_na=False, dtype=str)
s = d.Set_name.eq("Square")
n = d[s].assign(N=d.N.astype(int)).groupby("Square").N.sum()
d["Column_no"] = d.Square.where(s, "").str[:1].map(lambda q: str(ord(q) - 96) if q else "")
d["Row_no"] = d.Square.where(s, "").str[1:]
d["Dot"] = ["" if not k else "1 Hottest square" if q == n.idxmax() else "2 Other square" for k, q in zip(s, d.Square)]
d.to_csv(c / "puzzles_op.csv", index=False)
print(len(d), n.idxmax(), n.max(), n.sum())
