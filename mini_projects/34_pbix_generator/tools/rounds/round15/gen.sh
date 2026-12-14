set -e
# Round 15: build the two projects (run from anywhere: bash gen.sh [OUT] [meteorites|cities|all])
S=C:/Users/Kamil/AppData/Local/Temp/claude/8623ec700f36ec7e/1fbf58bd-8fad-498e-8fe0-7c8f5d1741d0/scratchpad
PY=C:/Users/Kamil/Documents/GitHub/kagap.github.io/.venv/Scripts/python.exe
T=C:/Users/Kamil/Documents/GitHub/python_project/mini_projects/34_pbix_generator/pbigen.py
OUT=${1:-C:/pbi_new}
WHICH=${2:-all}
D=$S/data/pbi15/clean
if [ "$WHICH" = all ] || [ "$WHICH" = meteorites ]; then
$PY -X utf8 $T $D/meteorites.csv --name MeteoriteLandings --title "Meteorites of the world, 860 to 2013" --style ember --layout meteorites --embed --only-custom --out "$OUT" --date Date --rows-name "Meteorite rows" \
 --about "The Meteoritical Society's database of meteorites as NASA publishes it under the name Meteorite Landings: 45,638 valid meteorites with the year they fell or were found, their mass in grams, class, whether they were seen to fall or found on the ground, and the place (latitude and longitude). A row is one meteorite. The year is the year of the fall or the find, the data stops in 2013 and 290 rows have no year (they have no date and are left out of the charts by year). 13,524 rows have no usable coordinates, so they are in the counts and the tables but not on the map (the area No coordinates). Relict meteorites (75 heavily weathered ones) and one row with the year 2101 are left out. The type group is a rule of this report applied to the class (ordinary chondrites H, L and LL, carbonaceous chondrites, enstatite chondrites, irons, stony-irons, achondrites from asteroids, meteorites from the Moon or Mars, and the rest), the mass class is the mass in bands, and the area is a rule of this report applied to the coordinates (boxes of latitude and longitude, checked in this order: Antarctica, the Arabian Peninsula, the Sahara and North Africa, Australia, Europe, Africa south of the Sahara, Asia, North America and South America; a place in none of them is Elsewhere), so the borders are rough. The map is drawn from 2-degree cells and not from a map service. Where meteorites are found says as much about where people searched (the ice of Antarctica and the deserts of Oman and the Sahara are searched systematically) as about where they fall, and an old find is often weathered or a piece of a larger body, so counts of finds are not counts of falls. A fall is a meteorite seen to fall; all the others are finds." \
 --source "NASA Open Data Portal, Meteorite Landings (https://data.nasa.gov/dataset/meteorite-landings, the file Meteorite_Landings.csv, 3.9 MB), compiled from the Meteoritical Bulletin Database of the Meteoritical Society, retrieved on 14 December 2026. NASA open data is public domain unless a dataset says otherwise (stated from memory and not re-read when this report was made). Prepared: the relict rows and the impossible year removed, the type group, mass class, area, decade and 2-degree cell added, and the column names changed." \
 --dims "Type_group,Fall,Area,Mass_class,Decade,Class" \
 --measure "Meteorites=COUNTROWS({T})|#,0" \
 --measure "Total mass (tonnes)=SUM({T}[Mass_g]) / 1000000|#,0.0" \
 --measure "Heaviest (kg)=MAX({T}[Mass_g]) / 1000|#,0" \
 --measure "Median mass (g)=MEDIAN({T}[Mass_g])|#,0" \
 --measure "Seen to fall=CALCULATE(COUNTROWS({T}), {T}[Fall] = \"Seen to fall\")|#,0" \
 --measure "Found on the ground=CALCULATE(COUNTROWS({T}), {T}[Fall] = \"Found on the ground\")|#,0" \
 --measure "Share seen to fall=DIVIDE(CALCULATE(COUNTROWS({T}), {T}[Fall] = \"Seen to fall\") + 0, COUNTROWS({T}))|0.0%" \
 --measure "Iron share=DIVIDE(CALCULATE(COUNTROWS({T}), {T}[Type_group] = \"Iron\") + 0, COUNTROWS({T}))|0.0%" \
 --measure "Cell longitude=AVERAGE({T}[Lon])|0.0" \
 --measure "Cell latitude=AVERAGE({T}[Lat])|0.0" \
 --measure "Mass in kg (log10)=LOG10(SUM({T}[Mass_g]) / 1000)|0.0" \
 --measure "Oldest record (year)=MIN({T}[Year])|0" \
 --measure "Heaviest (tonnes)=MAX({T}[Mass_g]) / 1000000|0.0" \
 --measure "Antarctic share=DIVIDE(CALCULATE(COUNTROWS({T}), {T}[Area] = \"Antarctica\") + 0, COUNTROWS({T}))|0.0%" | grep -E "wrote|WARNING|rror"
