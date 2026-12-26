"""Round 26: after gen.py: what the generator has no option for. An item of a free page may hold chart_size (points of the letters in the chart, 14 if not given) and fx = {object: {property: number, "#colour", True or "text"}}.
python finish_fx.py CLEAN_DIR C:/pbi_new NAME"""
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "round18")]


def lit(x):
    v = "true" if x is True else "false" if x is False else f"{x}D" if isinstance(x, (int, float)) else f"'{x}'"
    e = {"expr": {"Literal": {"Value": v}}}
    return {"solid": {"color": e}} if isinstance(x, str) and x.startswith("#") else e


def put(o, name, props):
    parts = o.setdefault(name, [])
    plain = [q for q in parts if "selector" not in q]
    if not plain:
        plain = [{"properties": {}}]
        parts.insert(0, plain[0])
    plain[0]["properties"].update({k: lit(v) for k, v in props.items()})


clean, out, name = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
pages = {p["tab"]: p["free"] for p in importlib.import_module(f"pages_{name}").P[name]["pages"](clean)}
for f in (out / name).rglob("page.json"):
    items = pages.get(json.loads(f.read_text(encoding="utf-8"))["displayName"])
    if not items:
        continue
    files = [(json.loads(v.read_text(encoding="utf-8")), v) for v in f.parent.glob("visuals/*/visual.json")]
    files = sorted((q for q in files if "visualLink" not in q[0]["visual"].get("visualContainerObjects", {})), key=lambda q: q[0]["position"]["z"])
    assert len(files) == len(items), (f, len(files), len(items))
    for (v, path), (*_, it) in zip(files, items):
        if it["kind"] in ("text", "kpi"):
            continue
        o = v["visual"].setdefault("objects", {})
        if v["visual"]["visualType"].endswith("Chart") or it["kind"] in ("treemap", "map", "bubble"):
            for part in ("labels", "categoryAxis", "valueAxis", "legend"):
                if part in o:
                    put(o, part, {"fontSize": it.get("chart_size", 14)})
        for part, props in it.get("fx", {}).items():
            put(v["visual"]["visualContainerObjects"] if part in ("padding", "spacing") else o, part, props)
        path.write_text(json.dumps(v, indent=2, ensure_ascii=False), encoding="utf-8")
print("finished", name)
