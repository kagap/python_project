"""Round 22: the clean table of the stadiums. python -I prep_Stadiums.py RAW_DIR CLEAN_DIR"""
import io
import json
import re
import sys
import unicodedata
import zipfile
from collections import defaultdict
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "Stadiums", Path(sys.argv[2])
PAGES = {p["title"]: p["revisions"][0]["slots"]["main"]["content"] for p in json.loads((RAW / "lists.json").read_text(encoding="utf-8"))["query"]["pages"] if "revisions" in p}

ci = [x.split("\t") for x in (RAW / "countryInfo.txt").read_text(encoding="utf-8").splitlines() if x and x[0] != "#"]
ISO = {}
NAME, CONT = {}, {}
for r in ci:
    ISO[r[1]] = ISO[r[4].lower()] = r[0]
    NAME[r[0]], CONT[r[0]] = r[4], {"EU": "Europe", "AS": "Asia", "AF": "Africa", "NA": "North America", "SA": "South America", "OC": "Oceania", "AN": "Antarctica"}[r[8]]
ISO |= dict(GER="DE", NED="NL", POR="PT", SUI="CH", CRO="HR", DEN="DK", GRE="GR", RSA="ZA", URU="UY", PAR="PY", CHI="CL", ALG="DZ", ENG="GB", SCO="GB", WAL="GB", NIR="GB", UK="GB", US="US", USA="US", BUL="BG", ROM="RO", ROU="RO", SRI="LK", INA="ID", MAS="MY", PHI="PH", VIE="VN", KSA="SA", UAE="AE", IRI="IR", KUW="KW",
            LAT="LV", SLO="SI", NGR="NG", ZIM="ZW", ZAM="ZM", TAN="TZ", CRC="CR", HON="HN", GUA="GT", ESA="SV", HAI="HT", LIB="LB", GDR="DE", TCH="CZ", YUG="RS", URS="RU", MGL="MN", SIN="SG", TPE="TW", ANG="AO", LBY="LY", BAN="BD", BAR="BB", CIV="CI", ROC="TW", PRC="CN", PUR="PR", TRI="TT", GAM="GM", BOT="BW", MAD="MG", SUD="SD", CGO="CG", BUR="BF", NIG="NE", GRN="GD", SKN="KN", VIN="VC", ANT="AG", BAH="BS", BIZ="BZ", IRE="IE", KOR="KR")
ISO |= {"england": "GB", "scotland": "GB", "wales": "GB", "northern ireland": "GB", "great britain": "GB", "turkey": "TR", "türkiye": "TR", "czech republic": "CZ", "czechoslovakia": "CZ", "ivory coast": "CI", "cote d'ivoire": "CI", "côte d'ivoire": "CI", "dr congo": "CD", "democratic republic of the congo": "CD", "congo": "CG", "republic of the congo": "CG",
        "people's republic of china": "CN", "south korea": "KR", "north korea": "KP", "east germany": "DE", "west germany": "DE", "soviet union": "RU", "yugoslavia": "RS", "cape verde": "CV", "macau": "MO", "republic of ireland": "IE", "swaziland": "SZ", "eswatini": "SZ", "palestine": "PS", "state of palestine": "PS", "taiwan": "TW", "netherlands": "NL",
        "the gambia": "GM", "gambia": "GM", "brunei": "BN", "east timor": "TL", "timor-leste": "TL", "united states of america": "US", "vatican city": "VA", "macedonia": "MK", "north macedonia": "MK", "myanmar": "MM", "burma": "MM", "trinidad & tobago": "TT", "antigua": "AG", "saint vincent": "VC", "bahamas": "BS", "the bahamas": "BS", "curaçao": "CW", "korea": "KR", "roman empire": "IT", "byzantine empire": "TR"}
NAME |= {"US": "United States", "GB": "United Kingdom", "CZ": "Czechia", "TR": "Turkey"}
CONT |= {"TR": "Europe", "RU": "Europe", "CY": "Europe"}


