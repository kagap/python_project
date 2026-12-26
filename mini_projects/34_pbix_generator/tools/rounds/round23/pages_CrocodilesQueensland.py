"""Round 23: crocodiles reported in Queensland, a linocut."""
from pages1 import ch
from pages2 import wmap

INK, PAPER, GREEN, RUST = "#17150F", "#EFE6D2", "#5F7340", "#B5482A"
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
SIZES = ["1 Under 1 m", "2 1 to 2 m", "3 2 to 3 m", "4 3 to 4 m", "5 4 to 5 m", "6 5 m or more"]
TOWNS = ["Cairns", "Innisfail", "Townsville", "Port Douglas", "Cardwell", "Thursday Island", "Rockhampton", "Hervey Bay"]
FULL = [2010, 2011, 2012, 2013, 2014, 2016]
txt = lambda t, size=14, **k: dict(kind="text", text=t, size=size, **k)
kpi = lambda m, size, **k: dict(kind="kpi", m=m, size=size, label=False, **k)


def pages(clean):
    return [
        dict(key="call", tab="The call", title="Look out", free=[
            [330, 160, 350, 130, kpi("Reports", 82, color=PAPER, font="Arial Black", align="center")],
            [350, 292, 310, 90, txt("times somebody told the state\nabout a crocodile, January 2010\nto March 2017", 13, ink=PAPER, bold=True, align="center")],
            [770, 8, 500, 540, wmap("Where: reports in each square of about 27 km", "Reports_here", {"0 Land": "#C9BB98", "1 One to 4": GREEN, "2 Five to 19": "#D08A4E", "3 20 to 99": RUST, "4 100 or more": INK}, ranges=[[137, 154.4], [-29.4, -9.4]], filter=["Part", ["Map"]], axes=False, title_size=12)]]),
        dict(key="october", tab="October", free=[
            [236, 176, 1002, 356, ch("clusteredColumnChart", "Month_name", "Reports in six full years", "Reports by the month of the sighting, six full years together (2010 to 2014 and 2016)", filter=["Month_name", MON], colors=["Month_name", {m: RUST if m == "10 Oct" else INK for m in MON}], units=1, sort=["c", "Month_name", "Ascending"], title_size=12)],
            [850, 36, 390, 110, txt("brings the most reports:\n246, twice as many as July.", 19, ink="#FFFFFF", bold=True)],
            [18, 190, 200, 330, txt("Of all 2,669 reports, 702 mention swimming in the note on the place.\n\nIn 98 the animal attacked or behaved aggressively.", 17, ink="#FFFFFF")]]),
        dict(key="metres", tab="3 metres", free=[
            [28, 60, 370, 200, kpi("Median size (m)", 130, color=PAPER, font="Arial Black")],
            [32, 350, 350, 190, txt("is the middle size in the reports: half of the animals were said to be smaller, half larger. Most sizes are guesses from the bank.", 14, ink=PAPER)],
            [450, 20, 480, 520, ch("clusteredBarChart", "Size", "Reports", "What people saw: reports by size", filter=["Size", SIZES], colors=["Size", {s: RUST if s[0] == "4" else INK for s in SIZES}], units=1, sort=["c", "Size", "Ascending"], title_size=14)],
            [950, 180, 310, 360, ch("clusteredBarChart", "Size", "Removed of 100 reports", "What was taken away: removed, of 100 reports of the size", filter=["Size", SIZES], colors=["Size", {s: GREEN for s in SIZES}], sort=["c", "Size", "Ascending"], title_size=11)],
            [956, 28, 300, 140, txt("Small animals are taken away more often than big ones.", 17, bold=True)]]),
        dict(key="wanted", tab="Wanted", free=[
            [22, 40, 300, 150, kpi("Crocodiles of concern", 100, color=PAPER, font="Arial Black")],
            [26, 200, 290, 330, txt("reports were marked as a crocodile of concern: an unacceptable risk to people.\n\n183 reports end with the word removed.\n\nNew zones for Cairns, Cassowary Coast, Hinchinbrook and Townsville came in 2013.", 16, ink="#FFFFFF")],
            [372, 162, 500, 364, ch("clusteredBarChart", "Near", "Crocodiles of concern", "Nearest town: two of three near Cairns", filter=["Near", TOWNS], colors=["Near", {t: RUST if t == "Cairns" else INK for t in TOWNS}], units=1, title_size=13)],
            [890, 162, 340, 364, ch("clusteredColumnChart", "Year_no", "Crocodiles of concern", "By year (2017: three months)", filter=["Part", ["Report"]], colors=["Part", {"Report": INK}], units=1, years=[2009, 2018], title_size=13)]]),
    ]


