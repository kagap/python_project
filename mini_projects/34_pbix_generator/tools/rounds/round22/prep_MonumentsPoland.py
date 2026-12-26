"""Round 22: the clean table of the Polish monuments. python -I prep_MonumentsPoland.py RAW_DIR CLEAN_DIR"""
import json
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "MonumentsPoland", Path(sys.argv[2])
z = zipfile.ZipFile(RAW / "reg.zip")
d = pd.read_csv(z.open(next(n for n in z.namelist() if n.endswith(".csv"))), sep=";", encoding="cp1250", dtype=str, keep_default_na=False)
VOI = {"dolnośląskie": ("Lower Silesia", "02"), "kujawsko-pomorskie": ("Kuyavia-Pomerania", "04"), "lubelskie": ("Lublin", "06"), "lubuskie": ("Lubusz", "08"), "łódzkie": ("Łódź", "10"), "małopolskie": ("Lesser Poland", "12"), "mazowieckie": ("Masovia", "14"),
       "opolskie": ("Opole", "16"), "podkarpackie": ("Subcarpathia", "18"), "podlaskie": ("Podlasie", "20"), "pomorskie": ("Pomerania", "22"), "śląskie": ("Silesia", "24"), "świętokrzyskie": ("Holy Cross", "26"), "warmińsko-mazurskie": ("Warmia-Masuria", "28"),
       "wielkopolskie": ("Greater Poland", "30"), "zachodniopomorskie": ("West Pomerania", "32")}
# English names of the most common kinds
TYPE = {"budynek mieszkalny": "Dwelling house", "kościół": "Church", "kamienica": "Town house", "park": "Park", "dwór": "Manor house", "mur/ogrodzenie": "Wall or fence", "pałac": "Palace", "cmentarz rzymskokatolicki": "Roman Catholic cemetery", "kaplica": "Chapel", "willa": "Villa",
        "ogród": "Garden", "zespół - dwór": "Manor complex", "Otoczenie zabytku": "Surroundings of a monument", "dzwonnica": "Bell tower", "budynek gospodarczy": "Outbuilding", "oficyna mieszkalna": "Dwelling annex", "spichlerz (folwarczny/chłopski)": "Farm granary", "kapliczka": "Wayside shrine",
        "cmentarz protestancki": "Protestant cemetery", "plebania": "Rectory", "budynek administracyjny": "Office building", "stajnia": "Stable", "szkoła": "School", "zespół - pałac": "Palace complex", "zespół - kościół": "Church complex", "chałupa": "Cottage", "cmentarz I wojna światowa": "First World War cemetery",
        "miasto": "Historic town layout", "obora": "Cowshed", "stodoła": "Barn", "brama": "Gate", "zieleń towarzysząca": "Greenery", "cerkiew": "Eastern church (cerkiew)", "klasztor": "Monastery", "aleja": "Avenue of trees", "magazyn": "Warehouse", "zamek": "Castle", "zespół - folwark": "Manor farm", "mauzoleum": "Mausoleum",
        "koszary": "Barracks", "młyn": "Mill", "ratusz": "Town hall", "schron": "Bunker", "cmentarz żydowski": "Jewish cemetery", "dworzec": "Railway station", "wieża ciśnień": "Water tower", "wiatrak": "Windmill", "kuźnia": "Forge", "most": "Bridge", "szpital": "Hospital", "synagoga": "Synagogue",
        "cmentarz greckokatolicki": "Greek Catholic cemetery", "cmentarz prawosławny": "Orthodox cemetery", "cmentarz II wojna światowa": "Second World War cemetery", "fort": "Fort", "baszta": "Defensive tower", "karczma": "Inn", "browar": "Brewery", "gorzelnia": "Distillery", "szałas": "Shepherd's hut", "hotel": "Hotel", "teatr": "Theatre"}