def inner(m):
    """What stays of a template: @x for a country, the text for a box of text, nothing for the rest."""
    p = [x.strip() for x in m.group(1).split("|")]
    n = p[0].lower()
    if n in ("flag", "flagu", "flagcountry", "flagdeco", "flagicon", "flag icon", "flagg", "flaglink", "flag country", "flagathlete") and len(p) > 1:
        x = [q for q in p[1:] if "=" not in q]
        return f"@{x[0]}@" if x else ""
    if len(p) <= 3 and p[0] in ISO and p[0].isupper():
        return f"@{p[0]}@"
    if n in ("center", "nowrap", "small", "nobr", "sort", "nts", "formatnum", "formatnum:", "lang", "sortname", "ill", "interlanguage link", "circa", "c.", "right", "popdf"):
        return p[1] if n in ("ill", "interlanguage link") and len(p) > 1 else p[-1] if len(p) > 1 else ""
    if n in ("collapsible list", "ubl", "plainlist", "unbulleted list", "plain list", "hlist"):
        return ", ".join(p[1:])
    if n.startswith("formatnum:"):
        return n[10:]
    return ""


def flat(t):
    t = re.sub(r"<!--.*?-->", "", re.sub(r"\{\{row counter\s*\|", "\n", t), flags=re.S)
    t = re.sub(r"<ref[^<>]*?/>", "", t)
    t = re.sub(r"<ref.*?</ref\s*>", "", t, flags=re.S | re.I)
    t = t.replace("{{!}}", "|").replace("{{=}}", "=").replace("{{!!}}", "||")
    t = re.sub(r"\[\[(?:File|Image):(?:[^\[\]]|\[\[[^\]]*\]\])*\]\]", "·", t)
    t = re.sub(r"\[\[([^\]|]+)\|([^\]]*)\]\]", lambda m: f"⟦{m.group(1).strip()}¦{m.group(2).strip()}⟧", t)
    t = re.sub(r"\[\[([^\]|]+)\]\]", lambda m: f"⟦{m.group(1).strip()}¦{m.group(1).strip()}⟧", t)
    for _ in range(6):
        t = re.sub(r"\{\{([^{}]*)\}\}", inner, t)
    return t


plain = lambda s: re.sub(r"\s+", " ", re.sub(r"'''?|@[^@]*@|<[^>]*>|·|♦|†|‡|\*", " ", re.sub(r"⟦([^¦⟧]*)¦([^⟧]*)⟧", r"\2", s)).replace("&nbsp;", " ").replace("&ndash;", "–")).strip(" ,;")
link = lambda s: (re.search(r"⟦([^¦⟧]*)¦", s) or [None, None])[1]


def cells(row):
    out = []
    for line in row.split("\n"):
        if line and line[0] in "|!" and line[:2] not in ("|}", "|+"):
            for c in re.split(r"\|\||!!", line[2:] if line[:2] in ("||", "!!", "!|") else line[1:]):
                c = re.sub(r"^\s*\|", "", c)
                m = re.match(r"^\s*(?:(?:style|align|class|width|scope|rowspan|colspan|data-sort-[a-z]+|id|valign|bgcolor|nowrap)\s*(?:=\s*(?:\"[^\"]*\"|[^\s|]+))?\s*)+\|(?!\|)", c)
                span = re.search(r"rowspan\s*=\s*\"?(\d+)", m.group(0)) if m else None
                out.append([c[m.end():] if m else c, int(span[1]) if span else 1])
        elif out:
            out[-1][0] += " " + line
    return out


