"""Round 23: after gen.py, for AncientPlaces and FamousPeople: what the generator has no option for. Bigger letters in the charts, square stones and smaller dots on the maps. python finish_art.py C:/pbi_new NAME"""
import json
import sys
from pathlib import Path

lit = lambda x: {"expr": {"Literal": {"Value": x}}}
name = sys.argv[2]
SIZE, TABLE = {"AncientPlaces": (14, 11), "FamousPeople": (14, 8.5)}[name]
MARK = {"AncientPlaces": ("-11L", "'square'"), "FamousPeople": ("-6L", "'circle'")}[name]
for f in (Path(sys.argv[1]) / name).rglob("visual.json"):
    v = json.loads(f.read_text(encoding="utf-8"))
    w = v.get("visual", {})
    kind, o = w.get("visualType"), w.get("objects", {})
    if kind == "scatterChart":
        o["bubbles"] = [{"properties": {"bubbleSize": lit(MARK[0]), "markerShape": lit(MARK[1]), "showSeries": lit("false")}}]
    elif kind == "tableEx" and len(w["query"]["queryState"]["Values"]["projections"]) > 5:          # the table of the page Details
        for part in ("values", "columnHeaders", "total"):
            o.setdefault(part, [{"properties": {}}])[0]["properties"]["fontSize"] = lit(f"{TABLE}D")
    elif kind and kind.endswith("Chart"):
        for part in ("labels", "categoryAxis", "valueAxis", "legend"):
            if part in o:
                o[part][0]["properties"]["fontSize"] = lit(f"{SIZE}D")
    else:
        continue
    w["objects"] = o
    f.write_text(json.dumps(v, indent=2, ensure_ascii=False), encoding="utf-8")
print("finished", name)
