"""Round 23: how Europeans spend 24 hours."""
import pandas as pd
from pages1 import ch

INK, ROSE, BLUE = "#1E2A56", "#D6456B", "#2B3F87"
KIND = {"1 Sleep and washing": BLUE, "2 Eating": "#F08A3C", "3 Work and study": ROSE, "4 Way to work or school": "#7A4B9A", "5 Home, shopping, care": "#3FA796", "6 Free time": "#F2B01E", "7 Television": "#5FB2E6", "8 Not stated": "#A9AEBF"}
SCREEN = {"1 Television and video": "#FFD166", "2 Computer and video games": "#FF7A90", "3 Other computer time": "#7FD1C7", "4 Calls, chats, social media": "#B9A6FF"}
AGES = ["10 to 14", "15 to 24", "25 to 34", "35 to 44", "45 to 54", "55 to 64", "65 to 74", "75 or older"]
FOUR = {"Hungary": ROSE, "Poland": "#F08A3C", "Germany": "#7A4B9A", "Netherlands": BLUE}
SOFT = "Candara Light"
L = dict(labels=False)
ALL = ["Sex", ["Everybody"]]


def pages(clean):
    txt = lambda t, size, **k: dict(kind="text", text=t, size=size, **k)
    kpi = lambda m, size, color, **k: dict(kind="kpi", m=m, size=size, color=color, font=SOFT, label=False, **k)
    return [
        dict(key="day", tab="Day", free=[
            [40, 0, 720, 720, dict(kind="map", cell="Dot", m=["Across", "Up"], series="Activity", title="", filter=["Part", ["Ring"]], ranges=[[50.5, 749.3], [11.3, 705.2]], colors=KIND, axes=False, legend=False)],
            [776, 70, 310, 124, txt("Each spoke is ten minutes.\nEach dot is 5% of the people.\nMidnight is at the foot, noon at\nthe top.", 15)],
            [764, 200, 330, 420, ch("clusteredBarChart", "Activity", "Hours of the day", "Hours of an average day in 11 countries", filter=["Part", ["Clock"]], also=ALL, colors=["Activity", KIND], sort=["c", "Activity", "Ascending"], title_size=13)]]),
        dict(key="morning", tab="Morning", free=[
            [100, 192, 270, 120, txt("Half of Hungary has started the\nday. In the Netherlands almost\nfour in five are still in bed or\nwashing.", 14.5)],
            [390, 52, 670, 620, ch("lineChart", "Hour_no", "In bed or washing", "Share of people in bed or washing, by the clock", series="Country", filter=["Part", ["Clock"]], also=["Country", list(FOUR)], colors=["Country", FOUR], sort=["c", "Hour_no", "Ascending"], years=[4, 11], title_size=15, **L)],
            [44, 330, 330, 340, ch("clusteredBarChart", "Country", "In bed or washing at 7", "In bed or washing at 7:00", filter=["Part", ["Clock"]], title_size=13)]]),
        dict(key="work", tab="Work", free=[
            [330, 150, 750, 520, ch("clusteredBarChart", "Country", "Home and care, minutes a day", "Minutes a day for the home, shopping and care", series="Sex", filter=["Sex", ["Women", "Men"]], also=["Part", ["Day"]], colors=["Sex", {"Women": ROSE, "Men": BLUE}], title_size=15)],
            [92, 180, 240, 110, kpi("Women more, home (min)", 84, ROSE)],
            [96, 296, 240, 70, txt("minutes a day more than\nmen for the home,\non average", 14.5, bold=True)],
            [92, 396, 240, 110, kpi("Men more, paid work (min)", 84, BLUE)],
            [96, 512, 240, 130, txt("minutes a day more than\nwomen in paid work.\nWeekends and holidays\ncount too.", 14.5, bold=True)]]),
        dict(key="evening", tab="Evening", free=[
            [40, 150, 690, 520, ch("columnChart", "Age", "Minutes at a screen", "Minutes a day at a screen, by age", series="Activity", filter=["Part", ["Screens"]], also=["Age", AGES], colors=["Activity", SCREEN], sort=["c", "Age", "Ascending"], ink="#FFFFFF", title_size=15, **L)],
            [752, 268, 330, 400, ch("clusteredBarChart", "Country", "Television, ages 45 to 64", "Television at 45 to 64: minutes a day", series="Survey_round", filter=["Part", ["Ten years"]], colors=["Survey_round", {"Round 2010": "#B9A6FF", "Round 2020": "#FFD166"}], ink="#FFFFFF", title_size=13)]]),
    ]


