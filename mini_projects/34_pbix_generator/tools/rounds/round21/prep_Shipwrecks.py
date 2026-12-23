"""Round 21: the clean table of the wrecks around Ireland, one row per record. python -I prep_Shipwrecks.py RAW_DIR CLEAN_DIR"""
import re
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "Shipwrecks", Path(sys.argv[2])
r = pd.read_csv(RAW / "wrecks.csv", keep_default_na=False, dtype=str, encoding="utf-8-sig")
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
LONG = "January,February,March,April,May,June,July,August,September,October,November,December".split(",")
d = pd.DataFrame({"Wreck_no": r["Wreck No"], "Ship": r["Wreck Name"].str.strip().str.replace(r"\s+", " ", regex=True), "Kind": r.Classification.str.strip().replace({"Unknown": "Not known", "": "Not known"}), "Place": r["Place of Loss"].str.strip().str.replace(r"\s+", " ", regex=True).replace({"Unknown": "Not known", "unknown": "Not known", "": "Not known"}).str.slice(0, 90)})
y = pd.to_numeric(r.Date_of_Loss_Year_Only, errors="coerce")
d["Year_lost"] = y.astype("Int64")
full = r["Date of Loss"].str.extract(r"^(\d\d)/(\d\d)/(\d{4})$")
word = r["Date of Loss"].str.extract(rf"^({'|'.join(LONG)}) (\d{{4}})$")[0]
m = full[1].astype(float).fillna(word.map({x: i + 1 for i, x in enumerate(LONG)}))
d["Month_lost"] = m.map(lambda v: MON[int(v) - 1] if v == v else "Not known")
d["Day_lost"] = [f"{int(a)} {LONG[int(b) - 1]} {c}" if isinstance(a, str) else "Not known" for a, b, c in full.itertuples(index=False)]
d["Decade"] = [f"{int(v) // 10 * 10}s" if v >= 1740 else "Before 1740" if v == v else "Not known" for v in y]

# the submarines the Allies sank on purpose after the war: called "Deadlight" in the register, or a submarine lost between November 1945 and 1946
text = r.Description.where(~r.Description.str.startswith("We regret"), "").str.replace(r"\s+", " ", regex=True).str.replace(r"-{4,}", "", regex=True).str.strip()
dl = text.str.contains("Deadlight", case=False) | r["Wreck Name"].str.contains("Deadlight", case=False) | (r.Classification.eq("Submarine") & (y.eq(1946) | (y.eq(1945) & m.ge(11))))
P = ["1 Before 1914", "2 1914 to 1918", "3 1919 to 1938", "4 1939 to 1945", "5 U-boats sunk after the war", "6 Since 1946", "7 Year not known"]
d["Period"] = pd.cut(y, [0, 1913, 1918, 1938, 1945, 2100], labels=[P[0], P[1], P[2], P[3], P[5]]).astype(object).fillna(P[6])
d.loc[dl, "Period"] = P[4]

k = r.Classification.str.lower()
G = [("Submarines", r"submarine"), ("Steam and motor ships", r"steam|screw|paddle|liner|tanker|collier|motor|coaster|cargo ship|tug|trawler|drifter|dredger|hopper|ferry"),
     ("Warships", r"man o|destroyer|cruiser|battleship|frigate|corvette|mine-?sweeper|admiralty|royal ship|gun ?boat|sloop of war"),
     ("Fishing and small boats", r"smack|fish|hooker|canoe|yacht|nobby|curragh|pleasure|row|longboat|whale|zulu|pookaun|punt|logboat|lifeboat|^boat|wherry|sailing boat|skiff|pilot|lighter|barge|cot\b"),
     ("Sailing ships", r"schooner|brig|barque|bark|sloop|ketch|lugger|cutter|yawl|sailing|snow|galliot|dandy|rigged|lugsail|spritsail|gabb?ard|gabart|clipper|galleon|indiaman|packet|zabra|urca|carvel|galley|polacca|nao|flat"),
     ("Unknown", r"^unknown$|^$|airplane|aircraft")]
grp = pd.Series("Ship, kind not clear", index=r.index)
for name, rx in reversed(G):
    grp[k.str.contains(rx)] = name
d["Ship_group"] = grp.replace("Unknown", "Not known")

