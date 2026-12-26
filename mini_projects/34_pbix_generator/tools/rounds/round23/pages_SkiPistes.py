"""Round 23: ski areas, pistes and lifts of the world."""
import pandas as pd
from pages1 import ch
from pages2 import heat

COL = {"1 Green": "#1F9E57", "2 Blue": "#1767C2", "3 Red": "#D7263D", "4 Black": "#12263F", "5 Off piste or extreme": "#F28C28", "6 Not known": "#B4BFCC"}
BAND = {"1 One ski area": "#7FB2E5", "2 2 to 5": "#1767C2", "3 6 to 15": "#D7263D", "4 Over 15": "#12263F"}
INK, BLUE, RED = "#12263F", "#1767C2", "#D7263D"
txt = lambda t, size, ink=INK, **k: dict(kind="text", text=t, size=size, ink=ink, **k)
big = lambda m, size, color=INK, **k: dict(kind="kpi", m=m, size=size, color=color, label=False, font="Georgia", **k)


def pages(clean):
    d = pd.read_csv(clean / "ski.csv", low_memory=False, keep_default_na=False)
    d["Km"] = pd.to_numeric(d.Km)
    p, l, a = (d[d.Part.eq(x)] for x in ("Piste", "Lift", "Ski area"))
    real = lambda s: [c for c in s.index if c not in ("On a border", "Not given")]
    km = real(p.groupby("Country").Km.sum().sort_values(ascending=False))
    lf = real(l.Country.value_counts())
    giants = list(a.nlargest(14, "Km").Name)
    return [
        dict(key="overview", tab="The mountain", free=[
            [44, 290, 640, 410, ch("clusteredBarChart", "Country", "Km of pistes", "Kilometres of downhill pistes on the map", filter=["Country", km[:12]], colors=["Country", {c: BLUE for c in km[:12]} | {"United States": RED}], units=1)],
            [730, 330, 320, 74, big("Nordic trails, km", 52, BLUE)],
            [730, 404, 320, 60, txt("kilometres of cross-country trails are\nmapped too: twice the length.", 13)],
            [730, 510, 320, 74, big("Ski areas", 52, RED)],
            [730, 584, 320, 60, txt("downhill ski areas are marked as open,\nfrom a village slope to a giant.", 13)]]),
        dict(key="world", tab="The world", free=[
            [36, 212, 1010, 490, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", title="Every dot is a square of about one degree with downhill ski areas", ranges=[[-170, 180], [-56, 80]], colors=BAND, axes=False)]]),
        dict(key="colours", tab="The colours", free=[
            [40, 204, 1000, 500, ch("hundredPercentStackedBarChart", "Country", "Km of pistes", "Kilometres by colour of the piste: each part of the world has its own signs", series="Colour", filter=["Country", km[:16]], colors=["Colour", COL], labels=False)]]),
        dict(key="giants", tab="The giants", free=[
            [40, 196, 620, 508, ch("clusteredBarChart", "Name", "Km in the ski area", "The largest ski areas, kilometres of pistes", filter=["Name", giants], also=["Part", ["Ski area"]], colors=["Name", {g: BLUE for g in giants} | {giants[0]: RED}], units=1)],
            [720, 250, 330, 120, dict(big("Middle ski area, km", 92, RED), prec=True)],
            [720, 384, 330, 110, txt("kilometres of pistes: that is all the\nmiddle ski area has. Half of the ski\nareas have more, half have less.", 14)],
            [720, 520, 330, 60, big("Middle ski area, lifts", 44, BLUE)],
            [720, 584, 330, 50, txt("lifts pull its guests up the hill.", 14)]]),
        dict(key="lifts", tab="The lifts", free=[
            [40, 200, 1010, 440, dict(heat("Country", "Lift_type", "Share of the lifts", "How each country goes up: share of its lifts by type", [12, 8], first=130, size=11, filter=["Country", lf[:14]]), also=["Lift_type", sorted(set(l.Lift_type))])],
            [44, 636, 160, 50, big("Climb of all lifts, km", 38, RED)],
            [210, 646, 830, 50, txt("kilometres: the climb of all 25,003 lifts one on top of the other. That is 470 times the height of Mount Everest.", 13)]]),
    ]


s = lambda c, part, extra="": f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'
n = lambda part, extra="": f'CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'
P = {"SkiPistes": dict(csv="ski.csv", pages=pages, title="The ski mountains of the world on one map", style="piste_map", rows="Data rows", dims="Country,Colour,Lift_type,Ski_area,Name,Cell_band,Part", 
    about="Downhill skiing as volunteers have drawn it on OpenStreetMap: 99,005 pistes with 54,375 km, 25,003 working lifts in ski areas and 5,642 downhill ski areas that are marked as open. "
          "The map is not complete and not equal everywhere: a country with keen mappers looks bigger, and some closed places may still be marked as open. A piste here is a line on the map with downhill use; wide pistes drawn only as areas have no length and are left out. Marked off-piste routes are in the total (3,123 km). "
          "Kilometres are measured along the slope by OpenSkiMap and can differ from the numbers that resorts advertise. Pistes and lifts that cross a border count in the world but not in a country. "
          "The colour is given by OpenSkiMap from the difficulty and the custom of the region: Europe has green, blue, red and black, North America green, blue and black, Japan green, red and black. Off piste or extreme joins free routes and the hardest runs. "
          "Large ski regions such as Dolomiti Superski are counted next to the smaller areas inside them, so the kilometres of ski areas must not be added up. The middle ski area is the median of the areas with a mapped piste, or with a mapped lift. Mountain railways and funiculars are not in the lifts. "
          "Cross-country trails: 113,495 km, also from lines only. The dots of the world show the middle or an edge point of a ski area, put into squares of 1.25 by 1 degree.",
    source="OpenSkiMap, https://openskimap.org, files ski_areas.geojson, runs.csv and lifts.csv from https://tiles.openskimap.org, state of 24 December 2026, retrieved on 24 December 2026. © OpenStreetMap contributors, data available under the Open Database License (ODbL) 1.0, https://www.openstreetmap.org/copyright; some ski areas come from Skimap.org. The prepared table is a derived database under the same licence. Prepared: open downhill areas, downhill pistes and working lifts chosen, long names shortened, types of lifts joined, squares counted.", m=[
    f"Km of pistes={s('Km', 'Piste')}|#,0", f"Pistes={n('Piste')}|#,0", f"Lifts={n('Lift')}|#,0", f"Ski areas={n('Ski area')}|#,0", f"Nordic trails, km={s('Km', 'Nordic trails')}|#,0", f"Km in the ski area={s('Km', 'Ski area')}|#,0",
    'Middle ski area, km=CALCULATE(MEDIAN({T}[Km]), KEEPFILTERS({T}[Part] = "Ski area"), KEEPFILTERS({T}[Km] > 0))|0.0', 'Middle ski area, lifts=CALCULATE(MEDIAN({T}[Lifts_n]), KEEPFILTERS({T}[Part] = "Ski area"), KEEPFILTERS({T}[Lifts_n] > 0))|0',
    f"Share of the lifts=DIVIDE({n('Lift')}, {n('Lift', ', REMOVEFILTERS({T}[Lift_type])')})|0%", f"Climb of all lifts, km=DIVIDE({s('Drop_m', 'Lift')}, 1000)|#,0", "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"])}
