"""Round 21: the emoji files of Unicode, the names in CLDR and the page views of the emoji on Wikipedia. python fetch_EmojiWorld.py RAW_DIR"""
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "EmojiWorld"
RAW.mkdir(parents=True, exist_ok=True)


def get(u):
    for i in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:                                   # nobody opened this title
                return None
            wait = int(e.headers.get("Retry-After") or 0)
            print("retry", e.code, wait, u[-60:], flush=True)
            time.sleep(max(wait, 15 * (i + 1)))
        except OSError:
            time.sleep(5 * (i + 1))
    raise SystemExit("failed " + u)


if not (RAW / "tr51.html").exists():
    (RAW / "tr51.html").write_bytes(get("https://www.unicode.org/reports/tr51/"))
for f in ("emoji-test", "emoji-sequences", "emoji-zwj-sequences"):
    if not (RAW / f"{f}.txt").exists():
        (RAW / f"{f}.txt").write_bytes(get(f"https://www.unicode.org/Public/emoji/latest/{f}.txt"))
if not (RAW / "core.zip").exists():
    (RAW / "core.zip").write_bytes(get("https://www.unicode.org/Public/cldr/49/core.zip"))
titles = set()                                                  # the keycaps # and * are not valid titles
for line in (RAW / "emoji-test.txt").read_text(encoding="utf-8").splitlines():
    m = re.match(r"([0-9A-F ]+?)\s*; fully-qualified", line)
    if m and not re.search("1F3F[B-F]", m[1]):                   # without the skin tones
        e = "".join(chr(int(c, 16)) for c in m[1].split())
        titles |= {e, e.replace("\ufe0f", "")} if e[0] not in "#*" else set()
A = "https://en.wikipedia.org/w/api.php?"                          # the last 60 days, 50 titles at a time; redirects are not followed, so a title is the emoji itself


def views(ts):
    q, out = dict(action="query", prop="pageviews|info", format="json", formatversion=2, pvipdays=60, titles="|".join(ts)), {}
    more = {}
    while more is not None:
        d = json.loads(get(A + urllib.parse.urlencode(q | more)))
        for p in d["query"]["pages"]:
            o = out.setdefault(p["title"], {"missing": p.get("missing", False), "redirect": p.get("redirect", False), "views": {}})
            o["views"].update({k: v for k, v in p.get("pageviews", {}).items() if v is not None})
        more = d.get("continue")
        print(ts[0], len(out), sum(len(o["views"]) > 0 for o in out.values()), flush=True)
        time.sleep(6)
    return out


KEEP = RAW / "views60_parts.jsonl"                                # one line a block of 50 titles, so a second run goes on where the first one stopped
done = [json.loads(x) for x in KEEP.read_text(encoding="utf-8").splitlines()] if KEEP.exists() else []
ts, out = sorted(titles), {}
for d in done:
    out.update(d)
for i in range(50 * len(done), len(ts), 50):
    d = views(ts[i:i + 50])
    out.update(d)
    with KEEP.open("a", encoding="utf-8") as f:
        f.write(json.dumps(d) + "\n")
(RAW / "views60.json").write_text(json.dumps(out), encoding="utf-8")
print(len(titles), len(out), "titles,", sum(not o["missing"] for o in out.values()), "are pages,", sum(sum(o["views"].values()) for o in out.values()), "views")
