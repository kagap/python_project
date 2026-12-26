"""Round 22: the galaxies of Galaxy Zoo and the Sloan survey."""
from pages1 import ch
from pages2 import heat

KIND = {"Spiral": "#4DB8FF", "Elliptical": "#FF6B6B", "Not certain": "#8B7FC7"}
TONE = {"1 Blue: many young stars": "#3FB6FF", "2 Mostly blue": "#5FE0C8", "3 Mostly red": "#FFB86B", "4 Red: old stars": "#FF4F7B"}
STEP = dict(zip(["01 Bluest"] + [f"{i:02d} step" for i in range(2, 10)] + ["10 Reddest"], ("#3F8CFF", "#3FB6FF", "#45D3E8", "#5FE0C8", "#B6E388", "#FFE066", "#FFB86B", "#FF8F5E", "#FF6B6B", "#FF3D6E")))
DIST = ["1 Under 0.5", "2 0.5 to 1", "3 1 to 1.5", "4 1.5 to 2", "5 2 to 2.5", "6 2.5 to 3", "7 Over 3"]
CROWD = dict(zip(("1 Alone", "2 1 to 2", "3 3 to 5", "4 6 to 10", "5 11 to 20", "6 Over 20"), ("#3FB6FF", "#5FE0C8", "#FFE066", "#FFB86B", "#FF6B6B", "#FF4FA3")))
ARMS = {"1 One arm": "#5FE0C8", "2 Two arms": "#FF4FA3", "3 Three arms": "#FFE066", "4 Four arms": "#FFB86B", "5 Five or more": "#3FB6FF"}
ODD = {"Ring": "#FFE066", "Irregular": "#5FE0C8", "Merger": "#FF6B6B", "Dust lane": "#C98BFF", "Disturbed": "#3FB6FF", "Lens or arc": "#FFB86B"}
L = dict(labels=False)
steps = ["Colour_step", list(STEP)]
asc = lambda c: ["c", c, "Ascending"]
ask = lambda q: ["Question", [q]]


