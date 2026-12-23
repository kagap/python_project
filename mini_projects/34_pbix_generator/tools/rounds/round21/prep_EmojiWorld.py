"""Round 21: the clean table of the emoji. python -I prep_EmojiWorld.py RAW_DIR CLEAN_DIR"""
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "EmojiWorld", Path(sys.argv[2])
html = (RAW / "tr51.html").read_text(encoding="utf-8")
txt = re.sub(r"\|+", "|", re.sub(r"\s*<[^>]*>\s*", "|", html))
DATE = {e: d for d, e in re.findall(r"\|(20\d\d-\d\d-\d\d)\|Unicode [\d.]+\|(E[\d.]+)\|", txt)}          # table "Emoji Versions" of the standard
print(DATE)
rows, grp, sub = [], "", ""
for line in (RAW / "emoji-test.txt").read_text(encoding="utf-8").splitlines():
    if line.startswith("# group:"):
        grp = line[9:].strip()
    elif line.startswith("# subgroup:"):
        sub = line[12:].strip()
    elif m := re.match(r"([0-9A-F ]+?)\s*; fully-qualified\s*# \S+ (E[\d.]+) (.+)", line):
        rows.append((m[1], grp, sub, m[2], m[3]))
t = pd.DataFrame(rows, columns=["Code", "Emoji_group", "Subgroup", "Version", "Name"])
cps = t.Code.str.split()
t["Emoji"] = cps.map(lambda v: "".join(chr(int(c, 16)) for c in v))
TONE = {"1F3FB": "1 Light", "1F3FC": "2 Medium-light", "1F3FD": "3 Medium", "1F3FE": "4 Medium-dark", "1F3FF": "5 Dark"}
tones = cps.map(lambda v: [TONE[c] for c in v if c in TONE])
t["Skin_tone"] = tones.map(lambda v: "No skin tone" if not v else v[0] if len(set(v)) == 1 else "6 Two different tones")
t["Form"] = np.where(tones.str.len().gt(0), "With a skin tone", "Basic form")
t["Codes_n"] = cps.str.len()
t["Built"] = np.select([t.Emoji_group.eq("Flags") & cps.str[0].str.startswith("1F1"), cps.map(lambda v: "200D" in v), tones.str.len().gt(0), cps.map(lambda v: "20E3" in v or "E007F" in v)], ["Two letters make a flag", "Several joined into one", "One with a skin tone", "Keycap or region flag"], "A single character")
t["Year_added"] = t.Version.map(lambda v: int(DATE[v][:4]))
ver = t.Version.str[1:]
t["Version"] = "Emoji " + ver

# ---- names and keywords in CLDR
z = zipfile.ZipFile(RAW / "core.zip")
LANG = {"en": "Name_English", "pl": "Name_Polish", "de": "Name_German", "es": "Name_Spanish", "fr": "Name_French"}


def cldr(lang):
    name, words = {}, {}
    for d in ("annotations", "annotationsDerived"):
        for e in ET.fromstring(z.read(f"common/{d}/{lang}.xml")).iter("annotation"):
            (name if e.get("type") == "tts" else words)[e.get("cp")] = e.text
    return name, words


bare = t.Emoji.str.replace("\ufe0f", "")
for k, col in LANG.items():
    name, words = cldr(k)
    t[col] = bare.map(name).fillna(t.Emoji.map(name))
    if k == "en":
        t["kw"] = bare.map(words).fillna(t.Emoji.map(words))
print("no name", {c: int(t[c].isna().sum()) for c in LANG.values()}, "no keywords", int(t.kw.isna().sum()))
t["Keywords_n"] = t.kw.map(lambda v: len(v.split(" | ")) if isinstance(v, str) else 0)

# ---- the title page of each emoji on the English Wikipedia
v = json.loads((RAW / "views60.json").read_text(encoding="utf-8")) if (RAW / "views60.json").exists() else {}
if not v:
    for x in (RAW / "views60_parts.jsonl").read_text(encoding="utf-8").splitlines():
        v.update(json.loads(x))
