"""Round 23: CO2 in the air, one line a page."""
import pandas as pd
from pages1 import ch

COLOUR = dict(ice="#7FE3FF", now="#FF5A3C", breath="#7CFF9B", pace="#FFC93C")


def pages(clean):
    d = pd.read_csv(clean / "CarbonAir.csv", keep_default_na=False)
    for c in ("Time_no", "CO2_ppm", "Growth_ppm", "Season_ppm", "Month_no", "Year_no"):
        d[c] = pd.to_numeric(d[c])

    def line(key, box, part, x, y, m, rng, px):
        """The real line of the page and the light behind it. px = the heights on the page of the lowest and the highest value, read from a picture (Power BI chooses the value axis itself); the line runs from x = 17 to 1262."""
        g = d[d.Part == part].sort_values(x)
        lo, hi = g[y].min(), g[y].max()
        glow = [[(17 + (u - rng[0]) / (rng[1] - rng[0]) * 1245) / 1280, (box[1] + box[3] - (px[0] + (v - lo) / (hi - lo) * (px[1] - px[0]))) / box[3]] for u, v in zip(g[x], g[y])]
        return [*box, dict(ch("lineChart", x, m, "", series="Part", filter=["Part", [part]], years=list(rng), sort=["c", x, "Ascending"], colors=["Part", {part: COLOUR[key]}], labels=False), axes=False, legend=False, glow=glow)]

    big = lambda m, key, **k: dict(kind="kpi", m=m, size=k.pop("size", 190), color=COLOUR[key], font="Segoe UI Light", label=False, **k)
    say = lambda t, size=20, **k: dict(kind="text", text=t, size=size, ink=k.pop("ink", "#F2F4F7"), **k)
    end = lambda t, align="left": dict(kind="text", text=t, size=12, ink="#9AA0AA", align=align)
    return [
        dict(key="ice", tab="Ice", free=[
            line("ice", (0, 230, 1280, 410), "Ice and air", "Time_no", "CO2_ppm", "CO2 (ppm)", (-804000, 22000), (598, 274)),
            [56, 4, 480, 250, big("CO2 in 2025 (ppm)", "ice")],
            [560, 84, 660, 110, say("parts of CO2 in a million parts of air in 2025.\nIn 800,000 years of ice, no sample from before 1750 has over 299.")],
            [20, 636, 240, 28, end("800,000 years ago")], [1020, 636, 240, 28, end("now", "right")]]),
        dict(key="now", tab="Now", free=[
            line("now", (0, 40, 1280, 520), "Monthly", "Time_no", "CO2_ppm", "CO2 (ppm)", (1958, 2027), (505, 82)),
            [560, 380, 640, 230, big("Growth since 1959", "now", align="right")],
            [560, 606, 636, 46, say("more CO2 in the air in 2025 than in 1959.", align="right")],
            [20, 560, 240, 28, end("1958: 316 ppm")], [20, 20, 1240, 28, end("May 2026: 432 ppm", "right")]]),
        dict(key="breath", tab="Breath", free=[
            line("breath", (0, 90, 1280, 540), "Breath", "Month_no", "Season_ppm", "Season (ppm)", (1, 12), (585, 146)),
            [690, 10, 480, 230, big("Fall from May to September (ppm)", "breath")],
            [704, 236, 560, 76, say("parts per million go out of the air from May to September,\nwhile the plants of the north grow. Then they come back.", 16)],
            [20, 636, 240, 28, end("January")], [1020, 636, 240, 28, end("December", "right")]]),
        dict(key="pace", tab="Pace", free=[
            line("pace", (0, 150, 1280, 480), "Growth", "Time_no", "Growth_ppm", "Growth (ppm)", (1959, 2025), (578, 187)),
            [56, 4, 360, 250, big("Growth a year since 2020 (ppm)", "pace")],
            [430, 84, 560, 100, say("parts per million are added each year since 2020.\nIn the 1960s it was 0.9.")],
            [1010, 480, 220, 130, dict(ch("clusteredColumnChart", "Decade", "Growth (ppm)", "", filter=["Decade", ["1960s", "1970s", "1980s", "1990s", "2000s", "2010s", "2020s"]], colors=["Decade", {f"{y}s": "#7A6224" if y < 2020 else "#FFC93C" for y in range(1960, 2030, 10)}], sort=["c", "Decade", "Ascending"]), axes=False, ink="#F2F4F7")],
            [20, 636, 240, 28, end("1959")], [1020, 636, 240, 28, end("2025", "right")]]),
    ]