RULE = [("Public buildings and other", r"dom kultury|bursa|dom zdrojowy|klubu sport|widowiskowo|schronisko|pawilon wystaw|zoologiczny|^pralnia$|^pensjonat|łazienki"), ("Industry and transport", r"nastawni|wiata peron|elektr"),
        ("Surroundings and walls", r"^Otoczenie|mur/ogrodzenie|mur oporowy|^brama$|brama/furtka|^ogrodzenie|schody|nawierzchnia"),
        ("Cemeteries and tombs", r"cmentarz|mauzoleum|nagrobek|grob|kostnica|pogrzeb|krypta|kwatera|krematorium|lapidarium"),
        ("Churches and shrines", r"kości[oó]ł|kapli|cerkiew|klasztor|dzwonnica|synagoga|plebania|kanonia|organist|erem|wikar|zakrystia|dom parafialny|dom modlitwy|seminarium|meczet|zbór|bożnic|katedr|kalwari|krzyż|bazylik|opactw|kruchta|wieża kościelna|kolegiat|sakraln|mykwa|molenn|kuri|kapituł|biskup|pastor|zakon|wieża kościoła"),
        ("Castles and forts", r"zamek|^fort|zespół - fort|obron|baszt|bastion|schron|koszar|warowni|fortecz|fosa|umocnieni|arsena|działobit|miejski$|brama miejska|wartowni|prochowni|twierdz|sztab|bateri|kazamat|barbakan|kurtyn|rawelin|kaponier|militar|wojskow|szaniec|ujeżdżalnia|kordegard|blokhauz|rogatka|strzelnic|poterna|lunet|reduta|donżon|kojec|ostróg"),
        ("Farm buildings", r"gospodarcz|spichlerz \(folw|stajni|obora|stodoła|folwark|chlew|owczarni|szałas|wozownia|zagrod|lamus|gołęb|kuźni|piwnica|kurnik|wiatrak|młyn|gorzelni|lodowni|spichlerz|suszarni|szklarni|jałow|cielętni|bacówk|tartak|wiata|sad$|rolnicz|bróg|piekarnia|dziedziniec gosp|gumno|budynek inwentarski|wędzarni"),
        ("Parks and gardens", r"park|ogród|ogrod|aleja|zieleń|oranżeri|pawilon parkowy|fontann|altan|drzew|staw|planty|skwer|wzgórze|grot|gloriet|palmiarni|bulwar|promenad|kompozycj"),
        ("Palaces and manors", r"dwór|pałac|rezydenc|rządcówk"),
        ("Industry and transport", r"przemysł|fabryk|magazyn|kolej|dworzec|most|wiadukt|wieża ciśnień|lokomotyw|parowoz|kotłowni|maszynowni|szyb|kopaln|hut|browar|warsztat|elektro|elektrown|trafostac|pompowni|śluz|jaz |kanał|hydrot|ujęcie wody|komin|tunel|przepust|tkalni|przędzalni|odlewni|słodowni|wyciąg|gazowni|garaż|zbiornik|portow|dźwig|żuraw|latarni|przemysł|cegielni|piec|stolarni|waga|produkc|rzeźni|młotowni|walcowni|hala|cukrowni|farbiarni|zajezdni|papierni|stacja|peron|parowozowni|transformator|wodoc|filtr|bocznic|sortowni|chłodni|technicz|osadnik|zapora|drog|kuźnic|sterowni|węz|kruszarni|gisern|modelarni|akumulat|sprężarkown|rozdzielni|garbarni|ładown|parownia|wozówka|taśmoc|kład|przystań|nabrzeż|tama|hamerni|akwedukt|wieża wod|warzeln|tężni|rampa|wytwórni|łazienki górn|młot|pralni|spalarni|cechowni|lampiarni|tram|silos|suwnic|estakad|kocioł"),
        ("Houses", r"mieszkaln|kamienica|willa|chałupa|oficyna|dom |^dom$|czworak|domek|wielorodzinn|fasada|gajówka|leśniczówk|baraki? mieszk|łącznik|dozorc|kordegarda|ośmiorak|dwojak|sześciorak|dom$|robotnicz"),
        ("Towns and streets", r"^miasto|^wieś|^ulica|^plac|osiedle|dzielnica|^osada|założenie|układ|dziedziniec|podwórze|rynek|urbanist|ruralist|przedmieście|zabudow|kwartał")]


def group(f):
    f = f.strip()
    return next((g for g, r in RULE if re.search(r, f)), "Public buildings and other")


ROM = {"X": 10, "V": 5, "I": 1}


def roman(s):
    v = [ROM[c] for c in s]
    return sum(-a if i + 1 < len(v) and a < v[i + 1] else a for i, a in enumerate(v))


def century(t):
    """The century in which the building began: from the first year or the first Roman numeral of the text."""
    if re.search(r"n\.? ?e", t):
        return None
    y = re.search(r"\b(\d{4})\b", t)
    r = re.search(r"\b([XVI]+)\b", t)
    if y and not (r and r.start() < y.start()):
        c = (int(y[1]) - 1) // 100 + 1
        return c if 8 <= c <= 21 else None
    c = roman(r[1]) if r else None
    return c if c and 8 <= c <= 21 else None


