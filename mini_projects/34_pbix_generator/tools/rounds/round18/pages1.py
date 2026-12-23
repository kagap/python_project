"""Round 18, part 1: surnames, cars, powerlifting."""
import pandas as pd


def S(col, *f):
    """The sum of a column under filters written in DAX without the table."""
    return f"CALCULATE(SUM({{T}}[{col}])" + "".join(", " + x for x in f) + ")" if f else f"SUM({{T}}[{col}])"


def K(cond):
    return f"KEEPFILTERS({cond})"


def ratio(a, b):
    return f"DIVIDE(SUM({{T}}[{a}]), SUM({{T}}[{b}]))"


def ch(kind, cat, m, title, **kw):
    return dict(kind=kind, cat=cat, m=m, title=title, **kw)


def surnames(clean):
    d = pd.read_csv(clean / "surnames.csv", keep_default_na=False)
    a = d[~d.Surname.eq("All rarer surnames")]
    top = list(a.groupby("Surname").People.sum().nlargest(14).index)
    new = a[a.Home_region.str.startswith("(few")].groupby("Surname").People.sum().nlargest(20)
    n = "People with the surname"
    known = ["Region", [r for r in sorted(d.Region.unique()) if r != "Region not given"]]
    return [
        dict(key="overview", tab="Surnames", kpi=["People counted", "Different surnames", "Surnames of under 10 people", "People named Nowak", "Women with a double surname"], prec=["Women with a double surname"], rows=[
            [1, [[1.1, ch("clusteredBarChart", "Surname", n, "The most common surnames, men and women together", units=1)],
                 [1, [ch("clusteredColumnChart", "Rarity", "Different surnames", "Surnames by the number of people who carry them", units=1), ch("clusteredColumnChart", "Rarity", "People counted", "People by how common their surname is", units=1)]]]]]),
        dict(key="regions", tab="Regions", rows=[
            [1.25, [[1, dict(kind="heat", cat="Surname", series="Region", m="Per 10,000 in the region", title="People with the surname per 10,000 in the region", filter=["Surname", top], n=[14, 17], first=100, size=8)]]],
            [1, [[1, ch("clusteredBarChart", "Surname", n, "The most common surnames; click a region to filter", units=1)], [1, ch("clusteredBarChart", "Region", "People counted", "People with a permanent address in the region", units=1, filter=known)]]]]),
        dict(key="local", tab="Local names", title="Local names", rows=[
            [1, [[1.35, dict(kind="rank", cols=["Surname", "Home_region"], m=[n, "Share in the home region"], bar="Share in the home region", title="Surnames that stayed at home: 1,500 people or more")],
                 [1, [ch("clusteredBarChart", "Home_region", "Local surnames", "Surnames with over half of their people in one region", units=1), ch("clusteredBarChart", "Surname", n, "Newcomers: surnames almost missing among permanent addresses", filter=["Surname", list(new.index)], units=1)]]]]]),
        dict(key="endings", tab="Endings", rows=[
            [1, [[1, ch("clusteredBarChart", "Ending", "People counted", "People by the ending of the surname", units=1)], [1.4, dict(kind="heat", cat="Region", series="Ending", m="Share of the ending", title="Share of the ending among the people of the region", n=[17, 9], first=120, size=8)]]],
            [0.8, [[1, ch("clusteredBarChart", "Region", "Share of -ski", "Surnames on -ski, -cki and -dzki: share by region", filter=known)], [1, ch("clusteredBarChart", "Region", "Share of -uk", "Surnames on -uk: share by region", filter=known)]]]]),
        dict(key="meanings", tab="Meanings", title="Meanings", rows=[
            [1, [[1, ch("clusteredBarChart", "Surname", n, "Named after an animal", filter=["Meaning", ["Animals"]], units=1)], [1, ch("clusteredBarChart", "Surname", n, "Named after a trade or an office", filter=["Meaning", ["Trades and offices"]], units=1)],
                 [1, ch("clusteredBarChart", "Surname", n, "Named after food or a plant", filter=["Meaning", ["Food and plants"]], units=1)]]]]),
    ]


