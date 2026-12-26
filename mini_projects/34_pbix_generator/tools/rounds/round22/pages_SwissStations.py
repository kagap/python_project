"""Round 22: the railway stations of Switzerland."""
import pandas as pd
from pages1 import ch
from pages2 import heat

TYPE = {"1 Work trains: weekend under 60%": "#1F6FC4", "2 Weekend 60% to 80%": "#19A974", "3 Weekend 80% to 100%": "#F2A900", "4 Leisure trains: weekend over 100%": "#D7262B", "5 Small stop under 200 a day": "#8C6BB1"}          # the order of the style, which the dots of the map take
RAIN = ["#1F6FC4", "#19A974", "#F2A900", "#D7262B", "#8C6BB1", "#E46BA0", "#0FA3B1", "#8A5A2B", "#6BA539", "#6B7C8F"]
SIZE = dict(zip(["1 Under 1,000", "2 1,000 to 4,999", "3 5,000 to 19,999", "4 20,000 to 49,999", "5 50,000 or more"], RAIN[5:9] + ["#D7262B"]))
DAYS = "1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(",")
FOUR = {"Zürich HB": "#D7262B", "Bern": "#1F6FC4", "Genève": "#F2A900", "Luzern": "#19A974", "Zürich Hardbrücke": "#8C6BB1"}
L = dict(labels=False)
ST = ["Part", ["Station"]]
CAN = "Ticino,Fribourg,Geneva,Obwalden,Vaud,Valais,Graubünden,Schaffhausen,Lucerne,Schwyz,St. Gallen,Aargau,Zürich,Solothurn,Zug,Basel-Stadt,Bern".split(",")


def each(col, v):
    return [col, {x: RAIN[i % 10] for i, x in enumerate(v)}]


def pages(clean):
    d = pd.read_csv(clean / "swissstations.csv", keep_default_na=False, low_memory=False)
    for c in ("Year_no", "Day_n", "Work_n", "Free_n", "Share", "Hour_no"):
        d[c] = pd.to_numeric(d[c])
    s = d[d.Part == "Station"]
    n = s[s.Year_no == 2025].set_index("Station")
    typed = lambda v: ["Station", {x: TYPE[n.Weekend_type[x]] for x in v}]
    top = list(n.Day_n.nlargest(18).index)
    same = s[s.Same == "In all five years"].pivot(index="Station", columns="Year_no", values="Day_n")
    big = same[same[2018] >= 5000]
    g = (big[2025] / big[2018] - 1).sort_values()
    up, down = list(g.index[-14:][::-1]), list(g.index[:8])
    r = (n.Free_n / n.Work_n)[n.Day_n >= 1000].sort_values()
    leis, work = list(r.index[-14:][::-1]), list((n.Free_n / n.Work_n)[n.Day_n >= 5000].sort_values().index[:14])
    hr = ["Zürich HB", "Bern", "Luzern", "Winterthur", "Basel SBB", "Lausanne", "Zürich Oerlikon", "Genève", "Olten", "Zürich Hardbrücke", "Lugano", "Genève-Aéroport"]
    kt = list(n[n.Canton != "Abroad"].groupby("Canton").Day_n.sum().nlargest(14).index)
    return [
        dict(key="overview", tab="Network", kpi=["Stations in 2025", "On and off a day", "At Zürich HB a day", "Growth since 2018", "Stations busier at the weekend"], prec=[], rows=[
            [1, [[2.1, dict(kind="bubble", cat="Point", m=["Longitude", "Latitude", "On and off a day"], series="Weekend_type", title="Every station in 2025: a bigger dot has more passengers, red has more on free days than on working days", filter=ST, also=["Weekend_type", list(TYPE)], ranges=[[5.9, 10.6], [45.75, 47.85]])],
                 [1, ch("clusteredBarChart", "Station", "On and off a day", "The busiest stations, people on and off a day", filter=["Station", top], also=ST, colors=typed(top), units=1)]]]]),
        dict(key="giants", tab="Big and small", title="A few giants and hundreds of small stops, 2025", rows=[
            [1, [[1, [ch("clusteredColumnChart", "Size_class", "Stations in 2025", "Stations by people on and off a day", filter=["Size_class", list(SIZE)], colors=["Size_class", SIZE], sort=["c", "Size_class", "Ascending"], units=1),
                      ch("clusteredColumnChart", "Size_class", "Share of all passengers", "12 stations carry 35% of all people on and off", filter=["Size_class", list(SIZE)], colors=["Size_class", SIZE], sort=["c", "Size_class", "Ascending"])]],
                 [1.25, dict(kind="treemap", cat="Canton", m="On and off a day", title="People on and off a day by canton", filter=ST)]]]]),
        dict(key="growth", tab="Growth", title="Who won passengers since 2018", rows=[
            [1, [[1, ch("clusteredBarChart", "Station", "Growth since 2018", "Fastest growth, 2025 against 2018 (stations with 5,000 or more in 2018)", filter=["Station", up], also=ST, colors=each("Station", up))],
                 [1, [ch("clusteredBarChart", "Station", "Growth since 2018", "The biggest losses among the same stations", filter=["Station", down], also=ST, colors=each("Station", down)),
                      ch("clusteredColumnChart", "Year_no", "Same stations a day", "The 1,068 stations counted in all five years, people on and off a day", filter=ST, units=1)]],
                 [1, ch("clusteredBarChart", "Canton", "Growth since 2018", "Growth in 17 cantons, same stations", filter=["Canton", CAN], also=ST, colors=each("Canton", CAN))]]]]),
        dict(key="weekend", tab="Weekend", title="Trains to work, trains to the mountains, 2025", rows=[
            [1, [[1, ch("clusteredBarChart", "Station", "Free day against a working day", "Leisure stations: 150% is half as many people again on a free day", filter=["Station", leis], also=ST, colors=typed(leis))],
                 [1, ch("clusteredBarChart", "Station", "Free day against a working day", "Work stations with 5,000 or more a day: quiet on free days", filter=["Station", work], also=ST, colors=typed(work), sort=["m", "Free day against a working day", "Ascending"])]]],
            [.8, [[1, ch("hundredPercentStackedColumnChart", "Canton", "Stations in 2025", "Stations by weekend type, the 14 cantons with the most passengers", series="Weekend_type", filter=["Canton", kt], also=ST, colors=["Weekend_type", TYPE], **L)]]]]),
        dict(key="hours", tab="Hours", title="The day inside the big stations, 2025", rows=[
            [1.15, [[1, heat("Station", "Hour_text", "Share of the day", "Share of the people in the station by hour", [12, 24], filter=["Part", ["Hours"]], also=["Station", hr], size=8, first=125) ]]],
            [1, [[1.2, ch("lineChart", "Hour_no", "Share of the day", "Commuter peaks at Hardbrücke, a gentler day in Luzern", series="Station", filter=["Station", ["Luzern", "Zürich Hardbrücke", "Genève"]], also=["Part", ["Hours"]], colors=["Station", FOUR], sort=["c", "Hour_no", "Ascending"], years=[0, 23], **L)],
                 [1, ch("lineChart", "Year_no", "People in 18 big stations", "People in 18 big stations a day, travellers and shoppers: 2020 broke the line", filter=["Part", ["Users"]], years=[2015, 2025], **L)]]]]),
    ]


