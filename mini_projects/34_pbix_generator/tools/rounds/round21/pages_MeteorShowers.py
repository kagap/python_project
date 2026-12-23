"""Round 21: the meteors of 2025 seen by the Global Meteor Network."""
from pages1 import ch
from pages2 import heat, rank

SRC = {"alpha Capricornids": "#FFB061", "Another shower": "#E6EAFF", "April Lyrids": "#8CF08C", "eta Aquariids": "#4CC9F0", "Geminids": "#FFD93D", "Leonids": "#FF5C5C", "Orionids": "#B78CFF", "Perseids": "#2EE6C0", "Quadrantids": "#FF86C8", "Southern delta Aquariids": "#5B8CFF", "Southern Taurids": "#FF8A3D", "No known shower": "#5661B0"}          # the order of the style, which the bubbles take
TEN = [k for k in SRC if k not in ("Another shower", "No known shower")]
FIVE = {k: SRC[k] for k in ("Another shower", "eta Aquariids", "Geminids", "Orionids", "Perseids", "Southern delta Aquariids", "No known shower")}
BAND = {"1 Under 20 km/s": "#5B8CFF", "2 20 to 29": "#4CC9F0", "3 30 to 39": "#8CF08C", "4 40 to 49": "#FFD93D", "5 50 to 59": "#FF8A3D", "6 60 or more": "#FF5C8A"}
LIGHT = {"1 Mag. -4 or brighter": "#FFFFFF", "2 -4 to -3": "#FFF1A8", "3 -3 to -2": "#FFD93D", "4 -2 to -1": "#FF8A3D", "5 -1 to 0": "#FF5C8A", "6 0 to 1": "#9A6BFF", "7 Fainter than 1": "#4F6BD0"}
MANY = {"1 Under 10": "#4F6BD0", "2 10 to 99": "#4CC9F0", "3 100 to 999": "#8CF08C", "4 1,000 to 9,999": "#FFD93D", "5 10,000 or more": "#FF5C8A"}
MONTH = dict(zip("01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(","), ("#FF86C8", "#5B8CFF", "#5B8CFF", "#8CF08C", "#4CC9F0", "#5B8CFF", "#FFB061", "#2EE6C0", "#5B8CFF", "#B78CFF", "#FF8A3D", "#FFD93D")))
L = dict(labels=False)
TWO = ["Source", ["Geminids", "Perseids"]]
PART = lambda p: ["Part", [p]]


def pages(clean):
    return [
        dict(key="overview", tab="Sky", kpi=["Meteors", "Share from a known shower", "Known showers", "Best day of the year", "Fireballs"], prec=["Share from a known shower"], rows=[
            [1, [[2.1, dict(kind="map", cell="Cell", m=["Across", "Up"], series="Source", title="The sky they came from: each shower is a patch around its radiant (right ascension and declination, degrees)", ranges=[[-5, 365], [-78, 90]], colors=SRC, filter=PART("Sky"))],
                 [1, ch("clusteredBarChart", "Source", "Meteors", "Meteors of ten famous showers in 2025", filter=["Source", TEN], colors=["Source", SRC], units=1)]]]]),
        dict(key="calendar", tab="Calendar", title="A year of nights", rows=[
            [1.1, [[1, heat("Month_name", "Day_text", "Thousand meteors", "Thousand meteors on each day of 2025 (UTC): the Geminids of 13 and 14 December tower over the year", [12, 31], filter=PART("By day"), size=8, first=60)]]],
            [1, [[1.9, ch("columnChart", "Month_name", "Meteors", "Meteors by month and source", series="Source", filter=PART("By day"), colors=["Source", SRC], sort=["c", "Month_name", "Ascending"], **L)], [1, ch("clusteredColumnChart", "Month_name", "Share from a known shower", "Share of meteors that belong to a known shower", filter=PART("By day"), colors=["Month_name", MONTH], sort=["c", "Month_name", "Ascending"])]]]]),
        dict(key="duel", tab="Duel", title="Perseids against Geminids", rows=[
            [1, [[1, ch("lineChart", "Peak_day", "Meteors around the peak", "Meteors by day: 0 is the best day, 12 August and 14 December", series="Source", filter=PART("Duel"), colors=["Source", SRC], years=[-14, 7], **L)],
                 [1, ch("hundredPercentStackedBarChart", "Source", "Meteors by speed and light", "Brightness: a smaller magnitude is brighter", series="Bright_band", filter=TWO, also=PART("Speed"), colors=["Bright_band", LIGHT], **L)]]],
            [1, [[1, ch("clusteredColumnChart", "Source", "Average speed (km/s)", "Average speed (km/s)", filter=TWO, colors=["Source", SRC])], [1, ch("clusteredColumnChart", "Source", "Height at the start (km)", "Average height where the light begins (km)", filter=TWO, colors=["Source", SRC])],
                 [1, ch("clusteredColumnChart", "Source", "Height at the end (km)", "Average height where it ends (km)", filter=TWO, colors=["Source", SRC])], [1, ch("clusteredColumnChart", "Source", "Fireballs in 1,000 meteors", "Fireballs in 1,000 meteors", filter=TWO, colors=["Source", SRC])]]]]),
        dict(key="speed", tab="Speed", title="Slow ones and fast ones", rows=[
            [1.25, [[1.35, dict(kind="map", cell="Cell", m=["Across", "Up"], series="Speed_band", title="The sky seen from the moving Earth: 0 is the way we fly, and there the meteors are fastest (average of the square)", ranges=[[-180, 180], [-80, 90]], colors=BAND, filter=PART("Earth view"))],
                    [1, dict(kind="bubble", cat="Shower", m=["Shower speed (km/s)", "Shower start height (km)", "Shower meteors"], series="Source", title="Showers with 1,000 meteors or more: the faster, the higher they light up", filter=PART("Shower averages"), ranges=[[10, 75], [88, 118]])]]],
            [1, [[1.35, ch("columnChart", "Speed_no", "Meteors by speed and light", "Meteors by speed (km/s) and source: two humps, slow and fast", series="Big_five", filter=PART("Speed"), colors=["Big_five", FIVE], years=[8, 76], **L)], [1, ch("clusteredColumnChart", "Speed_band", "Average seconds of light", "Slow meteors last longer: average seconds of light", filter=PART("Speed"), also=["Speed_band", list(BAND)], colors=["Speed_band", BAND])]]]]),
        dict(key="night", tab="Night", title="Stay up late", rows=[
            [1, [[1, ch("columnChart", "Night_hour", "Meteors by hour", "Meteors by hours from midnight, local solar time: two of three were filmed after midnight", series="Big_five", filter=PART("Hour"), colors=["Big_five", FIVE], years=[-7, 7], **L)],
                 [1, ch("lineChart", "Night_hour", "Speed without showers (km/s)", "Average speed without showers (km/s): the morning side of the Earth meets them head on", filter=PART("Hour"), also=["Hour_text", ["18:00", "19:00", "20:00", "21:00", "22:00", "23:00", "00:00", "01:00", "02:00", "03:00", "04:00", "05:00"]], years=[-6, 5], **L)]]],
            [1.15, [[1.6, dict(kind="map", cell="Cell", m=["Across", "Up"], series="Count_band", title="Where the cameras look: meteors in squares of 2 degrees", ranges=[[-180, 180], [-56, 70]], colors=MANY, filter=PART("Ground"))],
                    [1, rank(["Shower"], ["Meteors", "Average speed (km/s)", "Height at the start (km)"], "Meteors", "The largest showers", filter=["Source", [k for k in SRC if k != "No known shower"]])]]]]),
    ]


D = 'KEEPFILTERS({T}[Part] = "%s")'
s = lambda c, p="By day", *f: f'CALCULATE(SUM({{T}}[{c}]), {", ".join([D % p, *f])})'
NO = 'KEEPFILTERS({T}[Source] <> "No known shower")'
ALL = lambda c: f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] IN {{"By day"}}))'
P = {"MeteorShowers": dict(csv="meteors.csv", pages=pages, title="A year of shooting stars: 966,072 meteors", style="perseid", rows="Sum rows", dims="Shower,Source,Month_name,Day_text,Speed_band,Bright_band,Hour_text,Part",
    about="ABOUT", source="SOURCE",
    m=[f"Meteors={ALL('Meteors_n')}|#,0", f"Share from a known shower=DIVIDE({s('Meteors_n', 'By day', NO)}, [Meteors])|0.0%", f"Known showers=CALCULATE(DISTINCTCOUNT({{T}}[Shower]), {D % 'By day'}, {NO})|0",
       f"Best day of the year=MAXX(CALCULATETABLE(SUMMARIZE({{T}}, {{T}}[Month_name], {{T}}[Day_no]), {D % 'By day'}), {s('Meteors_n')})|#,0", f"Fireballs={s('Fireballs_n')}|#,0", "Thousand meteors=DIVIDE([Meteors], 1000)|0.0",
       f"Average speed (km/s)=DIVIDE({s('Speed_sum')}, [Meteors])|0.0", f"Height at the start (km)=DIVIDE({s('Begin_sum')}, [Meteors])|0.0", f"Height at the end (km)=DIVIDE({s('End_sum')}, [Meteors])|0.0", "Fireballs in 1,000 meteors=DIVIDE([Fireballs] * 1000, [Meteors])|0.0",
       f"Meteors around the peak={s('Meteors_n', 'Duel')}|#,0", f"Meteors by speed and light={s('Meteors_n', 'Speed')}|#,0", f"Average seconds of light=DIVIDE({s('Dur_sum', 'Speed')}, [Meteors by speed and light])|0.00", f"Meteors by hour={s('Meteors_n', 'Hour')}|#,0",
       f"Speed without showers (km/s)=DIVIDE({s('Speed_sum', 'Hour', 'KEEPFILTERS({T}[Source] = ' + chr(34) + 'No known shower' + chr(34) + ')')}, {s('Meteors_n', 'Hour', 'KEEPFILTERS({T}[Source] = ' + chr(34) + 'No known shower' + chr(34) + ')')})|0.0",
       "Shower speed (km/s)=AVERAGE({T}[V])|0.0", "Shower start height (km)=AVERAGE({T}[H])|0.0", f"Shower meteors={s('Meteors_n', 'Shower averages')}|#,0", "Across=AVERAGE({T}[X])|0.0", "Up=AVERAGE({T}[Y])|0.0"])}