fi
if [ "$WHICH" = all ] || [ "$WHICH" = cities ]; then
$PY -X utf8 $T $D/cities.csv --name CityWarming --title "How much warmer are 40 big cities? 1850 to 2026" --style warming --layout cities --stripes $D/stripes.txt --embed --only-custom --out "$OUT" --date Date --rows-name "City-months" \
 --about "Monthly mean temperatures of 40 big cities, from the long station records of NOAA's Global Historical Climatology Network, monthly, version 4 (GHCN-M, the quality-controlled and homogenised file, tavg), from 1850 (the early records of Amsterdam, Berlin, Warsaw and others begin in the 1700s) to November 2026: 70,846 months. For each city one station was chosen, the one with the longest record within about 40 km of the city centre, among the stations with a record of at least 100 years that is still running (the stations are often airports or observatories outside the centre, and the station name is in the data; Amsterdam is De Bilt, New York is Newark, Los Angeles is Long Beach, Vancouver is Blaine and Seoul is Incheon). The anomaly is the temperature of a month minus the average of the same calendar month in 1961 to 1990 (the baseline of the World Meteorological Organization) at the same station, so it needs at least 20 years of that month in the baseline. Warming since 1951-1980 is the average anomaly of 2001 to 2025 minus the average of 1951 to 1980. A chart of several cities averages the cities that have the year, so the average of all cities in the early years is made of fewer cities (13 in 1850, 28 in 1880, 33 in 1900, about 37 since 1950). The seasons are meteorological (December to February is winter in the north and summer in the south), the climate zone is from the latitude of the station, and the continent and country are those of the city. The stations are cities, with the heat of the city (airports and built-up land), so this is the warming of where people live and not of the planet, and the homogenised data has been adjusted by NOAA to remove breaks (a move of the station, a new instrument)." \
 --source "NOAA National Centers for Environmental Information, Global Historical Climatology Network monthly (GHCN-M) version 4.0.1, mean temperature (tavg), the quality-controlled adjusted file ghcnm.tavg.latest.qcf.tar.gz (44 MB), data of 13 December 2026, retrieved on 14 December 2026 (https://www.ncei.noaa.gov/pub/data/ghcn/v4/). NOAA climate data is public domain (stated from memory and not re-read when this report was made); the citation asked for is Menne et al., GHCN-Monthly version 4. Prepared: 40 cities and one station for each chosen, the anomaly against 1961-1990, the climate zone, season, period and decade added, and the stripes of the header coloured from the yearly average anomaly of the cities (a scale of plus and minus 2.5 degrees)." \
 --dims "Continent,Country,City,Climate_zone,Season,Period" \
 --measure "Average temperature (°C)=AVERAGE({T}[Temp])|0.0" \
 --measure "Anomaly (°C)=AVERAGE({T}[Anomaly])|0.0" \
 --measure "Cities=DISTINCTCOUNT({T}[City])|0" \
 --measure "Anomaly 2001-2025 (°C)=CALCULATE(AVERAGE({T}[Anomaly]), {T}[Year] >= 2001, {T}[Year] <= 2025)|0.0" \
 --measure "Anomaly 1951-1980 (°C)=CALCULATE(AVERAGE({T}[Anomaly]), {T}[Year] >= 1951, {T}[Year] <= 1980)|0.0" \
 --measure "Warming since 1951-1980 (°C)=IF(NOT(ISBLANK([Anomaly 2001-2025 (°C)])) && NOT(ISBLANK([Anomaly 1951-1980 (°C)])), [Anomaly 2001-2025 (°C)] - [Anomaly 1951-1980 (°C)])|0.0" \
 --measure "Anomaly in 2025 (°C)=CALCULATE(AVERAGE({T}[Anomaly]), {T}[Year] = 2025)|0.0" \
 --measure "Anomaly colour (°C)=MAX(-2.5, MIN(2.5, AVERAGE({T}[Anomaly])))|0.0" \
 --measure "Share of warm months=DIVIDE(CALCULATE(COUNTROWS({T}), {T}[Anomaly] > 0) + 0, COUNTROWS({T}))|0%" \
 --measure "Years of record=DISTINCTCOUNT({T}[Year])|0" \
 --measure "Latitude (average)=AVERAGE({T}[Latitude])|0.0" \
 --measure "Anomaly 1901-1930 (°C)=CALCULATE(AVERAGE({T}[Anomaly]), {T}[Year] >= 1901, {T}[Year] <= 1930)|0.0" \
 --measure "Warming since 1901-1930 (°C)=IF(NOT(ISBLANK([Anomaly 2001-2025 (°C)])) && NOT(ISBLANK([Anomaly 1901-1930 (°C)])), [Anomaly 2001-2025 (°C)] - [Anomaly 1901-1930 (°C)])|0.0" \
 --measure "Warmest year (°C)=MAXX(VALUES({T}[Year]), CALCULATE(AVERAGE({T}[Anomaly])))|0.0" \
 --measure "Coldest year (°C)=MINX(VALUES({T}[Year]), CALCULATE(AVERAGE({T}[Anomaly])))|0.0" \
 --measure "Share of warm months since 2001=DIVIDE(CALCULATE(COUNTROWS({T}), {T}[Anomaly] > 0, {T}[Year] >= 2001), CALCULATE(COUNTROWS({T}), {T}[Year] >= 2001))|0%" | grep -E "wrote|WARNING|rror"
fi
