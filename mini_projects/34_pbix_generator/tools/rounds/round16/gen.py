"""Round 16: build the six projects. python gen.py CLEAN_DIR OUT_DIR [name ...] (no names: all, in parallel)"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOL = Path(__file__).resolve().parents[3] / "pbigen.py"
CLEAN, OUT = Path(sys.argv[1]), sys.argv[2]


def world(expr):
    return f'CALCULATE({expr}, {{T}}[Scope] = "Country lists")'


LAST = "VAR d = CALCULATE(MAX({T}[Date]), ALL({T})) RETURN "


def now(col, where=""):
    return LAST + f"CALCULATE(AVERAGE({{T}}[{col}]), {{T}}[Date] = d{where})"


def at(country, fuel):
    return now("Pump_price", f', {{T}}[Country] = "{country}", {{T}}[Fuel] = "{fuel}"')


MIN = "SUM({T}[%s]) / 1000000|#,0.0"
P = {
    "NetflixTop10": dict(csv="netflix.csv", title="Netflix Top 10: what the world watched, 2021 to 2026", style="marquee", layout="top10", date="Date", rows="List rows", dims="Kind,Country,Region,Language,Reach_band",
        about="The weekly top 10 lists that Netflix publishes, from the week ending 4 July 2021 to the week ending 20 December 2026. There are two kinds of rows. The country lists hold the ten films and ten series of every country and week (94 countries, 532,660 rows; Russia stops in February 2022) with the rank only. The global list holds forty titles a week (11,440 rows) with the hours viewed, and since June 2023 also the views (hours divided by running time). So the hours and the views are worldwide figures of the titles on the global lists, not of the whole service, and they are empty when a country is chosen. A country-week is one place on one country's list in one week; a series with two seasons on the list at once counts twice. A title is matched by its name, so two different titles with the same name are counted as one. The language is known only in the global list (in English or not). Titles that charted nowhere else are titles that were on the list of one country only in the whole period. 2021 has only the second half of the year.",
        source="Netflix Top 10 (https://www.netflix.com/tudum/top10), the files all-weeks-countries.tsv (34 MB) and all-weeks-global.tsv (0.9 MB), retrieved on 23 December 2026. The data belongs to Netflix; its terms were not re-read when this report was made. This report is not affiliated with Netflix. Prepared: the two files joined in one table, the region, language and reach of a title added.",
        m=["Hours viewed (billion)=SUM({T}[Hours]) / 1000000000|#,0.0", "Titles=DISTINCTCOUNT({T}[Title])|#,0", "Countries reached=" + world("DISTINCTCOUNT({T}[Country])") + "|0", "Country-weeks in the top 10=" + world("COUNTROWS({T})") + "|#,0",
           'Country-weeks at number 1=CALCULATE(COUNTROWS({T}), {T}[Scope] = "Country lists", {T}[Rank] = 1)|#,0', 'Share of hours not in English=DIVIDE(CALCULATE(SUM({T}[Hours]), {T}[Language] = "Not in English"), SUM({T}[Hours]))|0.0%',
           "Views (million)=SUM({T}[Views_count]) / 1000000|#,0.0", 'Share of one-country titles=DIVIDE(CALCULATE(DISTINCTCOUNT({T}[Title]), {T}[Scope] = "Country lists", {T}[Reach] = 1) + 0, ' + world("DISTINCTCOUNT({T}[Title])") + ")|0.0%",
           'Weeks in the global top 10=CALCULATE(DISTINCTCOUNT({T}[Date]), {T}[Scope] = "Global list")|0', "Hours viewed (million)=SUM({T}[Hours]) / 1000000|#,0",
           'Hours a week (million)=DIVIDE(SUM({T}[Hours]), CALCULATE(DISTINCTCOUNT({T}[Date]), {T}[Scope] = "Global list")) / 1000000|#,0']),
    "DataBreaches": dict(csv="breaches.csv", title="Data breaches: what leaked, 2007 to 2026", style="dossier", layout="breaches", date="Breach_date", rows="Breach and data rows",
        dims="Class_group,Data_class,Source_kind,Size_band,Delay_band,Passwords_leaked,Added_year",
        about="The breaches loaded into Have I Been Pwned up to 20 December 2026: 1,060 breaches with 18.1 billion accounts. A row is one breach and one kind of data that was in it, so the breaches are counted once and the accounts of a breach are added once. An account is an address in one breach: the same person is counted in every breach they are in, so the sum is not a number of people. The list holds the breaches that reached this one database and says nothing about those that did not. Three breaches that the source marks as fabricated are left out. The names of the 95 breaches that the source marks as sensitive are withheld in this report. The year is the year the breach happened; the delay is the time from the breach to the day it was added to the database, so breaches of the last years can only have short delays. The groups of data are a rule of this report applied to the 160 or so kinds of data that the source names.",
        source="Have I Been Pwned, the public list of breaches (https://haveibeenpwned.com/api/v3/breaches, 1.1 MB), retrieved on 23 December 2026. The source publishes its breach data under the Creative Commons Attribution 4.0 licence (stated from memory and not re-read when this report was made). Prepared: one row for each breach and kind of data, the group of data, size band, delay and source added.",
        m=["Breaches=DISTINCTCOUNT({T}[Breach_id])|#,0", "Accounts (billion)=SUMX(VALUES({T}[Breach_id]), CALCULATE(MAX({T}[Accounts_count]))) / 1000000000|#,0.0", "Largest breach (million)=MAX({T}[Accounts_count]) / 1000000|#,0",
           'Share with passwords=DIVIDE(CALCULATE(DISTINCTCOUNT({T}[Breach_id]), {T}[Passwords_leaked] = "Yes") + 0, DISTINCTCOUNT({T}[Breach_id]))|0%', "Median days until known=MEDIANX(VALUES({T}[Breach_id]), CALCULATE(MAX({T}[Delay_days])))|#,0",
           "Accounts (million)=SUMX(VALUES({T}[Breach_id]), CALCULATE(MAX({T}[Accounts_count]))) / 1000000|#,0.0", "Share of breaches=DIVIDE(DISTINCTCOUNT({T}[Breach_id]), CALCULATE(DISTINCTCOUNT({T}[Breach_id]), ALL({T}[Data_class], {T}[Class_group])))|0%",
           "Kinds of data in a breach=DIVIDE(COUNTROWS({T}), DISTINCTCOUNT({T}[Breach_id]))|0.0"]),
    "ChessPlayers": dict(csv="chess.csv", title="The world's chess players, December 2026", style="gambit", layout="chess", date=None, rows="Table rows", dims="Continent,Federation,Sex,Title_held,Age_band,Rating_band,Status",
        about="Every player on the FIDE standard (classical) rating list of December 2026: 576,961 players of 208 federations. The 2,470 strongest (grandmasters, woman grandmasters and everyone rated 2500 or more) have a row and a name each; all the others are grouped by federation, sex, title, age, rating band and status, with the number of players and the sum of their ratings, so all the counts and averages are exact. The list starts at 1400, so the average rating is the average of rated players and not of people who play chess. The age is 2026 minus the year of birth (8,428 players have no usable year and are in the band Unknown). Inactive is the flag of FIDE for a player without a rated game for a longer time; an inactive player keeps the last rating. A title is the open title if there is one and the women's title if not. The average of the ten best uses active players with a name in this report, so it is only shown for federations with ten of them. The federation is the one a player plays for, not a nationality, and players under the FIDE flag are a group of their own.",
        source="FIDE, the standard rating list of December 2026 (https://ratings.fide.com/download_lists.phtml, standard_rating_list.zip, 13.5 MB), retrieved on 23 December 2026. The data belongs to FIDE; its terms were not re-read when this report was made. Prepared: the text file cut into columns, federation codes turned into names, players below the top grouped.",
        m=["Players=SUM({T}[Players_count])|#,0", "Average rating=DIVIDE(SUM({T}[Rating_sum]), SUM({T}[Players_count]))|#,0", 'Grandmasters=CALCULATE(SUM({T}[Players_count]), {T}[Title_held] = "1 Grandmaster (GM)")|#,0',
           'Share of women=DIVIDE(CALCULATE(SUM({T}[Players_count]), {T}[Sex] = "Women and girls") + 0, SUM({T}[Players_count]))|0.0%', 'Share active=DIVIDE(CALCULATE(SUM({T}[Players_count]), {T}[Status] = "Active") + 0, SUM({T}[Players_count]))|0.0%',
           "Highest rating=MAX({T}[Rating])|0",
           'Average of the ten best=VAR s = FILTER({T}, {T}[Status] = "Active" && NOT(ISBLANK({T}[Rating]))) RETURN IF(COUNTROWS(s) >= 10, AVERAGEX(TOPN(10, s, {T}[Rating], DESC, {T}[Player], ASC), {T}[Rating]))|0',
           'Titled players=CALCULATE(SUM({T}[Players_count]), {T}[Title_held] <> "9 No title")|#,0', "Average age=DIVIDE(SUMX({T}, {T}[Age] * {T}[Players_count]), CALCULATE(SUM({T}[Players_count]), NOT(ISBLANK({T}[Age]))))|0.0",
           "Share under 20=DIVIDE(CALCULATE(SUM({T}[Players_count]), {T}[Age] < 20, NOT(ISBLANK({T}[Age]))) + 0, SUM({T}[Players_count]))|0.0%"]),
    "WorldHeritage": dict(csv="heritage.csv", title="World Heritage, 1978 to 2026", style="heritage", layout="unesco", date="Date", rows="Site rows", dims="Region,Country,Kind,Criterion,Danger,Shared,Decade",
        about="The World Heritage List of UNESCO as it stands in December 2026: 1,273 sites in 174 countries. A site can be in several countries and meet several of the ten criteria, so the table has one row for each site, country and criterion, and every measure counts a site once. The sum over countries, regions or criteria is therefore higher than the total. The year is the year a site was first put on the list. Sites taken off the list are not in the data. 40 sites have no coordinates in the file and are missing on the map (they are in all the counts); a site spread over several places is one dot. The region of a shared site is the region of each of its countries. The area is the area of the site itself without the buffer zone, 18 sites have none, and the large ones are mostly sea. In danger is the List of World Heritage in Danger. The country names are shortened, and one entry is Jerusalem, which the list keeps as a site proposed by Jordan and not under a country.",
        source="UNESCO World Heritage Centre, World Heritage List (https://whc.unesco.org/en/list/xls/, 2.9 MB), retrieved on 23 December 2026. The list is copyright of the UNESCO World Heritage Centre; its terms were not re-read when this report was made. Prepared: one row for each site, country and criterion, the names cleaned, the year on the danger list read from the notes.",
        m=["Sites=DISTINCTCOUNT({T}[Site_no])|#,0", "Countries with a site=DISTINCTCOUNT({T}[Country])|0", 'In danger=CALCULATE(DISTINCTCOUNT({T}[Site_no]), {T}[Danger] = "In danger now")|0',
           'Share natural=DIVIDE(CALCULATE(DISTINCTCOUNT({T}[Site_no]), {T}[Kind] = "Natural") + 0, DISTINCTCOUNT({T}[Site_no]))|0%', 'Shared sites=CALCULATE(DISTINCTCOUNT({T}[Site_no]), {T}[Shared] = "Shared by several countries")|0',
           "Area (thousand km²)=SUMX(VALUES({T}[Site_no]), CALCULATE(MAX({T}[Area_km2]))) / 1000|#,0", "Criteria per site=AVERAGEX(VALUES({T}[Site_no]), CALCULATE(DISTINCTCOUNT({T}[Criterion])))|0.00", "Latitude=AVERAGE({T}[Lat])|0.0", "Longitude=AVERAGE({T}[Lon])|0.0",
           "Sites so far=VAR y = MAX({T}[Year]) RETURN CALCULATE(DISTINCTCOUNT({T}[Site_no]), ALL({T}[Year]), {T}[Year] <= y)|#,0",
           'Share in danger=DIVIDE(CALCULATE(DISTINCTCOUNT({T}[Site_no]), {T}[Danger] = "In danger now") + 0, DISTINCTCOUNT({T}[Site_no]))|0.0%', "Years on the danger list=2026 - MIN({T}[Danger_since])|0"]),
    "FuelPrices": dict(csv="fuel.csv", title="Fuel prices in Europe, 2005 to 2026", style="station", layout="pump", date="Date", rows="Weekly prices", dims="Fuel,Country,Group", board=True,
        about="The weekly prices of petrol 95, diesel, LPG and heating oil in the countries of the European Union, with and without tax, from January 2005 to 14 December 2026: 116,579 prices in euros a litre. The member states report the price that is charged most often, so the numbers are averages of a country and not of a station. The Commission converts the prices of countries outside the euro area at the exchange rate of the week, so a price in Poland also moves with the zloty. The EU average is the Commission's own, weighted by consumption and made of the members of the time (the United Kingdom reports until 2020). Now means the week of 14 December 2026, and the change in a year compares it with the week of 15 December 2025. The tax is the price at the pump minus the price before tax (VAT, excise duty and other charges). Not every country reports every fuel. Countries differ in the quality of fuel and the way they collect prices, and a few weeks in the file look like typing errors (heating oil in Romania in June 2023); they are left as published. A tank is 50 litres of petrol 95 in Poland.",
        source="European Commission, Weekly Oil Bulletin, price history since 2005 (https://energy.ec.europa.eu/data-and-analysis/weekly-oil-bulletin_en, Weekly_Oil_Bulletin_Prices_History_maticni_4web.xlsx, 4.5 MB), retrieved on 23 December 2026. Reproduction is authorised provided the source is acknowledged. © European Commission. Prepared: the wide sheets turned into one row for each week, country and fuel, prices divided by 1,000 to euros a litre, the tax calculated, the fuel oils for industry left out.",
        m=["EU petrol 95 (€/l)=" + at("EU average", "Petrol 95") + "|0.00", "EU diesel (€/l)=" + at("EU average", "Diesel") + "|0.00", "Poland petrol 95 (€/l)=" + at("Poland", "Petrol 95") + "|0.00", "Poland diesel (€/l)=" + at("Poland", "Diesel") + "|0.00",
           "A 50-litre tank in Poland (€)=50 * [Poland petrol 95 (€/l)]|0.00", "Price at the pump (€/l)=AVERAGE({T}[Pump_price])|0.00", "Before tax (€/l)=AVERAGE({T}[Net_price])|0.00", "Tax (€/l)=AVERAGE({T}[Tax_amount])|0.00",
           "Price now (€/l)=" + now("Pump_price") + "|0.00",
           "Change in a year=VAR d = CALCULATE(MAX({T}[Date]), ALL({T})) VAR a = CALCULATE(AVERAGE({T}[Pump_price]), {T}[Date] = d) VAR b = CALCULATE(AVERAGE({T}[Pump_price]), {T}[Date] = d - 364) RETURN IF(NOT(ISBLANK(a)) && NOT(ISBLANK(b)), DIVIDE(a, b) - 1)|0.0%",
           "Highest price (€/l)=MAX({T}[Pump_price])|0.00", "Fuel now (€/l)=" + now("Net_price") + "|0.00", "Tax now (€/l)=" + now("Tax_amount") + "|0.00", "Tax share now=DIVIDE([Tax now (€/l)], [Price now (€/l)])|0%",
           'Poland minus EU (€/l)=CALCULATE(AVERAGE({T}[Pump_price]), {T}[Country] = "Poland") - CALCULATE(AVERAGE({T}[Pump_price]), {T}[Country] = "EU average")|0.00', "Tax share=DIVIDE(SUM({T}[Tax_amount]), SUM({T}[Pump_price]))|0%"]),
    "FlightDelays": dict(csv="flights.csv", title="US flights in 2025: who was late, and when", style="departures", layout="flights", date="Date", rows="Flight groups", dims="Airline,Airport,Hour_block,Weekday",
        about="All 7,001,619 domestic flights of 2025 that the 14 reporting airlines filed with the US Department of Transportation. The flights are grouped by day, airline, airport of departure and block of departure hours, with counts and sums, so nothing is sampled and the shares are exact. Late means arriving 15 minutes or more after the timetable, the rule of the Department; the share of late flights is a share of the flights that arrived (cancelled and diverted flights are not in it), and the average delay counts early arrivals as zero. The hour is the scheduled hour of departure in local time. The 30 airports with the most departures are named and the other 322 are one group. Regional airlines (SkyWest, Republic, Envoy, PSA) fly for the large ones under their brands, so their delays are part of what a passenger of American, Delta or United sees. The causes are what the airlines report for late flights only: late aircraft (the same plane came in late), the airline itself, the airspace and airports (including ordinary weather), and extreme weather; security is very small and only in the table. A connection missed because of a delay is not in the data.",
        source="US Bureau of Transportation Statistics, Airline On-Time Performance, Reporting Carrier (https://transtats.bts.gov, twelve monthly files of 2025, about 350 MB), retrieved on 23 December 2026. Works of the US government are in the public domain (stated from memory and not re-read when this report was made). Prepared: the flights grouped by day, hour block, airline and airport.",
        m=["Flights=SUM({T}[Flights_count])|#,0", "Share late=DIVIDE(SUM({T}[Late_count]), SUM({T}[Arrived_count]))|0.0%", "Share cancelled=DIVIDE(SUM({T}[Cancelled_count]), SUM({T}[Flights_count]))|0.0%", "Average delay (min)=DIVIDE(SUM({T}[Delay_min]), SUM({T}[Arrived_count]))|0.0",
           "Share over 2 hours late=DIVIDE(SUM({T}[Late2h_count]), SUM({T}[Arrived_count]))|0.0%", "Delay minutes (million)=" + MIN % "Delay_min", "The airline itself=" + MIN % "Airline_min", "Late aircraft=" + MIN % "Late_aircraft_min", "Airspace and airports=" + MIN % "Airspace_min",
           "Extreme weather=" + MIN % "Weather_min", "Cancelled flights=SUM({T}[Cancelled_count])|#,0", "Cancelled for weather=SUM({T}[Weather_cancelled])|#,0"]),
}


def board():
    import csv
    rows = [r for r in csv.DictReader(open(CLEAN / "fuel.csv", encoding="utf-8")) if r["Country"] == "EU average"]
    last = max(r["Date"] for r in rows)
    p = {r["Fuel"]: float(r["Pump_price"]) for r in rows if r["Date"] == last}
    return ",".join(f"{n}={p[k]:.2f}" for n, k in (("95", "Petrol 95"), ("Diesel", "Diesel"), ("LPG", "LPG (autogas)"))) + f"|EU average, {last}"


def build(name):
    p = P[name]
    a = [sys.executable, "-X", "utf8", str(TOOL), str(CLEAN / p["csv"]), "--name", name, "--title", p["title"], "--style", p["style"], "--layout", p["layout"], "--embed", "--only-custom", "--out", OUT, "--rows-name", p["rows"],
         "--about", p["about"], "--source", p["source"], "--dims", p["dims"]]
    a += ["--date", p["date"]] if p["date"] else []
    a += ["--board", board()] if p.get("board") else []
    for m in p["m"]:
        a += ["--measure", m]
    r = subprocess.run(a, capture_output=True, text=True, encoding="utf-8")
    return name, r.returncode, "\n".join(x for x in (r.stdout + r.stderr).splitlines() if any(k in x for k in ("wrote", "WARN", "rror", "date column", "dimensions", "measure name", "File")))


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(build, sys.argv[3:] or list(P)):
            print(*r)
