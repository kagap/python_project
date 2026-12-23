"""Round 20: named features of planets, moons and small bodies. python -I prep_PlanetNames.py RAW_DIR CLEAN_DIR"""
import re
import struct
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

raw, clean = Path(sys.argv[1]) / "PlanetNames" / "zip", Path(sys.argv[2])


def dbf(b):
    n, head, size = struct.unpack("<IHH", b[4:12])
    f, p = [], 32
    while b[p] != 13:
        f.append((b[p:p + 11].split(b"\0")[0].decode(), b[p + 16]))
        p += 32
    out = []
    for i in range(n):
        q = head + i * size
        if b[q:q + 1] == b"*":
            continue
        q, r = q + 1, {}
        for name, w in f:
            r[name] = b[q:q + w].decode("utf-8", "replace").replace("\0", "").strip()
            q += w
        out.append(r)
    return out


rows = []
for z in sorted(raw.glob("*.zip")):
    f = zipfile.ZipFile(z)
    for r in dbf(f.read([n for n in f.namelist() if n.lower().endswith(".dbf")][0])):
        rows.append(dict(r, body=z.name.split("_nomen")[0]))
d = pd.DataFrame(rows)
d = d[~d.link.duplicated() & (d.type != "Satellite Feature")].reset_index(drop=True)          # 12 features are listed twice; lettered craters (Hevelius B) carry no name of their own
THEME = [
    ("Older map names", r"albedo (feature|name)|from albedo|classical (albedo )?feature|classical name"),
    ("Nearby features", r"named (for|from) (a |the )?nearby|nearby crater"),
    ("Epics and fiction", r"charlemagne|saracen|aene|argonaut|arthur\b(?! [a-z]\.)|roland|baligant|rutulian|trojan|troy\b|macbeth|all.s well|king charles|lancelot|round table|\bdune\b|tolkien|fiction|novel[s ]|fantasy|character|asimov|lewis carroll|star trek|star wars|middle.earth|in .*(play|tale of|tragedy|opera|nights)|shakespeare|decameron|chanson|arthurian|legend of|malory|childe|captain nemo|aeneid|odyssey|iliad"),
    ("Gods and myths", r"god(dess)?(es|s)?\b|(mother|father|daughter|son|brother|wife|sister|queen|maiden|king|mistress|lord) of\b|earth mother|maiden|heroine|deit|myth|spirit|\bhero|nymph|titan|giant|demon|creator|creation|underworld|saga|legend|epic|folklore|tale|warrior|sibyl|amazon|ancestor|personification|bird|serpent|monster|\bio\b|zeus|europa|festival|ritual|witch|fairy|vestal|sorcer|shaman|sun\b|thunder|enchant|mermaid|water maiden|harvest|fertility|prophet|patron"),
    ("Towns", r"\b(town|city|village|port\b|capital|settlement|spa\b|suburb|railway)"),
    ("First names", r"(first|female|male|form of|given|masculine|feminine) .*name|first name"),
    ("Astronauts and explorers", r"astronaut|cosmonaut|explorer|navigator|\bship\b|vessel|expedition|aviat|pilot|apollo|landing|rocket|traveler|spacecraft|voyage|mission|lander|rover"),
    ("Artists and writers", r"poet|writer|author|painter|composer|sculptor|artist|novelist|playwright|dramatist|singer|actress|actor|dancer|musician|architect|photograph|pianist|calligraph|printmaker|choreograph|engraver|ballerina|journalist|film|essayist|ceramic|potter|storyteller|designer|violin|literature"),
    ("Scientists and scholars", r"astronom|physicist|mathematic|chemist|geolog|biolog|botan|scientist|engineer|geograph|philosoph|inventor|physician|doctor|optic|geophys|astrophys|geodes|naturalist|surgeon|research|nobel|meteorolog|professor|mineralog|anatom|cartograph|selenograph|historian|zoolog|psycho|linguist|educator|nurse|econom|scholar|physiolog|anthropolog|archaeolog|agronom|crystallograph|seismolog|patholog|geochem|instrument|telescope|observ|cosmolog|teacher|astrolog|entomolog|planetary|led |crater studies|led the|mechanic"),
    ("Places and nature on Earth", r"river|lake|island|sea\b|bay|mountain|region|desert|gulf|valley|fjord|site|earth|crater in|impact|volcan|cave|coal|gem|mine|ocean|strait|peninsula|province|area|forest|spring|plain|wind|channel|reef|lagoon|pan\b|state|country|loch|dam\b|dune field|hill"),
]
THEME = [(k, re.compile(r, re.I)) for k, r in THEME]
BODY = {"DONALDJOHANSON": "Donaldjohanson"}
WORLDS = {"MOON": "Moon", "MARS": "Mars", "VENUS": "Venus", "MERCURY": "Mercury", "IO": "Moons of Jupiter", "GANYMEDE": "Moons of Jupiter", "CALLISTO": "Moons of Jupiter", "EUROPA": "Moons of Jupiter", "AMALTHEA": "Moons of Jupiter", "THEBE": "Moons of Jupiter",
          "PHOBOS": "Mars moons and small bodies", "DEIMOS": "Mars moons and small bodies", "PLUTO": "Pluto and its moons", "CHARON": "Pluto and its moons", "NIX": "Pluto and its moons"}
