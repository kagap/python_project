"""Round 26: after gen.py: finish_fx.py, and the table of the page Details becomes a list of the seats, the newest first.
python finish_Astronauts.py CLEAN_DIR C:/pbi_new Astronauts"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from pbigen import dax_col, filter_config, fld_col, num, oid, proj, solid, tx  # noqa: E402,F401

subprocess.run([sys.executable, "-B", "-X", "utf8", str(HERE / "finish_fx.py"), *sys.argv[1:4]], check=True)
T = "Astronauts"
COLS = {"Year_no": ("Year", 90), "Person": ("Person", 400), "Country": ("Country", 230), "Mission": ("Mission", 250), "Ship": ("Ship", 240), "Job": ("Job of the traveller", 270), "Days": ("Days", 110)}
root = Path(sys.argv[2]) / sys.argv[3]
page = next(f for f in root.rglob("page.json") if json.loads(f.read_text(encoding="utf-8"))["displayName"] == "Details")
for f in page.parent.glob("visuals/*/visual.json"):
    v = json.loads(f.read_text(encoding="utf-8"))
    if v["visual"]["visualType"] != "tableEx":
        continue
    q = v["visual"]["query"]
    q["queryState"]["Values"]["projections"] = [{**proj(fld_col(T, c), T, c), "displayName": n} for c, (n, _) in COLS.items()]
    q["sortDefinition"] = {"sort": [{"field": fld_col(T, "Year_no"), "direction": "Descending"}]}
    o = v["visual"]["objects"]
    for part in ("columnHeaders", "values"):
        o[part][0]["properties"]["fontSize"] = num(14)
    o["columnWidth"] = [{"properties": {"value": num(w)}, "selector": {"metadata": f"{T}.{c}"}} for c, (_, w) in COLS.items()]
    o["total"] = [{"properties": {"totals": {"expr": {"Literal": {"Value": "false"}}}}}]
    v["filterConfig"] = filter_config(T, "Part", ["Seat"], "details", "seats")
    v["visual"]["visualContainerObjects"]["title"][0]["properties"]["text"] = tx("Seats, the newest first. Passengers and crew of short hops are not named, so equal rows are one row")
    f.write_text(json.dumps(v, indent=2, ensure_ascii=False), encoding="utf-8")
print("table of Details done")