def cars(clean):
    d = pd.read_csv(clean / "cars.csv", keep_default_na=False)
    r = d[(d.Status == "On the road") & ~d.Model.eq("Rarer models")]
    pk = r.groupby("Model").Peak_cars.max()
    big = list(pk[pk > 200000].index)
    gone = ["Ford Escort", "Vauxhall Cavalier", "Ford Sierra", "Austin Metro", "Rover 200 Series"]
    gone = [g for g in gone if g in pk.index]
    y = [1994, 2026]
    L = dict(labels=False)
    return [
        dict(key="overview", tab="Overview", kpi=["Cars on the road", "Cars off the road (SORN)", "Models with under 1% left", "Electric share", "Diesel share"], prec=["Electric share", "Diesel share"], rows=[
            [1, [[1.4, ch("lineChart", "Year", "Cars on the road", "From everywhere to nowhere: five favourites of the nineties", series="Model", filter=["Model", gone], full=True, years=y, **L)], [1, dict(kind="rank", cols=["Model"], m=["Most ever on the road", "Cars on the road", "Share left"], bar="Share left", sort_by="Share left", asc=True, title="Models that were over 200,000 and nearly vanished", filter=["Model", big])]]],
            [0.8, [[1, ch("clusteredColumnChart", "Fate", "Models", "How much is left of the models that reached 2,000 cars", units=1, filter=["Fate", ["1 Under 1% left", "2 1 to 5% left", "3 5 to 25% left", "4 25 to 75% left", "5 Over 75% left"]])], [1, ch("areaChart", "Year", "Cars on the road", "All licensed cars", years=y, **L)]]]]),
        dict(key="models", tab="Models", rows=[
            [1, [[1.2, dict(kind="rank", cols=["Model", "Make"], m=["Most ever on the road", "Peak year", "Cars on the road", "Cars off the road (SORN)", "Share left"], bar="Share left", sort_by="Most ever on the road", title="Every model: its best year and what is left", size=9)],
                 [1, [ch("clusteredBarChart", "Model", "Cars of the model", "On the road today", units=1), ch("lineChart", "Year", "Cars on the road", "Today's five leaders over the years", series="Model", filter=["Model", ["Ford Fiesta", "Volkswagen Golf", "Vauxhall Corsa", "Ford Focus", "Nissan Qashqai"]], full=True, years=y, **L)]]]]]),
        dict(key="makes", tab="Makes", rows=[
            [1, [[1, ch("clusteredBarChart", "Make", "Cars on the road", "Makes today", units=1000)], [1.3, ch("lineChart", "Year", "Cars on the road", "The British makes fade, the German ones grow", series="Make", filter=["Make", ["Rover", "Austin", "BMW", "Audi", "Mercedes", "Ford"]], full=True, years=y, **L)]]],
            [0.9, [[1, dict(kind="rank", cols=["Make"], m=["Cars on the road", "Cars off the road (SORN)", "Off the road for each 100 on it"], bar="Off the road for each 100 on it", title="Makes that stand in garages")], [1, ch("lineChart", "Year", "Cars on the road", "Newer names", series="Make", filter=["Make", ["Tesla", "BYD", "Kia", "Hyundai", "Skoda"]], full=True, years=y, **L)]]]]),
        dict(key="fuels", tab="Fuels", rows=[
            [1, [[1.4, ch("hundredPercentStackedColumnChart", "Year", "Cars on the road", "What the cars run on", series="Fuel", years=y, **L)], [1, ch("lineChart", "Year", "Diesel share", "The rise and fall of diesel", years=y, **L)]]],
            [0.9, [[1, ch("columnChart", "Year", "Cars on the road", "Electric cars", filter=["Fuel", ["Electric"]], full=True, years=[2011, 2026], **L)], [1, ch("clusteredBarChart", "Model", "Cars of the model", "Electric models on the road", filter=["Fuel", ["Electric"]], units=1)]]]]),
        dict(key="sorn", tab="Garages", title="Garages", rows=[
            [1, [[1, ch("clusteredBarChart", "Model", "Cars off the road (SORN)", "Most cars declared off the road", units=1, filter=["Fate", ["1 Under 1% left", "2 1 to 5% left", "3 5 to 25% left", "4 25 to 75% left", "5 Over 75% left"]])],
                 [1.2, [ch("columnChart", "Year", "Cars off the road (SORN)", "Cars declared off the road", full=True, years=[2007, 2026], **L), dict(kind="rank", cols=["Model"], m=["Cars on the road", "Cars off the road (SORN)", "Off the road for each 100 on it"], bar="Off the road for each 100 on it", title="More in garages than on the road")]]]]]),
    ]


