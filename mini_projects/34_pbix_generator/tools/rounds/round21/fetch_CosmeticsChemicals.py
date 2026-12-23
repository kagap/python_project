"""Round 21: Chemicals in Cosmetics (California Safe Cosmetics Program). python fetch_CosmeticsChemicals.py RAW_DIR"""
import json
import sys
import time
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "CosmeticsChemicals"
RAW.mkdir(parents=True, exist_ok=True)


class Plain(urllib.request.HTTPRedirectHandler):
    """The portal redirects to a signed link with ":443" in it; urllib would send the port in the Host header, which is signed without it, and get 403."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, newurl.replace(":443/", "/", 1))


urllib.request.install_opener(urllib.request.build_opener(Plain))


def get(u):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read()
        except Exception as e:
            print("retry", u, e, flush=True)
            time.sleep(5 * (i + 1))
    raise SystemExit("failed " + u)


b = get("https://data.ca.gov/api/3/action/package_show?id=chemicals-in-cosmetics")
(RAW / "dataset.json").write_bytes(b)
for r in json.loads(b)["result"]["resources"]:
    if r["format"] in ("CSV", "PDF", "XLSX"):
        c = get(r["url"])
        (RAW / r["url"].rsplit("/", 1)[1]).write_bytes(c)
        print(r["name"], len(c), flush=True)