days = sorted({d for o in v.values() for d in o["views"]})
print("days", days[:1], days[-1:], len(days), "titles", len(v))
total = {k: sum(o["views"].values()) for k, o in v.items()}
base = t.Form.eq("Basic form")
both = [{e, b} for e, b in zip(t.Emoji, bare)]
t["Lookups_n"] = [sum(total.get(x, 0) for x in s) if b else 0 for s, b in zip(both, base)]
t["Has_page"] = [any(x in v and not v[x]["missing"] for x in s) for s in both]

# ---- a smiley drawn with one dot for every basic form: rings from the centre outwards, with holes for the eyes and the mouth
n = int(base.sum())


def free(x, y):
    eye = any(((x - a) / 0.105) ** 2 + ((y - 0.30) / 0.17) ** 2 < 1 for a in (-0.34, 0.34))
    r = math.hypot(x, y + 0.02)
    mouth = y < -0.12 and 0.50 < r < 0.68
    return not (eye or mouth)


def dots(step):
    out, k = [], 0
    while (r := k * step) <= 1:
        m = max(1, round(2 * math.pi * r / step))
        out += [(r * math.cos(a), r * math.sin(a)) for a in (2 * math.pi * i / m for i in range(m)) if free(r * math.cos(a), r * math.sin(a))]
        k += 1
    return out


step = next(s for s in np.arange(0.06, 0.02, -0.00005) if len(dots(s)) >= n)
P = sorted(dots(step), key=lambda p: -math.hypot(*p))[:n]
P.sort(key=lambda p: (math.pi / 2 - math.atan2(p[1], p[0])) % (2 * math.pi))                    # clockwise from the top, so a group is a slice
t.loc[base, "Dot_x"], t.loc[base, "Dot_y"] = [round(p[0] * 100, 2) for p in P], [round(p[1] * 100, 2) for p in P]
t["Label"] = t.Emoji + "  " + t.Name
t["Part"] = "Emoji"
w = t[base].assign(Word=t.kw.str.split(" | ", regex=False)).explode("Word")
w = w[w.Word.notna()].groupby(["Word", "Emoji_group"], as_index=False).size().rename(columns={"size": "Word_n"})
w["Part"] = "Word"
w = w[w.groupby("Word").Word_n.transform("sum").ge(3)]
out = pd.concat([t.drop(columns=["kw", "Code"]), w])
for c in ("Emoji", "Label", "Subgroup", "Version", "Name", "Skin_tone", "Form", "Built", "Word", *LANG.values()):
    out[c] = out[c].fillna("(none)")
for c in ("Codes_n", "Year_added", "Keywords_n", "Lookups_n", "Word_n"):
    out[c] = out[c].astype("Int64")
out = out.rename(columns={"Emoji": "Picture"})
out.to_csv(CLEAN / "emoji.csv", index=False)
b = t[base]
print(len(t), n, step)
for g in ("Emoji_group", "Form", "Built", "Skin_tone", "Codes_n", "Year_added"):
    print(g, t[g].value_counts().sort_index().to_dict(), "\n    basic", b[g].value_counts().sort_index().to_dict())
print(pd.crosstab(b.Year_added, b.Emoji_group).to_string())
print(b.groupby("Emoji_group").Keywords_n.mean().round(1).to_dict(), b.nlargest(8, "Keywords_n")[["Label", "Keywords_n"]].values.tolist())
print(w.groupby("Word").Word_n.sum().nlargest(50).to_dict())
print(b.nlargest(30, "Lookups_n")[["Label", "Lookups_n"]].values.tolist(), b.Lookups_n.sum(), b.Has_page.sum(), b[b.Lookups_n.eq(0)].shape)
print(b.groupby("Emoji_group").Lookups_n.agg(["sum", "median", "mean"]).round(1), b.groupby("Year_added").Lookups_n.agg(["sum", "median"]))
print(t.nlargest(5, "Codes_n")[["Label", "Codes_n"]].values.tolist(), t[t.Year_added.eq(2026) & base].Label.tolist(), t.Subgroup.nunique())