R = lambda *c: "CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Part] = \"Report\")" + "".join(f", KEEPFILTERS({x})" for x in c) + ")"
P = {"CrocodilesQueensland": dict(csv="CrocodilesQueensland.csv", pages=pages, title="Look out: crocodiles of Queensland", style="linocut", rows="Rows in the table", dims="Near,Year_no,Month_name,Size,Species,Outcome,Of_concern,Confirmed,Aggressive,Swimming,Part",
    about="Every report of a crocodile that people made to CrocWatch, the reporting service of the government of Queensland, Australia, from January 2010 to 31 March 2017: 2,669 reports. A report is a call and not an animal: one crocodile can be reported many times, and few people live where most crocodiles live, so the map shows where people meet crocodiles. An officer confirmed 742 of the reports. The file for 2015 ends in October and 2017 has three months, so the page October uses the six full years only; 140 reports of these years have no date of the sighting and are left out there. Sizes are mostly estimates by the public. A range such as 3 to 4 m counts as its middle, 39 ranges that a spreadsheet had turned into dates were put back (3 April stood for 3-4), and 330 reports have no size that can be used. A crocodile of concern is an animal that the department declared an unacceptable risk; the number counts reports, so one animal can be in it more than once. The words for the outcome changed over the years, and many reports have none; removed counts only the reports with that word (183), not those marked captured (27) or found dead (27). Swimming, fishing and other uses were read from the free text of the report. The nearest town was worked out for this report from the position, with sixteen towns placed by hand. Positions are rounded to about 1 km, and descriptions of places and people were left out. Three double rows were removed, and 14 reports without a usable position are not on the map. The source was last updated in 2021 and says nothing about the years after March 2017.",
    source="Crocodiles in Queensland: CrocWatch crocodile sightings 2010-2015, 2016 and January to March 2017, State of Queensland, Department of the Environment, Tourism, Science and Innovation, https://www.data.qld.gov.au/dataset/crocodile-sightings-in-queensland, retrieved on 24 December 2026, licence Creative Commons Attribution 4.0. Outline of Queensland: Natural Earth 1:10m, naturalearthdata.com, public domain. Prepared: three files put into one, spellings joined, sizes turned into metres, nearest town and squares of the map worked out.",
    m=[f"Reports={R()}|#,0", f"Reports in six full years={R('{T}[Year_no] IN {2010, 2011, 2012, 2013, 2014, 2016}')}|#,0", "Median size (m)=CALCULATE(MEDIAN({T}[Metres]), KEEPFILTERS({T}[Part] = \"Report\"))|0.0",
       f"Crocodiles of concern={R('{T}[Of_concern] = ' + chr(34) + 'Declared a crocodile of concern' + chr(34))}|#,0", f"Removed={R('{T}[Outcome] = ' + chr(34) + 'Removed' + chr(34))}|#,0", f"Removed of 100 reports=100 * DIVIDE({R('{T}[Outcome] = ' + chr(34) + 'Removed' + chr(34))}, {R()})|0.0",
       f"Confirmed by an officer={R('{T}[Confirmed] = ' + chr(34) + 'Confirmed' + chr(34))}|#,0", "Longitude=AVERAGE({T}[Dot_lon])|0.00", "Latitude=AVERAGE({T}[Dot_lat])|0.00"])}
