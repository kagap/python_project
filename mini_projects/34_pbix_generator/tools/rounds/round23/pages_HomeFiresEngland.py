"""Round 23: fires in homes in England, room by room."""
import pandas as pd
from pages1 import ch

RED, ORANGE, BLUE, INK, GREEN = "#D62839", "#EE8A1D", "#5E7FC0", "#3B2418", "#6F9A3C"
L = dict(labels=False)
HEAD = "Rockwell"
FIRES = ["Part", ["Fires"]]


def pages(clean):
    d = pd.read_csv(clean / "homefires.csv", keep_default_na=False, low_memory=False)
    f = d[d.Part == "Fires"].copy()
    f[["Year_no", "Fires_n", "Hurt_n"]] = f[["Year_no", "Fires_n", "Hurt_n"]].astype(int)
    vague = ["Other source", "Not known"]
    kit = [s for s in f[f.Room == "Kitchen"].groupby("Source_of_fire").Fires_n.sum().nlargest(13).index if s not in vague][:10]
    b = f[f.Room == "Bedroom"].groupby("Source_of_fire").Fires_n.sum()
    bed = [s for s in b[b >= 400].index if s not in vague]
    y = f[f.Year_no.isin([2010, 2025])].groupby(["Source_of_fire", "Year_no"]).Fires_n.sum().unstack()
    y = y[(y[2010] >= 180) & ~y.index.isin(vague)]
    ups = {s: (RED if y.loc[s, 2025] > y.loc[s, 2010] else GREEN) for s in y.index}
    txt = lambda t, size, **k: dict(kind="text", text=t, size=size, **k)
    kpi = lambda m, size, color, **k: dict(kind="kpi", m=m, size=size, color=color, font=HEAD, label=False, **k)
    return [
        dict(key="house", tab="House", free=[
            [22, 22, 976, 676, dict(kind="map", cell="Dot", m=["Across", "Down"], series="Dot_kind", title="", filter=["Part", ["Dots"]], ranges=[[32.8, 987.1], [33.2, 682.7]], colors={"A Nobody was hurt": "#E8771A", "B Someone was hurt": RED}, axes=False, legend=False)],
            [1026, 248, 246, 62, kpi("Home fires", 38, "#F9C74F")],
            [1028, 306, 246, 136, txt("fires in homes in England,\nApril 2010 to March 2026.\nMore than half began\nin the kitchen.", 15, ink="#FFFFFF")]]),
        dict(key="kitchen", tab="Kitchen", free=[
            [44, 302, 212, 92, kpi("Share that began in the kitchen", 60, "#F9C74F", align="center")],
            [176, 505, 122, 100, txt("of home\nfires begin\nin the kitchen", 13, ink="#FFFFFF", bold=True)],
            [358, 160, 616, 452, ch("clusteredBarChart", "Source_of_fire", "Fires in the kitchen", "What started 16 years of kitchen fires", filter=FIRES, also=["Source_of_fire", kit], colors=["Source_of_fire", {s: (RED if s == "Cooker or oven" else "#E9A15B") for s in kit}], units=1, title_size=16, title_font=HEAD)],
            [1046, 72, 204, 300, ch("clusteredColumnChart", "Year_no", "Chip pan fires", "Chip pan fires a year", filter=["Part", ["Causes"]], years=[2009, 2026], title_size=12, title_font=HEAD, **L)],
            [1050, 376, 198, 112, txt("From 2,329 to 964. One\nin three hurt somebody.", 12.5)]]),
        dict(key="bedroom", tab="Bedroom", free=[
            [68, 186, 250, 100, kpi("Hurt in the bedroom", 66, RED, align="center")],
            [84, 292, 220, 74, txt("of bedroom fires\nhurt someone", 16, align="center")],
            [68, 444, 250, 100, kpi("Hurt in the kitchen", 66, BLUE, align="center")],
            [84, 550, 220, 74, txt("of kitchen fires\nhurt someone", 16, align="center")],
            [418, 166, 558, 466, ch("clusteredBarChart", "Source_of_fire", "Bedroom fires that hurt someone", "Bedroom fires that hurt someone, by what lit them", filter=FIRES, also=["Source_of_fire", bed], colors=["Source_of_fire", {s: (RED if s in ("Electric blanket", "Cigarettes and other smoking", "Lighters", "Candles") else "#8FAAE0") for s in bed}], title_size=15, title_font=HEAD)],
            [1046, 48, 204, 270, ch("clusteredBarChart", "Time_of_day", "Fires that hurt someone", "All rooms, by time of day", filter=["Part", ["Hours"]], colors=["Time_of_day", {"1 Morning": "#E9A15B", "2 Afternoon": "#E9A15B", "3 Evening": "#E9A15B", "4 Night": RED}], sort=["c", "Time_of_day", "Ascending"], title_size=12, title_font=HEAD)],
            [1050, 330, 198, 160, txt("Night is midnight to 6. It has\nthe fewest fires, but one in\nfive hurts someone. Hurt also\ncovers advice to get a\ncheck-up.", 12)]]),
        dict(key="stairs", tab="Stairs", free=[
            [20, 150, 970, 496, ch("hundredPercentStackedColumnChart", "Year_text", "Fires by alarm", "What the smoke alarm did, share of the fires of each year", series="Alarm", filter=["Part", ["Alarms"]], colors=["Alarm", {"1 The alarm rang and warned": "#2A7F8E", "2 It worked but warned nobody": "#F2C14E", "3 There, but silent": "#EE8A1D", "4 No smoke alarm": RED}], sort=["c", "Year_text", "Ascending"], title_size=16, title_font=HEAD, **L)],
            [1062, 104, 168, 84, kpi("Alarm rang, 2025/26", 46, "#2A7F8E", align="center")],
            [1026, 268, 246, 60, txt("of the fires of 2025/26:\nthe alarm rang and warned", 14.5, bold=True)],
            [1026, 336, 246, 190, txt("It was 36% in 2010/11. Still, in\n23% of the fires there was no\nalarm, and in 19% it stayed\nsilent, most often because the\nsmoke did not reach it.", 14)]]),
        dict(key="garden", tab="Garden", free=[
            [76, 124, 596, 540, ch("clusteredBarChart", "Source_of_fire", "Change since 2010/11", "Fires a year by what lit them: 2025/26 against 2010/11", filter=FIRES, also=["Source_of_fire", list(y.index)], colors=["Source_of_fire", ups], title_size=14, title_font=HEAD)],
            [746, 126, 220, 104, kpi("Battery fires, times as many", 66, "#FFD166", align="center")],
            [746, 368, 242, 70, txt("as many fires from batteries,\ngenerators and chargers", 14, bold=True)],
            [740, 436, 252, 226, ch("clusteredColumnChart", "Year_no", "Battery fires", "Batteries, generators, chargers", filter=FIRES, years=[2009, 2026], title_size=11, title_font=HEAD, **L)]]),
    ]


