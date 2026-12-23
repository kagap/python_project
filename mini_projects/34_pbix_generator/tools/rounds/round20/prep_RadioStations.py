"""Round 20: radio stations on the internet. python -I prep_RadioStations.py RAW_DIR CLEAN_DIR
The rows of Part = All stations are the stations; the rows of Part = Decade are the decades that stations name in their tags (one station can name several)."""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

raw, clean = Path(sys.argv[1]) / "RadioStations", Path(sys.argv[2])
# The genre with the most fitting tags wins; at a tie the one that comes first here. Stations without tags are judged by their name.
GENRE = [
    ("Faith", r"christ(?!mas)|gospel|relig|cathol|islam|quran|coran|bible|worship|church|kirche|evang|katol|católic|catholique|spiritual|praise|prayer|ortodox|orthodox|cristian|muslim|hindu|bhakti|jewish|adventis"),
    ("Sport", r"\bsports?\b|deporte|esporte|football|futbol|soccer"),
    ("News and talk", r"news|talk|notici|informa|actualit|nachrichten|politic|speech|wiadomo|новост|spoken|podcast|comedy|\bnpr\b|public radio|culture|cultura|education|university"),
    ("Classical", r"classical|klassik|clásica|classique|opera|baroque|symphon|orchestr|piano|klasyczn|классик"),
    ("Jazz and blues", r"jazz|blues|swing|bossa"),
    ("Hip-hop, soul and R&B", r"hip.?hop|\brap\b|r ?[&n']+ ?b\b|\brnb\b|\bsoul\b|funk|urban|motown"),
    ("Electronic and dance", r"dance|electro|house|techno|trance|\bedm\b|disco|drum and bass|dnb|dubstep|club|hardstyle|synth|eurodance"),
    ("Rock and metal", r"rock|metal|punk|grunge|indie|alternative|hardcore"),
    ("Country and folk", r"country|folk|bluegrass|americana|schlager|volksmusik|celtic|traditional|laiko|laika|λαϊκ|entexn|greek music|polka|manele|turbo"),
    ("Latin", r"latin(?!oam)|salsa|cumbia|reggaeton|bachata|merengue|tropical|banda|grup[ei]r|ranchera|norteñ|mariachi|regional mexican|mexicana|vallenato|samba|sertanej|forr[oó]|tango|\bmpb\b|pagode"),
    ("Reggae, Bollywood and world", r"reggae|\bska\b|dancehall|afro|world music|bollywood|desi|tamil|k-?pop|j-?pop|anime|arabic music|caribbean|soca|zouk"),
    ("Calm", r"chill|ambient|lounge|relax|easy listening|meditat|sleep|new age|downtempo|nature|soft|instrumental"),
    ("Oldies", r"oldies|classic hits|retro|\b[2-9]0'?s\b|19[3-9]0s?|nostalg|golden|evergreen|gold\b|década|vintage"),
    ("Pop and hits", r"\bpop\b|hits?\b|top ?40|top ?100|charts?|adult contemporary|\bchr\b|\bac\b|contempor|romántic|romantic|love|variety|hot ac"),
]
GENRE = [(k, re.compile(r, re.I)) for k, r in GENRE]
NAMES = {"US": "United States", "GB": "United Kingdom", "RU": "Russia", "NL": "Netherlands", "TR": "Turkey", "PH": "Philippines", "AE": "United Arab Emirates", "VE": "Venezuela", "BO": "Bolivia", "IR": "Iran", "KR": "South Korea", "KP": "North Korea",
         "TW": "Taiwan", "MD": "Moldova", "SY": "Syria", "TZ": "Tanzania", "CD": "DR Congo", "CG": "Congo", "LA": "Laos", "PS": "Palestine", "DO": "Dominican Republic", "MK": "North Macedonia", "VA": "Vatican", "BN": "Brunei", "CI": "Ivory Coast", "FM": "Micronesia"}
LANG = {"american english": "English", "british english": "English", "brazilian portuguese": "Portuguese", "español": "Spanish", "castellano": "Spanish", "mexican spanish": "Spanish", "deutsch": "German", "français": "French", "mandarin": "Chinese", "swiss german": "German",
        "español mexico": "Spanish", "mandarin chinese": "Chinese", "standard chinese": "Chinese", "中文": "Chinese", "русский": "Russian", "polski": "Polish", "italiano": "Italian"}


def genre(tags, name):
    for words in ([t.strip() for t in tags.split(",") if t.strip()], [name]):
        best, n = "", 0
        for k, r in GENRE:
            c = sum(bool(r.search(w)) for w in words)
            if c > n:
                best, n = k, c
        if best:
            return best
    return "No genre given"