def pages(clean):
    return [
        dict(key="overview", tab="Cosmic web", kpi=["Galaxies", "Votes of volunteers", "Clear spirals", "Clear ellipticals", "No clear answer"], prec=["No clear answer"], rows=[
            [1, [[1.6, dict(kind="map", cell="Dot", m=["Across", "Away"], series="Tone", title="The cosmic web: where galaxies crowd together (we are at the bottom, distance in billion light years)", ranges=[[-1.4, 1.4], [0, 1.42]], colors=TONE)],
                 [1, [ch("clusteredBarChart", "Kind", "Galaxies", "What the volunteers saw", colors=["Kind", KIND], units=1),
                      ch("columnChart", "Distance_band", "Galaxies", "Galaxies by the time their light travelled (billion years)", series="Kind", filter=["Distance_band", DIST], colors=["Kind", KIND], sort=asc("Distance_band"), **L)]]]]]),
        dict(key="shapes", tab="Shapes", title="Blue spirals, red ellipticals", rows=[
            [1, [[1.5, ch("columnChart", "Colour_step", "Galaxies", "Galaxies from the bluest to the reddest", series="Kind", filter=steps, colors=["Kind", KIND], sort=asc("Colour_step"), **L)],
                 [1, ch("clusteredColumnChart", "Colour_step", "Elliptical share", "Ellipticals among the galaxies with a clear shape", filter=steps, colors=["Colour_step", STEP], sort=asc("Colour_step"))]]],
            [1, [[1, ch("hundredPercentStackedColumnChart", "Distance_band", "Galaxies", "Far away, clear spirals disappear: share by light travel time (billion years)", series="Kind", filter=["Distance_band", DIST], colors=["Kind", KIND], sort=asc("Distance_band"), **L)],
                 [1.3, heat("Colour_step", "Kind", "Galaxies", "Shape and colour together", [10, 3], first=130, size=9, filter=steps)]]]]),
        dict(key="arms", tab="Arms", title="Arms, bars and rings", rows=[
            [1, [[1, ch("clusteredColumnChart", "Answer", "Galaxies with the answer", "Two arms is the clear winner", filter=ask("Arms"), colors=["Answer", ARMS], sort=asc("Answer"), units=1)],
                 [1, ch("clusteredColumnChart", "Colour_step", "Share with a bar", "Bars are most common in fairly red discs, rare in blue ones", filter=steps, colors=["Colour_step", STEP], sort=asc("Colour_step"))]]],
            [1, [[1.2, ch("clusteredBarChart", "Answer", "Galaxies with the answer", "Odd things the volunteers found", filter=ask("Odd"), colors=["Answer", ODD], units=1)],
                 [1, ch("clusteredColumnChart", "Answer", "Galaxies with the answer", "Which way do the arms turn?", filter=ask("Turn"), colors=["Answer", {"Clockwise": "#5FE0C8", "Anticlockwise": "#C98BFF"}], units=1)],
                 [1, ch("clusteredColumnChart", "Answer", "Galaxies with the answer", "How tight are the arms wound?", filter=ask("Winding"), colors=["Answer", {"1 Tight": "#FF4FA3", "2 Medium": "#FFE066", "3 Loose": "#3FB6FF"}], sort=asc("Answer"), units=1)]]]]),
        dict(key="neighbours", tab="Neighbours", title="Crowded places make red galaxies", rows=[
            [1, [[1, ch("clusteredColumnChart", "Crowd", "Ellipticals by neighbours", "Ellipticals among clear shapes, by number of bright neighbours", filter=["Crowd", list(CROWD)], colors=["Crowd", CROWD], sort=asc("Crowd"))],
                 [1, ch("clusteredColumnChart", "Crowd", "Red by neighbours", "Red galaxies, by number of bright neighbours", filter=["Crowd", list(CROWD)], colors=["Crowd", CROWD], sort=asc("Crowd"))]]],
            [1, [[1, ch("columnChart", "Crowd", "Bright galaxies nearby", "Bright galaxies by neighbours and shape", series="Kind", filter=["Crowd", list(CROWD)], colors=["Kind", KIND], sort=asc("Crowd"), **L)],
                 [1, ch("hundredPercentStackedBarChart", "Kind", "Bright galaxies nearby", "Each shape by its number of neighbours", series="Crowd", filter=["Crowd", list(CROWD)], colors=["Crowd", CROWD], **L)]]]]),
        dict(key="time", tab="Deep time", title="Looking back in time", rows=[
            [1.1, [[1, ch("columnChart", "Light_age", "Spectra", "Galaxies and quasars by how long their light travelled (billion years)", series="Object", filter=["Part", ["Spectrum"]], colors=["Object", {"Galaxy": "#4DB8FF", "Quasar": "#FFE066"}], sort=asc("Light_age"), **L)]]],
            [1, [[1.5, ch("clusteredColumnChart", "Light_age", "Quasars", "Quasars alone: half of them shone 9 to 11 billion years ago", filter=["Part", ["Spectrum"]], colors=["Light_age", {f"{i:02d} to {i + 1}": c for i, c in enumerate(("#3F8CFF", "#3FB6FF", "#45D3E8", "#5FE0C8", "#8FE3A0", "#B6E388", "#FFE066", "#FFCB6B", "#FFB86B", "#FF8F5E", "#FF6B6B", "#FF4FA3", "#C98BFF"))}], sort=asc("Light_age"), units=1)],
                 [1, ch("hundredPercentStackedColumnChart", "Light_age", "Spectra", "Share of quasars by light travel time", series="Object", filter=["Part", ["Spectrum"]], colors=["Object", {"Galaxy": "#4DB8FF", "Quasar": "#FFE066"}], sort=asc("Light_age"), **L)]]]]),
    ]


def n(part, *f, c="N"):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}")' + "".join(f", KEEPFILTERS({x})" for x in f) + ")"


