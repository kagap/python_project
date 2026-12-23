"""Round 19: lottery balls of New York (Powerball and Mega Millions)."""
from pages1 import ch
from pages2 import heat, rank

L = dict(labels=False)
TENS = dict(zip(["1 1 to 9", "2 10 to 19", "3 20 to 29", "4 30 to 39", "5 40 to 49", "6 50 to 59", "7 60 to 69", "8 70 to 79"], ["#FF3D7F", "#FF7A2F", "#F5B400", "#35B457", "#00B3CC", "#2196F3", "#9C5BFF", "#8D7BA8"]))
GAME = {"Powerball": "#FF3D7F", "Mega Millions": "#2196F3"}
R7 = list(TENS.values())
NOW, PB, MM, WH, CO = ["Rules", ["Today's ranges"]], ["Set_name", ["Powerball, white, today"]], ["Set_name", ["Mega Millions, white, today"]], ["Ball_kind", ["White ball"]], ["Ball_kind", ["Coloured ball"]]
PC, MC = ["Set_name", ["Powerball, coloured, today"]], ["Set_name", ["Mega Millions, coloured, today"]]
SUMS = ["1 Under 100", "2 100 to 129", "3 130 to 159", "4 160 to 189", "5 190 to 219", "6 220 or more"]


def balls(flt, title, m="Times drawn"):
    return ch("columnChart", "Ball", m, title, series="Tens", filter=flt, colors=["Tens", TENS], sort=["c", "Ball", "Ascending"], units=1, **L)


def rainbow(flt, title, n):
    return ch("clusteredColumnChart", "Ball", "Times drawn", title, filter=flt, colors=["Ball", {f"#{i:02d}": R7[(i - 1) % 7] for i in range(1, n + 1)}], sort=["c", "Ball", "Ascending"], units=1)


def pages(clean):
    return [
        dict(key="overview", tab="White balls", kpi=["Draws", "Balls drawn", "Average sum", "Draws with neighbours", "Balls that are odd"], prec=["Draws with neighbours", "Balls that are odd"], rows=[
            [1, [[1, balls(PB, "Powerball since October 2015: how often each white ball from 1 to 69 was drawn")]]],
            [1, [[1, balls(MM, "Mega Millions since October 2017: how often each white ball from 1 to 70 was drawn")]]]]),
        dict(key="gold", tab="Coloured balls", title="The coloured balls", rows=[
            [1, [[1, rainbow(PC, "The red Powerball, 1 to 26, since October 2015", 26)]]],
            [1, [[1, rainbow(MC, "The gold Mega Ball, 1 to 25 (to 24 since April 2025), since October 2017", 25)]]]]),
        dict(key="luck", tab="Luck", title="Lucky numbers?", rows=[
            [1, [[1, rank(["Ball"], ["Times drawn", "Against chance", "Last drawn"], "Times drawn", "Powerball: white balls, most drawn first", filter=PB)], [1, rank(["Ball"], ["Times drawn", "Against chance", "Last drawn"], "Times drawn", "Mega Millions: white balls, most drawn first", filter=MM)]]]]),
        dict(key="draws", tab="Patterns", title="What a draw looks like", rows=[
            [1, [[1, ch("clusteredColumnChart", "Sum_band", "Draws", "The sum of the five white balls, today's ranges", filter=NOW, units=1, colors=["Sum_band", dict(zip(SUMS, R7))])], [1, ch("clusteredColumnChart", "Odd_text", "Draws", "How many of the five are odd, today's ranges", filter=NOW, units=1, colors=["Odd_text", {f"{i} odd": R7[i] for i in range(6)}])]]],
            [1, [[1, ch("lineChart", "Year", "Draws with neighbours", "Share of draws with two numbers in a row, like 23 and 24", series="Game", years=[2010, 2026], colors=["Game", GAME], **L)], [1, ch("columnChart", "Year", "Draws", "Draws a year: Powerball got a third day in 2021", series="Game", years=[2002, 2026], colors=["Game", GAME], **L)]]]]),
        dict(key="years", tab="Years", title="Year by year", rows=[
            [1, [[1, heat("Tens_band", "Year_text", "Against chance", "Powerball: 1.00 is what chance would give, by tens and year", [7, 12], first=90, filter=PB, size=11)]]],
            [1, [[1, heat("Tens", "Year_text", "Against chance", "Mega Millions: 1.00 is what chance would give, by tens and year", [8, 10], first=90, filter=MM, size=11)]]]]),
    ]


P = {"LotteryBalls": dict(csv="lotto.csv", pages=pages, title="Lottery balls: 4,609 draws, no lucky number", style="lottodrum", rows="Ball rows", dims="Game,Rules,Ball_kind,Tens,Weekday,Ball,Sum_band,Odd_text,Set_name",
    about="Every draw of Powerball since February 2010 (2,041) and of Mega Millions since May 2002 (2,568) that the New York State Gaming Commission publishes, one row for each of the six balls. Nothing here helps to win: the draws are independent, and each number has the same chance every time. Some balls lead by chance alone. A test of the white balls agrees: the differences are of the size that luck gives (chi-square divided by its degrees of freedom is 1.11 for Powerball and 0.98 for Mega Millions, where about 1 is expected). The ranges of numbers changed several times, so the number charts use only the draws under today's ranges of the white balls: Powerball from 7 October 2015 (five of 69 and one of 26) and Mega Millions from 31 October 2017 (five of 70 and one of 25). The Mega Ball has gone only to 24 since April 2025, so number 25 cannot catch up. Against chance divides the times drawn by the number expected if all balls were equal. The chance of a jackpot is 1 in 292,201,338 in Powerball and 1 in 290,472,336 in Mega Millions. The second Powerball draw, called Double Play, the multipliers and the prizes are not included.",
    source="Lottery Powerball Winning Numbers: Beginning 2010 and Lottery Mega Millions Winning Numbers: Beginning 2002, New York State Gaming Commission, Open Data NY (data.ny.gov, d6yy-54nr and 5xaw-6ayf), retrieved on 23 December 2026. Prepared: one row for each ball, ranges, tens, sums and odd numbers added.",
    m=["Draws=SUM({T}[Draw_flag])|#,0", "Balls drawn=COUNTROWS({T})|#,0", "Times drawn=COUNTROWS({T})|#,0", "Average sum=CALCULATE(AVERAGE({T}[Sum_white]), KEEPFILTERS({T}[Draw_flag] = 1))|0.0", "Draws with neighbours=DIVIDE(CALCULATE(SUM({T}[Pair]), KEEPFILTERS({T}[Draw_flag] = 1)), SUM({T}[Draw_flag]))|0.0%",
       "Balls that are odd=DIVIDE(CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Odd_flag] = 1)), COUNTROWS({T}))|0.0%",
       "Against chance=DIVIDE(COUNTROWS({T}), CALCULATE(COUNTROWS({T}), REMOVEFILTERS({T}[Number], {T}[Ball], {T}[Tens], {T}[Tens_band], {T}[Odd_flag])) * CALCULATE(DISTINCTCOUNT({T}[Number]), REMOVEFILTERS({T}[Year_text])) / MAX({T}[Range_max]))|0.00",
       "Last drawn=MAX({T}[Date])|yyyy-MM-dd"])}
