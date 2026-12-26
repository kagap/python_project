"""Round 22: genres and styles of recorded music."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

G = {"Rock": "#D62839", "Pop": "#FF5FA2", "Funk and soul": "#F0672A", "Blues": "#1D4E9E", "Jazz": "#F2A100", "Classical": "#8D6E4F", "Stage and screen": "#5A6B7F", "Folk, world and country": "#4C9A3B", "Latin": "#C9C21B", "Reggae": "#0B7A4B", "Hip hop": "#7A3FD1", "Electronic": "#18B6C9",
     "Spoken word and sounds": "#B5A7C9", "For children": "#FF9E80", "Brass and military": "#3C2A52"}
MAIN = [g for g in G if g not in ("Brass and military", "For children", "Spoken word and sounds")]
DEC = [f"{y}s" for y in range(1950, 2030, 10)]
DC = dict(zip(DEC, ("#8D6E4F", "#F2A100", "#F0672A", "#FF5FA2", "#7A3FD1", "#2E8FE0", "#18B6C9", "#4C9A3B")))
L = dict(labels=False)
part = lambda p: ["Part", [p]]
PAIR = ["#FF5FA2", "#18B6C9", "#D62839", "#4C9A3B", "#C9C21B", "#F2A100", "#F0672A", "#7A3FD1", "#2E8FE0", "#5A6B7F", "#0B7A4B", "#1D4E9E", "#B5A7C9", "#8D6E4F"]


def pages(clean):
    d = pd.read_csv(clean / "music.csv", keep_default_na=False, low_memory=False)
    n = lambda q: q.assign(N=pd.to_numeric(q.Works_n))
    st = n(d[d.Part == "Style"])
    tops = st.groupby("Style").N.sum().nlargest(20).index
    own = st.drop_duplicates("Style").set_index("Style").Genre
    hs = ["Swing", "Rock & Roll", "Soul", "Psychedelic Rock", "Reggae", "Country", "Disco", "New Wave", "Synth-pop", "Euro House", "House", "Drum n Bass", "Punk", "Techno", "Black Metal", "Ambient", "Vaporwave"]
    pk = d[d.Part == "Peak"].assign(late=lambda q: pd.to_numeric(q.Late_n) / pd.to_numeric(q.Works_n))
    young = pk.nlargest(14, "late")
    old = pk.nsmallest(20, "late")
    assert old.late.max() < 0.05
    col = lambda v: ["Style", {s: G[own[s]] for s in v}]
    pairs = list(n(d[d.Part == "Pair name"]).nlargest(14, "N").Pair)
    art = n(d[d.Part == "Artist"]).nlargest(14, "N")
    words = sorted(d[d.Part == "Word"].Word.unique())
    return [
        dict(key="overview", tab="Record", kpi=["Works", "Artists", "Styles", "Works by Mozart", "In two genres or more"], prec=["In two genres or more"], rows=[
            [1, [[1.3, dict(kind="map", cell="Dot", m=["Across", "Up"], series="Genre", title="The record of recorded music: each ring is five years, from 1950 inside to 2024 outside, shared out by genre", ranges=[[-52, 52], [-32.5, 32.5]], colors=G, filter=part("Dot"))],
                 [1, [ch("clusteredBarChart", "Genre", "Works in the genre", "The twelve largest genres; a work can have several", filter=["Genre", MAIN], also=part("Genre"), colors=["Genre", G], units=1000),
                      ch("clusteredColumnChart", "Decade", "Works", "Works by decade of the first release (2020s to November 2026)", filter=["Decade", DEC], also=part("All"), colors=["Decade", DC], sort=["c", "Decade", "Ascending"], units=1000)]]]]]),
        dict(key="time", tab="Decades", title="Seventy-five years of genres", rows=[
            [1.15, [[1, ch("hundredPercentStackedColumnChart", "Year_no", "Works in the genre", "Share of the genres by year, 1950 to November 2026", series="Genre", filter=part("Genre"), also=["Decade", DEC], colors=["Genre", G], years=[1949, 2027], **L)]]],
            [1, [[1, ch("lineChart", "Year_no", "Works in the genre", "Five genres, works a year (2026 to November)", series="Genre", filter=["Genre", ["Rock", "Pop", "Electronic", "Jazz", "Hip hop"]], also=part("Genre"), colors=["Genre", G], years=[1949, 2027], **L)],
                 [1, heat("Genre", "Decade", "Share of the decade", "Share of the genre in its decade", [12, 8], filter=["Genre", MAIN], also=["Decade", DEC], size=9, first=150)]]]]),
        dict(key="styles", tab="Styles", title="Styles that rise and fall", rows=[
            [1, [[1, ch("clusteredBarChart", "Style", "Works in the style", "The twenty most common styles, coloured by their main genre", filter=["Style", list(tops)], also=part("Style"), colors=col(tops), units=1000)],
                 [1.35, heat("Style", "Decade", "Works in 1,000", "The life of a style: works with it in every 1,000 of the decade", [len(hs), 8], filter=["Style", hs], also=["Decade", DEC], size=9, first=120)]]]]),
        dict(key="peaks", tab="Peaks", title="Yesterday and today", rows=[
            [1, [[1, ch("clusteredBarChart", "Style", "Share from 2016 to 2025", "The youngest styles: share of their works from 2016 to 2025", filter=["Style", list(young.Style)], also=part("Peak"), colors=col(young.Style))],
                 [1, rank(["Style", "Genre"], ["Best year", "Works since 1950", "Share from 2016 to 2025"], "Works since 1950", "The faded styles: under 5 in 100 of their works are from the last ten years", filter=["Style", list(old.Style)], also=part("Peak"), size=10)]]]]),
        dict(key="mixes", tab="Mixes", title="Mixes, names and words", rows=[
            [1, [[1, ch("clusteredBarChart", "Pair", "Works in both genres", "The most common pairs of genres", filter=["Pair", pairs], colors=["Pair", dict(zip(pairs, PAIR))], units=1000)],
                 [1, ch("clusteredBarChart", "Artist", "Works by artist", "Mozart leads: works by the first name on the cover", filter=["Artist", list(art.Artist)], colors=["Artist", {a: G[g] for a, g in zip(art.Artist, art.Genre)}], units=1)]]],
            [1.1, [[1, heat("Genre", "Word", "In 1,000 titles", "Words in the titles: how many of 1,000 titles have the word", [12, len(words)], filter=["Genre", MAIN], also=part("Word"), size=9, first=150)]]]]),
    ]


A = lambda p, c="Works_n", *f: f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{p}")' + "".join(f", {x}" for x in f) + ")"
FACT = lambda x: f'CALCULATE(SUM({{T}}[Works_n]), {{T}}[Part] = "Fact", {{T}}[Fact] = "{x}")'
P = {"MusicStyles": dict(csv="music.csv", pages=pages, title="Music in 2.6 million works", style="glitter", rows="Rows in the table", dims="Genre,Style,Decade,Artist,Pair,Word,Part",
    about="Every master release in Discogs, a database of recorded music that its users write: 2,619,228 works. A master stands for one work, such as an album or a single, however many versions of it were pressed; music that was entered only once as a single release has no master and is not here. So the numbers show what collectors care about and typed in, not what was sold or played. Electronic music and rock are very well covered, other kinds of music and other parts of the world less well. The year is that of the first version; 175,130 works have no usable year (three said 2027 and one 1860) and are missing from the charts over time. The last years are incomplete, because a work gets a master only when a second version appears, and 2026 ends in November. Discogs has 15 genres and 756 styles. One in four works carries several genres and is counted once in each, so the shares are shares of genre entries. The colour of a style is the genre it appears with most often. The record on the first page has 2,033 dots: each ring stands for five years and its dots are shared out by genre, so a ring shows shares and not the number of works. An artist is the first name on the cover; Various, Unknown Artist and similar entries are left out, and different artists with the same name are kept apart. For classical music the first name is mostly the composer, which is why composers lead. Words were counted once in each title, in lower case. The years after 2021 look weak partly for the reasons above.",
    source="Discogs data dumps, file discogs_20261201_masters.xml.gz of 1 December 2026, https://data.discogs.com/, retrieved on 24 December 2026; the page says that the data is made available under the CC0 No Rights Reserved license. Not made or approved by Discogs. Prepared: 2,619,228 works read, counted by year, genre, style, pair of genres, first artist and words in the title; seven names of genres shortened or made clearer, the dots of the record calculated.",
    m=[
       f"Works={A('All')}|#,0", f"Artists={FACT('Artists')}|#,0", f"Styles={FACT('Styles')}|#,0", f"Works by Mozart={A('Artist', 'Works_n', '{T}[Artist] = ' + chr(34) + 'Wolfgang Amadeus Mozart' + chr(34))}|#,0", f"In two genres or more=DIVIDE({FACT('Several genres')}, {A('All')})|0.0%",
       f"Works in the genre={A('Genre')}|#,0", f"Share of the decade=DIVIDE({A('Genre')}, {A('Genre', 'Works_n', 'REMOVEFILTERS({T}[Genre])')})|0%",
       f"Works in the style={A('Style')}|#,0", f"Works in 1,000=DIVIDE({A('Style')}, CALCULATE(SUM({{T}}[Works_n]), REMOVEFILTERS({{T}}[Style]), {{T}}[Part] = \"All\")) * 1000|0.0",
       f"Works since 1950={A('Peak')}|#,0", f"Share from 2016 to 2025=DIVIDE({A('Peak', 'Late_n')}, {A('Peak')})|0.0%", "Best year=MAX({T}[Peak_year])|0",
       f"Works in both genres={A('Pair name')}|#,0", f"Works by artist={A('Artist')}|#,0", f"In 1,000 titles=DIVIDE({A('Word')}, {A('Word', 'Base_n')}) * 1000|0",
       "Across=AVERAGE({T}[Dot_x])|0", "Up=AVERAGE({T}[Dot_y])|0"])}