def year(t):
    """An exact year of the start, only when the text gives one year or a span of at most ten years."""
    m = re.fullmatch(r"(?:ok\. )?(\d{4})(?: r\.)?(?: - (\d{4})(?: r\.)?)?", t.strip())
    return int(m[1]) if m and (not m[2] or 0 <= int(m[2]) - int(m[1]) <= 10) else None


MAT = {"ceglane": "Brick", "drewniane": "Wood", "kamienne": "Stone", "szachulcowe": "Timber frame", "mur pruski": "Timber frame", "betonowe": "Concrete", "żelbetonowe": "Concrete", "metalowe": "Metal", "ziemne": "Earth"}
STY = {"barokowy": "Baroque", "klasycystyczny": "Classicist", "neogotycki": "Gothic Revival", "eklektyczny": "Eclectic", "gotycki": "Gothic", "modernistyczny": "Modernist", "ludowy": "Folk", "secesyjny": "Art Nouveau", "renesansowy": "Renaissance", "neoklasycystyczny": "Neoclassical",
       "neorenesansowy": "Renaissance Revival", "neobarokowy": "Baroque Revival", "neoromański": "Romanesque Revival", "romański": "Romanesque", "socrealistyczny": "Socialist Realist", "zakopiański": "Zakopane"}
FAITH = {"cmentarz rzymskokatolicki": "Roman Catholic", "cmentarz protestancki": "Protestant", "cmentarz żydowski": "Jewish", "cmentarz greckokatolicki": "Greek Catholic", "cmentarz prawosławny": "Orthodox", "cmentarz I wojna światowa": "First World War", "cmentarz II wojna światowa": "Second World War"}
f = d.FUNKCJA.str.strip()
c = d.CHRONOLOGIA.map(century)
CEN = lambda v: "Not known" if v != v or v is None else ("13th or before" if v <= 13 else "20th or after" if v >= 20 else f"{int(v)}th")
t = pd.DataFrame({"Part": "Monument", "Kind": f.map(group), "Monument_type": f.map(TYPE).fillna("Another type"), "Voivodeship": d.WOJEWODZTWO.map(lambda v: VOI[v][0]), "County": d.POWIAT, "Town": d.MIEJSCOWOSC, "Century": c.map(CEN), "Start_year": d.CHRONOLOGIA.map(year),
                  "Material": d.MATERIAL_BUDOWY.map(MAT).fillna("Not known or other"), "Building_style": d.STYL_ARCHITEKTONICZNY.map(STY).fillna("Not known or other"), "Cemetery": f.map(FAITH).fillna("Not a cemetery of these kinds"), "Entry_date": d.DATA_WPISU, "Entry_year": d.DATA_WPISU.str[:4].astype(int), "Monuments_n": 1})