def lifting(clean):
    L, y = dict(labels=False), [1980, 2026]
    known = lambda c, n: [c, n]
    ages = ["1 Under 18", "2 18 to 22", "3 23 to 29", "4 30 to 39", "5 40 to 49", "6 50 to 59", "7 60 to 69", "8 70 and over"]
    wts = ["1 Up to 60 kg", "2 60 to 70 kg", "3 70 to 80 kg", "4 80 to 90 kg", "5 90 to 100 kg", "6 100 to 110 kg", "7 110 to 125 kg", "8 Over 125 kg"]
    mw = ["Sex", ["Men", "Women"]]
    return [
        dict(key="overview", tab="Overview", kpi=["Starts", "Lifters", "Share of women", "Average total (kg)", "Kilos lifted for each kilo of body"], prec=["Share of women", "Kilos lifted for each kilo of body"], rows=[
            [1, [[1.4, ch("columnChart", "Year", "Starts", "Starts in competitions by year", series="Sex", filter=mw, full=True, years=y, **L)], [1, ch("lineChart", "Year", "Share of women", "Share of women", years=y, **L)]]],
            [0.9, [[1.4, ch("columnChart", "Year", "Lifters", "First starts: new lifters by year", full=True, years=y, **L)], [1, ch("clusteredBarChart", "Meet_country", "Starts", "Where they compete", units=1000)]]]]),
        dict(key="lifts", tab="Three lifts", title="Squat, bench press, deadlift", rows=[
            [1, [[1, ch("clusteredColumnChart", "Sex", ["Average squat (kg)", "Average bench press (kg)", "Average deadlift (kg)"], "The three lifts, average best", filter=mw)], [1.4, ch("clusteredColumnChart", "Weight_band", ["Average squat (kg)", "Average bench press (kg)", "Average deadlift (kg)"], "By body weight", filter=["Weight_band", wts])]]],
            [1, [[1, ch("lineChart", "Weight_band", "Kilos lifted for each kilo of body", "Total for each kilo of body: the light ones win", series="Sex", filter=["Weight_band", wts], also=mw)], [1.4, dict(kind="heat", cat="Weight_band", series="Equipment", m="Average total (kg)", title="Average total by body weight and equipment (kg)", filter=["Weight_band", wts], n=[8, 4], first=150, size=10)]]]]),
        dict(key="records", tab="Strongest", title="The strongest, without a suit", rows=[
            [1, [[1, dict(kind="rank", cols=["Lifter"], m=["Best total (kg)", "Best score (Dots)"], bar="Best total (kg)", title="Men: the biggest totals", filter=["Sex", ["Men"]])], [1, dict(kind="rank", cols=["Lifter"], m=["Best total (kg)", "Best score (Dots)"], bar="Best total (kg)", title="Women: the biggest totals", filter=["Sex", ["Women"]])],
                 [1, dict(kind="rank", cols=["Lifter", "Sex"], m=["Best score (Dots)"], bar="Best score (Dots)", title="Best score corrected for body weight")]]]]),
        dict(key="ages", tab="Ages", rows=[
            [1, [[1.2, ch("lineChart", "Age_band", "Average total (kg)", "Average total by age", series="Sex", filter=["Age_band", ages], also=mw)], [1, ch("clusteredColumnChart", "Age_band", "Starts", "Starts by age, if known", filter=["Age_band", ages], units=1000)]]],
            [1, [[1.2, ch("clusteredColumnChart", "Age_band", "Share of women", "Share of women by age", filter=["Age_band", ages])], [1, ch("clusteredColumnChart", "Age_band", "Disqualified", "Share without a valid result", filter=["Age_band", ages])]]]]),
        dict(key="gear", tab="Equipment", title="Equipment and countries", rows=[
            [1, [[1.4, ch("hundredPercentStackedColumnChart", "Year", "Starts", "From suits back to a T-shirt", series="Equipment", years=y, **L)], [1, ch("clusteredBarChart", "Equipment", "Average total (kg)", "Average total by equipment (kg)")]]],
            [1, [[1.4, dict(kind="rank", cols=["Meet_country"], m=["Starts", "Lifters", "Share of women", "Average total (kg)", "Disqualified"], bar="Share of women", sort_by="Starts", title="Countries of the competitions")], [1, ch("clusteredBarChart", "Event", "Starts", "Kind of competition", units=1000)]]]]),
    ]


