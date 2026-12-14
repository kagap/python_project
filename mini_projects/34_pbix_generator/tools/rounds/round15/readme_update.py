"""Add the round 15 styles, layouts, the --stripes option and the tools folder to the README of the generator."""
p = "C:/Users/Kamil/Documents/GitHub/python_project/mini_projects/34_pbix_generator/README.md"
s = open(p, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:90])
    s = s.replace(old, new)


rep("`passport` (a dark green cover", "`ember` (a night sky: near-black blue, a sky strip with stars and a comet under the header, ember orange and gold), `warming` (a dark bar with one stripe for every year under it, coloured from the data with `--stripes`; blue to red on a warm grey page), `passport` (a dark green cover")
rep("`harvest` (crops and livestock: staples and yields, producers, regions, growth since 1961) or `planets`",
    "`harvest` (crops and livestock: staples and yields, producers, regions, growth since 1961), `meteorites` (a world map of cells, timeline, types, places, giants), `cities` (temperature anomalies of big cities: warming stripes by continent, a city ranking, a decades heat table, seasons, records) or `planets`")
rep("| `wikitop` |", "| `meteorites` | type group, fall, area, mass class, decade, class | meteorites, total mass, heaviest (kg), median mass, seen to fall, found, share seen to fall, iron share, cell longitude and latitude, mass in kg (log10), oldest record, heaviest (tonnes), Antarctic share (14 in this order) | a date column (rows without a year have no date) and columns Mass_g, Lat, Lon, Cell; the type colours and the area names are written into the layout |\n| `cities` | continent, country, city, climate zone, season, period | average temperature, anomaly, cities, anomaly 2001-2025 and 1951-1980, warming since 1951-1980, anomaly in 2025, a capped colour measure, share of warm months, years of record, latitude (average), anomaly 1901-1930, warming since 1901-1930, warmest and coldest year, share of warm months since 2001 (16 in this order) | a date column (Month and Year are added) and columns Temp, Anomaly, Latitude, Decade; the stripes matrix is `v_stripes` (a matrix painted by a diverging scale with no readable text) |\n| `wikitop` |")
rep("Examples (the first three of each round): ", "Examples (the first two of round 15): [`CityWarming_NOAA_1850_2026`](https://github.com/kagap/powerbi/tree/main/CityWarming_NOAA_1850_2026) (`warming` + `cities`, with `--stripes`), [`MeteoriteLandings_NASA_860_2013`](https://github.com/kagap/powerbi/tree/main/MeteoriteLandings_NASA_860_2013) (`ember` + `meteorites`); the first three of each earlier round: ")
s = s.rstrip("\n") + """

## Tools and the scripts of the rounds

The folder `tools/` holds what is needed around the generator: `dl.py` (download one URL with a plain client name), `verify_pages.ps1` and `shot.ps1` (open a generated project in Power BI Desktop with a Polish interface, refresh it, select each page through UI Automation and save a screenshot of the Desktop window; no keystrokes or mouse), and `tools/rounds/round15/` with the data preparation (`prep_meteorites.py`, `select_stations.py`, `prep_cities.py`), the generation commands (`gen.sh`), the numbers used in the READMEs (`facts.py`) and the script that copies the projects to the `powerbi` repository (`place.py`). The paths inside them point at a temporary working folder of one session and have to be changed before a rerun. The option `--stripes FILE` takes a text file of comma-separated hex colours, one for every year, for the header of the `warming` style.
"""
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("readme ok")