COUNTY = [("Wexford", r"wexford|blackwater|tuskar|tusker|rosslare|kilmore|saltee|hook\b|carnsore|ballyteige|ballyteigue|bannow"), ("Wicklow", r"wicklow|arklow|codling|greystones|bray\b|kilcoole|killoughter"), ("Dublin", r"dublin|dun laoghaire|howth|skerries|kish|liffey|dalkey|lambay|balbriggan|clontarf|malahide"),
          ("Louth", r"louth|dundalk|drogheda|carlingford|dunany|clogher ?head|greenore"), ("Waterford", r"waterford|tramore|dungarvan|dunmore east|ardmore"), ("Cork", r"\bcork\b|kinsale|youghal|cobh|bantry|bear ?haven|baltimore|ballycotton|fastnet|mizen|galley head|cape clear|crookhaven|clonakilty|daunt"),
          ("Kerry", r"kerry|dingle|tralee|valentia|skellig|blasket|ventry|kenmare"), ("Clare", r"\bclare\b|kilrush|loop head|scattery|kilkee|labasheeda"), ("Limerick", r"limerick|foynes"), ("Galway", r"galway|aran is|slyne|clifden|salthill"), ("Mayo", r"mayo|achill|westport|killala|eagle island|black ?sod|clew"),
          ("Sligo", r"sligo"), ("Donegal", r"donegal|malin|\btory\b|swilly|fanad|inishtrahull|killybegs|arranmore|downings|ballyshannon")]
pl = r["Place of Loss"].str.lower()
d["Coast"] = "Another place"
hit = pd.DataFrame({c: pl.str.extract(rf"({rx})", expand=False).notna() for c, rx in COUNTY})
county = pl.str.extract(r"\bco\.? (" + "|".join(c.lower() for c, _ in COUNTY) + r")\b", expand=False)          # "Co Cork" decides, else the first name in the list
d["Coast"] = county.str.title().where(county.notna(), hit.idxmax(axis=1).where(hit.any(axis=1))).fillna("Another place")
d.loc[d.Place.eq("Not known"), "Coast"] = "Not known"

t = text.str.lower().where(~dl, "")
def pick(rules, s, none):
    out = pd.Series(none, index=s.index)
    for name, rx in reversed(rules):
        out[s.str.contains(rx, regex=True)] = name
    return out.where(s.ne(""), "No description")
CAUSE = [("Torpedo", r"torpedo"), ("Mine", r"struck a mine|\bmined\b|by a mine|hit a mine|by mines?\b|german mine|mine laid"), ("Captured, shelled or bombed", r"gunfire|shelled|bombed|by aircraft|scuttled by|sunk by (?:a |the )?(?:german|u-?boat|u\d|uc|submarine)|captured by"), ("Collision", r"collision|collided|run down|ran into by"),
         ("Fire", r"on fire|caught fire|burnt (?:out|to)|was burnt|burned|gutted|explosion|exploded|blew up|blown up"), ("Capsized", r"capsiz|overturned|upset"), ("Ran aground", r"strand|ashore|aground|on (?:the |a )?rocks?|struck|hit a|driven on|went to pieces|on shore|\bbank\b|broke from|parted|beach"), ("Foundered or sank", r"founder|sank|sunk|sprung a leak|leak|waterlogged|went down")]
d["Cause"] = pick(CAUSE, t, "Not told")
no_loss = r"no lives (?:were )?lost|no loss of li|without loss of li|nobody was lost|no casualt"
lost = t.str.replace(no_loss, "saved", regex=True).str.contains(r"drown|perish|lives lost|life lost|lives were lost|live lost|crew (?:were |was |all )?lost|crew lost|all hands|loss of (?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|all|life|lives)|no survivors|lost their lives|were killed|died|bodies|(?:crew|men|people|passengers) lost")
saved = t.str.contains(no_loss + r"|crew (?:\w+ ){0,5}(?:saved|rescued|survived|safe|landed|escaped)|(?:saved|rescued) (?:\w+ ){0,3}crew|all saved|got ashore safely|left vessel safely|all on board (?:\w+ ){0,2}saved")
d["People"] = "Not told"
d.loc[saved, "People"] = "Crew saved, nobody reported lost"
d.loc[lost, "People"] = "Lives lost"
d.loc[t.eq(""), "People"] = "No description"
CARGO = [("Ballast (no cargo)", r"in ballast|ballast"), ("General goods", r"general|merchandise|sundr"), ("Coal", r"coals?\b|culm|coke|patent fu|coasl"), ("Timber", r"timber|\bdeals?\b|wood|\bpine\b|sleepers|pit ?props|staves|planks|logs"), ("Grain and flour", r"grain|corn|wheat|oats?\b|oatmeal|barley|flour|maize|meal\b|malt"), ("Iron, metal and ore", r"iron|copper|\bore\b|steel|lead\b|\btin\b|pyrites|zinc|rails"),
         ("Salt", r"salt\b"), ("Food and animals", r"potato|butter|fish|herring|provisions|cattle|pork|beef|cheese|fruit|oranges|bacon|mackerel|pigs|horses|sheep|eggs"), ("Stone, slate and bricks", r"limestone|slate|bricks?|clay|stone|cement|gravel|granite|\bsand\b|\bflags\b"), ("Sugar, tobacco and tea", r"sugar|tobacco|\btea\b|coffee|molasses"),
         ("Wine and spirits", r"wine|brandy|\brum\b|whiske?y|spirits|\bgin\b|beer|porter|\bale\b"), ("Cloth and cotton", r"cotton|linen|flax|wool|cloth|silk|yarn"), ("Manure and guano", r"manure|guano|phosphate|nitrate"), ("Oil", r"\boil\b|petrol|paraffin|kerosene")]
