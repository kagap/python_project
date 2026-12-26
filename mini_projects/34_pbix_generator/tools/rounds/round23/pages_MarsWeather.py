"""Round 23: the weather of Gale crater on Mars."""
from pages1 import ch
from pages2 import heat

YEAR = {"MY 31": "#5A2219", "MY 32": "#A8452A", "MY 33": "#CF6A3C", "MY 34": "#E08F45", "MY 35": "#B99A3C", "MY 36": "#6E9A78", "MY 37": "#2F7480", "MY 38": "#123A45"}
T = lambda text, size, ink, **k: dict(kind="text", title="", text=text, size=size, ink=ink, card="none", **k)
L = dict(labels=False)
HI, LO, GH, GL = "Air, warmest (°C)", "Air, coldest (°C)", "Ground, warmest (°C)", "Ground, coldest (°C)"


def pages(clean):
    return [
        dict(key="poster", tab="Poster", free=[
            [34, 222, 1010, 326, dict(ch("lineChart", "Sol_step", [HI, LO], "Air temperature on Mars in °C: afternoon and night, average of 20 sols (across: days of the mission)", years=[0, 5000], **L), ink="#08242B", muted="#08242B", card="none", title_size=13)]]),
        dict(key="packing", tab="Packing", title="What to pack", free=[
            [34, 128, 700, 226, dict(ch("lineChart", "Mars_month", [GH, HI], "Warmest of the day: ground and air (°C)", **L), ink="#3B1A14", card="none", title_size=13)],
            [34, 412, 700, 212, dict(ch("lineChart", "Mars_month", GL, "Coldest of the night: ground (°C). M01 to M12 are the months of the Martian year", **L), ink="#FFF1DA", card="none", title_size=13)],
            [776, 152, 260, 54, T("the warmest sand,\n16 April 2022", 13, "#3B1A14", bold=True, align="center")],
            [776, 548, 280, 60, T("the coldest sand,\n9 June 2017", 14, "#FFF1DA", bold=True, align="center")]]),
        dict(key="storm", tab="Storm", title="Forecast: sunny", free=[
            [44, 244, 700, 440, dict(ch("lineChart", "Sol", [HI, LO], "Warmest and coldest air of the sol (°C), sols 2030 to 2174", filter=["Storm_window", ["Yes"]], years=[2030, 2175], **L), ink="#3B1A14", card="none", title_size=14)],
            [764, 386, 272, 296, T("colder afternoons within ten\ndays, in June 2018. Dust hid\nthe Sun. The nights became\n10 °C warmer, because the dust\nalso kept the heat in.\n \nThe sky column of the data says\nSunny on all 4,742 sols where\nit is filled in. Also on these.", 13.5, "#3B1A14")]]),
        dict(key="thin", tab="Thin air", title="Thin air", free=[
            [150, 34, 790, 520, dict(ch("lineChart", "Sun_step", "Pressure (Pa)", "Air pressure in pascals through the Martian year (across: angle of the Sun, 0 to 360)", series="Mars_year", colors=["Mars_year", YEAR], years=[0, 360], **L), ink="#3B1A14", card="none", title_size=14)],
            [952, 34, 310, 210, T("On Earth it is about 101,000.\n \nPart of the air freezes onto the\npoles each winter and comes back.\nAnd each year the line is lower:\nthe rover climbs a mountain.", 13, "#3B1A14")]]),
        dict(key="towel", tab="Best time", title="Best time to come", free=[
            [50, 172, 958, 400, dict(heat("Mars_year", "Mars_month", HI, "Average warmest air of the sol (°C), by Martian year and month", [7, 12], size=14, first=80, filter=["Mars_year", [f"MY {y}" for y in range(32, 39)]]), ink="#3B1A14", card="none", title_size=13)],
            [230, 612, 800, 84, T("The blue stripe is the cold season. In MY 34 the great dust storm spoiled the holidays:\nmonth 8 was minus 15 instead of about zero. A month here has 46 to 67 sols.", 15, "#3B1A14", bold=True)]]),
    ]


A = lambda c: f"AVERAGE({{T}}[{c}])"
P = {"MarsWeather": dict(csv="mars.csv", pages=pages, title="Holidays on Mars: 4,745 sols of weather", style="mars_postcards", rows="Sum rows", dims="Mars_year,Mars_month,UV_index,Sky,Above_zero,Storm_window", date="Earth_date", about="", source="",
    m=["Sols=COUNTROWS({T})|#,0", f"{HI}={A('Air_high_c')}|0", f"{LO}={A('Air_low_c')}|0", f"{GH}={A('Ground_high_c')}|0", f"{GL}={A('Ground_low_c')}|0", f"Pressure (Pa)={A('Pressure_pa')}|0", "Hottest sand=MAX({T}[Ground_high_c])|0", "Coldest sand=MIN({T}[Ground_low_c])|0",
       'Sols above zero=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Above_zero] = "Yes"))|#,0', f"Daylight (hours)={A('Daylight_h')}|0.0"])}
P["MarsWeather"]["about"] = ("The weather at the place of the rover Curiosity in Gale crater, a little south of the equator of Mars, from 7 August 2012 to 25 August 2026. A sol is a day on Mars, about 24 hours and 40 minutes; sol 0 is the day of the landing. The data hold 4,745 of the 4,995 sols; the others are missing, and on 28 more there is no air temperature. "
    "For each sol there is only the coldest and the warmest value of air and ground and one value of the pressure. The instrument does not measure all the time and its hours change from sol to sol, and the warm rover stands next to it, so a single value can be too high or too low. "
    "A Martian year has 668 to 669 sols and is counted here as astronomers do: MY 31 is the year of the landing. A year is cut into 12 months by the angle of the Sun, 30 degrees each; month 1 begins when spring begins in the north. MY 31 has only its second half, and MY 38 is not finished. "
    "Poster: averages of 20 sols. The air rose above zero on 480 of the 4,717 sols with a value; the ground did on 2,900 of 4,716. "
    "Storm: the average warmest air was 3.9 °C on sols 2060 to 2075 and minus 24.6 °C on sols 2085 to 2100; the coldest went from minus 71.3 to minus 60.8 °C. "
    "Thin air: the rover drives uphill, so the lower pressure is not a change of the climate of Mars. Wind and humidity are empty in the source for all sols. The index of ultraviolet light is in the table but not on a page, since dust settles on the sensor.")
P["MarsWeather"]["source"] = ("Rover Environmental Monitoring Station (REMS) on the Curiosity rover, Centro de Astrobiologia (CSIC-INTA) and NASA/JPL-Caltech, https://mars.nasa.gov/rss/api/?feed=weather&category=msl&feedtype=json, retrieved on 24 December 2026. The file names no licence. It says that it is provided by the Centro de Astrobiologia and is intended for outreach purposes only, and that any other use is discouraged; scientific data are in the NASA Planetary Data System. "
    "This report is such outreach and not science. Prepared: Martian years, months and steps of 20 sols added, texts turned into numbers.")
