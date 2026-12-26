"""Round 22: the railway stations of France."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

BAND = {"1 None": "#8A8F98", "2 Under 10 a day": "#8E5BD0", "3 10 to 100 a day": "#2F7FD6", "4 100 to 1,000": "#12A594", "5 1,000 to 10,000": "#F2A900", "6 10,000 to 100,000": "#EE6123", "7 100,000 or more": "#D0214B"}
KIND = {"Big hub": "#2F7FD6", "City station": "#F2A900", "High speed station": "#8E5BD0", "Local station": "#12A594", "Paris region": "#D0214B", "Small halt": "#EE6123"}
REGION = {"Paris region": "#D0214B", "Auvergne-Rhône-Alpes": "#F2A900", "Grand Est": "#8E5BD0", "Hauts-de-France": "#12A594", "Provence and Riviera": "#2F7FD6", "Nouvelle-Aquitaine": "#EE6123", "Occitanie": "#7CB518", "Pays de la Loire": "#E0569B", "Brittany": "#3599B8", "Centre-Val de Loire": "#DFBFBF", "Bourgogne-Franche-Comté": "#4AC5BB", "Normandy": "#5F6B6D"}          # by passengers, the order in which the treemap takes the colours
MONTH = dict(zip("01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(","), ("#2F7FD6", "#2F7FD6", "#12A594", "#12A594", "#12A594", "#F2A900", "#F2A900", "#F2A900", "#EE6123", "#EE6123", "#EE6123", "#2F7FD6")))
L = dict(labels=False)
V, F, SH = "Passengers", "Checks failed", ["Share of all stations", "Share of all passengers"]


def pages(clean):
    d = pd.read_csv(clean / "stations.csv", low_memory=False, keep_default_na=False)
    st = d[d.Part == "Station"].copy()
    st["Passengers_n"] = st.Passengers_n.astype(float)
    top = st.nlargest(20, "Passengers_n")
    out = st[st.Region != "Paris region"].nlargest(15, "Passengers_n")
    col = lambda q: ["Station", {a: REGION[b] for a, b in zip(q.Station, q.Region)}]
    c = d[(d.Part == "Cleaning") & d.Year_no.astype(int).ge(2025) & d.Top.eq("Over 3 million passengers")].copy()
    c[["Checks_n", "Failed_n"]] = c[["Checks_n", "Failed_n"]].astype(float)
    g = c.groupby(["Station", "Region"], as_index=False)[["Checks_n", "Failed_n"]].sum()
    g = g.assign(s=g.Failed_n / g.Checks_n).sort_values("s")
    part = lambda p: ["Part", [p]]
    kinds, regs = ["Kind", list(KIND)], ["Region", list(REGION)]
    new = "Checks failed since 2025"
    return [
        dict(key="overview", tab="Map", kpi=["Passengers in 2025", "Stations", "Share of the ten busiest", "Stations with under 10 a day", "Stations without passengers"], prec=["Share of the ten busiest"], rows=[
            [1, [[1.35, dict(kind="map", cell="Station", m=["Longitude", "Latitude"], series="Size_band", title="Each dot is a station, coloured by its passengers a day in 2025", ranges=[[-5.6, 9.2], [42.0, 51.3]], colors=BAND, filter=["Size_band", list(BAND)])],
                 [1, [ch("clusteredBarChart", "Station", "Passengers in 2025", "The ten busiest stations", filter=["Station", list(top.Station[:10])], colors=col(top), units=1000000),
                      ch("clusteredColumnChart", "Size_band", SH, "Few stations carry most passengers (passengers a day)", filter=["Size_band", list(BAND)], sort=["c", "Size_band", "Ascending"])]]]]]),
        dict(key="giants", tab="Giants", title="The busiest stations, 2025", rows=[
            [1, [[1, ch("clusteredBarChart", "Station", "Passengers in 2025", "Outside the Paris region: Lyon Part Dieu leads", filter=["Station", list(out.Station)], colors=col(out), units=1000000)],
                 [1, [dict(kind="treemap", cat="Region", m="Passengers in 2025", title="Seven of ten passengers are in the Paris region"), ch("clusteredBarChart", "Kind", "Passengers per station", "Average station by kind, 2025", filter=kinds, colors=["Kind", KIND], units=1000)]]]]]),
        dict(key="years", tab="Ten years", title="Ten years, 2015 to 2024 (older way of counting)", rows=[
            [1, [[1.15, ch("columnChart", "Year_no", "Passengers by year", "Passengers by year and kind of station", series="Kind", filter=part("Year"), also=kinds, colors=["Kind", KIND], years=[2014, 2025], **L)],
                 [1, ch("lineChart", "Year_no", "Against 2019", "Passengers against 2019 (100% = 2019)", series="Kind", filter=part("Year"), also=kinds, colors=["Kind", KIND], years=[2015, 2024], **L)]]],
            [1, [[1.15, heat("Region", "Year_no", "Against 2019", "Regions against 2019: every region was above it in 2024", [12, 10], filter=part("Year"), size=9, first=150)],
                 [1, rank(["Station", "Region"], ["Passengers in 2019", "Passengers in 2024", "Change since 2019"], "Change since 2019", "Biggest growth: a million or more in 2019, outside Paris region", filter=["Top", ["Over a million in 2019, outside the Paris region"]], size=9)]]]]),
        dict(key="quiet", tab="Quiet stops", title="Quiet stops, 2025", rows=[
            [1, [[1.2, ch("hundredPercentStackedBarChart", "Region", "Stations", "Stations of each region by passengers a day", series="Size_band", filter=regs, also=part("Station"), colors=["Size_band", BAND], **L)],
                 [1, [ch("clusteredBarChart", "Region", "Share under 10 a day", "Stations with fewer than 10 passengers a day, or none", filter=regs, colors=["Region", REGION]), ch("clusteredColumnChart", "Size_band", "Stations", "Stations by passengers a day", filter=["Size_band", list(BAND)], colors=["Size_band", BAND], units=1, sort=["c", "Size_band", "Ascending"])]]]]]),
        dict(key="cleaning", tab="Cleaning", title="Cleaning checks, 2021 to November 2026", rows=[
            [1, [[1, ch("clusteredBarChart", "Station", new, "Most failed checks since 2025, big stations", filter=["Station", list(g.Station.tail(10))], colors=col(g))],
                 [1, ch("clusteredBarChart", "Station", new, "Fewest failed checks since 2025, big stations", filter=["Station", list(g.Station.head(10))], colors=col(g), sort=["m", new, "Ascending"])]]],
            [1, [[1.2, heat("Year_no", "Month_name", F, "Failed checks by month: August is the dirtiest", [6, 12], filter=part("Cleaning"), size=10, first=60)],
                 [1, ch("clusteredBarChart", "Region", new, "Failed checks since 2025 by region", filter=regs, colors=["Region", REGION])]]]]),
    ]


def s(c, part, extra=""):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'


def n(extra=""):
    return f'CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({{T}}[Part] = "Station"){extra})'


Y = lambda y: f", KEEPFILTERS({{T}}[Year_no] = {y})"
B = lambda *b: ', KEEPFILTERS({T}[Size_band] IN {' + ", ".join(f'"{x}"' for x in b) + '})'
ALL = lambda c, f: f'CALCULATE({f}, REMOVEFILTERS({{T}}[Size_band]), KEEPFILTERS({{T}}[Part] = "Station"))'
P = {"StationsFrance": dict(csv="stations.csv", pages=pages, title="France by rail: 52 stations carry half of all passengers", style="suitcase", rows="Sum rows", dims="Station,Region,Kind,Size_band,Month_name,Year_no,Part",
    about="Every railway station of SNCF Gares & Connexions with trains for passengers, and how many people used it. A passenger here is one boarding or one arrival: a person who travels there and back counts four times, and since 2025 a change of trains counts twice. The map, Giants and Quiet stops use 2025: 2,998 stations. The page Ten years uses the older series, 2015 to 2024. SNCF changed its sources and its method in 2025 and says that the two must not be compared, so we never put them in one chart. In the older series tickets sold by other companies are missing, some places changed how they count, and a few stations opened or got new lines, so a big growth is not always more travellers. In the Paris region the numbers are estimates from counts made every few years. The metro of Paris (RATP) is not included, also not its part of the RER. Non-travellers in the stations are left out. A station with no passengers in 2025 can be closed or have no trains. Passengers a day are the passengers of the year divided by 365. Cleaning: SNCF and its cleaning firms check floors, windows, signs and platforms; a check failed when the spot was not clean enough. SNCF wants at least 90% good checks. These are the checks of the company itself, not opinions of travellers, and not every station is checked in every month; 2021 to November 2026. Big stations are those with more than 3 million passengers in 2025. Regions come from the postcode; Monaco is with Provence and Riviera. One tiny stop has no position and is not on the map.",
    source="Fréquentation en gares (2025), Fréquentation en gares 2015 - 2024 [Archive], Contrôles de propreté en gare, Gares de voyageurs and Liste des gares, SNCF Open Data, https://ressources.data.sncf.com/explore/dataset/frequentation-gares/, retrieved on 24 December 2026. Licence: Open Database License (ODbL). Prepared: regions from postcodes, kinds of stations translated, stations put into bands by passengers a day, position of Monaco put in by hand. The table in this report is offered under the ODbL too.",
    m=[f"Passengers in 2025={s('Passengers_n', 'Station')}|#,0", f"Stations={n()}|#,0", f"Share of the ten busiest=DIVIDE({s('Passengers_n', 'Station', ', KEEPFILTERS({T}[Top] = ' + chr(34) + 'Ten busiest' + chr(34) + ')')}, {s('Passengers_n', 'Station')})|0.0%",
       f"Stations with under 10 a day={n(B('2 Under 10 a day'))}|0", f"Stations without passengers={n(B('1 None'))}|0", f"Share under 10 a day=DIVIDE({n(B('1 None', '2 Under 10 a day'))}, {n()})|0.0%", f"Passengers per station=DIVIDE({s('Passengers_n', 'Station')}, {n()})|#,0",
       f"Share of all stations=DIVIDE({n()}, {ALL('', 'COUNTROWS({T})')})|0%", f"Share of all passengers=DIVIDE({s('Passengers_n', 'Station')}, {ALL('', 'SUM({T}[Passengers_n])')})|0%",
       f"Passengers by year={s('Passengers_n', 'Year')}|#,0", f"Passengers in 2019={s('Passengers_n', 'Year', Y(2019))}|#,0", f"Passengers in 2024={s('Passengers_n', 'Year', Y(2024))}|#,0", f"Change since 2019=DIVIDE({s('Passengers_n', 'Year', Y(2024))}, {s('Passengers_n', 'Year', Y(2019))}) - 1|+0%;-0%;0%",
       f"Against 2019=DIVIDE({s('Passengers_n', 'Year')}, CALCULATE(SUM({{T}}[Passengers_n]), REMOVEFILTERS({{T}}[Year_no]), {{T}}[Year_no] = 2019, KEEPFILTERS({{T}}[Part] = \"Year\")))|0%",
       f"Checks failed=DIVIDE({s('Failed_n', 'Cleaning')}, {s('Checks_n', 'Cleaning')})|0.0%", f"Checks failed since 2025=DIVIDE({s('Failed_n', 'Cleaning', ', KEEPFILTERS({T}[Year_no] >= 2025)')}, {s('Checks_n', 'Cleaning', ', KEEPFILTERS({T}[Year_no] >= 2025)')})|0.0%",
       "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
