"""Round 17: build the six projects. python gen.py CLEAN_DIR OUT_DIR [name ...] (no names: all, three at a time)"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOL = Path(__file__).resolve().parents[3] / "pbigen.py"
CLEAN, OUT = Path(sys.argv[1]), sys.argv[2]


def ratio(a, b):
    return f"DIVIDE(SUM({{T}}[{a}]), SUM({{T}}[{b}]))"


def share_all(col, *over):
    """The share in the total of everything but the given columns (which stay on the axis or in the rows)."""
    return f"DIVIDE(SUM({{T}}[{col}]), CALCULATE(SUM({{T}}[{col}]), " + ", ".join(f"REMOVEFILTERS({{T}}[{o}])" for o in over) + "))"


P = {
    "NycDogs": dict(csv="dogs.csv", title="The dogs of New York: names, breeds and neighbourhoods", style="kennel", layout="dogs", date="", rows="Dog rows", dims="Borough,Neighbourhood,Breed,Kind,Sex,Birth_band,Active",
        about="The dogs with a licence in New York City. The city publishes a yearly list of active licences; this report joins the lists of 2016, 2017, 2018, 2022, 2023, 2024 and 2026, 819,323 rows, and counts a dog once. The lists have no number for a dog, so a dog is a unique set of name, sex, year of birth, breed and ZIP code: two dogs that agree in all five are counted as one, and a dog that moved or whose breed was typed in another way is counted twice. The lists of 2019 to 2021 and 2025 are not in the file, and a licence is an owner's duty that many skip, so this is not the number of dogs in the city. The breed is what the owner wrote; spellings of one breed were joined and the sizes of poodles, schnauzers and dachshunds put together; 'crosses included' means that a Labrador and a Labrador cross are both under Labrador Retriever. Shares by breed or name are shares of all dogs in the same group. The neighbourhoods are the 42 areas that the city's health department makes from ZIP codes; the list of ZIP codes was written from memory. Years of birth after 2024 are not complete.",
        source="NYC Dog Licensing Dataset, Department of Health and Mental Hygiene, NYC Open Data (https://data.cityofnewyork.us/Health/NYC-Dog-Licensing-Dataset/nu7n-tubp), 85.8 MB, retrieved on 23 December 2026. Prepared: the yearly lists joined and each dog counted once, breeds and names cleaned, borough and neighbourhood added from the ZIP code.",
        m=["Dogs=SUM({T}[Dogs_count])|#,0", 'Different names=CALCULATE(DISTINCTCOUNT({T}[Name]), {T}[Name] <> "No name given")|#,0', 'Different breeds=CALCULATE(DISTINCTCOUNT({T}[Breed]), {T}[Breed] <> "Not stated")|#,0',
           'Crossbreeds=DIVIDE(CALCULATE(SUM({T}[Dogs_count]), {T}[Kind] = "Crossbreed"), CALCULATE(SUM({T}[Dogs_count]), {T}[Kind] <> "Not stated"))|0.0%', 'In the newest list=CALCULATE(SUM({T}[Dogs_count]), {T}[Active] = "In the newest list")|#,0',
           'Dogs with the name=CALCULATE(SUM({T}[Dogs_count]), KEEPFILTERS({T}[Name] <> "No name given"))|#,0', "Share with the name=" + share_all("Dogs_count", "Name") + "|0.00%", "Share of the breed=" + share_all("Dogs_count", "Breed") + "|0.0%",
           'Dogs of the breed=CALCULATE(SUM({T}[Dogs_count]), KEEPFILTERS({T}[Breed] <> "Not stated"))|#,0']),
    "WildlifeStrikes": dict(csv="strikes.csv", title="Birds against aeroplanes: wildlife strikes, 1990 to 2026", style="flock", layout="strikes", date="Date", rows="Strike rows",
        dims="Airport,State,Species,Animal_kind,Animal_size,Phase,Time_of_day,Height_band,Damaged,Calendar",
        about="Collisions of aircraft with wildlife reported to the Federal Aviation Administration of the United States, January 1990 to December 2026: 363,477 strikes, with the file as it stood on 18 December 2026. Reporting is voluntary and has grown a lot, so more strikes on the chart does not have to mean more collisions, and the last months are not complete. In 40 per cent of the strikes the species was not identified, and the phase, height and time of day are often missing; the charts say 'if known' and leave those out. A strike counts as damage when the report indicates damage; no word about damage counts as none, so the share is a lower limit. The cost is what was reported, repairs and other costs together, in the source's inflation-adjusted dollars; it is given for few strikes, so the true sum is higher. The 80 airports with the most strikes are named, the rest is 'Other airports'. Remarks and names from the reports are not used.",
        source="FAA Wildlife Strike Database (https://wildlife.faa.gov), the full download, retrieved on 23 December 2026. Prepared: eight double rows dropped, the columns cut from 102 to 16, bands of height and time of day added, birds told from other animals by the species code of the source.",
        m=["Strikes=SUM({T}[Strikes_count])|#,0", "Share with damage=" + ratio("Damage_count", "Strikes_count") + "|0.0%", "Reported cost (million $)=SUM({T}[Cost_usd]) / 1000000|#,0", "People killed=SUM({T}[Killed])|#,0",
           'Species identified=CALCULATE(DISTINCTCOUNT({T}[Species]), {T}[Species] <> "Not identified")|#,0', 'Strikes, species known=CALCULATE(SUM({T}[Strikes_count]), KEEPFILTERS({T}[Species] <> "Not identified"))|#,0', "Strikes with damage=SUM({T}[Damage_count])|#,0",
           'Strikes at the airport=CALCULATE(SUM({T}[Strikes_count]), KEEPFILTERS(NOT {T}[Airport] IN {{"Airport not known", "Other airports"}}))|#,0', 'Strikes, phase known=CALCULATE(SUM({T}[Strikes_count]), KEEPFILTERS({T}[Phase] <> "Not known"))|#,0',
           'Strikes, height known=CALCULATE(SUM({T}[Strikes_count]), KEEPFILTERS({T}[Height_band] <> "Not known"))|#,0', 'Strikes, time known=CALCULATE(SUM({T}[Strikes_count]), KEEPFILTERS({T}[Time_of_day] <> "Not known"))|#,0',
           'Cost of the strike (million $)=CALCULATE(SUM({T}[Cost_usd]), KEEPFILTERS({T}[Costly_strike] <> "Smaller or no cost")) / 1000000|#,0.0']),
    "WorldWars": dict(csv="wars.csv", title="The world's wars: deaths in organised violence, 1989 to 2025", style="briefing", layout="wars", date="Date", rows="Event rows", dims="Region,Country,Violence,Conflict,Decade,Cell_band",
        about="Deaths in organised violence recorded by the Uppsala Conflict Data Program: 417,968 events from 1989 to 2025. There are three kinds of violence: wars in which a state is a side, fights between armed groups without a state, and attacks on civilians by a state or a group. Only conflicts that reached 25 deaths in some year are in the data, and only direct deaths from the violence: hunger, disease and missing care, which in many wars kill more people, are not counted. The figures are the source's best estimate; the low and high estimates are on the first page. Events are found mostly through news and reports, so places with little reporting are undercounted, and the newest year is usually corrected later. The civilians are those that the source could identify as civilians, a lower limit. The genocide in Rwanda in 1994, with over 770,000 deaths in the data, towers over everything else on some charts. A dot on the map is a square of two degrees, not a place.",
        source="UCDP Georeferenced Event Dataset (GED) Global version 26.1, Uppsala Conflict Data Program (https://ucdp.uu.se/downloads), licence CC BY 4.0, retrieved on 23 December 2026. Cite: Davies, Pettersson and \u00d6berg (2026), Organized violence 1989\u20132025, Journal of Peace Research; Sundberg and Melander (2013), Introducing the UCDP Georeferenced Event Dataset, Journal of Peace Research 50(4). Changed: events summed by month, conflict and square of two degrees.",
        m=["Deaths=SUM({T}[Deaths_best])|#,0", "Deaths in 2025=CALCULATE(SUM({T}[Deaths_best]), {T}[Date] >= DATE(2025, 1, 1))|#,0", "Civilians killed=SUM({T}[Civilians])|#,0", "Countries with deaths=CALCULATE(DISTINCTCOUNT({T}[Country]), {T}[Deaths_best] > 0)|0",
           "Conflicts=CALCULATE(DISTINCTCOUNT({T}[Conflict]), {T}[Deaths_best] > 0)|#,0", "Events=SUM({T}[Events_count])|#,0", "Low estimate=SUM({T}[Deaths_low])|#,0", "High estimate=SUM({T}[Deaths_high])|#,0", "Latitude=AVERAGE({T}[Lat])|0", "Longitude=AVERAGE({T}[Lon])|0",
           "Share of civilians=" + ratio("Civilians", "Deaths_best") + "|0.0%", 'Attacks on civilians, deaths=CALCULATE(SUM({T}[Deaths_best]), KEEPFILTERS({T}[Violence] = "Attacks on civilians"), KEEPFILTERS({T}[Country] <> "Rwanda" || YEAR({T}[Date]) <> 1994))|#,0']),
    "LondonRescues": dict(csv="rescues.csv", title="London's animal rescues: the fire brigade and the cat, 2009 to 2026", style="brigade", layout="rescues", date="Date", rows="Call-out rows",
        dims="Borough,Animal_group,Rescue_type,Place,Hour_block,Weekday,Season,Calendar,Cell_band",
        about="Every call-out of the London Fire Brigade to help an animal, January 2009 to October 2026: 14,484 incidents. The kind of animal is what the control room wrote down, so a kitten is counted with the cats and an animal nobody could name is 'Not recorded'. The cost is notional: the brigade multiplies the hours of the engines by a standard price that rises every year, so it is not money paid, and a rise in the average is partly a rise in that price. The position is rounded by the source, and the map counts the call-outs of a square kilometre. The descriptions are the brigade's own words; the source withholds about a fifth of them, and the report says so. 2026 has ten months only.",
        source="Animal rescue incidents attended by LFB, London Datastore (https://data.london.gov.uk/dataset/animal-rescue-incidents-attended-by-lfb), Open Government Licence v3.0, retrieved on 23 December 2026. Contains public sector information licensed under the Open Government Licence v3.0. Prepared: animals grouped, time bands and map squares added.",
        m=["Call-outs=COUNTROWS({T})|#,0", "Call-outs in 2025=CALCULATE(COUNTROWS({T}), YEAR({T}[Date]) = 2025)|#,0", 'Share of cats=DIVIDE(CALCULATE(COUNTROWS({T}), {T}[Animal] = "Cat"), COUNTROWS({T}))|0.0%', "Notional cost (million \u00a3)=SUM({T}[Cost_gbp]) / 1000000|0.0",
           "Average cost (\u00a3)=AVERAGE({T}[Cost_gbp])|#,0", "East (km)=AVERAGE({T}[East_km])|0", "North (km)=AVERAGE({T}[North_km])|0", 'Highest cost (\u00a3)=CALCULATE(MAX({T}[Cost_gbp]), KEEPFILTERS({T}[What_happened] <> "(withheld by the source)"))|#,0',
           "Hours of the engines=SUM({T}[Engine_hours])|#,0", "Median cost (\u00a3)=MEDIAN({T}[Cost_gbp])|#,0"]),
    "HimalayaClimbs": dict(csv="himalaya.csv", title="Climbing the Himalaya: summits and deaths, 1905 to 2026", style="summit", layout="climbs", date="", rows="Climber rows",
        dims="Peak,Height_class,Season,Nation,Role,Sex,Age_band,Oxygen,Death_cause,Death_height,Side,Decade",
        about="The expeditions to the peaks of the Nepal Himalaya in the Himalayan Database, started by the journalist Elizabeth Hawley, as of 10 December 2026. A row is one person on one expedition, so somebody who went ten times is counted ten times. The database covers Nepal and the peaks on its borders: K2, Nanga Parbat and the other mountains of Pakistan are not in it. The share of success is the number of people with a summit divided by the people who climbed above base camp; the rate of death is the deaths above base camp divided by the same number. A summit counts once for a person and an expedition. The autumn and winter of 2026 are not complete. Early expeditions are known less well, and hired climbers were written down less carefully than members in the past. No names of people are in this report; the nation is the citizenship, and the first one if there are two.",
        source="The Himalayan Database (https://www.himalayandatabase.com), the free public download, retrieved on 23 December 2026. Copyright of the Himalayan Database; the website gives no licence for reuse, so please go to the source for the data itself. Prepared: members, expeditions and peaks joined, codes turned into words, names, exact ages and expedition codes left out.",
        m=["Climbers=COUNTROWS({T})|#,0", "Summits=SUM({T}[Summit_count])|#,0", "Share with a summit=" + ratio("Summit_count", "Above_camp") + "|0.0%", "Deaths=SUM({T}[Death_count])|#,0", "Death rate=" + ratio("Death_above", "Above_camp") + "|0.00%",
           "Expeditions=DISTINCTCOUNT({T}[Expedition])|#,0", "Peaks tried=DISTINCTCOUNT({T}[Peak])|#,0", 'Share of women=DIVIDE(CALCULATE(COUNTROWS({T}), {T}[Sex] = "Women"), COUNTROWS({T}))|0.0%',
           'Summits with oxygen=DIVIDE(CALCULATE(SUM({T}[Summit_count]), {T}[Oxygen] = "With bottled oxygen"), SUM({T}[Summit_count]))|0.0%', "Height (m)=MAX({T}[Height_m])|#,0"]),
    "ParisTrees": dict(csv="trees.csv", title="The trees of Paris", style="boulevard", layout="trees", date="", rows="Tree rows", dims="Tree,Species,District,Place,Stage,Height_band,Main_tree",
        about="The register of trees looked after by the city of Paris on 18 December 2026: 220,281 trees with species, height, girth and position. It holds the trees of streets, city parks, cemeteries, schools and the ring road. Trees in private courtyards, in state gardens such as the Tuileries or the Luxembourg, and most of the forest of the two woods are not in it, so an empty place on the map does not have to be a place without trees. Three areas outside the city limits (Seine-Saint-Denis, Val-de-Marne and Hauts-de-Seine) are there because Paris has cemeteries and other land in them; the map shows the city and leaves most of them out. A height or girth of 0 means that nobody measured it and is left out of the averages, as are three heights over 45 metres and one girth over 8 metres, which look like typing errors. A dot on the map is a block of about 200 by 200 metres with the colour of its most common kind of tree. The English names of the trees go by the genus.",
        source="Les arbres, Ville de Paris, Direction des Espaces Verts et de l'Environnement (https://opendata.paris.fr/explore/dataset/les-arbres), Open Database License (ODbL), 13.6 MB, retrieved on 23 December 2026. Contains information from this database, which is made available under the ODbL; the derived table in this report is offered under the same licence. Prepared: trees grouped by species, place, size and block, English names added.",
        m=["Trees=SUM({T}[Trees_count])|#,0", 'Different species=CALCULATE(DISTINCTCOUNT({T}[Species]), NOT CONTAINSSTRING({T}[Species], "species not given"), {T}[Species] <> "Not stated")|#,0', 'Share of plane trees=DIVIDE(CALCULATE(SUM({T}[Trees_count]), {T}[Tree] = "Plane"), SUM({T}[Trees_count]))|0.0%',
           "Average height (m)=" + ratio("Height_sum", "Height_n") + "|0.0", "Average girth (cm)=" + ratio("Girth_sum", "Girth_n") + "|0", 'Remarkable trees=CALCULATE(SUM({T}[Trees_count]), {T}[Remarkable] = "Yes")|#,0', "Share of the kind=" + share_all("Trees_count", "Tree") + "|0.0%",
           "Latitude=AVERAGE({T}[Lat])|0.000", "Longitude=AVERAGE({T}[Lon])|0.000", "Tallest (m)=MAX({T}[Height_top])|0", "Widest girth (cm)=MAX({T}[Girth_top])|0", 'Trees of the kind=CALCULATE(SUM({T}[Trees_count]), KEEPFILTERS({T}[Tree] <> "Other kinds" && {T}[Tree] <> "Not stated"))|#,0']),
}


def build(name):
    p = P[name]
    a = [sys.executable, "-X", "utf8", str(TOOL), str(CLEAN / p["csv"]), "--name", name, "--title", p["title"], "--style", p["style"], "--layout", p["layout"], "--embed", "--only-custom", "--out", OUT, "--rows-name", p["rows"],
         "--about", p["about"], "--source", p["source"], "--dims", p["dims"]]
    a += ["--date", p["date"]] if p["date"] else []
    for m in p["m"]:
        a += ["--measure", m.replace("{{", "{").replace("}}", "}")]
    r = subprocess.run(a, capture_output=True, text=True, encoding="utf-8")
    return name, r.returncode, "\n".join(x for x in (r.stdout + r.stderr).splitlines() if any(k in x for k in ("wrote", "WARN", "rror", "date column", "dimensions", "measure name", "File")))


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(build, sys.argv[3:] or list(P)):
            print(*r)