NOW = "VAR y = CALCULATE(MAX({T}[Year]), " + ", ".join(f"REMOVEFILTERS({{T}}[{c}])" for c in ("Make", "Model", "Fuel", "Status", "Fate", "Peak_year", "Peak_cars", "Cars_count")) + ") RETURN "
ONROAD = 'CALCULATE(SUM({T}[Cars_count]), {T}[Status] = "On the road", {T}[Year] = y)'
SORN = 'CALCULATE(SUM({T}[Cars_count]), {T}[Status] = "Off the road (SORN)", {T}[Year] = y)'
PEAK = 'CALCULATE(MAX({T}[Peak_cars]), REMOVEFILTERS({T}[Year]))'
HOMESUM = "SUMX(FILTER({T}, {T}[Region] = {T}[Home_region]), {T}[People])"
REGSUM = 'CALCULATE(SUM({T}[People]), KEEPFILTERS({T}[Region] <> "Region not given"))'
NAMED = K('{T}[Surname] <> "All rarer surnames"')

P = {
    "PolishSurnames": dict(csv="surnames.csv", pages=surnames, title="Polish surnames: 42.8 million people, 556 thousand names", style="lineage", rows="Surname rows", dims="Surname,Region,Sex,Ending,Rarity,Double,Meaning,Home_region",
        about="Surnames of the living people in the Polish population register PESEL on 20 January 2026: 42,757,839 people. That is more than the population of Poland, because the register also holds foreigners with a PESEL number and Poles abroad. The source leaves out surnames carried by one person of a sex. The male and the female form (Kowalski, Kowalska) are counted as one surname when both exist. The regions come from a second file, which holds only people registered for permanent residence, 33.9 million; the rest is 'Region not given' and is left out of the regional shares. Many Ukrainian and Vietnamese surnames are almost missing from the regional file, since their bearers rarely have a permanent address. Surnames of 1,500 people or more are named, the others are 'All rarer surnames'. The endings are a rule of thumb applied to the last letters, not linguistics, and the lists of animals, trades and foods were put together by hand from common words, so they are not complete and the meaning is that of the word, not of the origin of a family.",
        source="Nazwiska wyst\u0119puj\u0105ce w rejestrze PESEL, Ministry of Digital Affairs, dane.gov.pl (https://dane.gov.pl/pl/dataset/1681), licence CC0 1.0, state on 20 January 2026, retrieved on 23 December 2026. Prepared: four files joined, male and female forms put together, endings, rarity and meanings added.",
        m=["People counted=SUM({T}[People])|#,0", "Different surnames=CALCULATE(SUM({T}[Surnames_count]), REMOVEFILTERS({T}[Region]), REMOVEFILTERS({T}[Sex]))|#,0",
           'Surnames of under 10 people=CALCULATE(SUM({T}[Surnames_count]), REMOVEFILTERS({T}[Region]), REMOVEFILTERS({T}[Sex]), {T}[Rarity] = "1 Under 10 people")|#,0', 'People named Nowak=CALCULATE(SUM({T}[People]), {T}[Surname] = "Nowak")|#,0',
           'Women with a double surname=DIVIDE(CALCULATE(SUM({T}[People]), {T}[Sex] = "Women", {T}[Double] = "Double surname"), CALCULATE(SUM({T}[People]), {T}[Sex] = "Women"))|0.00%', "People with the surname=" + S("People", NAMED) + "|#,0",
           "Per 10,000 in the region=10000 * DIVIDE(SUM({T}[People]), CALCULATE(SUM({T}[People]), REMOVEFILTERS({T}[Surname])))|0.0", f"Share in the home region=CALCULATE(DIVIDE({HOMESUM}, {REGSUM}), {NAMED})|0.0%",
           'Local surnames=COUNTROWS(FILTER(VALUES({T}[Surname]), CALCULATE(' + f"DIVIDE({HOMESUM}, {REGSUM})" + ') > 0.5))|#,0', "Share of the ending=DIVIDE(SUM({T}[People]), CALCULATE(SUM({T}[People]), REMOVEFILTERS({T}[Ending])))|0.0%",
           'Share of -ski=DIVIDE(CALCULATE(SUM({T}[People]), {T}[Ending] = "-ski, -cki, -dzki"), SUM({T}[People]))|0.0%', 'Share of -uk=DIVIDE(CALCULATE(SUM({T}[People]), {T}[Ending] = "-uk"), SUM({T}[People]))|0.0%']),
    "VanishingCars": dict(csv="cars.csv", pages=cars, title="Vanishing cars: what is left on British roads, 1994 to 2026", style="scrapyard", rows="Car rows", dims="Year,Make,Model,Fuel,Status,Fate,Moment",
        about="Cars registered in Great Britain by model at the end of every year from 1994 to 2025, and at the end of June 2026. 'On the road' means licensed; 'off the road' means a statutory off-road notification (SORN), a car that its owner declared as not used on public roads. A car that was scrapped, exported or lost its registration is in neither. The off-road declarations are in the data from 2007. The records start in 1994, so a model that had its best year before that, such as the Austin Metro or the Ford Cortina, had more cars once than the peak shown here, and even less of it is left. Models are the source's generic models, which join all generations and engines: every Ford Fiesta since 1976 is one model. Models that never reached 2,000 cars, and cars whose model the source does not know, are 'Rarer models'. Hybrids include plug-in hybrids.",
        source="Vehicle licensing statistics data files, df_VEH0120_GB, Department for Transport and DVLA (https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-files), Open Government Licence v3.0, retrieved on 23 December 2026. Contains public sector information licensed under the Open Government Licence v3.0. Prepared: cars only, the last quarter of every year, summed by generic model.",
        m=[f"Cars on the road={NOW}{ONROAD}|#,0", f"Cars off the road (SORN)={NOW}{SORN}|#,0", f"Most ever on the road={PEAK}|#,0", "Peak year=CALCULATE(MAX({T}[Peak_year]), REMOVEFILTERS({T}[Year]))|0",
           f'Share left=IF(SELECTEDVALUE({{T}}[Model], "Rarer models") <> "Rarer models", {NOW}DIVIDE({ONROAD} + 0, {PEAK}))|0.0%', 'Models=CALCULATE(DISTINCTCOUNT({T}[Model]), KEEPFILTERS({T}[Model] <> "Rarer models"))|#,0',
           'Models with under 1% left=CALCULATE(DISTINCTCOUNT({T}[Model]), {T}[Fate] = "1 Under 1% left")|#,0', f'Electric share={NOW}DIVIDE(CALCULATE({ONROAD}, {{T}}[Fuel] = "Electric"), {ONROAD})|0.0%', f'Diesel share={NOW}DIVIDE(CALCULATE({ONROAD}, {{T}}[Fuel] = "Diesel"), {ONROAD})|0.0%',
           f'Cars of the model={NOW}CALCULATE({ONROAD}, KEEPFILTERS({{T}}[Model] <> "Rarer models"))|#,0', f"Off the road for each 100 on it={NOW}VAR a = {ONROAD} RETURN IF({SORN} >= 1000, DIVIDE(100 * {SORN}, a))|#,0"]),
    "Powerlifting": dict(csv="lifting.csv", pages=lifting, title="Powerlifting: four million starts under the bar", style="barbell", rows="Lifting rows", dims="Sex,Equipment,Event,Age_band,Weight_band,Meet_country,Lifter,Year",
        about="Results of powerlifting competitions gathered by the volunteers of OpenPowerlifting, as of 19 December 2026. A start is one lifter in one competition and division, so a person who competes often, or in two divisions on one day, is counted more than once; competitions marked as not sanctioned are left out. The averages of the three lifts and of the total come from full competitions (squat, bench press and deadlift) with a valid result, all equipment together unless a chart splits it. Results are collected by hand, best for the United States, so countries are not compared fairly by numbers of starts, and old years are thin. A lifter is a name in the database; people who share a name are told apart by the source. 'The strongest' lists the 40 best men and women without a supportive suit or knee wraps, by total and by Dots, a score that makes body weights comparable. Drug testing differs by federation and is not shown. 2026 is not complete.",
        source="OpenPowerlifting (https://www.openpowerlifting.org), bulk CSV of 19 December 2026, public domain, retrieved on 23 December 2026. This report uses data from the OpenPowerlifting project. Prepared: 4.1 million rows summed by year, sex, age, body weight, equipment and country.",
        m=["Starts=SUM({T}[Entries_count])|#,0", "Lifters=SUM({T}[Debut_count])|#,0", 'Share of women=DIVIDE(CALCULATE(SUM({T}[Entries_count]), {T}[Sex] = "Women"), SUM({T}[Entries_count]))|0.0%', "Average total (kg)=" + ratio("Total_sum", "Full_count") + "|0", "Kilos lifted for each kilo of body=" + ratio("Total_sum", "Weight_sum") + "|0.0",
           "Average squat (kg)=" + ratio("Squat_sum", "Full_count") + "|0", "Average bench press (kg)=" + ratio("Bench_sum", "Full_count") + "|0", "Average deadlift (kg)=" + ratio("Deadlift_sum", "Full_count") + "|0",
           "Best total (kg)=VAR b = MAX({T}[Best_total]) RETURN IF(b > 0, b)|#,0.0", "Best score (Dots)=VAR b = MAX({T}[Best_dots]) RETURN IF(b > 0, b)|0.0", "Disqualified=" + ratio("Failed_count", "Entries_count") + "|0.0%"]),
}
