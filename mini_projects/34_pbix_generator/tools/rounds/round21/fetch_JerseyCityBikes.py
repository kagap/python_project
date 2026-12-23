"""Round 21: all monthly trip files of the bike share in Jersey City and Hoboken. python fetch_JerseyCityBikes.py RAW_DIR
The files come from the bucket that https://citibikenyc.com/system-data links to; the licence is https://citibikenyc.com/data-sharing-policy."""
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "JerseyCityBikes"
RAW.mkdir(parents=True, exist_ok=True)
URL = "https://s3.amazonaws.com/tripdata/"


def get(u):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=180).read()
        except Exception as e:
            print("retry", u, e, flush=True)
            time.sleep(8 * (i + 1))
    raise SystemExit(f"failed: {u}")


def one(k):
    f = RAW / f"{re.search(r'JC-(\d{6})', k)[1]}.zip"
    if not f.exists():
        f.write_bytes(get(URL + urllib.parse.quote(k)))
    return f.stat().st_size


keys = [k for k in re.findall(r"<Key>([^<]+)</Key>", get(URL).decode()) if k.startswith("JC-")]
with ThreadPoolExecutor(3) as ex:
    size = list(ex.map(one, keys))
print(len(keys), "files", sum(size) // 10**6, "MB")