P["MeteorShowers"]["about"] = ("Every meteor of 2025 whose path was worked out by the Global Meteor Network: 966,072 meteors, each filmed by at least two of its video cameras. The network does not see every meteor. Cloud, moonlight, daylight and the places of the cameras decide what is filmed, and two of three meteors here come from the northern half of the Earth. So the numbers compare what was filmed, not what fell. Cameras miss faint meteors, and a fast meteor is brighter than a slow one of the same mass. "
    "The network itself decides which shower a meteor belongs to; 710,078 meteors, 73%, have no known shower. Showers use the names in the list of the International Astronomical Union; four small showers have only a number there, so their code is shown. The Quadrantids run over the new year, so 2025 holds parts of two seasons. Days are days of universal time, so one night in America or Asia may be split between two dates. The hour is mean solar time at the place of the meteor, not the time on a clock. "
    "Speed is the speed before the pull of the Earth. A fireball here is a meteor of magnitude -4 or brighter; smaller magnitudes are brighter. The two sky maps show squares: a coloured shower square has 30 shower meteors or more and takes the colour of its strongest shower, a square without a shower has 100 or more, and a square of the map seen from the moving Earth has 40 or more. The empty part of that map lies around the Sun, where the day hides meteors. Measurements have errors, and no meteor was taken out.")
P["MeteorShowers"]["source"] = ("Global Meteor Network, trajectory summary of 2025, https://globalmeteornetwork.org/data/, retrieved on 23 December 2026, licence CC BY 4.0 (Vida et al. 2020 and 2021, Monthly Notices of the Royal Astronomical Society). Names of showers: IAU Meteor Data Center, https://www.ta3.sk/IAUC22DB/MDC2007/. Prepared: 966,072 rows added up by day, shower, hour, speed and brightness; positions put into squares.")
