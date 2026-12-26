"""Round 22: the ozone hole day by day (NASA Ozone Watch) and the gases that make it (NOAA GML). python fetch_OzoneHole.py RAW_DIR"""
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "OzoneHole"
RAW.mkdir(parents=True, exist_ok=True)
N = "https://ozonewatch.gsfc.nasa.gov/meteorology/figures/ozone/"
F = [(f"{k}_{y}.txt", f"{N}{k}_{y}_toms+omi+omps.txt") for y in range(1979, 2027) for k in ("to3areas", "to3mins", "omds")]
F += [(f"to3latbnds_{m}.txt", f"{N}to3latbnds_{m}_toms+omi+omps.txt") for m in ["annual"] + [f"{i:02d}" for i in range(1, 13)]]
F += [("annual_data.html", "https://ozonewatch.gsfc.nasa.gov/statistics/annual_data.html")]
G = "https://gml.noaa.gov/aftp/data/hats/"
F += [("odgi.html", "https://gml.noaa.gov/odgi/")] + [(f"{g}.txt", f"{G}{p}") for g, p in (("f11", "cfcs/cfc11/combined/HATS_global_F11.txt"), ("f12", "cfcs/cfc12/combined/HATS_global_F12.txt"), ("f113", "cfcs/cfc113/combined/HATS_global_F113.txt"))]


def one(a):
    n, u = a
    for i in range(3):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=60).read()
            (RAW / n).write_bytes(b)
            return
        except urllib.error.HTTPError as e:
            if e.code == 404:
                print("404", u, flush=True)
                return
            print(n, e, flush=True)
        except Exception as e:
            print(n, e, flush=True)
        time.sleep(4 * (i + 1))


t = time.time()
with ThreadPoolExecutor(3) as ex:
    list(ex.map(one, F))
print(len(list(RAW.iterdir())), "files", round(time.time() - t), "s")
