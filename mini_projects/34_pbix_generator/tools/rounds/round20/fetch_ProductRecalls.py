"""Round 20: every recall of the US Consumer Product Safety Commission. python fetch_ProductRecalls.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

out = Path(sys.argv[1]) / "ProductRecalls"
out.mkdir(parents=True, exist_ok=True)
url = "https://www.saferproducts.gov/RestWebServices/Recall?format=json&RecallDateStart=1970-01-01"
with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300) as r:
    b = r.read()
(out / "recalls.json").write_bytes(b)
print(len(b))