K = lambda k: f'{{T}}[Kind] = "{k}"'
SURE = '{T}[Kind] IN {"Spiral", "Elliptical"}'
BAR = '{T}[Question] = "Bar"'
P = {"DeepSky": dict(csv="deepsky.csv", pages=pages, title="Galaxy Zoo: 660,521 galaxies sorted by eye", style="spiral", rows="Sum rows", dims="Kind,Colour_step,Distance_band,Tone,Crowd,Question,Answer,Object,Light_age,Part",
    about="Volunteers of the project Galaxy Zoo looked at pictures from the Sloan Digital Sky Survey and voted on the shape of each galaxy. The report uses the 660,521 galaxies with votes and a reliable distance; objects that turned out to be stars or quasars are left out. A shape is clear only when 80% of the corrected votes agree, so 62% of the galaxies have no clear answer. That does not mean they are strange: far galaxies are small and blurred. The survey sees only bright galaxies at large distances, and these are mostly red, so changes with distance are partly an effect of the camera. Colour is the difference between ultraviolet and red light, in ten steps. Distances come from the redshift, with a flat universe, a Hubble constant of 70 and 30% matter. The cosmic web shows one slice of the sky, four degrees thick, up to 1.4 billion light years away: a dot is a square of 20 million light years with at least three galaxies and 25% more of them than an average square at the same distance. The 1,521 dots hold 17,607 of the 22,263 galaxies of the slice, and the colour is their average colour. Empty places on the chart are not quite empty. On the page Arms the answers come from Galaxy Zoo 2, which asked more about 243,500 bright galaxies; only clear answers are counted. The difference between clockwise and anticlockwise is known to come from the human eye, not from the universe. Neighbours are galaxies of similar brightness in a cube with sides of about 33 million light years, for 94,385 bright galaxies not far from us. The page Deep time counts all 3.4 million galaxies and quasars with a good spectrum up to a redshift of 5; the peaks show what the survey looked for, not how many there are.",
    source="Sloan Digital Sky Survey, Data Release 18, SkyServer, https://skyserver.sdss.org/dr18, tables zooSpec, zoo2MainSpecz, SpecObj and PhotoObj, retrieved on 24 December 2026. The survey says that all data in its public releases are in the public domain (https://www.sdss.org/collaboration/). Votes: Galaxy Zoo, Lintott and others 2011, Willett and others 2013. Prepared: distances, colour steps, squares of the slice and neighbours calculated, rows added up.",
    m=[f"Galaxies={n('Galaxies')}|#,0", f"Votes of volunteers={n('Galaxies', c='Votes')}|#,0", f"Clear spirals={n('Galaxies', K('Spiral'))}|#,0", f"Clear ellipticals={n('Galaxies', K('Elliptical'))}|#,0", f"No clear answer=DIVIDE({n('Galaxies', K('Not certain'))}, {n('Galaxies')})|0.0%",
       f"Elliptical share=DIVIDE({n('Galaxies', K('Elliptical'))}, {n('Galaxies', SURE)})|0%", f"Galaxies with the answer={n('Question')}|#,0", f"Share with a bar=DIVIDE({n('Question', BAR, '{T}[Answer] = ' + chr(34) + 'Bar' + chr(34))}, {n('Question', BAR)})|0%",
       f"Ellipticals by neighbours=DIVIDE({n('Neighbours', K('Elliptical'))}, {n('Neighbours', SURE)})|0%", f"Red by neighbours=DIVIDE({n('Neighbours', '{T}[Red] = ' + chr(34) + 'Red' + chr(34))}, {n('Neighbours')})|0%", f"Bright galaxies nearby={n('Neighbours')}|#,0",
       f"Spectra={n('Spectrum')}|#,0", f"Quasars={n('Spectrum', '{T}[Object] = ' + chr(34) + 'Quasar' + chr(34))}|#,0", "Across=AVERAGE({T}[X])|0.0", "Away=AVERAGE({T}[Y])|0.0"])}
