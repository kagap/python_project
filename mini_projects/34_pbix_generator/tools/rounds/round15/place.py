"""Copy the two Round 15 projects into the powerbi repo, write READMEs, add the root README lines and commit each project on its own (no push here)."""
import shutil
import subprocess
from pathlib import Path

REPO = Path("C:/Users/Kamil/Documents/GitHub/powerbi")
SRC = Path("C:/pbi_new")

OPEN = """## Open it

This is a Power BI project (PBIP, text files), so it opens in **Power BI Desktop** (recent version):

1. Open `{pbip}` from this folder (or `{rep}/definition.pbir`).
2. Click **Refresh now** in the banner. The data is stored inside the model ({rows}), so there is nothing else to download and no file path to change.
3. To get a single file or to publish, use **File > Save as** (`.pbix`) or **Publish**. Before publishing, click the first tab: the published report opens on the page that was active.

Keep the folder path short: Windows stops at 260 characters and Power BI will refuse to read the project if the path to the deepest file is longer.
"""
TAIL = """The project was generated with a script and checked in Power BI Desktop 2.160. The tooltips, the Filters pane and the page tabs are in the files but were not clicked through automatically, so try them once after opening.
"""

P = [
    dict(
        folder="MeteoriteLandings_NASA_860_2013", name="MeteoriteLandings", pbip="MeteoriteLandings.pbip", rep="MeteoriteLandings.Report", rows="one table, 45,638 meteorites",
        before="- **MetroTraffic_I94Volume/**", after=None, words=("fifty-one", "fifty-two"),
        msg="Add Power BI project: meteorites of the world 860-2013 (ember look, a night sky with a comet, ember orange and gold)",
        line="- **MeteoriteLandings_NASA_860_2013/** — Power BI project (`MeteoriteLandings.pbip`, seven pages, **a night sky: a dark report with a sky strip of stars and a comet under the header**, ember orange and gold) on NASA's Meteorite Landings, 45,638 meteorites from 860 to 2013: a world map drawn from cells, the timeline of finds, types, places and the heaviest\n",
        readme="""# Meteorites of the world, 860 to 2013

A seven-page Power BI report on **NASA's Meteorite Landings** (the Meteoritical Society's database): **45,638 meteorites** with the year they fell or were found, their mass, class, whether they were seen to fall or found on the ground, and where. A row is one meteorite.

The look is a night sky: **a near-black report with a sky strip under the header that holds stars and a comet**, ember orange and gold, and one colour for each type of meteorite on the map. The map is drawn from the meteorites themselves (a dot for every 2-degree cell and type on a longitude and latitude scatter), so no map service is involved and it works in Publish to web. A collapsible Filters pane on the right filters by type, fall, area, mass class, decade and class.

| Page | What it shows |
|---|---|
| Map | Five cards (meteorites, total mass in tonnes, the heaviest in tonnes, the share seen to fall, the Antarctic share) and **a world map of cells** coloured by type and sized by the number of meteorites |
| Timeline | Meteorites by year stacked by fall and found, by decade, by year for the five richest areas and the meteorites seen to fall by year |
| Types | A treemap of the type groups, the share seen to fall by type, a table of the classes and the meteorites by mass class |
| Places | Meteorites and mass by area, **a heat table of area by decade** and the areas compared |
| Giants | The heaviest meteorites, **the 100 kg and over by year and mass (log scale)**, total mass and median mass by type |
| Details | The underlying rows |
| About | The data source, the preparation, the measures with their DAX, and how to use the report |

What the data says: **almost everything we have is an ordinary stone picked up on the ice or in a desert**. 87% of the meteorites are ordinary chondrites and only 2.4% (1,105) were seen to fall. 22,096 (48%) come from Antarctica, mostly found in four decades from 1970 (4,398 in the 1970s, 6,363 in the 1980s, 6,771 in the 1990s and 4,458 in the 2000s), and another 3,159 from the Arabian Peninsula and 2,478 from the Sahara and North Africa. Irons are 2.3% of the meteorites and 85% of the mass (514 of 605 tonnes), because the heaviest are irons found on the ground: Hoba (60 tonnes, found in 1920), Cape York (58 tonnes, 1818) and Campo del Cielo (50 tonnes, 1575). The heaviest meteorite seen to fall is Sikhote-Alin (23 tonnes, 1947). 284 meteorites come from the Moon or Mars. These counts say as much about where people searched as about where meteorites fall.

""" + OPEN.format(pbip="MeteoriteLandings.pbip", rep="MeteoriteLandings.Report", rows="one table, 45,638 meteorites") + """
## Data

NASA Open Data Portal, Meteorite Landings (<https://data.nasa.gov/dataset/meteorite-landings>, the file `Meteorite_Landings.csv`, 3.9 MB), compiled from the Meteoritical Bulletin Database of the Meteoritical Society, retrieved on 14 December 2026. NASA open data is public domain unless a dataset says otherwise (stated from memory and not re-read when this report was made).
Preparation, stated on the About page: the relict rows and the impossible year removed, the type group, mass class, area, decade and 2-degree cell added, and the column names changed.
**Things to keep in mind.** The data stops in 2013 and 290 rows have no year. 13,524 rows have no usable coordinates: they are in the counts and tables but not on the map. The type group is a rule of this report applied to the class, and the area is a rule applied to the coordinates (boxes of latitude and longitude checked in a fixed order), so the borders are rough. Where meteorites are found says as much about where people searched (the ice of Antarctica and the deserts of Oman and the Sahara are searched systematically) as about where they fall.

## Measures

`Meteorites`, `Total mass (tonnes)`, `Heaviest (kg)`, `Median mass (g)`, `Seen to fall`, `Found on the ground`, `Share seen to fall`, `Iron share`, `Cell longitude`, `Cell latitude`, `Mass in kg (log10)`, `Oldest record (year)`, `Heaviest (tonnes)` and `Antarctic share` are defined, with their DAX, on the About page.
""" + TAIL),
    dict(
        folder="CityWarming_NOAA_1850_2026", name="CityWarming", pbip="CityWarming.pbip", rep="CityWarming.Report", rows="one table, 70,846 city-months",
        before="- **ConsumerPrices_Europe_1997_2025/**", after=None, words=("fifty-two", "fifty-three"),
        msg="Add Power BI project: how much warmer are 40 big cities 1850-2026 (warming look, stripes of the years in the header)",
        line="- **CityWarming_NOAA_1850_2026/** — Power BI project (`CityWarming.pbip`, seven pages, **warming stripes: a row of 100 stripes in the header, one for every year from 1926, coloured from the data**) on the monthly temperatures of 40 big cities from NOAA GHCN-M, 1850 to 2026: stripes by continent, a ranking of cities, a heat table of every city by decade, seasons and records\n",
        readme="""# How much warmer are 40 big cities? 1850 to 2026

A seven-page Power BI report on the **monthly mean temperatures of 40 big cities** from the long station records of NOAA's Global Historical Climatology Network (GHCN-M version 4): **70,846 months from 1850 to November 2026**, each as an anomaly against the same station's 1961 to 1990 average. One station was chosen for every city, the one with the longest record near the centre, among the stations with at least 100 years that are still running.

The look is warming stripes: **a dark bar with a row of 100 stripes under it, one for every year from 1926 to 2025, coloured from the data** (the average anomaly of the cities that have the year: blue colder, red warmer than 1961 to 1990), a warm grey page, and a diverging blue to red scale in every heat table. A collapsible Filters pane on the right filters by continent, country, city, climate zone, season and period.

| Page | What it shows |
|---|---|
| Stripes | Five cards (cities, anomaly in 2025, warming since 1951-1980, the warmest year, the share of warm months since 2001), **the warming stripes of every continent from 1926 to 2025**, the anomaly by year, by decade, by continent and by climate zone |
| Cities | **A table of the cities: 2001-2025 against 1951-1980**, warming against latitude for every city, and how long each record is |
| Decades | **A heat table of every city by decade**, the share of warm months by decade and the warming since 1901-1930 by continent |
| Seasons | The anomaly by year and season, by season and period, a heat table of season by decade and the warming by season |
| Records | The warmest and the coldest years, the share of warm months by year and the average temperature of each city |
| Details | The underlying rows |
| About | The data source, the preparation, the measures with their DAX, and how to use the report |

What the data says: **the cities got warmer in every decade since the 1970s**. Against 1961-1990 the average anomaly of the cities was about -0.9 degrees in the 1880s and is +1.9 degrees in 2025; the warmest years are 2024 (+2.1), 2025, 2023 and 2026 (to November, +1.9 each). 2001 to 2025 is 1.4 degrees warmer on average than 1951 to 1980, most in Kyiv (+2.1), Saint Petersburg (+2.0), Helsinki and Geneva (+1.9) and least in Chennai (+0.6), Kolkata (+0.6) and Honolulu (+0.8); by continent Europe warmed 1.6 degrees and Oceania 0.9, and by climate zone the tropics 1.0 and the mid and high latitudes 1.6. Winters warmed the most (1.6 degrees). 82% of the months since 2001 were warmer than the 1961-1990 normal, against 47% over the whole record. These are the stations of cities (often airports), with the heat of the city in them, and the file is NOAA's adjusted version.

""" + OPEN.format(pbip="CityWarming.pbip", rep="CityWarming.Report", rows="one table, 70,846 city-months") + """
## Data

NOAA National Centers for Environmental Information, Global Historical Climatology Network monthly (GHCN-M) version 4.0.1, mean temperature, the quality-controlled adjusted file `ghcnm.tavg.latest.qcf.tar.gz` (44 MB), data of 13 December 2026, retrieved on 14 December 2026 (<https://www.ncei.noaa.gov/pub/data/ghcn/v4/>). NOAA climate data is public domain (stated from memory and not re-read when this report was made); the citation asked for is Menne et al., GHCN-Monthly version 4.
Preparation, stated on the About page: 40 cities and one station for each chosen, the anomaly against 1961-1990, the climate zone, season, period and decade added, and the stripes of the header coloured from the yearly average anomaly of the cities (a scale of plus and minus 2.5 degrees).
**Things to keep in mind.** The record of the early years is made of fewer cities (13 in 1850, 28 in 1880, 33 in 1900 and about 37 since 1950), so the average of all cities in the early years is not the same set as today. Some stations are not in the city (Amsterdam is De Bilt, New York is Newark, Los Angeles is Long Beach, Vancouver is Blaine, Seoul is Incheon). The data is NOAA's homogenised file, adjusted for breaks such as a move of the station. 2026 has eleven months. The seasons are meteorological and follow the hemisphere.

## Measures

`Average temperature (°C)`, `Anomaly (°C)`, `Cities`, `Anomaly 2001-2025 (°C)`, `Anomaly 1951-1980 (°C)`, `Warming since 1951-1980 (°C)`, `Anomaly in 2025 (°C)`, `Anomaly colour (°C)`, `Share of warm months`, `Years of record`, `Latitude (average)`, `Anomaly 1901-1930 (°C)`, `Warming since 1901-1930 (°C)`, `Warmest year (°C)`, `Coldest year (°C)` and `Share of warm months since 2001` are defined, with their DAX, on the About page.
""" + TAIL),
]


def git(*a):
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True)


for it in P:
    dst = REPO / it["folder"]
    if dst.exists():
        raise SystemExit(f"{dst} exists, not overwriting")
    shutil.copytree(SRC / it["name"], dst, ignore=shutil.ignore_patterns("cache.abf", "localSettings.json"))
    (dst / "README.md").write_text(it["readme"], encoding="utf-8", newline="\n")
    root = (REPO / "README.md").read_text(encoding="utf-8")
    assert it["before"] in root, it["before"]
    root = root.replace(it["before"], it["line"] + it["before"], 1)
    a, b = it["words"]
    assert f"A collection of {a} Power BI" in root, a
    root = root.replace(f"A collection of {a} Power BI", f"A collection of {b} Power BI", 1)
    (REPO / "README.md").write_text(root, encoding="utf-8", newline="\n")
    git("add", "README.md", it["folder"])
    r = git("commit", "-m", it["msg"])
    print(it["folder"], (r.stdout.strip().splitlines() or [r.stderr.strip()[:200]])[0])