def tables(title):
    """[(heading, [column], [[cell]])] of a page."""
    t, res = flat(PAGES[title]), []
    for m in re.finditer(r"^\{\|.*?^\|\}", t, re.S | re.M):
        head = re.findall(r"^==+\s*(.*?)\s*==+\s*$", t[:m.start()], re.M)
        rows, col, carry = [cells(r) for r in re.split(r"^\|-.*$", m.group(0), flags=re.M)], None, {}
        body = []
        for r in rows:
            r = [c for c in r]
            if col is None:
                if len(r) >= 4:
                    col = [plain(c[0]).lower() for c in r]
                continue
            if not r:
                continue
            full, i = [], 0
            r = list(r)
            while i < len(col) and (r or i in carry):
                if i in carry:
                    v, k = carry.pop(i)
                    full.append(v)
                    if k > 1:
                        carry[i] = (v, k - 1)
                else:
                    v, k = r.pop(0)
                    full.append(v)
                    if k > 1:
                        carry[i] = (v, k - 1)
                i += 1
            body.append(full)
        if col:
            res.append((head[-1] if head else "", col, body))
    return res


def number(s):
    m = re.search(r"\d{1,3}(?:[,. ]\d{3})+|\d{3,6}", plain(s))
    return int(re.sub(r"\D", "", m[0])) if m else None


def land(s):
    for x in re.findall(r"@([^@]*)@", s) + [plain(s)] + [re.split(r"[,(/]", plain(s))[0].strip()]:
        k = ISO.get(x.strip()) or ISO.get(x.strip().lower())
        if k:
            return k


SPORT = {"association football": "Football", "football": "Football", "soccer": "Football", "american football": "American football", "canadian football": "American football", "cricket": "Cricket", "rugby union": "Rugby", "rugby league": "Rugby", "rugby": "Rugby", "rugby sevens": "Rugby", "baseball": "Baseball",
         "athletics": "Athletics", "sport of athletics": "Athletics", "track and field": "Athletics", "australian rules football": "Australian football", "gaelic football": "Gaelic games", "hurling": "Gaelic games", "gaelic games": "Gaelic games", "tennis": "Tennis"}
LIST = {"List of association football stadiums by capacity": "Football", "List of cricket grounds by capacity": "Cricket", "List of rugby union stadiums by capacity": "Rugby", "List of rugby league stadiums by capacity": "Rugby", "List of ballparks by capacity": "Baseball", "List of tennis stadiums by capacity": "Tennis", "List of indoor arenas by capacity": "Indoor arena"}
HAND_LAND = {"Estadio Cuscatlán": "SV", "St. Jakob-Park": "CH", "Stade de Suisse": "CH", "Stade de Genève": "CH", "Ravenhill Stadium": "GB", "Apia Park": "WS", "Churchill Park": "FJ", "Sophia Gardens": "GB", "Cardiff Arms Park": "GB"}          # rows whose flag could not be read
rec, lost = [], []
ORDER = ["List of stadiums by capacity"] + [k for k in PAGES if k not in ("List of stadiums by capacity", "Lists of stadiums", "List of closed stadiums by capacity", "List of future stadiums", "List of motor racing venues by capacity")] + ["List of closed stadiums by capacity", "List of future stadiums", "List of motor racing venues by capacity"]
for title in ORDER:
    for head, col, body in tables(title):
        find = lambda *w: next((i for i, c in enumerate(col) if any(c.startswith(x) or x == c for x in w)), None)
        a, b, c, e = find("stadium", "past stadium", "ground", "name", "arena", "venue"), find("capacity", "seating capacity", "tennis event"), find("city"), find("country")
        if None in (a, b, c, e):
            print("  table left out:", title, "/", head, col)
            continue
        o, z, sp = find("opening", "built", "estimated completion"), find("closed"), find("sport")
        h = head.lower()
        status = "Ancient" if "ancient" in h else "Closed" if title.startswith("List of closed") or re.search("former|closed|defunct|demolished", h) else "Planned" if title.startswith("List of future") or re.search("construction|future", h) else "In use"
        if title.startswith("List of tennis") and status != "Closed" and "grand slam" not in h and "Current" not in head:
            continue                                                       # courts built for a week inside another hall or stadium
        if title.startswith("List of tennis") and status == "Closed":
            continue
        for r in body:
            if len(r) <= max(a, b, c, e):
                lost.append((title, [plain(x)[:30] for x in r][:4])) if len(r) > 1 else None
                continue
            n, k = number(r[b]), land(r[e]) or HAND_LAND.get(plain(r[a]))
            sports = [SPORT.get(plain(x).lower().split(" (")[0].strip(" .")) for x in re.split(r",|<br\s*/?>|/|;", r[sp])] if sp is not None and len(r) > sp else []
            rec.append(dict(List=title, Status="Race track" if "motor" in title else status, Key=link(r[a]) or plain(r[a]), Name=plain(r[a]), Capacity=n, City=plain(r[c]), City_link=link(r[c]) or "", Iso=k, Country_raw=r[e][:60], Sports=[x for x in sports if x] + ([LIST[title]] if title in LIST else []),
                            Opened=plain(r[o]) if o is not None and len(r) > o else "", Closed=plain(r[z]) if z is not None and len(r) > z else ""))
