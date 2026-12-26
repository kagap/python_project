"""Round 22: the museums of France."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

SIZE = {"1 Under 5,000": "#3A86C8", "2 5,000 to 20,000": "#2A9D8F", "3 20,000 to 100,000": "#E9B02F", "4 100,000 to 1 million": "#E76F51", "5 Over 1 million": "#8E2A6B"}
PAL = ["#3A86C8", "#2A9D8F", "#E9B02F", "#E76F51", "#8E5AA8", "#D6457B", "#5C9E3A", "#C0813B", "#4B6CB7", "#17A2B8", "#B3243E", "#9BB53C", "#7A6255", "#F09A3E"]
L = dict(labels=False)
YR, TH, CG, NOW = ["Part", ["Year"]], ["Part", ["Theme"]], ["Part", ["Change"]], ["Year_no", [2024]]


def pages(clean):
    d = pd.read_csv(clean / "museums.csv", keep_default_na=False)
    reg = sorted(r for r in d.Region.unique())
    R = ["Region", dict(zip(reg, PAL))]
    themes = sorted(t for t in d.Theme.unique() if t != "(all)")
    T = ["Theme", dict(zip(themes, PAL))]
    y = d[(d.Part == "Year") & (d.Year_no.astype(str) == "2024")].assign(v=lambda q: q.Visitors_n.astype(int))
    top = y.nlargest(18, "v")
    c = d[(d.Part == "Change")].assign(a=lambda q: q.V_2019.astype(int), b=lambda q: q.V_2024.astype(int))
    c = c[(c.a >= 40000) & ((c.a >= 100000) | (c.b >= 100000))].assign(r=lambda q: q.b / q.a)
    up, down = c.nlargest(12, "r"), c.nsmallest(12, "r")
    col = lambda q: ["Museum", {m: R[1][r] for m, r in zip(q.Museum, q.Region)}]
    return [
        dict(key="overview", tab="Gallery", kpi=["Visitors in 2024", "Museums in 2024", "Middle museum in 2024", "Share of the nine largest", "Louvre and Versailles"], prec=["Share of the nine largest", "Louvre and Versailles"], rows=[
            [1, [[1.25, dict(kind="map", cell="Museum", m=["Longitude", "Latitude"], series="Size_band", title="A dot for each museum, coloured by its visitors in 2024 (mainland France and Corsica)", ranges=[[-5.6, 10], [41, 51.6]], colors=SIZE, filter=["On_map", [1]])],
                 [1, [ch("clusteredColumnChart", "Size_band", "Share of the museums", "Museums by size: more than half have under 20,000 visitors a year", filter=NOW, also=YR, colors=["Size_band", SIZE], sort=["c", "Size_band", "Ascending"]),
                      ch("clusteredColumnChart", "Size_band", "Share of the visitors", "Visitors by size of the museum: nine giants receive 44%", filter=NOW, also=YR, colors=["Size_band", SIZE], sort=["c", "Size_band", "Ascending"])]]]]]),
        dict(key="years", tab="Years", title="Twenty-four years", rows=[
            [1, [[1.5, ch("columnChart", "Year_no", "Visitors", "Visitors by year and size of the museum: a record in 2024", series="Size_band", filter=YR, colors=["Size_band", SIZE], years=[2000, 2025], **L)],
                 [1, ch("lineChart", "Year_no", "Middle museum", "The middle museum: half have more visitors, half have fewer", filter=YR, years=[2000, 2025], **L)]]],
            [1.05, [[1, heat("Region", "Year_no", "Visitors against 2019", "Visitors against 2019 (100% = as many as in 2019)", [14, 11], filter=YR, also=["Year_no", list(range(2014, 2025))], size=10, first=170)]]]]),
        dict(key="giants", tab="Giants", title="Giants, winners and losers", rows=[
            [1, [[1.15, ch("clusteredBarChart", "Museum", "Visitors in 2024", "The eighteen most visited museums in 2024, coloured by region", filter=["Museum", list(top.Museum)], colors=col(top), units=1)],
                 [1, [ch("clusteredBarChart", "Museum", "2024 against 2019", "Grew most since 2019 (100% = the same)", filter=["Museum", list(up.Museum)], colors=col(up)),
                      ch("clusteredBarChart", "Museum", "2024 against 2019", "Lost most since 2019 (100% = the same)", filter=["Museum", list(down.Museum)], colors=col(down), sort=["m", "2024 against 2019", "Ascending"])]]]]]),
        dict(key="themes", tab="Themes", title="What museums show", rows=[
            [1, [[1, ch("clusteredBarChart", "Theme", "Museums with the theme", "Museums by theme; one museum can have several", filter=TH, colors=T, units=1)],
                 [1, ch("clusteredBarChart", "Theme", "Middle museum of the theme", "Visitors of the middle museum of each theme", filter=TH, colors=T, units=1)]]],
            [1.05, [[1, heat("Theme", "Region", "Share of the region", "Share of the museums of a region that have the theme", [len(themes), len(reg)], filter=TH, size=9, first=180)]]]]),
        dict(key="visitors", tab="Visitors", title="Who comes, and who pays", rows=[
            [1, [[1, ch("hundredPercentStackedColumnChart", "Year_no", ["Paid entries", "Free entries"], "Paid and free entries, as the museums reported them", filter=["Year_no", list(range(2014, 2025))], years=[2013, 2025], **L)],
                 [1, ch("clusteredColumnChart", "Year_no", "Pupils in school groups", "Pupils in school groups", filter=["Year_no", list(range(2014, 2025))], years=[2013, 2025], units=1000000)]]],
            [1, [[1, ch("clusteredBarChart", "Region", "Free share", "Share of free entries by region, 2014 to 2024", filter=YR, colors=R)],
                 [1, ch("lineChart", "Year_no", "Share aged 18 to 25", "Young adults of 18 to 25, share of the visitors where the age was counted", filter=["Year_no", [y for y in range(2014, 2025)]], years=[2013, 2025])]]]]),
    ]


Y = '{T}[Part] = "Year"'
C = lambda x, *f: f"CALCULATE({x}, KEEPFILTERS({Y})" + "".join(f", KEEPFILTERS({k})" for k in f) + ")"
N = "{T}[Year_no] = 2024"
V = "SUM({T}[Visitors_n])"
ALL = lambda x, col: f"CALCULATE({x}, KEEPFILTERS({Y}), REMOVEFILTERS({{T}}[{col}]))"
P = {"Museums": dict(csv="museums.csv", pages=pages, title="Museums of France: 71 million visitors", style="gallery", rows="Rows in the table", dims="Region,Size_band,Theme,Year_no,Part",
    about="Visitors of the museums that carry the official label Musée de France, as each museum reported them to the Ministry of Culture. 884 museums gave a number above zero for 2024, together 71,192,245 visits. A visit is not a person: people who come twice count twice. Museums without the label are not here. Another 156 museums in the list for 2024 have a zero or no number, for example because they were closed, and they are left out of that year. The number of reporting museums changes from year to year (from 884 to 1,031), so the totals are not strictly comparable; the bars for winners and losers use only museums with a number in both 2019 and 2024. These 826 museums together had 7.9% more visits in 2024 than in 2019. A very large rise or fall can come from a closure or from a new way of counting, and the charts show only museums with at least 40,000 visits in 2019 and 100,000 in one of the two years. The middle museum is the median. Paid and free entries are shown as reported: for 2024 several museums, among them the natural history museum in Paris and the Musée Carnavalet, give no free entries at all, so the fall of the free share in 2024 is not certain. The share of young adults uses only the 164 to 269 museums a year that counted them. Some branches report together with their main museum. Themes come from the official register of museums; one museum can have several. The map leaves out the overseas museums and 11 mainland museums for which no single position was found.",
    source="Two data sets of the French Ministry of Culture on data.gouv.fr, retrieved on 24 December 2026: Fréquentation des Musées de France (https://www.data.gouv.fr/datasets/frequentation-des-musees-de-france-1/, Licence Ouverte) and Répertoire des Musées de France: base Muséofile (https://www.data.gouv.fr/datasets/musees-de-france-base-museofile/, Licence Ouverte 2.0). Prepared: 2001 to 2013 taken from the older file and 2014 to 2024 from the newer one, two double rows removed, names of themes translated and joined, size classes added.",
    m=[
       f"Visitors={C(V)}|#,0", f"Visitors in 2024={C(V, N)}|#,0", f"Museums in 2024={C('COUNTROWS({T})', N)}|#,0", f"Middle museum={C('MEDIAN({T}[Visitors_n])')}|#,0", f"Middle museum in 2024={C('MEDIAN({T}[Visitors_n])', N)}|#,0",
       "Share of the nine largest=DIVIDE(" + C(V, N, '{T}[Size_band] = "5 Over 1 million"') + ", " + C(V, N) + ")|0.0%",
       "Louvre and Versailles=DIVIDE(" + C(V, N, '{T}[Museum] IN {"Musée du Louvre, Paris", "Musée national des châteaux de Versailles et de Trianon"}') + ", " + C(V, N) + ")|0.0%",
       f"Share of the museums=DIVIDE({C('COUNTROWS({T})')}, {ALL('COUNTROWS({T})', 'Size_band')})|0%", f"Share of the visitors=DIVIDE({C(V)}, {ALL(V, 'Size_band')})|0%",
       f"Visitors against 2019=DIVIDE({C(V)}, CALCULATE({V}, {Y}, {{T}}[Year_no] = 2019))|0%",
       "2024 against 2019=DIVIDE(SUM({T}[V_2024]), SUM({T}[V_2019]))|0%",
       'Museums with the theme=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Part] = "Theme"))|#,0', 'Middle museum of the theme=CALCULATE(MEDIAN({T}[Visitors_n]), KEEPFILTERS({T}[Part] = "Theme"))|#,0',
       'Share of the region=DIVIDE(CALCULATE(DISTINCTCOUNT({T}[Museum]), KEEPFILTERS({T}[Part] = "Theme")), CALCULATE(DISTINCTCOUNT({T}[Museum]), KEEPFILTERS({T}[Part] = "Theme"), REMOVEFILTERS({T}[Theme])))|0%',
       f"Paid entries={C('SUM({T}[Paid_n])')}|#,0", f"Free entries={C('SUM({T}[Free_n])')}|#,0", f"Free share=DIVIDE({C('SUM({T}[Free_n])')}, {C('SUM({T}[Free_n]) + SUM({T}[Paid_n])')})|0%",
       f"Pupils in school groups={C('SUM({T}[Schools_n])')}|#,0", f"Share aged 18 to 25=DIVIDE({C('SUM({T}[Young_n])')}, {C('SUM({T}[Young_base])')})|0.0%",
       "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"])}
