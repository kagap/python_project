"""Round 22: the licences of the French sports federations."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

RAIN = ["#1D6FD8", "#E63946", "#F5B81F", "#12A37B", "#7B45C9", "#F28C1E", "#0FA3B8", "#D6457F", "#8DB92E", "#8A6B4F"]
SPORT = {"Football": "#12A37B", "Tennis": "#F5B81F", "Horse riding": "#8A6B4F", "Basketball": "#F28C1E", "Handball": "#D6457F", "Judo": "#7B45C9", "Golf": "#8DB92E", "Swimming": "#0FA3B8", "Rugby": "#E63946", "Gymnastics": "#F2705F", "Sailing": "#1D6FD8", "Athletics": "#C2410C", "Skiing": "#6FC3F2", "Pétanque": "#A3A9C2", "Another sport": "#3B4470"}
KIND = {"One sport": "#1D6FD8", "School and university": "#F5B81F", "Many sports": "#12A37B", "Disabled people": "#E63946"}
SEX = {"Women": "#E63946", "Men": "#1D6FD8", "Not given": "#C9CDDD"}
AGE = ["01 to 4", "05 to 9", "10 to 14", "15 to 19", "20 to 24", "25 to 29", "30 to 34", "35 to 39", "40 to 44", "45 to 49", "50 to 54", "55 to 59", "60 to 64", "65 to 69", "70 to 74", "75 to 79", "80 and over"]
AWAY = ["COM", "Etranger", "Monaco", "Mayotte", "NR - Non réparti", "(not used)"]
part = lambda x: ["Part", [x]]


def colour(v):
    spare = [c for c in RAIN]
    return {s: SPORT.get(s) or spare[i % 10] for i, s in enumerate(v)}


def pages(clean):
    d = pd.read_csv(clean / "frenchsports.csv", low_memory=False, keep_default_na=False)
    n = d[(d.Part == "Licences") & (d.Year_no.astype(str) == "2023") & (d.Kind == "One sport") & (d.Sport != "Smaller sports")].groupby("Sport").Licences_n.apply(lambda s: pd.to_numeric(s).sum()).sort_values(ascending=False)
    big, mid = list(n.index[:14]), list(n.index[:20])
    o = d[(d.Part == "Licences") & (d.Year_no.astype(str) == "2019") & (d.Kind == "One sport") & (d.Sport != "Smaller sports")].groupby("Sport").Licences_n.apply(lambda s: pd.to_numeric(s).sum())
    many = [s for s in n.index if max(n[s], o[s]) >= 60000]
    reg = [r for r in sorted(d[d.Part == "Licences"].Region.unique()) if r not in AWAY]
    lead = {k: SPORT[k] for k in sorted(d[d.Part == "Map"].Leader.unique())}
    rs = ["Football", "Tennis", "Horse riding", "Basketball", "Handball", "Rugby", "Sailing", "Skiing", "Pétanque", "Shooting", "Golf", "Swimming", "Hiking"]
    return [
        dict(key="overview", tab="Podium", kpi=["Licences", "Held by women", "Under 20 years old", "Federations", "Licences per 100 people"], rows=[
            [1, [[1.25, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Leader", title="Leave football out: the sport with the most licences in each square", ranges=[[-5.5, 10], [41.2, 51.4]], colors=lead, filter=part("Map"))],
                 [1, ch("clusteredBarChart", "Sport", "Licences", "Licences by sport, 2023", filter=["Sport", big], colors=["Sport", colour(big)], units=1)]]]]),
        dict(key="women", tab="Women", title="Women and men", rows=[
            [1, [[1, ch("clusteredBarChart", "Sport", "Held by women", "Share of licences held by women, the 20 biggest sports", filter=["Sport", mid], colors=["Sport", colour(mid)])],
                 [1, [ch("clusteredBarChart", "Sport", "Women, change in points", "Change in the share of women, 2019 to 2023, in points", filter=["Sport", big], colors=["Sport", colour(big)]),
                      ch("hundredPercentStackedBarChart", "Kind", "Licences by age", "Women and men by kind of federation", series="Sex", colors=["Sex", SEX], labels=False)]]]]]),
        dict(key="ages", tab="Ages", title="A matter of age", rows=[
            [1, [[1, ch("columnChart", "Age", "Licences by age", "Licences by age: the peak is at 10 to 14", series="Sex", filter=["Age", AGE], colors=["Sex", SEX], sort=["c", "Age", "Ascending"], labels=False)]]],
            [1.08, [[1, heat("Sport", "Age", "Share of the sport", "How old is each sport? Share of its licences in the age group", [15, 17], filter=["Sport", big[:8] + ["Rugby", "Sailing", "Pétanque", "Hiking", "Shooting", "Judo", "Gymnastics"]], also=["Age", AGE], first=110, size=10)]]]]),
        dict(key="regions", tab="Regions", rows=[
            [1.12, [[1, heat("Region", "Sport", "Against the average", "Licences per inhabitant against the average of France: 2.0 is twice as many", [17, 13], filter=["Region", reg], also=["Sport", rs], first=185, size=10)]]],
            [1, [[1, ch("clusteredColumnChart", "Region", "Licences per 100 people", "Licences per 100 people, all federations", filter=["Region", reg], colors=["Region", {r: RAIN[i % 10] for i, r in enumerate(reg)}])]]]]),
        dict(key="change", tab="Comeback", title="Before and after the pandemic", rows=[
            [1, [[1, ch("columnChart", "Year_name", "Licences of the year", "Licences by kind of federation", series="Kind", colors=["Kind", KIND], filter=["Year_name", ["Year 2019", "Year 2021", "Year 2023"]], sort=["c", "Year_name", "Ascending"], units=1)],
                 [1, ch("clusteredBarChart", "Sport", "Lost by 2021", "In the pandemic only 4 of the 14 biggest sports grew: 2019 to 2021", filter=["Sport", big], colors=["Sport", colour(big)])]]],
            [1.1, [[1, rank(["Sport"], ["Licences in 2019", "Licences", "Change since 2019"], "Change since 2019", "Winners from 2019 to 2023 (sports with 60,000 licences or more)", filter=["Sport", many], size=9)],
                   [1, rank(["Sport"], ["Licences in 2019", "Licences", "Change since 2019"], "Change since 2019", "Losers from 2019 to 2023 (sports with 60,000 licences or more)", filter=["Sport", many], size=9, asc=True)]]]]),
    ]


L = lambda y, c="Licences_n": f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "Licences"), KEEPFILTERS({{T}}[Year_no] = {y}))'
HOME = 'KEEPFILTERS(NOT {T}[Region] IN {"COM", "Etranger", "Monaco", "Mayotte", "NR - Non réparti"})'
LH = f'CALCULATE(SUM({{T}}[Licences_n]), KEEPFILTERS({{T}}[Part] = "Licences"), KEEPFILTERS({{T}}[Year_no] = 2023), {HOME})'
PEOPLE = f'CALCULATE(SUM({{T}}[People_n]), ALLEXCEPT({{T}}, {{T}}[Region]), {{T}}[Part] = "People", {HOME})'
ALLP = 'CALCULATE(SUM({T}[People_n]), ALL({T}), {T}[Part] = "People", {T}[Region] <> "Mayotte")'
AG = 'CALCULATE(SUM({T}[Licences_n]), KEEPFILTERS({T}[Part] = "Ages")'
P = {"FrenchSports": dict(csv="frenchsports.csv", pages=pages, title="Sport in France: 16.5 million licences", style="podium", rows="Count rows", dims="Sport,Kind,Region,Sex,Age,Year_name,Part",
    about="Licences that the French sports federations gave out: 16,535,056 in the season 2022/2023 or the year 2023, compared with 2019 and 2021. A licence is not a person: somebody who plays two sports in clubs, or plays at school and in a club, counts twice. People who run, swim or cycle without a club are not here at all. Licences count where people live, not where they play. The institute INJEP asks the federations, and the statistics office places the licences in communes; at that level the numbers are estimates, and three federations are only placed by department. The word sport here means a federation: football is all licences of the football federation. The charts by sport leave out the federations for schools and universities, for many sports and for disabled people, so school football is not in football. English names of the federations are translations by the author, and federations with less than about 25,000 licences are together as smaller sports. Five federations got a new code between the files; they were joined. Federations came and went and may have changed how they count, so read big jumps with care. The map shows 1,292 squares of about 20 km with 100 licences or more in the named sports; football is first in 1,089 of them, so the map shows the first sport after football. Licences per 100 people leave out Mayotte, Monaco, the other overseas territories and people abroad, and use the latest population of the communes, not that of 2023.", source="Données géocodées issues du recensement des licences et clubs auprès des fédérations sportives agréées par le ministère chargé des sports, Institut national de la jeunesse et de l'éducation populaire (INJEP), files lic-data-2019, 2021 and 2023, https://www.data.gouv.fr/datasets/donnees-geocodees-issues-du-recensement-des-licences-et-clubs-aupres-des-federations-sportives-agreees-par-le-ministere-charge-des-sports, licence Licence Ouverte / Open Licence. Positions and population of the communes: geo.api.gouv.fr. Both retrieved on 24 December 2026. Prepared: 2.8 million rows added up by sport, region, sex and age, map squares added.",
    m=[f"Licences={L(2023)}|#,0", f"Licences in 2019={L(2019)}|#,0", "Licences of the year=CALCULATE(SUM({T}[Licences_n]), KEEPFILTERS({T}[Part] = \"Licences\"))|#,0", f"Held by women=DIVIDE({L(2023, 'Women_n')}, {L(2023)})|0.0%",
       f"Women, change in points=100 * (DIVIDE({L(2023, 'Women_n')}, {L(2023)}) - DIVIDE({L(2019, 'Women_n')}, {L(2019)}))|0.0", f"Licences by age={AG})|#,0",
       'Under 20 years old=DIVIDE(' + AG + ', KEEPFILTERS({T}[Age] IN {"01 to 4", "05 to 9", "10 to 14", "15 to 19"})), ' + AG + "))|0.0%", 'Federations=CALCULATE(SUM({T}[Federations_n]), KEEPFILTERS({T}[Part] = "Federations"), KEEPFILTERS({T}[Year_no] = 2023))|0',
       f"Licences per 100 people=DIVIDE(100 * {LH}, {PEOPLE})|0.0", f"Share of the sport=DIVIDE({AG}), CALCULATE(SUM({{T}}[Licences_n]), REMOVEFILTERS({{T}}[Age]), KEEPFILTERS({{T}}[Part] = \"Ages\")))|0%",
       f"Against the average=DIVIDE(DIVIDE({LH}, {PEOPLE}), DIVIDE(CALCULATE({LH}, REMOVEFILTERS({{T}}[Region])), {ALLP}))|0.0", f"Lost by 2021=DIVIDE({L(2021)}, {L(2019)}) - 1|0.0%", f"Change since 2019=DIVIDE({L(2023)}, {L(2019)}) - 1|0.0%", "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"])}
