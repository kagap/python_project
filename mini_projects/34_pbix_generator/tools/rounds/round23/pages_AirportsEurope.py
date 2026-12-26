"""Round 23: the airports of Europe, printed on boarding passes and luggage labels."""
import pandas as pd
from pages1 import ch
from pages2 import heat

UP, DOWN = "#12806A", "#D9402B"
MONO = "Consolas"
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")


def kpi(m, size, color, align="left"):
    return dict(kind="kpi", m=m, size=size, color=color, font=MONO, label=False, align=align)


def txt(text, size, ink, bold=False, align="left"):
    return dict(kind="text", text=text, size=size, ink=ink, bold=bold, font=MONO, align=align)


def pages(clean):
    d = pd.read_csv(clean / "airports.csv", keep_default_na=False)
    a = d[d.Part == "Airport"].copy()
    a["o"] = pd.to_numeric(a.Passengers_2019).fillna(0)
    a["n"] = a.Passengers_n.astype(float)
    top = list(a.nlargest(12, "n").Code_and_city)
    big = a[a.o >= 8e6]
    return [
        dict(key="ist", tab="The biggest", title="Istanbul is the biggest airport in the tables", free=[
            [92, 398, 540, 106, kpi("Passengers in Istanbul 2025", 80, "#D9402B")],
            [96, 524, 646, 84, txt("Istanbul leads every airport that reports to Eurostat.\nLondon Heathrow is not in the race: British figures\nend with 2019, when it had 80.9 million passengers.", 14, "#14213D")],
            [764, 84, 330, 590, ch("clusteredBarChart", "Code_and_city", "Million passengers 2025", "", filter=["Code_and_city", top], colors=["Code_and_city", {x: ("#D9402B" if x.startswith("IST") else "#14213D") for x in top}], ink="#14213D")]]),
        dict(key="map", tab="The map", title="The south is up, Germany is down", free=[
            [330, 40, 770, 640, dict(kind="map", cell="Airport", m=["Map east", "Map north"], series="Against_2019", colors={"1 More passengers than in 2019": UP, "2 Fewer passengers than in 2019": DOWN, "3 No figure for 2019": "#5B6785"}, title="", filter=["Part", ["Airport"]], ranges=[[-14.8, 27.8], [22.3, 56]], axes=False, legend=False, ink="#14213D")],
            [52, 260, 250, 100, kpi("Airports above 2019", 76, UP)], [52, 412, 250, 100, kpi("Airports below 2019", 76, DOWN)]]),
        dict(key="krk", tab="Winners", title="Winners and losers since 2019", free=[
            [40, 226, 1060, 290, ch("clusteredColumnChart", "Code", "Change since 2019", "", filter=["Code", list(big.Code)], colors=["Code", {c: (UP if n > o else DOWN) for c, n, o in zip(big.Code, big.n, big.o)}], sort=["m", "Change since 2019", "Descending"], ink="#14213D")],
            [790, 104, 304, 100, kpi("Krakow since 2019", 72, UP, "right")], [320, 542, 270, 98, kpi("Berlin since 2019", 72, DOWN)]]),
        dict(key="reu", tab="The season", title="Ten passengers in February", free=[
            [392, 64, 706, 560, heat("Code_and_city", "Month_name", "Share of the year", "", [15, 12], filter=["Part", ["Month 2025"]], size=9, first=170, ink="#3B0A26")],
            [60, 330, 270, 110, kpi("Reus in February 2025", 80, "#FFFFFF")], [60, 516, 306, 84, kpi("Reus in August 2025", 54, "#FFFFFF")]]),
        dict(key="nil", tab="The stop", title="April 2020: flights cancelled", free=[
            [50, 350, 1050, 326, ch("areaChart", "Month", "Million passengers a month", "", filter=["Part", ["All airports by month"]], labels=False, series="Part", colors=["Part", {"All airports by month": "#FFC845"}], legend=False, ink="#F7F0DC", muted="#B9C3DA")],
            [60, 150, 420, 130, kpi("April 2020 against April 2019", 88, "#FFC845")]]),
    ]


