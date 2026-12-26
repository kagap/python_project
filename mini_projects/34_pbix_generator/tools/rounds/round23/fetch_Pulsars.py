"""Round 23: the ATNF Pulsar Catalogue: the database file and one query of the public form for the derived values. python fetch_Pulsars.py RAW_DIR"""
import io
import re
import sys
import tarfile
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "Pulsars"
RAW.mkdir(parents=True, exist_ok=True)
B = "https://www.atnf.csiro.au/research/pulsar/psrcat/"
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
t = tarfile.open(fileobj=io.BytesIO(get(B + "downloads/psrcat_pkg.tar.gz")))
(RAW / "psrcat.db").write_bytes(t.extractfile("psrcat_tar/psrcat.db").read())
COLS = "JName Gl Gb P0 P1 Dist ZZ XX YY Assoc Survey Date Type Binary BinComp Age Bsurf Edot".split()
q = [("version", "2.9.0")] + [(c, c) for c in COLS] + [("startUserDefined", "true"), ("sort_attr", "jname"), ("sort_order", "asc"), ("condition", ""), ("pulsar_names", ""), ("ephemeris", "short"), ("submit_ephemeris", ""), ("coords_unit", "raj/decj"), ("radius", ""), ("coords_1", ""), ("coords_2", ""),
     ("style", "Long csv without errors"), ("no_value", "*"), ("fsize", "3"), ("x_axis", ""), ("y_axis", ""), ("state", "query"), ("table_bottom.x", "40"), ("table_bottom.y", "10")]
h = get(B + "proc_form.php?" + urllib.parse.urlencode(q)).decode("utf-8", "replace")
pre = re.findall(r"<pre>(.*?)</pre>", h, re.S)
(RAW / "query.csv").write_text(re.sub(r"<[^>]*>", "", max(pre, key=len) if pre else h), encoding="utf-8")
print(len(h), len(pre))
