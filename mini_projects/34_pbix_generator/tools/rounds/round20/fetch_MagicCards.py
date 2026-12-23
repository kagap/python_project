"""Round 20: the oracle cards of Scryfall, one row for each card. python fetch_MagicCards.py RAW_DIR (the address changes every day, so it is read from the API)."""
import json, sys, urllib.request
from pathlib import Path
H = {"User-Agent": "data-portfolio/1.0", "Accept": "application/json"}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=300)
out = Path(sys.argv[1]) / "MagicCards"; out.mkdir(parents=True, exist_ok=True)
url = json.load(get("https://api.scryfall.com/bulk-data/oracle-cards"))["jsonl_download_uri"]
(out / "cards.jsonl.gz").write_bytes(get(url).read())
