"""Round 20: Magic cards -> magic.csv. python -I prep_MagicCards.py RAW_DIR CLEAN_DIR. Names, colours, costs and types only: no pictures, no rules text, no prices."""
import gzip, json, math, re, sys
from collections import Counter
from pathlib import Path
import pandas as pd

raw, clean = Path(sys.argv[1]) / "MagicCards", Path(sys.argv[2])
SKIP = {"art_series", "token", "front_card", "planar", "vanguard", "scheme", "emblem", "double_faced_token"}
ORDER, NAME = "WUBRG", dict(W="White", U="Blue", B="Black", R="Red", G="Green")
NUM = {"White": 1, "Blue": 2, "Black": 3, "Red": 4, "Green": 5}
TYPES = ["Creature", "Land", "Planeswalker", "Battle", "Instant", "Sorcery", "Artifact", "Enchantment"]
AUX = {"Time Lord": "Time-Lord"}
rows, subs, keys = [], Counter(), Counter()
for line in gzip.open(raw / "cards.jsonl.gz", "rt", encoding="utf-8"):
    if not line.strip():
        continue
    c = json.loads(line)
    if c["layout"] in SKIP or c["legalities"]["vintage"] == "not_legal":
        continue
    ci = [x for x in ORDER if x in c["color_identity"]]
    colours = " + ".join(NAME[x] for x in ci) or "Colourless"
    group = f"{NUM[colours]} {colours}" if len(ci) == 1 else {0: "8 Colourless", 2: "6 Two colours"}.get(len(ci), "7 Three or more")
    face = (c.get("card_faces") or [c])[0]
    line1 = face.get("type_line") or c["type_line"].split(" // ")[0]
    left, _, right = line1.partition(" — ")
    kind = next((t for t in TYPES if t in left), "Other")
    p, t = (face.get(k, c.get(k)) for k in ("power", "toughness"))
    num = lambda v: int(v) if v is not None and re.fullmatch(r"-?\d+", str(v)) else None
    mv = int(c["cmc"])
    rows.append(dict(Set_name="Card", Card=c["name"].split(" // ")[0], Colours=colours, Colour_group=group, Colour_count=len(ci), Card_type=kind, Mana_value=mv, Mana_band=("7 or more" if mv >= 7 else str(mv)) if kind != "Land" else "Land",
                     Rarity={"common": "1 Common", "uncommon": "2 Uncommon", "rare": "3 Rare", "mythic": "4 Mythic"}.get(c["rarity"], "5 Special"), Power=num(p) if kind == "Creature" else None, Toughness=num(t) if kind == "Creature" else None,
                     Legendary="Legendary" if "Legendary" in left else "Not legendary", Artist=(c.get("artist") or face.get("artist") or "Not named").strip(), Word="", N=1))
    if kind == "Creature":
        for s in right.replace("Time Lord", "Time-Lord").split():
            subs[s.replace("-", " "), colours, group] += 1
        for k in set(c.get("keywords", [])):
            keys[k, colours, group] += 1
d = pd.DataFrame(rows).sort_values(["Colours", "Card"]).reset_index(drop=True)

# the wheel: a dot for every ten cards; the colours sit on a pentagon, a combination between its colours; a cluster is a sunflower spiral
ang = {c: math.radians(90 - 72 * i) for i, c in enumerate(NAME.values())}
pos = {}
for col, g in d.groupby("Colours"):
    p = col.split(" + ")
    if col == "Colourless":
        x, y = 0, -132
    else:
        x = sum(100 * math.cos(ang[c]) for c in p) / len(p); y = sum(100 * math.sin(ang[c]) for c in p) / len(p)
    for j, i in enumerate(g.index):
        k = j // 10
        r, a = 1.55 * math.sqrt(k + 0.4), k * 2.39996
        pos[i] = (f"{col} {k + 1}", round(x + r * math.cos(a), 2), round(y + r * math.sin(a), 2))
d["Dot"], d["Dot_x"], d["Dot_y"] = zip(*[pos[i] for i in d.index])
extra = [dict(Set_name=s, Card="", Colours=c, Colour_group=g, Word=w, N=n) for s, q in (("Word: creature type", subs), ("Word: ability", keys)) for (w, c, g), n in q.items()]
out = pd.concat([d, pd.DataFrame(extra)], ignore_index=True)
for c in ("Mana_value", "Power", "Toughness", "Colour_count"):
    out[c] = out[c].astype("Int64")
out.to_csv(clean / "magic.csv", index=False, encoding="utf-8")
print(len(d), len(out)); print(d.Colour_group.value_counts().sort_index()); print(d.Card_type.value_counts().to_dict()); print(d.Mana_band.value_counts().to_dict()); print(d.Artist.value_counts().head(15).to_dict())
print(d.Colours.value_counts().iloc[5:].to_dict()); print(d.Rarity.value_counts().to_dict(), d[d.Mana_value > 12].Card.head(12).tolist())
m = d[d.Colour_count == 1]; print(m.groupby("Colours").agg(mv=("Mana_value", "mean"), p=("Power", "mean"), t=("Toughness", "mean"))); cr = m[m.Card_type == "Creature"].groupby("Colours").size()
for w in ("Flying", "Haste", "Trample", "Lifelink", "Deathtouch", "Vigilance", "Reach", "Menace", "First strike", "Defender", "Flash", "Ward"):
    print(w, {c: round(100 * keys[w, c, f"{NUM[c]} {c}"] / cr[c], 1) for c in NUM})
s = Counter()
for (w, c, g), n in subs.items(): s[w] += n
print(s.most_common(30))
print(Counter({w: sum(n for (a, b, g), n in keys.items() if a == w) for w in {k[0] for k in keys}}).most_common(25))
