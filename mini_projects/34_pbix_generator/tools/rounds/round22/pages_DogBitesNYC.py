"""Round 22: dog bites reported in New York City."""
import pandas as pd
from pages1 import ch
from pages2 import heat

BORO = {"Bronx": "#EF7D22", "Brooklyn": "#1F6FB5", "Manhattan": "#D7263D", "Queens": "#3FA66B", "Staten Island": "#7B4BA8", "Outside the city": "#8D99AB"}
KIND = {"1 Breed not known": "#A9B4C4", "2 Other mixed dog": "#F2B51D", "3 Pit bull type": "#D7263D", "4 Another named breed": "#1F6FB5"}
SEASON = {"1 Winter": "#5BB0E0", "2 Spring": "#3FA66B", "3 Summer": "#F2B51D", "4 Autumn": "#EF7D22"}
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
MONTH = {m: SEASON[["1 Winter", "2 Spring", "3 Summer", "4 Autumn"][(i + 1) // 3 % 4]] for i, m in enumerate(MON)}
WD = dict(zip("1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(","), ["#5BB0E0"] * 5 + ["#EF7D22"] * 2))
SEX = {"Male": "#1F6FB5", "Female": "#C2477F"}
AGES = {"1 Under 1 year": "#F2B51D", "2 1 to 2 years": "#EF7D22", "3 3 to 5 years": "#D7263D", "4 6 to 9 years": "#7B4BA8", "5 10 years or more": "#1F6FB5"}
RATE = {"1 Under 1.5": "#5BB0E0", "2 1.5 to 2.5": "#3FA66B", "3 2.5 to 3.5": "#F2B51D", "4 3.5 to 4.5": "#EF7D22", "5 4.5 or more": "#D7263D"}
L = dict(labels=False)
PAL = ["#1F6FB5", "#EF7D22", "#3FA66B", "#7B4BA8", "#0E8F9C", "#C2477F", "#E0A100", "#8A6B4F"]
CITY = [b for b in BORO if b != "Outside the city"]


def pages(clean):
    d = pd.read_csv(clean / "dogbites.csv", low_memory=False, keep_default_na=False)
    b = d[d.Breed_kind.eq("4 Another named breed") & d.Breed.ne("Other breed") & ~d.Breed.str.contains("not given")]
    top = list(b.Breed.value_counts().index[:16])
    bite, area, ys = ["Part", ["Bite"]], ["Part", ["Area"]], [2014, 2026]
    sexed = ["Sex", ["Male", "Female"]]
    return [
        dict(key="overview", tab="The round", title="The postman's round", kpi=["Bites reported", "Bites a day", "Most in one day", "Breed not known", "Males, if the sex is known"], prec=["Bites a day", "Breed not known", "Males, if the sex is known"], rows=[
            [1, [[1.35, dict(kind="map", cell="Zip_area", m=["Longitude", "Latitude"], series="Rate_band", colors=RATE, title="Reported bites a year per 10,000 people: every dot is a zip code area", filter=area, ranges=[[-74.27, -73.68], [40.49, 40.92]])],
                 [1, [ch("clusteredBarChart", "Borough", "Bites a year per 10,000 people", "Bites a year per 10,000 people: Staten Island leads", filter=["Borough", CITY], colors=["Borough", BORO]),
                      ch("clusteredColumnChart", "Year_no", "Bites reported", "2025 had almost twice the reports of 2020", filter=bite, units=1, years=ys)]]]]]),
        dict(key="years", tab="Years", title="Year after year", rows=[
            [1, [[1.2, ch("columnChart", "Year_no", "Bites reported", "Reported bites by year and borough", series="Borough", filter=bite, colors=["Borough", BORO], years=ys, **L)], [1, ch("lineChart", "Year_no", "Bites reported", "Every borough is now above its level of 2019", series="Borough", filter=["Borough", CITY], also=bite, colors=["Borough", BORO], years=ys, **L)]]],
            [1.1, [[1, heat("Year_no", "Month_name", "Bites reported", "Reported bites by month: the spring of 2020 is the pale spot", [11, 12], filter=bite, size=10, first=70)]]]]),
        dict(key="breeds", tab="Breeds", title="Breeds as reported, not a measure of danger", rows=[
            [1, [[1.1, ch("clusteredBarChart", "Breed", "Bites reported", "Named breeds apart from pit bull types: small dogs bite too", filter=["Breed", top], colors=["Breed", {n: PAL[i % 8] for i, n in enumerate(top)}], units=1)],
                 [1, [ch("hundredPercentStackedColumnChart", "Year_no", "Bites reported", "More and more reports without a breed", series="Breed_kind", filter=bite, colors=["Breed_kind", KIND], years=ys, **L),
                      ch("clusteredBarChart", "Breed_kind", "Bites reported", "What the reports say about the dog", filter=bite, colors=["Breed_kind", KIND], units=1, sort=["c", "Breed_kind", "Ascending"])]]]]]),
        dict(key="dogs", tab="The dogs", title="The dogs: age and sex, if known", rows=[
            [1, [[1.4, ch("clusteredColumnChart", "Age_no", "Bites reported", "Two-year-olds are named most often: bites by the age of the dog in full years", filter=bite, units=1, years=[-1, 21])], [1, ch("donutChart", "Sex", "Bites reported", "Seven in ten are male, if the sex is known", filter=sexed, colors=["Sex", SEX])]]],
            [1, [[1, ch("clusteredColumnChart", "Age_band", "Bites reported", "Bites by age group", filter=["Age_band", list(AGES)], colors=["Age_band", AGES], units=1, sort=["c", "Age_band", "Ascending"])], [1.2, heat("Breed", "Age_band", "Share of the breed", "Age of the dog by breed, share of the reports with an age", [10, 5], filter=["Breed", ["Pit bull type"] + top[:9]], also=["Age_band", list(AGES)], size=9, first=130)]]]]),
        dict(key="calendar", tab="Calendar", title="When dogs bite", rows=[
            [1, [[1, heat("Weekday", "Month_name", "Bites a day", "Reported bites on an average day: summer weekends are the peak", [7, 12], size=10, first=110)]]],
            [1, [[1.2, ch("clusteredColumnChart", "Month_name", "Bites a day", "Average day by month", colors=["Month_name", MONTH], filter=["Month_name", MON], sort=["c", "Month_name", "Ascending"])], [1, ch("clusteredColumnChart", "Weekday", "Bites a day", "Average day of the week", colors=["Weekday", WD], filter=["Weekday", list(WD)], sort=["c", "Weekday", "Ascending"])]]]]),
    ]


def f(c, part, extra=""):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'


q = lambda c, v: f', KEEPFILTERS({{T}}[{c}] = "{v}")'
FREE = ", REMOVEFILTERS({T}[Borough], {T}[Breed], {T}[Breed_kind], {T}[Breed_reported], {T}[Sex], {T}[Neutered], {T}[Age_band], {T}[Age_no], {T}[Zip_area], {T}[Zip_known], {T}[Date])"
KNOWN = ', KEEPFILTERS({T}[Age_band] <> "6 Not known")'
P = {"DogBitesNYC": dict(csv="dogbites.csv", pages=pages, title="Beware of the dog: 39,082 bites in New York", style="postman", rows="Sum rows", dims="Borough,Breed_kind,Breed,Age_band,Sex,Neutered,Season,Weekday,Month_name,Year_no,Part",
    about="Every dog bite reported to the health department of New York City from 1 January 2015 to 31 December 2025: 39,082 reports. Breeds are as reported and are not a measure of danger. The department did not check the breed, age or sex of the dog, and nobody knows from this list how many dogs of each breed live in the city. A popular breed has more bites, and people often guess the breed. Only reported bites are counted. Many bites are never reported, and more reports in 2025 may mean more bites, better reporting or both. The breed is missing or unknown for 27% of the reports, and for 41% in 2025. The age is missing or unclear for 55%, the sex for 52%. The spellings of over 2,000 texts were joined into groups. Pit bull type holds every text with pit bull, Staffordshire or bully, pure or mixed. Other dogs described as mixed are in one group of their own. The city does not separate dogs that are not neutered from dogs with no information. On the map are the 25,097 bites with a zip code in the city. The other 36% have no usable code, so the rates on the map are too low, and only the comparison of areas counts. The source does not explain why area 10065 stands out. The rates of the boroughs use all bites with a borough and one estimate of the population for all years. Outside the city means that the bite took place elsewhere but was reported here.",
    source="DOHMH Dog Bite Data, Department of Health and Mental Hygiene, NYC Open Data, https://data.cityofnewyork.us/d/rsgh-akpg, and Modified Zip Code Tabulation Areas with population estimates, https://data.cityofnewyork.us/d/pri4-ifjk, both retrieved on 24 December 2026. The pages name no licence; they are open data of the city. Prepared: spellings of breeds joined, ages turned into years, zip codes placed at the centre of their area.",
    m=["Bites reported=SUM({T}[Bite_n])|#,0", f"Bites a day=DIVIDE(SUM({{T}}[Bite_n]), {f('Day_n', 'Day', FREE)})|0.0", 'Most in one day=MAXX(CALCULATETABLE(VALUES({T}[Date]), KEEPFILTERS({T}[Part] = "Bite")), CALCULATE(SUM({T}[Bite_n])))|0',
       f"Breed not known=DIVIDE({f('Bite_n', 'Bite', q('Breed_kind', '1 Breed not known'))}, SUM({{T}}[Bite_n]))|0.0%", f"Males, if the sex is known=DIVIDE({f('Bite_n', 'Bite', q('Sex', 'Male'))}, CALCULATE(SUM({{T}}[Bite_n]), KEEPFILTERS({{T}}[Sex] <> \"Not known\")))|0.0%",
       "Bites with a zip code=SUM({T}[Area_bites])|#,0", f"Bites a year per 10,000 people=DIVIDE({f('Bite_n', 'Bite')} * 10000 / 11, {f('People', 'Area')})|0.0",
       f"Share of the breed=DIVIDE(CALCULATE(SUM({{T}}[Bite_n]){KNOWN}), CALCULATE(SUM({{T}}[Bite_n]), REMOVEFILTERS({{T}}[Age_band]), {{T}}[Age_band] <> \"6 Not known\"))|0%", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
