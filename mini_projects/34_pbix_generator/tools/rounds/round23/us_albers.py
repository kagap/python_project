"""Albers map of the lower 48 states for the wind and solar reports: the projection, and (run as a script) the outlines of the states from the Census Bureau file.
python us_albers.py cb_2023_us_state_20m.zip"""
import json
import math
import re
import sys
import zipfile
from pathlib import Path

R, P0, L0, P1, P2 = 6371.0, *(math.radians(v) for v in (37.5, -96, 29.5, 45.5))
N = (math.sin(P1) + math.sin(P2)) / 2
C = math.cos(P1) ** 2 + 2 * N * math.sin(P1)
RHO0 = R * math.sqrt(C - 2 * N * math.sin(P0)) / N
OUT = Path(__file__).resolve().parents[3] / "styles" / "us_states_albers.json"


def xy(lon, lat):
    """Kilometres east and north of 96 W, 37.5 N."""
    rho = R * math.sqrt(C - 2 * N * math.sin(math.radians(lat))) / N
    th = N * (math.radians(lon) - L0)
    return rho * math.sin(th), RHO0 - rho * math.cos(th)


if __name__ == "__main__":
    z = zipfile.ZipFile(sys.argv[1])
    kml = z.read(next(n for n in z.namelist() if n.endswith(".kml"))).decode("utf-8")
    rings = {}
    for pm in kml.split("<Placemark")[1:]:
        st = re.search(r'name="STUSPS">([A-Z]{2})<', pm).group(1)
        if st in ("AK", "HI", "PR"):
            continue
        for c in re.findall(r"<outerBoundaryIs>.*?<coordinates>(.*?)</coordinates>", pm, re.S):
            pts = [tuple(map(float, q.split(",")[:2])) for q in c.split()]
            rings.setdefault(st, []).append([[round(v, 1) for v in xy(*p)] for p in pts])
    OUT.write_text(json.dumps(rings, separators=(",", ":")), encoding="utf-8")
    a = [p for r in rings.values() for q in r for p in q]
    print(len(rings), len(a), min(p[0] for p in a), max(p[0] for p in a), min(p[1] for p in a), max(p[1] for p in a))
