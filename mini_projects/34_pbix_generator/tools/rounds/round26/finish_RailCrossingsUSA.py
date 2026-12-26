"""Round 26: after gen.py, bigger letters in the charts of RailCrossingsUSA (the generator has no option for it). python finish_RailCrossingsUSA.py C:/pbi_new"""
import json
import sys
from pathlib import Path

n = 0
for f in (Path(sys.argv[1]) / "RailCrossingsUSA").rglob("visual.json"):
    v = json.loads(f.read_text(encoding="utf-8")); w = v.get("visual", {})
    if not w.get("visualType", "").endswith("Chart"):
        continue
    o = w.setdefault("objects", {})
    small = v["position"]["width"] < 320 or v["position"]["height"] < 240          # the small plates
    for part in ("labels", "categoryAxis", "legend"):
        if part in o:
            o[part][0].setdefault("properties", {})["fontSize"] = {"expr": {"Literal": {"Value": "10D" if small else "12D"}}}
    f.write_text(json.dumps(v, indent=2, ensure_ascii=False), encoding="utf-8"); n += 1
print("finished", n)