SATURN = "TITAN RHEA DIONE ENCELADUS IAPETUS TETHYS MIMAS PHOEBE HYPERION JANUS EPIMETHEUS".split()
URANUS = "ARIEL MIRANDA TITANIA OBERON UMBRIEL PUCK TRITON PROTEUS".split()
FORM = {"Crater": "Craters", "Corona": "Coronae, round volcanic rings", "Mons": "Mountains and volcanoes", "Patera": "Mountains and volcanoes", "Tholus": "Mountains and volcanoes", "Eruptive center": "Mountains and volcanoes", "Fluctus": "Mountains and volcanoes", "Collis": "Mountains and volcanoes",
        "Vallis": "Valleys, canyons and cracks", "Fossa": "Valleys, canyons and cracks", "Chasma": "Valleys, canyons and cracks", "Rima": "Valleys, canyons and cracks", "Linea": "Valleys, canyons and cracks", "Flumen": "Valleys, canyons and cracks", "Labyrinthus": "Valleys, canyons and cracks",
        "Dorsum": "Ridges and cliffs", "Rupes": "Ridges and cliffs", "Sulcus": "Ridges and cliffs", "Scopulus": "Ridges and cliffs", "Planitia": "Plains, seas and lands", "Mare": "Plains, seas and lands", "Lacus": "Plains, seas and lands", "Sinus": "Plains, seas and lands", "Palus": "Plains, seas and lands",
        "Oceanus": "Plains, seas and lands", "Terra": "Plains, seas and lands", "Regio": "Plains, seas and lands", "Planum": "Plains, seas and lands", "Vastitas": "Plains, seas and lands", "Tessera": "Plains, seas and lands", "Albedo Feature": "Bright and dark patches", "Facula": "Bright and dark patches", "Macula": "Bright and dark patches"}


def first(t):
    if re.search(r"\(.*\d{3,4}.*\)", t):          # a person with years: the trade decides
        for k, r in THEME[-4:-1]:
            if r.search(t):
                return k
    for k, r in THEME:
        if r.search(t):
            return k
    return "Other"


CULT = {"Greek": "Greece", "Roman": "Rome and Latin", "Latin": "Rome and Latin", "American": "United States", "Great Britain": "United Kingdom", "England": "United Kingdom", "Scotland": "United Kingdom", "Wales": "United Kingdom", "Soviet": "Russia and USSR", "Russia": "Russia and USSR", "The Netherlands (Dutch)": "Netherlands",
        "Arabian": "Arab world", "Egypt": "Egypt", "Norse": "Norse", "Persian": "Persia and Iran", "Iran": "Persia and Iran", "Romania (Rumania)": "Romania", "Czechoslovakia": "Czechia and Slovakia", "Czech Republic": "Czechia and Slovakia", "Slovakia": "Czechia and Slovakia"}
t = d.type.str.split(",").str[0]
sub = pd.to_numeric(d.diameter).fillna(0)
lon = pd.to_numeric(d.center_lon) % 360
o = pd.DataFrame(dict(Feature=d["name"], World=[WORLDS.get(b) or ("Moons of Saturn" if b in SATURN else "Moons of Uranus and Neptune" if b in URANUS else "Mars moons and small bodies") for b in d.body], Body=d.body.str.title(), Form=[FORM.get(q, "Other forms") for q in t], Type=t,
                      Theme=[first(x) for x in d.origin], Named_after=d.origin.str.replace(r"\s+", " ", regex=True).str[:110], Culture=[CULT.get(q, q) or "Not given" for q in d.ethnicity], Continent=d.continent.replace("", "Not given"),
                      Year_approved=d.approvaldt.str[:4].astype(int), Size_km=sub.round(5), Size_known=(sub > 0).astype(int), Lon=lon.where(lon <= 180, lon - 360).round(2), Lat=pd.to_numeric(d.center_lat).round(2)))
o["World"] = o.World.replace({"Mars moons and small bodies": "Asteroids and moons of Mars"})
o["Decade"] = (o.Year_approved // 10 * 10).astype(str) + "s"
o["Name_and_origin"] = o.Feature + ": " + [x.rstrip(" .;,") if len(x) <= 85 else x[:85].rsplit(" ", 1)[0].rstrip(" .;,") + "..." for x in o.Named_after]
o["Person"] = d.origin.str.contains(r"\([^)]*\d{3,4}[^)]*\)|\d+(?:st|nd|rd|th).century").astype(int) * (~o.Theme.isin(["Older map names", "Towns", "Epics and fiction"])).astype(int)
o["Size_band"] = pd.cut(o.Size_km, [-1, 0, 1, 10, 50, 100, 500, 1000, 1e6], labels=["0 Not given", "1 Under 1 km", "2 1 to 10 km", "3 10 to 50 km", "4 50 to 100 km", "5 100 to 500 km", "6 500 to 1,000 km", "7 Over 1,000 km"]).astype(str)
o.to_csv(clean / "planetnames.csv", index=False, encoding="utf-8")
if len(sys.argv) > 3:
    for c in ("World", "Form", "Theme", "Culture", "Continent", "Size_band", "Decade", "Person"):
        print(c, o[c].value_counts().head(30).to_dict())
    print(o[o.Theme == "Other"].Named_after.sample(45, random_state=1).tolist())
    for k, g in o.groupby("Theme"):
        print(k, g.Named_after.sample(9, random_state=4).str[:80].tolist())
    print(pd.crosstab(o.World, o.Theme).to_string(), "\n", o.groupby("Body").Year_approved.agg(["min", "count"]).T.to_string())
    print(o[(o.Size_km > 0)].nsmallest(12, "Size_km")[["Feature", "Body", "Type", "Size_km"]].to_string())
    print(t[o.Form == "Other forms"].value_counts().to_dict())
