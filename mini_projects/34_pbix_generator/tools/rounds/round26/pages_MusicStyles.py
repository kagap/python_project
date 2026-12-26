"""Round 26: music styles again, as jazz record sleeves around 1960 (data, measures and texts of round 22). After gen.py run finish_fx.py: it sets the size of the letters in the charts."""
import runpy; from pathlib import Path
from pages1 import ch
from pages2 import heat
import pandas as pd
old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round22" / "pages_MusicStyles.py"))["P"]["MusicStyles"]

BLACK, CREAM, ORANGE, NAVY, MUSTARD, RED = "#14120F", "#F4EBD8", "#EE5A24", "#0F2F57", "#EDB51F", "#C3281D"
G = {"Rock": "#EE5A24", "Electronic": "#2AA9C9", "Pop": "#F08DB0", "Folk, world and country": "#7DB04A", "Jazz": "#EDB51F", "Funk and soul": "#B8371F", "Classical": "#A8937A", "Hip hop": "#9676D6", "Latin": "#C9C93A", "Stage and screen": "#7F95A8", "Reggae": "#149A6B", "Blues": "#3F72DB",
     "Spoken word and sounds": "#CFC4AE", "For children": "#F4B08A", "Brass and military": "#8A5A3C"}
MAIN = list(G)[:12]
DEC = [f"{y}s" for y in range(1950, 2030, 10)]
STYLES = ["Swing", "Rock & Roll", "Country", "Soul", "Psychedelic Rock", "Reggae", "Disco", "New Wave", "Synth-pop", "Euro House", "House", "Techno", "Drum n Bass", "Punk", "Black Metal", "Ambient", "Vaporwave"]
WORDS = ["Baby", "Christmas", "Dance", "Live", "Night", "Soul"]
part = lambda p: ["Part", [p]]
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)


def pages(clean):
    d = pd.read_csv(clean / "music.csv", keep_default_na=False, low_memory=False)
    num = lambda c: pd.to_numeric(d[c], errors="coerce")
    d = d.assign(N=num("Works_n"), Late=num("Late_n"))
    art = d[d.Part == "Artist"].nlargest(14, "N")
    pk = d[d.Part == "Peak"]
    young = list(pk.assign(s=pk.Late / pk.N).nlargest(12, "s").Style)
    line = {"Rock": ORANGE, "Electronic": "#53C4DE", "Jazz": MUSTARD, "Pop": "#F4A9C2"}
    return [
        dict(key="record", tab="Record", title="75 years in the grooves", free=[
            [605, 5, 650, 650, dict(kind="map", cell="Dot", m=["Across", "Up"], series="Genre", title="", ranges=[[-32.5, 32.5], [-32.5, 32.5]], colors=G, filter=part("Dot"), axes=False, legend=False)],
            [34, 178, 260, 74, dict(kind="kpi", m="Works", size=42, color=CREAM, ink=CREAM, font="Arial Black", label=False)],
            [296, 182, 300, 70, txt("works in Discogs. Each ring of\nthe record is five years,\nshared out by genre.", 12, ink=CREAM, bold=True)],
            [24, 268, 566, 376, dict(ch("clusteredBarChart", "Genre", "Works in the genre", "Works by genre, in the colours of the record", filter=["Genre", MAIN], also=part("Genre"), colors=["Genre", G], units=1000), chart_size=11, title_size=13)]]),
        dict(key="years", tab="Years", title="Jazz sinks, the machines take over", free=[
            [30, 186, 846, 464, dict(ch("lineChart", "Year_no", "Share of the decade", "Share of all genre entries of the year", series="Genre", filter=["Genre", list(line)], also=["Decade", DEC], colors=["Genre", line], years=[1949, 2027], labels=False), ink=CREAM, muted="#D5DBE2", chart_size=11, title_size=14)],
            [918, 400, 346, 250, dict(ch("clusteredColumnChart", "Decade", "Works", "Works by decade (2020s to November 2026)", filter=["Decade", DEC], also=part("All"), colors=["Decade", {q: BLACK for q in DEC}], sort=["c", "Decade", "Ascending"], units=1000), ink=BLACK, muted=BLACK, chart_size=11, title_size=12)]]),
        dict(key="styles", tab="Styles", title="Swing out, vaporwave in", free=[
            [262, 146, 612, 500, dict(heat("Style", "Decade", "Works in 1,000", "Works with the style in every 1,000 of the decade", [14, 8], filter=["Style", STYLES], also=["Decade", DEC], size=10, first=120), chart_size=11, title_size=13)],
            [910, 146, 360, 500, dict(ch("clusteredBarChart", "Style", "Share from 2016 to 2025", "The youngest: share of works from 2016 to 2025", filter=["Style", young], also=part("Peak"), colors=["Style", {s: MUSTARD if s != "Vaporwave" else ORANGE for s in young}]), ink=CREAM, muted=CREAM, chart_size=11, title_size=12)]]),
        dict(key="mozart", tab="Mozart", title="Mozart 3, Elvis 1", free=[
            [116, 178, 664, 474, dict(ch("clusteredBarChart", "Artist", "Works by artist", "Works by the first name on the cover", filter=["Artist", list(art.Artist)], colors=["Artist", {a: CREAM if g == "Classical" else BLACK for a, g in zip(art.Artist, art.Genre)}], units=1), ink=CREAM, muted=CREAM, chart_size=11, title_size=14)],
            [812, 40, 186, 260, txt("In all, Mozart has\n6,207 works and\nElvis Presley 2,001.\nThe first name on\na classical cover is\nmostly the composer.", 14, ink=CREAM, bold=True)],
            [806, 448, 460, 204, dict(ch("clusteredColumnChart", "Decade", "Share of the decade", "But classical music shrinks: its share by decade", filter=["Genre", ["Classical"]], also=["Decade", DEC], colors=["Decade", {q: MUSTARD for q in DEC}], sort=["c", "Decade", "Ascending"]), ink=CREAM, muted=CREAM, chart_size=11, title_size=13)]]),
        dict(key="love", tab="Love", title="Love in the titles", free=[
            [20, 214, 420, 440, dict(ch("clusteredBarChart", "Genre", "In 1,000 titles", "Titles with the word love, of 1,000", filter=["Genre", MAIN], also=["Word", ["Love"]], colors=["Genre", {g: MUSTARD if g == "Funk and soul" else CREAM for g in MAIN}]), ink=CREAM, muted=CREAM, chart_size=11, title_size=14)],
            [462, 196, 462, 450, dict(heat("Genre", "Word", "In 1,000 titles", "Other words, of 1,000 titles", [12, 6], filter=["Genre", MAIN], also=["Word", WORDS], size=9, first=112), chart_size=11, title_size=13)],
            [518, 82, 310, 84, txt("funk and soul titles have the word,\nthe most of all genres. In classical\nmusic it is 6 of 1,000.", 12, ink=CREAM, bold=True)]]),
    ]


P = {"MusicStyles": dict(old, pages=pages, style="record_sleeve")}