i = 0
t = flat(PAGES["List of American football stadiums by capacity"].replace("{{Stadiumimg\n", "\n§§\n").replace("{{StadiumimgStart", "\n§§\n"))
cut = t.find("== Former or demolished")
for x in re.finditer(r"§§(.*?)(?=§§|\Z)", t, re.S):
    g = dict(re.findall(r"^\s*\|\s*(stadium|capacity|city|state|Option1)\s*=\s*(.*?)\s*(?:\}\})?\s*$", x.group(1), re.M))
    if g.get("stadium") and number(g.get("capacity", "")):
        rec.append(dict(List="List of American football stadiums by capacity", Status="In use" if x.start() < cut else "Closed", Key=link(g["stadium"]) or plain(g["stadium"]), Name=plain(g["stadium"]), Capacity=number(g["capacity"]), City=plain(g.get("city", "")), City_link=link(g.get("city", "")) or "", Iso="US", Country_raw=plain(g.get("state", "")), Sports=["American football"], Opened="", Closed=g.get("Option1", "") if x.start() > cut else ""))
d = pd.DataFrame(rec)
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFKD", s.lower().replace("ł", "l").replace("ø", "o").replace("ı", "i").replace("đ", "d").replace("-", " ")).encode("ascii", "ignore").decode()).strip()
d["Name"] = [re.sub(r"[^\x00-\u024f\u1e00-\u1eff\u2010-\u2019].*$", "", s).replace("(; )", "").strip(" ,;") for s in d.Name]          # names in other scripts after the Latin one
d["Name"] = d.Name.replace({"Helsingin": "Helsinki Olympic Stadium", "München": "Olympiastadion"})
print("left out, no capacity or country:", d[d.Capacity.isna() | d.Iso.isna()][["Name", "Iso", "List"]].values.tolist())
d = d[d.Capacity.notna() & d.Iso.notna() & d.Name.str.contains("[A-Za-z]")].copy()

# places
z = zipfile.ZipFile(RAW / "cities500.zip")
g = pd.read_csv(io.BytesIO(z.read("cities500.txt")), sep="\t", header=None, usecols=[1, 2, 3, 4, 5, 7, 8, 10, 14], names=["n", "a", "alt", "lat", "lon", "kind", "iso", "adm", "pop"], dtype={"adm": str}, keep_default_na=False, quoting=3)
g["pop"] = g["pop"].astype(int)
by = defaultdict(list)
for r in g.itertuples(index=False):
    for x in {norm(r.n), norm(r.a)}:
        by[r.iso, x].append((2, r))
    for x in {norm(q) for q in r.alt.split(",")} - {norm(r.n), norm(r.a), ""}:
        by[r.iso, x].append((1, r))
