"""Round 25: build the projects. python gen.py CLEAN_DIR OUT_DIR [name ...] (no names: all, three at a time). The pages are data (see layout_spec in pbigen.py)."""
import importlib
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE.parents[2] / "pbigen.py"
CLEAN, OUT = Path(sys.argv[1]), sys.argv[2]
sys.path[:0] = [str(HERE), str(HERE.parent / "round18")]          # ch, ratio, heat, rank, wmap come from round 18
P = {}
for f in [HERE / f"pages_{n}.py" for n in sys.argv[3:]] or sorted(HERE.glob("pages_*.py")):          # one file per report, only the ones asked for
    P.update(importlib.import_module(f.stem).P)


def build(name):
    p = P[name]
    pages = Path(tempfile.mkdtemp(prefix="pages_")) / "pages.json"
    pages.write_text(json.dumps(p["pages"](CLEAN)), encoding="utf-8")
    a = [sys.executable, "-X", "utf8", str(TOOL), str(CLEAN / p["csv"]), "--name", name, "--title", p["title"], "--style", p["style"], "--layout", "spec", "--pages", str(pages), "--embed", "--only-custom", "--out", OUT, "--rows-name", p["rows"],
         "--about", p["about"], "--source", p["source"], "--dims", p["dims"]]
    a += ["--date", p["date"]] if p.get("date") else []
    for m in p["m"]:
        a += ["--measure", m]
    r = subprocess.run(a, capture_output=True, text=True, encoding="utf-8")
    return name, r.returncode, "\n".join(x for x in (r.stdout + r.stderr).splitlines() if any(k in x for k in ("wrote", "WARN", "rror", "measure name", "File")))


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(build, sys.argv[3:] or list(P)):
            print(*r)