def language(t):
    q = list(dict.fromkeys(LANG.get(w.strip(), w.strip().title()) for w in t.lower().split(",") if w.strip()))
    q = list(dict.fromkeys("Spanish" if re.match("Españ|Castell|Spanish", w) else "Portuguese" if re.match("Portug", w) else "Romanian" if re.match("Rom[aâ]n[iaă]", w) else "English" if re.match("English", w) else "German" if re.match("German |Deutsch", w) else w for w in q))
    q = [w for w in q if w not in ("Music", "Instrumental", "Various", "Multilingual")]
    return "Not given" if not q else q[0] if len(q) == 1 else "Two or more"


def country(code, name):
    if not code:
        return "Not given"
    return NAMES.get(code) or re.sub(r"^The | \(.*|^(Islamic |Bolivarian |Plurinational |United )?(Republic|State) Of ", "", name)


s = pd.DataFrame(json.load(open(raw / "stations.json", encoding="utf-8")))
d = pd.DataFrame(dict(Part="All stations", Station=s["name"].fillna("").str.replace(r"\s+", " ", regex=True).str.strip().str[:70], Country=[country(a, b) for a, b in zip(s.countrycode, s.country)], Language=s.language.fillna("").map(language),
                      Genre=[genre(a or "", b or "") for a, b in zip(s.tags, s["name"])], Format=s.codec.str.split(",").str[0].replace({"UNKNOWN": "Not known", "": "Not known", "FLV": "Other", "MP4": "Other"}),
                      Bitrate=s.bitrate.where((s.bitrate > 0) & (s.bitrate <= 2000), 0), Clicks=s.clickcount, Votes=s.votes, Lon=pd.to_numeric(s.geo_long), Lat=pd.to_numeric(s.geo_lat), Decade="No decade"))
d["Station"] = d.Station.where(d.Station != "", "(no name)")
d["Station"] = d.Station.mask(d.Station.str.contains("\ufffd"), "(name unreadable in the source)")
d["Bitrate_band"] = pd.cut(d.Bitrate, [-1, 0, 63, 95, 127, 128, 191, 256, 99999], labels=["9 Not known", "1 Under 64", "2 64 to 95", "3 96 to 127", "4 128", "5 129 to 191", "6 192 to 256", "7 Over 256"]).astype(str)
ok = d.Lon.between(-180, 180) & d.Lat.between(-90, 90) & ~((d.Lon.abs() < 0.5) & (d.Lat.abs() < 0.5))
d.loc[~ok, ["Lon", "Lat"]] = np.nan
q = 2
cx, cy = (d.Lon // q * q + q / 2), (d.Lat // q * q + q / 2)
d["Cell"] = np.where(ok, cx.fillna(0).astype(int).astype(str) + " / " + cy.fillna(0).astype(int).astype(str), "No place")
d["Cell_lon"], d["Cell_lat"] = cx, cy
d["Place_known"] = ok.astype(int)
known = d[ok & (d.Genre != "No genre given")]
lead = known.groupby(["Cell", "Genre"]).size().rename("n").reset_index().sort_values(["Cell", "n", "Genre"], ascending=[True, False, True]).drop_duplicates("Cell").set_index("Cell").Genre
d["Cell_genre"] = d.Cell.map(lead).fillna("No genre given")
top = d.Language.value_counts()
d["Language"] = d.Language.where(d.Language.map(top) >= 5, "Another language")
d["Top_rank"] = (d.Clicks.rank(method="first", ascending=False) <= 26).astype(int)
rows = []
for i, t in enumerate(s.tags.fillna("")):
    found = set()
    for m in re.finditer(r"\b(19|20)?([0-9])0'?s\b", t.lower()):
        c = m[1] or ("20" if m[2] in "01" else "19")
        if c + m[2] >= "193" and c + m[2] <= "201":
            found.add(c + m[2] + "0s")
    rows += [(i, f) for f in found]
x = pd.DataFrame(rows, columns=["i", "Decade"])
e = d.loc[x.i].copy()
e["Decade"], e["Part"] = x.Decade.values, "Decade"
d = pd.concat([d, e], ignore_index=True)
d["Bitrate"] = d.Bitrate.astype(int)
d.drop(columns=["Lon", "Lat"]).to_csv(clean / "radio.csv", index=False, encoding="utf-8")
if len(sys.argv) > 3:
    a = d[d.Part == "All stations"]
    for c in ("Genre", "Country", "Language", "Format", "Bitrate_band", "Cell_genre"):
        print(c, a[c].nunique(), a[c].value_counts().head(45).to_dict())
    print(e.Decade.value_counts().to_dict(), ok.sum(), a.Clicks.sum(), (a.Clicks == 0).mean(), a.Votes.sum())
    print(a.nlargest(25, "Clicks")[["Station", "Country", "Genre", "Clicks", "Votes", "Bitrate"]].to_string())
    print(a[a.Bitrate > 0].groupby("Genre").Bitrate.agg(["mean", "median"]).round(1))
    print(s[a.Genre.eq("No genre given").values & s.tags.ne("").values].tags.sample(30, random_state=1).tolist())