STATE = dict(x.split("=") for x in "Alabama=AL,Alaska=AK,Arizona=AZ,Arkansas=AR,California=CA,Colorado=CO,Connecticut=CT,Delaware=DE,Florida=FL,Georgia=GA,Hawaii=HI,Idaho=ID,Illinois=IL,Indiana=IN,Iowa=IA,Kansas=KS,Kentucky=KY,Louisiana=LA,Maine=ME,Maryland=MD,Massachusetts=MA,Michigan=MI,Minnesota=MN,Mississippi=MS,Missouri=MO,Montana=MT,Nebraska=NE,Nevada=NV,New Hampshire=NH,New Jersey=NJ,New Mexico=NM,New York=NY,North Carolina=NC,North Dakota=ND,Ohio=OH,Oklahoma=OK,Oregon=OR,Pennsylvania=PA,Rhode Island=RI,South Carolina=SC,South Dakota=SD,Tennessee=TN,Texas=TX,Utah=UT,Vermont=VT,Virginia=VA,Washington=WA,West Virginia=WV,Wisconsin=WI,Wyoming=WY,District of Columbia=DC,Washington, D.C.=DC".replace("Washington, D.C.=DC", "D.C.=DC").split(","))
HAND_CITY = {"college township": "State College", "university park": "State College", "the new capital": "New Cairo", "new administrative capital": "New Cairo", "new york city": "New York City", "miami gardens": "Miami Gardens", "twickenham": "Twickenham"}


def place(city, city_link, iso, state=""):
    st = next((STATE[x] for x in re.split(r", |\(|\)", f"{city}, {city_link}, {state}") if x in STATE), None) if iso == "US" else None
    for part in [x for q in (city, city_link) for x in re.split(r",|\(|\)|/| and ", q)]:
        n = norm(part)
        n = norm(HAND_CITY.get(n, n))
        c = by.get((iso, n), []) if n else []
        if st:
            c = [x for x in c if x[1].adm == st]
        if c:
            top = [x for x in c if x[0] == 2]
            best = max(top or c, key=lambda x: x[1].pop)[1]
            alt = max(c, key=lambda x: x[1].pop)[1]
            return alt if alt.pop > 20 * max(best.pop, 1) else best
    return None


pl = [place(*x) for x in zip(d.City, d.City_link, d.Iso, d.Country_raw)]
d["Part_of"] = [bool(p) and (p.kind == "PPLX" or (p.iso == "GB" and p.n in ("Wembley", "Stratford", "Holloway", "Twickenham"))) for p in pl]                  # a district of a bigger city: its population says little
d["Lat"], d["Lon"], d["Pop"], d["Town"] = ([getattr(p, k) if p else None for p in pl] for k in ("lat", "lon", "pop", "n"))
miss = d[d.Town.isna()]
print("without a place:", len(miss), "of", len(d), miss[["City", "Iso"]].drop_duplicates().values.tolist()[:90])

# one row for each venue
par = {}
def root(x):
    while par.setdefault(x, x) != x:
        x = par[x]
    return x
rows = d[d.Status.ne("Race track")]
COMMON = set("stadium stadion stade estadio stadio arena park field ground grounds national sports sport olympic olympics centre center city football soccer cricket international memorial university state municipal municipale municipality province provincial complex club athletic baseball indoor hall dome gymnasium convention event events coliseum colosseum bowl association rugby north south east west great home court main multi purpose expo greater community district garden gardens hockey green white blue road street lane place oval racecourse development monumental olimpico olympique jose juan general francisco john first bank training academy trade universiade basketball tennis forum pavilion palace".split())
# different stadiums of one town that share a word or a round number, checked by hand
APART = "Twickenham Stoop|Twickenham|Wembley|Saracoğlu|Ülker|Yadavindra|Capwell|Cornellà|RCDE|Thumama|Mohammed bin Zayed|Sheikh Zayed|Yizhong|Globe Life Park|Gelora Delta|Shanxi Provincial|Rufaro|Cidadela|Singh Babu"
ALSO = {"Ülker": "Saracoğlu", "RCDE": "Cornellà"}
SAME = {"Northwest Stadium": "Commanders Field", "Principality Stadium": "Millennium Stadium", "Dalian Suoyuwan Football Stadium": "Dalian Barracuda Bay Football Stadium", "Abuja Stadium": "Moshood Abiola National Stadium", "Choctaw Stadium": "Globe Life Park in Arlington", "Polsat Plus Arena Gdańsk": "Stadion Gdańsk",
        "Arena AufSchalke": "Veltins-Arena", "Ak Bars Arena": "Kazan Arena", "Ibn Batouta Stadium": "Tangier Grand Stadium", "Estadio Omnilife": "Estadio Akron"}          # one stadium under two names, from own knowledge