av = lambda part, extra="", sex=True: f'CALCULATE(AVERAGE({{T}}[Minutes_n]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'
E = lambda c, v: f', {{T}}[{c}] = "{v}"'
KE = lambda c, v: f', KEEPFILTERS({{T}}[{c}] = "{v}")'
HOME, PAID = E("Activity", "Home, shopping, care") + E("Age", "All ages"), E("Activity", "Paid work") + E("Age", "All ages")
P = {"DayInEurope": dict(csv="timeuse.csv", pages=pages, title="Twenty-four hours in Europe", style="clock_face", rows="Table rows", dims="Country,Sex,Age,Activity,Clock_time,Survey_round,Part",
    about="How people in 11 European countries spend a day, from the time use survey of Eurostat, round 2020: Austria, Bulgaria, Croatia, Estonia, Finland, Germany, Hungary, the Netherlands, Norway, Poland and Serbia. People write a diary in steps of ten minutes. All days of the week count, so paid work is low: weekends, holidays and people without a job are in the average.\nAn average is the simple mean of the countries: small Estonia counts as much as Germany. It is not an average of the European Union, and France, Italy and Spain are not in this round.\nOnly the main activity counts. Television that runs while somebody cooks is not here, and a phone in the hand during another activity is missing too, so real screen time is longer. In bed or washing is one group in the table by the clock. The source gives no 10 to 14 year olds for Croatia and Serbia, so that age has nine countries and the total of these two starts later.\nThe ring rounds shares to 5%, so rare activities can be missing in a spoke.\nThe television chart compares people of 45 to 64 in the nine countries that took part in both rounds. The two rounds name activities in slightly different ways, and part of round 2020 fell in the years of the pandemic. Some small groups are marked by Eurostat as less reliable.",
    source="Eurostat, Harmonised European Time Use Survey, tables tus_20startime, tus_20age and tus_00age, https://ec.europa.eu/eurostat/web/time-use-surveys, retrieved on 24 December 2026. Eurostat authorises reuse provided the source is acknowledged (CC BY 4.0). Prepared and changed by the author: activities grouped and renamed, times turned into minutes, simple means of countries, shares rounded for the ring. Eurostat is not responsible for this work.",
    m=[f'Hours of the day=CALCULATE(AVERAGE({{T}}[Share_pct]), KEEPFILTERS({{T}}[Part] = "Clock"), KEEPFILTERS({{T}}[Sex] = "Everybody")) * 24 / 100|0.0',
       'In bed or washing=CALCULATE(AVERAGE({T}[Share_pct]), KEEPFILTERS({T}[Part] = "Clock"), KEEPFILTERS({T}[Sex] = "Everybody"), KEEPFILTERS({T}[Activity] = "1 Sleep and washing")) / 100|0%',
       'In bed or washing at 7=CALCULATE(AVERAGE({T}[Share_pct]), KEEPFILTERS({T}[Part] = "Clock"), KEEPFILTERS({T}[Sex] = "Everybody"), KEEPFILTERS({T}[Activity] = "1 Sleep and washing"), {T}[Clock_time] = "at 07:00") / 100|0%',
       f"Home and care, minutes a day={av('Day', KE('Activity', 'Home, shopping, care') + KE('Age', 'All ages'))}|0",
       f"Women more, home (min)={av('Day', HOME + E('Sex', 'Women'))} - {av('Day', HOME + E('Sex', 'Men'))}|0", f"Men more, paid work (min)={av('Day', PAID + E('Sex', 'Men'))} - {av('Day', PAID + E('Sex', 'Women'))}|0",
       f"Minutes at a screen={av('Screens', KE('Sex', 'Everybody'))}|0", f"Television, ages 45 to 64={av('Ten years')}|0", "Minutes a day=AVERAGE({T}[Minutes_n])|0", "Across=AVERAGE({T}[Dot_x])|0", "Up=AVERAGE({T}[Dot_y])|0"])}
