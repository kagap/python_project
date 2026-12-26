"""Round 23: honey bee colonies and honey of the USA (USDA NASS). python fetch_HoneyBeesUSA.py RAW_DIR
The Honey reports come from ESMIS; the quarterly colony tables from the DataHub copy of the NASS releases, checked against the release of 2026."""
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "HoneyBeesUSA"
RAW.mkdir(parents=True, exist_ok=True)
E, D = "https://esmis.nal.usda.gov", "https://datahub.io/core/us-honey-bee-colonies/_r/-/"


def get(u, tries=5):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=60).read()
        except Exception as e:
            print("retry", u[-60:], e, flush=True)
            time.sleep(4 * (i + 1))
    return b""


def save(job):
    u, f = job
    if not f.exists():
        b = get(u)
        if b:
            f.write_bytes(b)
    return f.name, f.stat().st_size if f.exists() else "FAILED"


jobs = [(D + "README.md", RAW / "README.md"), (D + "data/colonies-by-quarter.csv", RAW / "colonies.csv"), (D + "data/stressors-by-quarter.csv", RAW / "stressors.csv"), (E + "/sites/default/release-files/796006/hcny0726.txt", RAW / "hcny0726.txt")]
links = set()
with ThreadPoolExecutor(3) as ex:
    for page in ex.map(get, [f"{E}/publication/honey?page={p}" for p in range(4)]):
        links |= set(re.findall(r'href="([^"]*release-files[^"]*\.txt)"', page.decode("utf-8", "replace")))
    print(len(links), "honey reports")
    for r in ex.map(save, jobs + [(E + u if u.startswith("/") else u, RAW / u.rsplit("/", 1)[1]) for u in sorted(links)]):
        print(*r, flush=True)