KEYS = d.drop_duplicates("Name").set_index("Name").Key
short = lambda s: norm(re.sub(r"\(.*?\)", "", s))
for r in rows.itertuples():
    ids = [("k", r.Key), ("n", r.Iso, short(r.Name), norm(str(r.Town or r.City))), ("k2", r.Iso, short(r.Key), norm(str(r.Town or r.City)))]
    town = norm(str(r.Town or r.City))
    tag, side = re.search(APART, r.Name + " " + r.Key), "shut" if r.Status in ("Closed", "Ancient") else r.Status
    if tag:
        ids.append(("tag", r.Iso, ALSO.get(tag[0], tag[0])))
    else:
        if r.Capacity >= 40000:
            ids.append(("c", side, r.Iso, town, r.Capacity))
        for w in set(short(r.Name).split()) - COMMON - set(town.split()) - set(norm(NAME[r.Iso]).split()):          # another spelling of the same name in the same town
            if len(w) > 3 and side != "Planned":
                ids.append(("w", side, r.Iso, town, w))
    if r.Iso == "SG" and "National Stadium" in r.Name:
        ids.append(("tag", "SG", "National Stadium"))
    if r.Name in SAME:
        if SAME[r.Name] in KEYS.index:
            ids.append(("k", KEYS[SAME[r.Name]]))
        else:
            print("  no other name for", r.Name)
    for x in ids[1:]:
        par[root(x)] = root(ids[0])
rows = rows.assign(Id=[root(("k", k)) for k in rows.Key])
out = []
for _, x in rows.groupby("Id", sort=False):
    use, shut, plan = x[x.Status == "In use"], x[(x.Status == "Closed") | (x.Status == "Ancient")], x[x.Status == "Planned"]
    main = shut[shut.List == "List of closed stadiums by capacity"]
    if len(use) and len(main) and "conflict" in sys.argv:
        print("both", use.Name.iloc[0], use.List.tolist(), main.Closed.tolist())
    if "same" in sys.argv and use.Capacity.max() >= 40000 and use.Name.nunique() > 1:
        print(use.City.iloc[0], "=", *use.Name.unique(), sep=" | ")
    gone = len(main) and "List of stadiums by capacity" not in set(use.List)          # two lists still name stadiums that are closed
    if len(use) and not gone:
        out.append(("In use", use))
    if len(main) or (len(shut) and not len(use)):
        out.append(("Closed", main if len(main) else shut))
    if len(plan):
        out.append(("Planned", plan))
v = []
for st, x in out:
    f = x.iloc[0]
    sp = list(dict.fromkeys(q for s in x.Sports for q in s))
    sp = [q for q in sp if q != "Tennis" or len(sp) == 1]          # the tennis list also has football grounds and halls that once had a match
    t = x[x.Town.notna()]
    year = lambda c, big=max: next((big(map(int, y)) for y in x[c].map(lambda s: re.findall(r"\b(1[89]\d\d|20\d\d)\b", s)) if y), None)
    v.append(dict(Part=st, Stadium=f.Name, Capacity=int(f.Capacity), Iso=f.Iso, City=t.Town.iloc[0] if len(t) else f.City, Lat=t.Lat.iloc[0] if len(t) else None, Lon=t.Lon.iloc[0] if len(t) else None, Population=int(t.Pop.iloc[0]) if len(t) and t.Pop.iloc[0] > 0 and not t.Part_of.iloc[0] else None, Sports=sp, Ancient=(x.Status == "Ancient").any(),
                  Year=year("Closed") if st == "Closed" else year("Opened", min) if st == "Planned" else None, Spread=int(x.Capacity.max() - x.Capacity.min()), Lists=len(x)))
