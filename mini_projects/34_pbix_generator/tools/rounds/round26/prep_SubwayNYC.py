"""Round 26: one more column for the subway data: Stop = the name of the station short enough for an axis, still different for every station.
python prep_SubwayNYC.py CLEAN_DIR (reads subway.csv, writes subway_short.csv)"""
import sys
from pathlib import Path

import pandas as pd

SHORT = {"Times Sq-42 St/Port Authority Bus Terminal": "Times Sq / Port Authority", "Jackson Hts-Roosevelt Av/74 St-Broadway": "Jackson Hts-Roosevelt Av", "Chambers St/WTC/Park Place/Cortlandt St": "Chambers St / WTC"}
c = Path(sys.argv[1])
d = pd.read_csv(c / "subway.csv", dtype=str, keep_default_na=False)
s = pd.Series(d.Station.unique())
base = s.str.replace(r" \([^()]*\)$", "", regex=True).replace(SHORT)
stop = base.where(~base.duplicated(False), base + s.str.extract(r"( \([^()]*\))$")[0].fillna(""))
assert stop.is_unique
d["Stop"] = d.Station.map(dict(zip(s, stop)))
d.to_csv(c / "subway_short.csv", index=False)
print(len(d), stop.str.len().max())
