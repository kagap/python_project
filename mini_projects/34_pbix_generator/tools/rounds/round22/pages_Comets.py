"""Round 22: comets."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

FAM = {"1 Kreutz sungrazers": "#E63946", "2 Meyer group": "#F4A300", "3 Marsden and Kracht": "#E0569B", "4 Jupiter family": "#3A6FD8", "5 Halley type": "#2E9E5B", "6 Long journeys": "#7B4FC9", "7 Other short orbits": "#17B3A3"}
KIND = {"1 People": "#F4A300", "2 Sky survey or observatory": "#0F8B9D", "3 Spacecraft": "#E63946", "4 Not named": "#8A94B8"}
WAY = {"With the planets": "#3A6FD8", "Against the planets": "#E0569B"}
SUN = ["#B3122B", "#E63946", "#FF7F3F", "#F4A300", "#C9B800", "#2E9E5B", "#17B3A3", "#3A6FD8", "#7B4FC9"]
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "comets.csv", low_memory=False, keep_default_na=False)
    top = lambda q, n: list(d[q].Finder.value_counts().index[:n])
    ppl, mach = top(d.Finder_kind.eq("1 People"), 15), top(d.Finder_kind.isin(["2 Sky survey or observatory", "3 Spacecraft"]), 15)
    kindof = d.drop_duplicates("Finder").set_index("Finder").Finder_kind
    fam = ["Family", FAM]
    known = sorted(x for x in d.Period_band.unique() if x[0].isdigit())
    eras = sorted(x for x in d.Era.unique() if x[0].isdigit())
    suns = dict(zip(sorted(d.Sun_band.unique()), SUN))
    asc = lambda c: ["c", c, "Ascending"]
    return [
        dict(key="overview", tab="Orbits", kpi=["Comets", "Sungrazers", "Found by SOHO", "Seen in pieces", "From other stars"], prec=[], rows=[
            [1, [[1.75, dict(kind="map", cell="Dot", m=["Direction of the orbit", "Tilt of the orbit"], series="Family", title="How the orbits lie (across: direction, 0 to 360 degrees; up: tilt): families show as clouds", ranges=[[0, 360], [0, 180]], colors=FAM)],
                 [1, [ch("clusteredBarChart", "Family", "Comets", "Comets by family", colors=fam, units=1), ch("donutChart", "Way", "Comets", "More than half go against the planets", colors=["Way", WAY])]]]]]),
        dict(key="discovery", tab="Discovery", title="When they were found", rows=[
            [1, [[1, ch("columnChart", "Year_no", "Comets with a year", "Comets a year since 1980: the red wave is the spacecraft SOHO, but few of its later finds are in the file", series="Finder_kind", colors=["Finder_kind", KIND], years=[1980, 2026], filter=["Finder_kind", list(KIND)], **L)]]],
            [1, [[1, ch("hundredPercentStackedColumnChart", "Era", "Comets", "Whose name they carry", series="Finder_kind", filter=["Era", eras], colors=["Finder_kind", KIND], sort=asc("Era"), **L)], [1, heat("Era", "Family", "Comets", "Families by the time of discovery", [len(eras), 7], filter=["Era", eras], first=110, size=9)]]]]),
        dict(key="finders", tab="Finders", title="The names of the comets", rows=[
            [1, [[1, ch("clusteredBarChart", "Finder", "Comets", "Machines: the names of surveys and spacecraft", filter=["Finder", mach], colors=["Finder", {m: KIND[kindof[m]] for m in mach}], units=1)],
                 [1, ch("barChart", "Finder", "Comets", "People: the names of the most successful hunters", series="Family", filter=["Finder", ppl], colors=fam, **L)]]]]),
        dict(key="distance", tab="Sun", title="Close to the Sun, or far away", rows=[
            [1, [[1.2, ch("clusteredColumnChart", "Sun_band", "Comets", "Closest distance to the Sun (1 is the distance of the Earth)", colors=["Sun_band", suns], sort=asc("Sun_band"), units=1)],
                 [1, ch("clusteredColumnChart", "Period_band", "Comets", "Years for one trip around the Sun, if known", filter=["Period_band", known], colors=["Period_band", dict(zip(known, SUN + ["#D6336C"]))], sort=asc("Period_band"), units=1)]]],
            [1, [[1.2, ch("columnChart", "Tilt_band", "Comets", "Tilt of the orbit in degrees: over 90 a comet goes against the planets", series="Family", colors=fam, sort=asc("Tilt_band"), **L)],
                 [1, ch("hundredPercentStackedBarChart", "Family", "Comets", "Which way they go", series="Way", colors=["Way", WAY], sort=asc("Family"), **L)]]]]),
        dict(key="records", tab="Records", rows=[
            [1, [[1, rank(["Comet"], ["Diameter (km)"], "Diameter (km)", "The largest of those with a known size")], [1, rank(["Comet"], ["Pieces"], "Pieces", "The comets that broke into the most pieces")]]],
            [1, [[1, rank(["Comet"], ["Years for one trip"], "Years for one trip", "The shortest trips around the Sun", asc=True)], [1, rank(["Comet"], ["Gap to the Earth's orbit (thousand km)"], "Gap to the Earth's orbit (thousand km)", "Orbits that come nearest to the orbit of the Earth", asc=True)]]]]),
    ]


c = lambda x="": f'CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({{T}}[Part] = "Comet"){x})'
P = {"Comets": dict(csv="comets.csv", pages=pages, title="Comets: 3,944 visitors and their orbits", style="comettail", rows="Comet rows", dims="Family,Finder_kind,Finder,Era,Way,Period_band,Sun_band,Tilt_band,Comet,Part",
    about="", source="", m=[f"Comets={c()}|#,0", f"Sungrazers={c(', KEEPFILTERS({T}[Sun_au] < 0.02)')}|#,0", f"Found by SOHO={c(', KEEPFILTERS({T}[Finder] = ' + chr(34) + 'SOHO' + chr(34) + ')')}|#,0", f"Seen in pieces={c(', KEEPFILTERS({T}[Pieces_n] > 0)')}|0", f"From other stars={c(', KEEPFILTERS({T}[Eccentricity] > 2)')}|0",
       f"Comets with a year={c(', KEEPFILTERS({T}[Year_no] > 0)')}|#,0", "Direction of the orbit=AVERAGE({T}[Node_x])|0", "Tilt of the orbit=AVERAGE({T}[Tilt_y])|0", "Diameter (km)=MAX({T}[Diameter_km])|0.0", "Pieces=SUM({T}[Pieces_n])|0", "Years for one trip=MIN({T}[Period_years])|0.00", "Gap to the Earth's orbit (thousand km)=MIN({T}[Near_earth_au]) * 149597.8707|#,0"])}
P["Comets"]["about"] = ("All 3,944 comets in the Small-Body Database of NASA's Jet Propulsion Laboratory on 24 December 2026. The file has 4,099 rows because 40 comets broke up or lost pieces and 172 pieces have rows of their own; here each comet counts once, and a comet known only by its pieces is described by the first one. "
    "These are comets with a computed orbit, not all that were ever seen. SOHO, a spacecraft that watches the Sun, has 1,463 comets here, nearly all from 1996 to 2008: the fall after 2008 comes from the file and not from the sky. "
    "The year is taken from the official name, such as C/1995 O1, and means the year of discovery or, for old comets, of the visit. The 507 comets with a number or an old short name, such as 1P/Halley, carry no year in the file and are left out of the charts by time; most of them are of the Jupiter family. "
    "Families: Jupiter family, Halley type and the other short orbits follow the classes of the database. The three groups near the Sun were set here by simple limits: Kreutz closer than 0.02 and tilted 125 to 155 degrees, Meyer 0.03 to 0.045 and 65 to 80 degrees, Marsden and Kracht up to 0.06 and up to 40 degrees; a few members may be wrong. Everything else is a long journey: over 200 years, or an open orbit. Distances are in units of the distance from the Earth to the Sun. "
    "For 2,333 comets there is no trip time, often because too few observations exist and the orbit was taken as a parabola. Two comets have orbits so open (eccentricity over 2) that they came from other stars. Names with one person or more count as people, though many of them work for the sky surveys; the list of surveys and spacecraft was made by hand. Only 103 comets have a known size. A small gap between two orbits does not mean a danger. On the picture of orbits a dot is a small cell and can hold many comets.")
P["Comets"]["source"] = ("NASA/JPL Small-Body Database Query API, https://ssd-api.jpl.nasa.gov/doc/sbdb_query.html, retrieved on 24 December 2026; the page names no licence and has a fair use policy for requests. Prepared: pieces joined to their comets, families, bands and kinds of finders added.")
