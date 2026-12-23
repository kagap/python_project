"""Round 20: recalls of the US Consumer Product Safety Commission, one row for each recall. python -I prep_ProductRecalls.py RAW_DIR CLEAN_DIR"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

raw, clean = Path(sys.argv[1]) / "ProductRecalls", Path(sys.argv[2])
# The first rule that fits wins. The rules read the product type and name; the title only when the source gives no type.
KIND = [
    ("Medicine and chemicals", r"vitamin|enteric|ferrous|supplement|\bdrugs?\b|medication|tylenol|excedrin|aspirin|ibuprofen|acetaminophen|lidocaine|minoxidil|numbing|methyl|pain relie|mouthwash|cleaning product|cleaners/|essential oil|drain opener|\blye\b|hydroxide|dietary|topical"),
    ("Clothing and jewelry", r"pajama|pyjama|nightgown|nightwear|sleepwear|robes?\b|clothing|cloth(es)?\b|jacket|sweatshirt|hood(ie|ed)|outerwear|shoes?\b|sandal|boots?\b|jewel|bracelet|necklace|earring|charm|hats?\b|scar(f|ves)|socks|costume|dress(es)?\b|shirt|pants|gown|sweater|watch(es)?\b|sunglasses|coats?\b|vests?\b|garment|apparel|onesie|loungewear|hair ?clip|headband|slippers|leggings|skirt|jeans"),
    ("Baby gear", r"\bcribs?\b|baby|infant|stroller|bassinet|pacifier|high ?chair|rattle|teeth|cradle|play ?yard|car seat|booster seat|walker|bouncer|swaddl|crib|sippy|bumper|diaper|toddler|nursery|bath seats|sleepers?\b|safety gate|gates? \(safety|child carrier|bed rails? \(child"),
    ("Bikes, ATVs and scooters", r"bicycle|\bbikes?\b|e-bike|cycl(e|ing)|atvs?\b|all.terrain|utility vehicle|utvs?\b|rovs?\b|off-?(road|highway)|snowmobile|golf (cart|car)|go-?kart|scooter|hoverboard|motorcycle|dirt bike|side-by-side|skateboard|personal transportation|recreational vehicle|minibike"),
    ("Toys and games", r"toys?\b|\bdolls?\b|plush|puzzle|game|\bplay ?set|building set|magnet|blocks|figur|science kit|balls?\b|trampoline|playground|swing set|swings?\b|activity (table|center|set)|crayon|arts & crafts|craft|slime|balloon|wagon|fireworks|sparkler|rocket|pogo|bubble|children.s (book|board)|books"),
    ("Electronics and batteries", r"batter|power bank|charger|adapter|adaptor|laptop|notebook computer|computer|phone|television|\btvs?\b|speaker|audio|camera|headphone|amplifier|dvd|stereo|tablet|monitor|remote|power (supply|cord|strip)|surge|extension cord|energy storage|solar|electrical (tester|outlet|system)|circuit|switch(es)?\b|outlet|receptacle|wiring|electric wire"),
    ("Home and appliances", r"\bhair|shaver|\birons?\b|curling|washing machine|washer/|clothes washer|dryer|laundry|vacuum|disposal|elevator|window|\bdoors?\b|decks?\b|decking|clock|toilet|flush|scaffold|hand truck|luggage|railing|railing|garage|\block(s|ing)?\b|sewing|massag|sauna|key ?(ring|chain)|toothbrush|steamer|refuse|trash|flooring|siding|faucet|shower|bathtub|grab bar"),
    ("Smoke alarms and safety", r"smoke|carbon monoxide|detector|alarm|extinguisher|sprinklers? \(fire|fire sprinkler|suppressor"),
    ("Heating and cooling", r"heater|heating|furnace|boiler|air condition|dehumidifier|humidifier|\bfans?\b|fireplace|stove \(wood|wood.burning|thermostat|ventilat|heat pump|blanket|heated|gas log|chimney|radiator|hvac|fire ?pit|gel fuel|purifier|electric throw|mattress pad"),
    ("Kitchen", r"oven|range|cook|microwave|refrigerator|freezer|dishwasher|coffee|espresso|tea ?(pot|kettle|sets?)|kettle|blender|mixer|toaster|fryer|juicer|juice|grill|smoker|mugs?\b|glass(ware|es)?\b|dish|cutler|knife|knives|food|bowl|bottle|tumbler|pressure cooker|griddle|kitchen|drink|water dispenser|cups?\b|slicer|pans?\b|pots?\b|barbe|utensil|crock"),
    ("Furniture", r"furniture|chair|stool|bench|dresser|chest|table|desk|bunk|\bbeds?\b|bed ?frame|mattress|sofa|couch|recliner|ottoman|cabinet|shel(f|ves|ving)|bookcase|futon|hammock|rocker|drawer|futon|cushion|pillow|rug|carpet|blinds?\b|shade|curtain|mirror|adult portable bed|bed rail"),
    ("Lights and candles", r"candle|\blights?\b|lamps?\b|lantern|flashlight|lighting|bulb|chandelier|sconce|night-?light|torch|lighter|luminair|christmas|holiday|potpourri|decorat|fluorescent|ballast"),
    ("Garden and power tools", r"mower|chain ?saw|\bsaws?\b|trimmer|blower|tractor|drill|sander|grinder|tool|ladder|generator|pressure washer|snow ?thrower|compressor|nailer|log splitter|garden|lawn|planter|sprayer|engine|hose|cutter|auger|chipper|tiller|jack|winch|welding|propane|gas (tank|control|can|cylinder|connector|regulator|valve)|cylinder|edger|hedge|wheelbarrow|excavator|router|staple|heat gun|soldering"),
    ("Sport and outdoors", r"helmet|exercise|treadmill|elliptical|fitness|climb|scuba|div(e|ing)|ski|snowboard|sled|skate|paddle|kayak|boat|pool|spa\b|hot tub|tent|camp|hunt|tree ?stand|gun|rifle|archery|bow\b|arrow|golf|baseball|bat\b|basketball|hockey|football|soccer|surf|life (jacket|vest)|swim|fishing|sport|gym|weight|harness|carabiner|rope|crossbow|paintball|canopy|equestrian|saddle|binocular|buoyancy|goggles|snow tube|float|yoga|raft|lacrosse|racquet"),
    ("Medicine and chemicals", r"medic|tablet|capsule|mouthwash|oil|cleaner|cleaning|chemical|paint|adhesive|glue|solvent|lidocaine|minoxidil|aspirin|ibuprofen|acetaminophen|cream|lotion|packag|detergent|pesticide|essential|drain|fragrance|perfume|hydroxide|lye|coating|stain|fuel|cosmetic|nicotine|pain relie"),
]
HAZ = [
    ("Lead", r"\blead\b(?! to| the| in )|lead (paint|content|poison|level|expos|hazard)"),
    ("Poisoning and chemicals", r"poison|child.resistant|child resistant|toxic|chemical|methyl salicylate|bacteria|microbial|mold|asbestos|ingestion of (iron|the)|methylene|phthalate|exposure"),
    ("Magnets and button batteries", r"magnet|button.?(cell)? batter|coin batter|battery ingestion|coin cell|ingest"),
    ("Tip-over", r"tip.?over|topple|unstable if they are not anchored"),
    ("Carbon monoxide", r"carbon monoxide"),
    ("Drowning", r"drown"),
    ("Strangling and entrapment", r"strang|entrap|entangle"),
    ("Choking and suffocation", r"chok|suffocat|aspirat|asphyx|small parts"),
    ("Fire and burns", r"fire|burn|flam|overheat|ignit|scald|explo|smoke|melt|hot "),
    ("Electric shock", r"shock|electrocut"),
    ("Crash", r"crash|collision|brake|rollover|steering|loss of control|vehicle accident"),
    ("Falls", r"\bfall|collapse"),
    ("Cuts and blows", r"lacerat|amputat|impact|cut\b|cuts|puncture|projectile|head injury|injur|pinch|strike|struck|break|shatter|hit|eject"),
]
KIND = [(k, re.compile(r, re.I)) for k, r in KIND]
HAZ = [(k, re.compile(r, re.I)) for k, r in HAZ]


def first(rules, *texts):
    """The first text that any rule fits decides."""
    for t in texts:
        for k, r in rules:
            if r.search(t):
                return k
    return ""


def units(t):
    t = re.split(r"(?i)\(|;? ?in addition|\band (about )?[\d,]+ (were sold )?in canada| in canada", t)[0]
    n = 0.0
    m = re.search(r"([\d][\d,]*\.?\d*)\s*(million|billion)?", t, re.I)
    if m:
        n = float(m[1].replace(",", "").rstrip(".") or 0) * {"million": 1e6, "billion": 1e9}.get((m[2] or "").lower(), 1)
    return n


ZERO = re.compile(r"(?i)^\W*(none|no (injuries|incidents|reports|known|confirmed|reported)|there (have been|are|were) no )")
rows = []
for x in json.load(open(raw / "recalls.json", encoding="utf-8")):
    p, title = x["Products"], " ".join(x["Title"].split())
    types, names = " / ".join(q["Type"] or "" for q in p[:3]), " / ".join(q["Name"] or "" for q in p[:3])
    short = re.split(r"(?i)\b(?:due to|because of)\b", title)[0]
    due = title[len(short):]
    kind = first(KIND, types, names, short)
    haz_text = " ".join(h["Name"] for h in x["Hazards"][:2])
    haz = first(HAZ, re.split(r"(?i)recall alert|sold ", due)[0], haz_text, title, (x["Description"] or "")[:1500])
    inj = " ".join(i["Name"] for i in x["Injuries"])
    gas = names.startswith("Propane (LP) Gas")          # counted in gallons or pounds, not in pieces
    n = 0 if gas else sum(units(t) for t in {q["NumberOfUnits"] or "" for q in p})
    deaths = bool(re.search(r"(?i)\b(died|fatal|fatalit(y|ies)|killed|deaths?)\b", re.sub(r"(?i)\bno\b[^.]*?\b(deaths?|fatalit\w+)|serious injury or death|injuries or deaths?", "", inj)))
    c = sorted({{"Korea": "South Korea", "Hong Kong": "Hong Kong", "Taiwan": "Taiwan"}.get(q["Country"], q["Country"]) for q in x["ManufacturerCountries"] if q["Country"]})
    r = [q.get("Option", "") for q in x["RemedyOptions"]]
    y = int(x["RecallDate"][:4])
    rows.append(dict(Recall_no=x["RecallNumber"], Date=x["RecallDate"][:10], Year_no=y, Decade=f"{y // 10 * 10}s", Month_no=int(x["RecallDate"][5:7]),
                     Product=(names or short).strip(" /")[:90], Kind=kind or "Other products", Hazard=haz or "Not stated", Made_in=c[0] if len(c) == 1 and not re.search(r"(?i)various|multiple| and |,", c[0]) else "Several countries" if c else "Not stated",
                     Units=int(round(n)), Units_known=int(n > 0), Reports="Deaths mentioned" if deaths else "Not given" if not inj.strip() else "Nothing reported" if ZERO.search(inj) and len(inj) < 160 else "Incidents or injuries",
                     Remedy=" or ".join(dict.fromkeys(q for q in r if q in ("Refund", "Repair", "Replace"))) or ("Other" if r else "Not given")))
d = pd.DataFrame(rows)
d["Size_band"] = pd.cut(d.Units, [-1, 0, 999, 9999, 99999, 999999, 1e12], labels=["0 Not known", "1 Under 1,000", "2 1,000 to 9,999", "3 10,000 to 99,999", "4 100,000 to 999,999", "5 A million or more"]).astype(str)
d["Offer"] = d.Remedy.map(lambda t: "A choice" if " or " in t else {"Replace": "Replacement"}.get(t, t))
top = d.Made_in[~d.Made_in.isin(["Not stated", "Several countries"])].value_counts().index[:9]
d["Maker"] = d.Made_in.where(d.Made_in.isin(list(top) + ["Not stated", "Several countries"]), "Another country")
d.to_csv(clean / "recalls.csv", index=False, encoding="utf-8")
if len(sys.argv) > 3:
    for c in ("Kind", "Hazard", "Maker", "Reports", "Remedy", "Size_band"):
        print(c, d[c].value_counts().to_dict())
    print(d.nlargest(25, "Units")[["Date", "Product", "Units", "Kind", "Hazard", "Made_in"]].to_string())
    print(d[d.Kind == "Other products"].Product.sample(40, random_state=1).tolist())
    print(d.sample(50, random_state=5)[["Product", "Kind", "Hazard"]].to_string())
    print(d[d.Hazard == "Not stated"].Product.head(20).tolist(), d.Units.sum())