q = lambda col, part, extra="": f'CALCULATE(SUM({{T}}[{col}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'
one = lambda col, part, code, extra="": f'CALCULATE(SUM({{T}}[{col}]), {{T}}[Part] = "{part}", {{T}}[Code] = "{code}"{extra})'
KNOWN = ", KEEPFILTERS({T}[Passengers_2019] > 0)"
P = {"AirportsEurope": dict(csv="airports.csv", pages=pages, title="Airports of Europe: who flies again", style="boarding_pass", rows="Data rows", dims="Country,Against_2019,Part,Month_name,Year_no", date="Date",
    about="", source="",
    m=[f"Passengers in 2025={q('Passengers_n', 'Airport')}|#,0", f"Million passengers 2025=DIVIDE({q('Passengers_n', 'Airport')}, 1000000)|0.0", f"Passengers in Istanbul 2025={one('Passengers_n', 'Airport', 'IST')}|#,0",
       f"Change since 2019=DIVIDE({q('Passengers_n', 'Airport', KNOWN)}, {q('Passengers_2019', 'Airport', KNOWN)}) - 1|+0%;-0%;0%",
       f"Krakow since 2019=DIVIDE({one('Passengers_n', 'Airport', 'KRK')}, {one('Passengers_2019', 'Airport', 'KRK')}) - 1|+0%;-0%;0%", f"Berlin since 2019=DIVIDE({one('Passengers_n', 'Airport', 'BER')}, {one('Passengers_2019', 'Airport', 'BER')}) - 1|+0%;-0%;0%",
       'Airports above 2019=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Against_2019] = "1 More passengers than in 2019"))|0', 'Airports below 2019=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Against_2019] = "2 Fewer passengers than in 2019"))|0',
       f"Share of the year={q('Share_of_year', 'Month 2025')}|0%", f"Reus in February 2025={one('Passengers_n', 'Month 2025', 'REU', ', {T}[Month_name] = ' + chr(34) + '02 Feb' + chr(34))}|#,0", f"Reus in August 2025={one('Passengers_n', 'Month 2025', 'REU', ', {T}[Month_name] = ' + chr(34) + '08 Aug' + chr(34))}|#,0",
       f"Million passengers a month=DIVIDE({q('Passengers_n', 'All airports by month')}, 1000000)|0.0",
       'April 2020 against April 2019=DIVIDE(CALCULATE(SUM({T}[Passengers_n]), {T}[Part] = "All airports by month", {T}[Year_no] = 2020, {T}[Month_name] = "04 Apr"), CALCULATE(SUM({T}[Passengers_n]), {T}[Part] = "All airports by month", {T}[Year_no] = 2019, {T}[Month_name] = "04 Apr"))|0.0%',
       "Map east=AVERAGE({T}[Map_x])|0.0", "Map north=AVERAGE({T}[Map_y])|0.0"])}
P["AirportsEurope"]["about"] = ("Passengers carried by the airports of Europe, as the countries report them to Eurostat: people who arrive and people who depart, so one person who flies from Rome to Paris is counted once in each airport. People who only pass through on the same plane are in the number. "
    "The newest full year is 2025, with 411 airports of 35 countries. The United Kingdom stopped reporting after 2019, so London Heathrow, with 80.9 million passengers in 2019, is missing. Türkiye is in the table since 2023 and has no figure for 2019. Small airports often do not report. "
    "Against 2019: 349 airports have both years, 215 of them carry more passengers than in 2019 and 134 fewer. Berlin 2019 is Tegel and the old Schönefeld together, because both were replaced by the new airport. Basel-Mulhouse is the sum of the Swiss and the French part. The page Winners shows airports with 8 million passengers or more in 2019. "
    "The map shows the airports with a known place; every dot is one airport, large or small; the Canary Islands, the Azores, Madeira and the overseas airports lie outside its frame. The page The season shows 17 airports that were chosen as examples, from winter to summer; a row adds up to 100% of 2025. Reus, near Barcelona, reported 10 passengers in February 2025 and 231,290 in August. "
    "The page The stop adds the airports of the 30 countries that reported every month from 2010 to 2025; Türkiye, the United Kingdom, Bosnia and Herzegovina, Montenegro, North Macedonia, Serbia and Kosovo are not in it. In April 2020 they had 1.6 million passengers, against 135.1 million in April 2019.")
P["AirportsEurope"]["source"] = ("Eurostat, table avia_paoa (air passenger transport by main airports in each reporting country), https://ec.europa.eu/eurostat/databrowser/view/avia_paoa, and the GISCO file Airports 2013 for codes and places, https://ec.europa.eu/eurostat/web/gisco, both retrieved on 24 December 2026. "
    "Eurostat authorises the reuse of its statistical data for commercial or non-commercial purposes provided the source is acknowledged. Prepared: passengers carried taken out of the full table, places turned into a flat map, nine missing or old airport codes and the approximate place of the new Istanbul airport put in by hand.")
