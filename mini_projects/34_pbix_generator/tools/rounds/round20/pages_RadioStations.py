"""Round 20: radio stations on the internet."""
import pandas as pd
from pages1 import ch
from pages2 import WORLD, heat, rank, wmap

G = {"Pop and hits": "#E11D62", "News and talk": "#2F80ED", "Rock and metal": "#5B4B8A", "Electronic and dance": "#0E9AA7", "Oldies": "#FF9F1C", "Faith": "#D9A400", "Country and folk": "#2FA84F", "Latin": "#F4623A", "Hip-hop, soul and R&B": "#8E44EC", "Calm": "#7FC8E8", "Jazz and blues": "#1C5D99",
     "Classical": "#B08968", "Reggae, Bollywood and world": "#9BC53D", "Sport": "#EC7FB4", "No genre given": "#D5CCD3"}
RAIN = ["#E11D62", "#0E9AA7", "#FF9F1C", "#7C5CE0", "#2FA84F", "#2F80ED", "#D9A400", "#C04CC8"]
BAND = ["1 Under 64", "2 64 to 95", "3 96 to 127", "4 128", "5 129 to 191", "6 192 to 256", "7 Over 256"]
ST, DE = ["Part", ["All stations"]], ["Part", ["Decade"]]


def each(col, v):
    return [col, {x: RAIN[i % 8] for i, x in enumerate(v)}]


def pages(clean):
    d = pd.read_csv(clean / "radio.csv", keep_default_na=False)
    s = d[d.Part == "All stations"]
    land = [c for c in s.Country.value_counts().index if c != "Not given"][:16]
    lang = [c for c in s.Language.value_counts().index if c not in ("Not given", "Another language", "Two or more")][:20]
    known = ["Genre", [g for g in G if g != "No genre given"]]
    dec = sorted(d[d.Part == "Decade"].Decade.unique())
    dl = [c for c in d[d.Part == "Decade"].Country.value_counts().index if c != "Not given"][:9]
    return [
        dict(key="overview", tab="Map", kpi=["Stations", "Countries", "Languages", "Listens in a day", "Stations on the map"], rows=[
            [1, [[2.5, wmap("Stations that give their place: a dot for each square of two degrees, coloured by the leading genre", "Cell_genre", {k: v for k, v in G.items()}) | dict(filter=ST, also=["Place_known", [1]])],
                 [1, ch("clusteredBarChart", "Country", "Stations", "Countries with the most stations", filter=["Country", land], colors=each("Country", land), units=1)]]]]),
        dict(key="genres", tab="Genres", rows=[
            [1, [[1, ch("clusteredBarChart", "Genre", "Stations", "Stations by genre, where the genre is known", filter=known, colors=["Genre", G], units=1)],
                 [1.7, heat("Country", "Genre", "Share of the country", "What each country plays: share of its stations with a known genre", [12, 14], filter=["Country", land[:12]], also=known, first=105, size=7)]]],
            [0.62, [[1, ch("clusteredColumnChart", "Genre", "Listens per station", "Listens per station in one day: which genres are really switched on", filter=known, colors=["Genre", G])]]]]),
        dict(key="languages", tab="Languages", rows=[
            [1, [[1, ch("clusteredBarChart", "Language", "Stations", "Stations by language, if one is given", filter=["Language", lang], colors=each("Language", lang), units=1)],
                 [1, [ch("clusteredBarChart", "Language", "Listens per station", "Listens per station in one day", filter=["Language", lang[:12]], colors=each("Language", lang)),
                      ch("clusteredBarChart", "Language", "Countries", "Countries where the language is on air", filter=["Language", lang[:12]], colors=each("Language", lang), units=1)]]]]]),
        dict(key="sound", tab="Decades", title="Decades and sound quality", rows=[
            [1, [[1, ch("clusteredColumnChart", "Decade", "Stations naming the decade", "Which decade do stations play? Decades named in their tags", filter=DE, colors=each("Decade", dec), sort=["c", "Decade", "Ascending"], units=1)],
                 [1.1, heat("Country", "Decade", "Stations naming the decade", "Who plays which decade", [9, 9], filter=["Country", dl], also=DE, first=110, size=8)]]],
            [1, [[1.3, ch("clusteredColumnChart", "Bitrate_band", "Stations", "Sound quality: stations by bitrate (kbit/s), if known", filter=["Bitrate_band", BAND], colors=each("Bitrate_band", BAND), sort=["c", "Bitrate_band", "Ascending"], units=1)],
                 [1, ch("clusteredBarChart", "Genre", "Average bitrate", "Average bitrate by genre (kbit/s)", filter=known, colors=["Genre", G])]]]]),
        dict(key="onair", tab="On air", title="What people switched on", rows=[
            [1, [[1.5, rank(["Station", "Country", "Genre"], ["Listens in a day", "Best bitrate"], "Listens in a day", "The most played stations, the day before Christmas Eve", filter=["Top_rank", [1]], also=ST, size=9)],
                 [1, [ch("clusteredBarChart", "Country", "Listens in a day", "Listens by country of the station", filter=["Country", list(s.groupby("Country").Clicks.sum().drop("Not given").nlargest(10).index)], colors=each("Country", land), units=1),
                      ch("donutChart", "Format", "Stations", "Stations by format of the stream")]]]]]),
    ]