t.loc[t.Entry_year.lt(1927), ["Entry_date", "Entry_year"]] = ["", None]           # two rows with the year 1900 stand for an unknown date
E = [(1945, "1 Before the war"), (1959, "2 1946 to 1959"), (1969, "3 1960s"), (1979, "4 1970s"), (1989, "5 1980s"), (1999, "6 1990s"), (2009, "7 2000s"), (2019, "8 2010s"), (2030, "9 2020 to 2026")]
t["Entry_period"] = t.Entry_year.map(lambda y: next(n for e, n in E if y <= e) if y == y else "Not known")
t["Build_decade"] = t.Start_year.map(lambda y: y // 10 * 10)
other = f[t.Kind.eq("Public buildings and other")].value_counts()
print(t.Kind.value_counts().to_dict(), "\nREST", other.head(120).to_dict())
for g, _ in RULE:
    print(g, f[t.Kind.eq(g)].value_counts().index[:70].tolist())
print("no century", d[c.isna()].CHRONOLOGIA.value_counts().head(25).to_dict())
# positions of the municipalities (Wikidata): code of 7 digits, the last one the type; town and countryside of one municipality are one dot
g = pd.DataFrame([(x["t"]["value"], x["n"]["value"], *map(float, x["p"]["value"][6:-1].split())) for x in json.loads((RAW / "gmina.json").read_text("utf-8"))["results"]["bindings"]], columns=["t", "n", "lon", "lat"])
g["t"] = g.t.map(lambda s: s[1:3] + s[5:] if len(s) == 10 else s)          # some codes are the longer statistical ones
clean = lambda s: re.sub(r"^(gmina|miasto|powiat) |( ?- (?:[Mm]iasto|[Oo]bszar [Ww]iejski|gmina wiejska)| \((gm\. miejska|Szczecińska|Jędrzejowska|wiejska|miejska)\))$", "", re.sub(r"^gmina (wiejska|miejska) ", "", s)).strip()
code = {v[1]: k for k, v in VOI.items()}
pow_ = {r.t: re.sub(r"^powiat (grodzki )?", "", r.n) for r in g[g.t.str.len().eq(4)].itertuples()}
m = g[g.t.str.len().eq(7)].copy()
m["voi"], m["name"] = m.t.str[:2].map(code), m.n.map(clean)
m["pow"] = m.t.str[:4].map(pow_).where(~m.t.str[2].isin(["6", "7"]), m["name"])
key = pd.DataFrame({"voi": d.WOJEWODZTWO, "pow": d.POWIAT, "name": d.GMINA.map(clean)})
pos = m.groupby(["voi", "pow", "name"])[["lon", "lat"]].median().reset_index()
city = g[g.t.str.len().eq(4)].assign(voi=lambda x: x.t.str[:2].map(code), pow=lambda x: x.t.map(pow_))
city = city[city.t.str[2].isin(["6", "7"])].assign(name=lambda x: x["pow"]).groupby(["voi", "pow", "name"])[["lon", "lat"]].median().reset_index()
pos = pd.concat([pos, city]).drop_duplicates(["voi", "pow", "name"], keep="last")
uniq = m.drop_duplicates(["voi", "name", "pow"]).groupby(["voi", "name"]).filter(lambda x: len(x) == 1).groupby(["voi", "name"])[["lon", "lat"]].median()          # county not matched: the name is unique in the voivodeship
k = key.merge(pos, "left", ["voi", "pow", "name"])
miss = k.lon.isna()
fill = key[miss.values].join(uniq, on=["voi", "name"])
k.loc[miss, ["lon", "lat"]] = fill[["lon", "lat"]].values
print("municipalities", key.drop_duplicates().shape, "without a position", key[k.lon.isna().values].value_counts().head(60).to_dict(), k.lon.isna().sum())
k["Kind"], k["wood"], k["frame"], k["mat"] = t.Kind.values, t.Material.eq("Wood").values, t.Material.eq("Timber frame").values, t.Material.ne("Not known or other").values
p = k.dropna(subset="lon").groupby(["voi", "pow", "name"]).agg(Cell_lon=("lon", "first"), Cell_lat=("lat", "first"), n=("Kind", "size"), wood=("wood", "sum"), frame=("frame", "sum"), mat=("mat", "sum")).reset_index()
real = k[~k.Kind.isin(["Surroundings and walls", "Public buildings and other"]) & k.lon.notna()]
lead = real.groupby(["voi", "pow", "name", "Kind"]).size().reset_index(name="x").sort_values(["x", "Kind"], ascending=[False, True]).drop_duplicates(["voi", "pow", "name"])
p = p.merge(lead[["voi", "pow", "name", "Kind"]].rename(columns={"Kind": "Leading_kind"}), "left").fillna({"Leading_kind": "Public buildings and other"})


def wood(r):
    if not r.mat:
        return "(material not known)"
    s, q = r.wood / r.mat, r.frame / r.mat
    return "Timber frame, a fifth or more" if q >= 0.2 and q >= s else "Wood, a half or more" if s >= 0.5 else "Wood, a fifth to a half" if s >= 0.2 else "Mostly brick and stone"


place = pd.DataFrame({"Part": "Municipality", "Cell": p["name"] + " (" + p["pow"] + ")", "Voivodeship": p.voi.map(lambda v: VOI[v][0]), "Leading_kind": p.Leading_kind, "Wood_band": p.apply(wood, axis=1), "Cell_lon": p.Cell_lon.round(4), "Cell_lat": p.Cell_lat.round(4), "Dot_monuments": p.n})
o = pd.concat([t, place])
for x in ("Entry_date", "Start_year", "Build_decade", "Entry_year", "Monuments_n", "Dot_monuments"):
    o[x] = o[x].astype("Int64") if x != "Entry_date" else o[x].fillna("")
for x in ("Kind", "Monument_type", "County", "Town", "Century", "Material", "Building_style", "Cemetery", "Entry_period", "Cell", "Leading_kind", "Wood_band"):
    o[x] = o[x].fillna("(all)")
o.to_csv(CLEAN / "monuments.csv", index=False)
print(len(o), len(place), place.Cell.duplicated().sum(), place.Wood_band.value_counts().to_dict(), place.Leading_kind.value_counts().to_dict(), place[["Cell_lon", "Cell_lat"]].describe())
