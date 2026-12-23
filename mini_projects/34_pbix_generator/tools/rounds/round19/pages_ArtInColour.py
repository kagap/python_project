"""Round 19: the colours of the Art Institute of Chicago."""
import pandas as pd
from pages1 import ch
from pages2 import LATLON, heat, rank

L = dict(labels=False)
COL = {"01 Black": "#22223B", "02 Grey": "#9A9AA6", "03 White": "#E4E1DA", "04 Beige": "#DCC9A3", "05 Brown": "#8B5E3C", "06 Red": "#D62828", "07 Orange": "#F77F00", "08 Yellow": "#F2C400", "09 Green": "#3FA34D", "10 Turquoise": "#17A2B8", "11 Blue": "#4361EE", "12 Purple": "#7B2CBF", "13 Pink": "#E83E8C"}
HUE = {"1 Red": "#D62828", "2 Orange": "#F77F00", "3 Yellow": "#F2C400", "4 Green": "#3FA34D", "5 Turquoise": "#17A2B8", "6 Blue": "#4361EE", "7 Purple": "#7B2CBF", "8 Pink": "#E83E8C"}
R = ["#D62828", "#F77F00", "#F2C400", "#3FA34D", "#17A2B8", "#4361EE", "#7B2CBF", "#E83E8C"]
BRIGHT = list(COL)[5:]


def pages(clean):
    d = pd.read_csv(clean / "art.csv", keep_default_na=False)
    per = [p for p in sorted(d.Period.unique()) if p != "Not known"]
    top = lambda c, n, q=d: [v for v in q[c].value_counts().index if v != "Not stated"][:n]
    each = lambda c, v: [c, {k: R[i % 8] for i, k in enumerate(v)}]
    STY = [v for v in top("Style_name", 40) if "entury" not in v and v != "Contemporary"][:12]
    big = d[d.Artist.ne("Not stated")].Artist.value_counts()
    many = list(big[big >= 100].index)
    colours = ["Colour", COL]
    return [
        dict(key="overview", tab="Wheel", title="The colour wheel", kpi=["Works", "Artists", "Works in a strong colour", "Average saturation", "Average lightness"], prec=["Works in a strong colour"], rows=[
            [1, [[1.25, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Hue_band", title="The key colours of the works on a wheel: the further out, the purer the colour", ranges=[[-150, 150], [-104, 104]], colors=HUE)],
                 [1, ch("clusteredBarChart", "Colour", "Works", "Works by their key colour", units=1, colors=colours, sort=["m", "Works", "Descending"])]]]]),
        dict(key="time", tab="Time", title="Colours through time", rows=[
            [1.2, [[1, ch("hundredPercentStackedColumnChart", "Period", "Works", "The key colours of each period", series="Colour", filter=["Period", per], colors=colours, **L)]]],
            [1, [[1, ch("lineChart", "Decade", "Average saturation", "How pure the key colour is, by decade (%)", years=[1700, 2020], **L)], [1, ch("hundredPercentStackedColumnChart", "Period", "Works", "Only the strong colours: what replaced what", series="Colour", filter=["Period", per], also=["Colour", BRIGHT], colors=colours, **L)]]]]),
        dict(key="kinds", tab="Kinds", title="Kinds of works", rows=[
            [1.15, [[1, heat("Work_type", "Colour", "Share of the row", "Which colours each kind of work has, share of its works", [12, 13], first=170, filter=["Work_type", top("Work_type", 12)], size=9)]]],
            [1, [[1, ch("clusteredBarChart", "Work_type", "Works", "Works by kind", filter=["Work_type", top("Work_type", 10)], units=1, colors=each("Work_type", top("Work_type", 10)))], [1, ch("clusteredBarChart", "Work_type", "Works in a strong colour", "Share in a strong colour", filter=["Work_type", top("Work_type", 10)], colors=each("Work_type", top("Work_type", 10)))]]]]),
        dict(key="artists", tab="Artists", rows=[
            [1, [[1.35, rank(["Artist"], ["Works", "Works in a strong colour", "Average saturation", "Average lightness"], "Works in a strong colour", "Artists by the share of strong colours, 100 works or more", filter=["Artist", many])],
                 [1, [ch("clusteredBarChart", "Artist", "Works", "The most works, by key colour", series="Colour", filter=["Artist", top("Artist", 10)], colors=colours, units=1) | dict(kind="barChart", labels=False),
                      ch("clusteredBarChart", "Style_name", "Works in a strong colour", "Styles, if stated: share in a strong colour", filter=["Style_name", STY], colors=each("Style_name", STY))]]]]]),
        dict(key="places", tab="Places", rows=[
            [1, [[1.6, heat("Place", "Colour", "Share of the row", "Colours by place of origin, share of its works", [14, 13], first=110, filter=["Place", top("Place", 14)], size=9)], [1, ch("clusteredBarChart", "Place", "Works in a strong colour", "Share in a strong colour", filter=["Place", top("Place", 14)], colors=each("Place", top("Place", 14)))]]],
            [0.8, [[1, ch("clusteredBarChart", "Department", "Works", "Departments of the museum", filter=["Department", top("Department", 11)], units=1, colors=each("Department", top("Department", 11)))], [1, ch("clusteredBarChart", "Colour", "Works", "Strong colours only", filter=["Colour", BRIGHT], units=1, colors=colours)]]]]),
    ]


P = {"ArtInColour": dict(csv="art.csv", pages=pages, title="Art in colour: the Art Institute of Chicago", style="paintbox", rows="Work rows", dims="Colour,Hue_band,Work_type,Department,Period,Place,Style_name,Artist",
    about="The works of the Art Institute of Chicago that have a colour in its public data: 120,963, from ancient Egypt to today. The colour is one tone for each picture, chosen by the software of the museum. It is a key tone and not always the main one: in half of the works it covers 1.3% of the picture or less, so a small red seal can decide for a whole print. It also describes the photograph of the work: yellowed paper, sepia and lighting count too, which is why old photographs can look orange and why many things come out brown or grey. The names of the colours were given here from hue, saturation and lightness. Tones with a saturation under 35% count as grey, beige or brown, the rest as strong colours (red to pink). The wheel shows each hue as an angle and the saturation as the distance from the middle; the numbers on its axes have no other meaning. The gap between red and orange is in the data itself: the software of the museum seems to skip tones close to skin. The year is that of completion. The collection is not a sample of all art: more than a third are prints, 31% come from the United States, and a few artists were collected in great numbers. Peoples and cultures given as makers (such as Nasca or Ancient Roman) are not counted as artists; workshops and firms are.", source="Art Institute of Chicago API (api.artic.edu), data on the works under CC0 1.0, retrieved on 23 December 2026; no pictures were used. Prepared: the key colour turned into a name, periods, bands and the points of the wheel added.",
    m=["Works=COUNTROWS({T})|#,0", 'Artists=CALCULATE(DISTINCTCOUNT({T}[Artist]), KEEPFILTERS({T}[Artist] <> "Not stated"))|#,0', "Works in a strong colour=DIVIDE(SUM({T}[Colour_flag]), COUNTROWS({T}))|0.0%", "Average saturation=AVERAGE({T}[Saturation_pct])|0", "Average lightness=AVERAGE({T}[Lightness_pct])|0",
       "Share of the row=DIVIDE(COUNTROWS({T}), CALCULATE(COUNTROWS({T}), REMOVEFILTERS({T}[Colour])))|0%"] + LATLON)}