Q = '{T}[Part] = "All stations"'
C = lambda x, *f: f"CALCULATE({x}, KEEPFILTERS({Q})" + "".join(f", KEEPFILTERS({k})" for k in f) + ")"
P = {"RadioStations": dict(csv="radio.csv", pages=pages, title="Radio on the internet: 70,542 stations", style="jukebox", rows="Count rows", dims="Genre,Country,Language,Format,Bitrate_band,Decade,Part",
    about="All stations in Radio Browser, a community list of internet radio streams that apps use to find stations. Listeners add the stations by hand, so the list shows what its users care about: a country with few entries does not have few stations, and one broadcaster can be in the list many times with different streams. The genres were assigned by the author with keyword rules from the tags of a station or, without tags, from its name; 31,974 stations say nothing about their genre and are left out of the genre charts. A station can only have one genre here. 18,502 stations give no language and 4,317 give more than one. Only 25,395 stations give their coordinates, so the map shows about a third of them; its dots are squares of two degrees with the genre that leads there. Listens are the clicks that apps reported to Radio Browser in the 24 hours before the download on 23 December 2026: a click is a start of a stream, not a person or an audience, and the day is close to Christmas. Decades come from tags such as 80s; one station can name several. Bitrates are those reported by the stream and missing for 10,512 stations.",
    source="Radio Browser (radio-browser.info), complete list of stations from the web service de1.api.radio-browser.info, downloaded on 23 December 2026. The page of the service says that it can be used freely, without a guarantee that it works; it names no formal licence. Prepared: short country names, languages joined under one name, genre, decades, bitrate bands and map squares added.",
    m=[f"Stations={C('COUNTROWS({T})')}|#,0", "Countries=" + C("DISTINCTCOUNT({T}[Country])", '{T}[Country] <> "Not given"') + "|0", "Languages=" + C("DISTINCTCOUNT({T}[Language])", 'NOT {T}[Language] IN {"Not given", "Two or more", "Another language"}') + "|0",
       f"Listens in a day={C('SUM({T}[Clicks])')}|#,0", "Stations on the map=" + C("COUNTROWS({T})", "{T}[Place_known] = 1") + "|#,0",
       f"Listens per station=DIVIDE({C('SUM({T}[Clicks])')}, {C('COUNTROWS({T})')})|0.0",
       f"Share of the country=DIVIDE({C('COUNTROWS({T})')}, CALCULATE(COUNTROWS({{T}}), {Q}, {{T}}[Genre] <> \"No genre given\"))|0%",
       'Stations naming the decade=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Part] = "Decade"))|#,0', "Average bitrate=" + C("AVERAGE({T}[Bitrate])", "{T}[Bitrate] > 0") + "|0", "Best bitrate=" + C("MAX({T}[Bitrate])") + "|0",
       "Longitude=AVERAGE({T}[Cell_lon])|0.0", "Latitude=AVERAGE({T}[Cell_lat])|0.0"])}