v = pd.DataFrame(v)

# the table of the report
v["Country"] = v.Iso.map(NAME)
v["Continent"] = v.Iso.map(CONT)
v["Sport"] = v.Sports.map(lambda s: s[0] if s else "Not given")
v.loc[v.Sport == "Australian football", "Sport"] = "Other"
v.loc[v.Sport == "Gaelic games", "Sport"] = "Other"
BAND = ["1 Under 40,000", "2 40,000 to 49,999", "3 50,000 to 59,999", "4 60,000 to 79,999", "5 80,000 and more"]
v["Size_band"] = pd.cut(v.Capacity, [0, 39999, 49999, 59999, 79999, 1e9], labels=BAND).astype(str)
v["Big"] = v.Capacity.ge(40000).astype(int)
v["Decade"] = v.Year.map(lambda y: f"{int(y) // 10 * 10}s" if y == y and y else "Not given")
v["Label"] = (v.Stadium + ", " + v.City).str.strip(", ")
v.loc[v.Ancient, "Part"] = "Ancient"
same = v.groupby(["Part", "Label"]).cumcount()
v["Label"] += same.map(lambda i: "" if i == 0 else f" ({i + 1})")
use = v[v.Part == "In use"]
sp = use.assign(Sport=use.Sports).explode("Sport").dropna(subset="Sport").copy()
sp["Part"] = "Sport"
sp["Sport_rank"] = sp.groupby("Sport").Capacity.rank(ascending=False, method="first").astype(int)
race = d[d.Status == "Race track"].drop_duplicates("Key")
race = pd.DataFrame({"Part": "Race track", "Stadium": race.Name, "Label": race.Name, "Capacity": race.Capacity.astype(int), "Iso": race.Iso, "City": race.City, "Country": race.Iso.map(NAME), "Continent": race.Iso.map(CONT), "Sport": "Motor racing"})
t = pd.concat([v, sp, race])
# dots of the map: stadiums in one town stand next to each other
t["Lon_dot"], t["Lat_dot"] = t.Lon, t.Lat
m = (t.Part == "In use") & (t.Big == 1) & t.Lat.notna()
k = t[m].sort_values("Capacity", ascending=False).groupby(["Lat", "Lon"]).cumcount()
t = t.reset_index(drop=True)
m = (t.Part == "In use") & (t.Big == 1) & t.Lat.notna()
k = t[m].groupby(["Lat", "Lon"]).cumcount()
t.loc[m, "Lon_dot"] += k * 0.9
t["Town_ratio"] = (t.Capacity / t.Population).round(3)
t = t.rename(columns={"Stadium": "Name", "Label": "Stadium"})[["Part", "Name", "Stadium", "City", "Country", "Continent", "Sport", "Capacity", "Size_band", "Big", "Year", "Decade", "Sport_rank", "Population", "Town_ratio", "Lon_dot", "Lat_dot"]].rename(columns={"Year": "Year_no", "Lon_dot": "Lon", "Lat_dot": "Lat"})
for c in ("Size_band", "Decade"):
    t[c] = t[c].fillna("(not used)")
for c in ("Year_no", "Big", "Sport_rank", "Population"):
    t[c] = t[c].astype("Int64")
if __name__ == "__main__":
    CLEAN.mkdir(exist_ok=True)
    t.to_csv(CLEAN / "stadiums.csv", index=False)
    print(len(t), t.groupby("Part").agg(n=("Name", "size"), big=("Big", "sum"), cap=("Capacity", "sum")).to_string(), t.isna().sum().to_dict())