X = lambda c, *f: f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "Station")' + "".join(f", KEEPFILTERS({k})" for k in f) + ")"
Y25, SAME = "{T}[Year_no] = 2025", '{T}[Same] = "In all five years"'
P = {"SwissStations": dict(csv="swissstations.csv", pages=pages, title="Swiss stations: 4.2 million on and off a day", style="alpine", rows="Count rows", dims="Weekend_type,Canton,Size_class,Owner,Station,Year_no,Part",
    about="How many people get on and off trains at Swiss railway stations on an average day, for the years 2018, 2022, 2023, 2024 and 2025. People who change trains count twice, once off and once on, so the numbers are not travellers. Trams, buses and people who only walk through are left out, and some railways are missing at some stations; Bern, for example, is without the trains of RBS. At Basel SBB and Genève people to and from abroad are only partly counted. In 2025 the data hold 1,095 stations and 4.22 million people on and off a day; two railways around Montreux and Gstaad (MOB and MVR) are missing in that year, so growth is measured only for the 1,068 stations with numbers in all five years. A jump can also come from a change in what is counted: Renens VD nearly doubled in one year, and the data do not say why. The numbers are rounded, and the smallest stops all have the value 49. Free days are Saturdays, Sundays and holidays; the weekend type divides an average free day by an average working day, for stations with 200 people or more a day. Three stations abroad have no position and are not on the map. The page Hours counts everybody in 28 big stations, also shoppers, and shows 2025 only, because in the weekday file of 2024 the names of several stations in Zürich and Zug seem to be mixed up. The line since 2015 adds the 18 stations with a number in every year.",
    source="SBB Open Data, https://data.sbb.ch: data sets passagierfrequenz, anzahl-sbb-bahnhofbenutzer, anzahl-sbb-bahnhofbenutzer-wochentag and anzahl-sbb-bahnhofbenutzer-tagesverlauf, retrieved on 24 December 2026. The terms (data.sbb.ch/page/licence) say that the data can be processed, analysed and published if data.sbb.ch is cited. Prepared: one name for each station, canton names written out, weekend types and size classes added.",
    m=[f"On and off a day={X('Day_n', Y25)}|#,0", 'Stations in 2025=CALCULATE(DISTINCTCOUNT({T}[Station]), KEEPFILTERS({T}[Part] = "Station"), KEEPFILTERS({T}[Year_no] = 2025))|#,0', 'At Zürich HB a day=CALCULATE(SUM({T}[Day_n]), KEEPFILTERS({T}[Year_no] = 2025), KEEPFILTERS({T}[Station] = "Zürich HB"))|#,0',
       f"Growth since 2018=DIVIDE({X('Day_n', Y25, SAME)}, {X('Day_n', '{T}[Year_no] = 2018', SAME)}) - 1|0.0%", 'Stations busier at the weekend=CALCULATE(DISTINCTCOUNT({T}[Station]), KEEPFILTERS({T}[Part] = "Station"), KEEPFILTERS({T}[Year_no] = 2025), KEEPFILTERS({T}[Weekend_type] = "4 Leisure trains: weekend over 100%"))|0',
       f"Share of all passengers=DIVIDE({X('Day_n', Y25)}, CALCULATE(SUM({{T}}[Day_n]), ALL({{T}}), {{T}}[Part] = \"Station\", {{T}}[Year_no] = 2025))|0.0%", f"Same stations a day={X('Day_n', SAME)}|#,0", f"Free day against a working day=DIVIDE({X('Free_n', Y25)}, {X('Work_n', Y25)})|0%",
       'Share of the day=CALCULATE(AVERAGE({T}[Share]), KEEPFILTERS({T}[Part] = "Hours"))|0.0%', 'People in 18 big stations=CALCULATE(SUM({T}[Users_n]), KEEPFILTERS({T}[Part] = "Users"))|#,0', "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