s = lambda c, part, extra="": f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'
KF = lambda c, v: f', KEEPFILTERS({{T}}[{c}] = {v})'
Q = chr(34)
room = lambda r: KF("Room", Q + r + Q)
BAT = f', KEEPFILTERS({{T}}[Source_of_fire] IN {{{Q}Batteries and generators{Q}, {Q}Battery charger{Q}}})'
yr = lambda n: f', {{T}}[Year_no] = {n}'
P = {"HomeFiresEngland": dict(csv="homefires.csv", pages=pages, title="Where homes burn: 477,556 fires in England", style="house_plan", rows="Sum rows", dims="Year_text,Room,Source_of_fire,Cause,Alarm,Time_of_day,Dot_kind,Part",
    about="Fires in homes in England that a fire service attended from April 2010 to March 2026: 477,556. Houses, flats, caravans, houseboats and shared houses count; hotels, care homes and student halls do not. The years run from April to March. Fire officers note the room, the source and the state of the smoke alarm after the fire, and part of that is their estimate.\nMorning is 6 to 12, afternoon 12 to 18, evening 18 to 24 and night 0 to 6.\nHurt means that at least one person died, was injured or was advised to have a check-up. That was so in 69,729 fires, or 14.6%. The number of people is not in these data.\nOn the floor plan a dot stands for 200 fires. The place of a dot inside its room means nothing, and the plan is a drawing, not a real house. Elsewhere holds rooms that the source calls Other. Outside walls are fittings and structures on the outside of the building.\nIf a home had more than one alarm, the best result counts. Batteries and generators are one group in the source, so not every one of these fires is a battery. The records do not say which device it was. A new recording system started in November 2025, and Suffolk is not complete from September 2024 to March 2025, so small changes in the last two years should be read with care. The data say how many fires there were, not how risky a thing is: nobody counts how many homes use candles.",
    source="Dwelling fires dataset, Fire and rescue incident level datasets, Ministry of Housing, Communities and Local Government, https://www.gov.uk/government/statistics/fire-statistics-incident-level-datasets, published 22 July 2026, retrieved on 24 December 2026, Open Government Licence v3.0. Contains public sector information licensed under the Open Government Licence v3.0. Prepared: three files joined, fires added up by year, room, source, cause and alarm, names shortened, rare sources joined as Other source.",
    m=[f"Home fires={s('Fires_n', 'Fires')}|#,0", f"Fires that hurt someone=DIVIDE(SUM({{T}}[Hurt_n]), SUM({{T}}[Fires_n]))|0.0%", f"Bedroom fires that hurt someone=DIVIDE({s('Hurt_n', 'Fires', room('Bedroom'))}, {s('Fires_n', 'Fires', room('Bedroom'))})|0.0%", f"Fires in the kitchen={s('Fires_n', 'Fires', room('Kitchen'))}|#,0",
       f"Share that began in the kitchen=DIVIDE({s('Fires_n', 'Fires', room('Kitchen'))}, {s('Fires_n', 'Fires')})|0%", f"Hurt in the bedroom=DIVIDE({s('Hurt_n', 'Fires', room('Bedroom'))}, {s('Fires_n', 'Fires', room('Bedroom'))})|0%", f"Hurt in the kitchen=DIVIDE({s('Hurt_n', 'Fires', room('Kitchen'))}, {s('Fires_n', 'Fires', room('Kitchen'))})|0%",
       f"Chip pan fires={s('Fires_n', 'Causes', KF('Cause', Q + 'Chip/ fat pan fires' + Q))}|#,0", f"Fires by alarm={s('Fires_n', 'Alarms')}|#,0", f"Alarm rang, 2025/26=DIVIDE({s('Fires_n', 'Alarms', KF('Alarm', Q + '1 The alarm rang and warned' + Q) + yr(2025))}, {s('Fires_n', 'Alarms', yr(2025))})|0%",
       f"Change since 2010/11=DIVIDE({s('Fires_n', 'Fires', yr(2025))}, {s('Fires_n', 'Fires', yr(2010))}) - 1|+0%;-0%", f"Battery fires={s('Fires_n', 'Fires', BAT)}|#,0", f"Battery fires, times as many=DIVIDE({s('Fires_n', 'Fires', BAT + yr(2025))}, {s('Fires_n', 'Fires', BAT + yr(2010))})|0.0x",
       "Across=AVERAGE({T}[Dot_x])|0", "Down=AVERAGE({T}[Dot_y])|0"])}
P["HomeFiresEngland"]["m"][12] = P["HomeFiresEngland"]["m"][12].replace("|0.0x", '|0.0"x"')