A = lambda col, part, extra="": f'CALCULATE(AVERAGE({{T}}[{col}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'
P = {"CarbonAir": dict(csv="CarbonAir.csv", pages=pages, title="One line: the CO2 in the air", style="one_line", rows="Data points", dims="Part,Source_kind,Month_name,Decade,Time_no,Year_no,Month_no",
    about="The amount of carbon dioxide (CO2) in the air, in parts per million (ppm): the number of CO2 molecules in a million molecules of dry air. Mauna Loa in Hawaii: monthly averages from March 1958 to November 2026, yearly averages from 1959 to 2025 and the growth in each year. The first years were measured by the Scripps Institution of Oceanography. From December 2022 to July 2023 the air was measured on Maunakea, 21 miles away, because the volcano erupted. The newest months can still be corrected. Ice: air bubbles in ice from Antarctica, up to 805,669 years before 1950. The highest of the 1,723 samples from before 1750 has 298.6 ppm. An ice sample is an average of many years, and up to 4,171 years lie between two samples, so a short peak could be missed. On the page Ice the line follows the ice until 1958 and the yearly averages of Mauna Loa from 1959. Breath: the average distance of each month from the trend, 2016 to 2025. The highest month (May) and the lowest (September) were 6.8 ppm apart; in 1959 to 1968 the highest and the lowest month were 5.9 ppm apart. Mauna Loa is one place in the northern half of the world; the world average was 425.6 ppm in 2025. The lines have no axis on purpose and do not start at zero; hover over a line to read its values.",
    source="Mauna Loa: Dr. Xin Lan, NOAA/GML (gml.noaa.gov/ccgg/trends/) and Dr. Ralph Keeling, Scripps Institution of Oceanography (scrippsco2.ucsd.edu/); the files say the data are made freely available to the public. Ice: Bereiter and others 2015, Antarctic Ice Cores Revised 800KYr CO2 Data, NOAA Paleoclimatology, ncdc.noaa.gov/paleo/study/17975; the file asks to be cited. Retrieved on 24 December 2026. Prepared: files put into one table, ages turned into calendar years, samples of the same age averaged, seasonal swing calculated.",
    m=[f"CO2 (ppm)=AVERAGE({{T}}[CO2_ppm])|#,0.0", "Growth (ppm)=AVERAGE({T}[Growth_ppm])|0.0", "Season (ppm)=AVERAGE({T}[Season_ppm])|0.0", f"CO2 in 2025 (ppm)={A('CO2_ppm', 'Yearly', ', {T}[Year_no] = 2025')}|0",
       f"Growth since 1959=DIVIDE({A('CO2_ppm', 'Yearly', ', {T}[Year_no] = 2025')}, {A('CO2_ppm', 'Yearly', ', {T}[Year_no] = 1959')}) - 1|+0%", "Fall from May to September (ppm)=CALCULATE(MAX({T}[Season_ppm]) - MIN({T}[Season_ppm]), KEEPFILTERS({T}[Part] = \"Breath\"))|0.0",
       f"Growth a year since 2020 (ppm)={A('Growth_ppm', 'Growth', ', KEEPFILTERS({T}[Decade] = ' + chr(34) + '2020s' + chr(34) + ')')}|0.0", 'Highest in old ice (ppm)=CALCULATE(MAX({T}[CO2_ppm]), KEEPFILTERS({T}[Part] = "Ice and air"), KEEPFILTERS({T}[Time_no] < 1750))|0.0'])}