snip = t.str.extract(r"(?:cargo(?:es)? (?:of|was|were|included|consisted of)|laden with|carrying|loaded with) ([^.;]{2,70})", expand=False).fillna(t.str.extract(r"(\w+ cargo|in ballast)", expand=False)).fillna("")
pos = pd.DataFrame({n: snip.map(lambda s, q=re.compile(rx): (q.search(s).start() if q.search(s) else 999)) for n, rx in CARGO})
d["Cargo"] = pos.idxmin(axis=1).where(pos.min(axis=1) < 999, "Not told")
d.loc[t.eq(""), "Cargo"] = "No description"
d["Described"] = t.ne("").map({True: "Yes", False: "No"})

name = d.Ship.str.replace(r"\s*\((?:SS|MV|RMS|HMS|FV|MFV|ST|PS)\)$", "", regex=True)
d["Name"] = name.where(~name.str.match(r"(?i)unknown|no name|unnamed|^$"), "No name known")
la, lo = pd.to_numeric(r.DD_Lat, errors="coerce").fillna(0), pd.to_numeric(r.DD_Long, errors="coerce").fillna(0)
ok = la.ne(0) & lo.ne(0)
d["Lat"], d["Lon"] = la.where(ok), lo.where(ok)
qx, qy = 0.09, 0.055                                                  # squares of about 6 km
cell = (lo // qx).astype(int).astype(str) + " " + (la // qy).astype(int).astype(str)
d["Cell"] = ("c " + cell).where(ok, "Not known")
top = d[ok].groupby(["Cell", "Period"]).size().reset_index(name="n").sort_values("n").drop_duplicates("Cell", keep="last").set_index("Cell").Period
d["Cell_period"] = d.Cell.map(top).fillna("No position")
d["Lat"], d["Lon"] = d.Lat.round(2), d.Lon.round(2)
d.to_csv(CLEAN / "shipwrecks.csv", index=False)
if __name__ == "__main__":
    print(len(d), "cells", d[ok].Cell.nunique(), "with position", ok.sum())
    for c in ("Period", "Ship_group", "Coast", "Cause", "People", "Cargo", "Month_lost", "Decade", "Cell_period"):
        print(c, d[c].value_counts().to_dict())
    print(d[~d.Name.eq("No name known")].Name.value_counts().head(24).to_dict())
    print(d.Kind[d.Ship_group.eq("Ship, kind not clear")].value_counts().head(25).to_dict())
    print(d.Place[d.Coast.eq("Another place")].value_counts().head(50).to_dict())
    sh = pd.DataFrame({"t": t, "c": d.Cause, "p": d.People, "g": d.Cargo})
    for n in ("Mine", "Captured, shelled or bombed", "Fire", "Not told"):
        print("\n##", n, *sh[sh.c.eq(n)].t.sample(6, random_state=1).str[:200], sep="\n- ")
    for n in ("Lives lost", "Not told", "Crew saved, nobody reported lost"):
        print("\n##", n, *sh[sh.p.eq(n)].t.sample(9, random_state=2).str[:230], sep="\n- ")
    print(sh[sh.g.eq("Not told") & snip.ne("")].index.size, *snip[sh.g.eq("Not told") & snip.ne("")].head(40), sep=" | ")
