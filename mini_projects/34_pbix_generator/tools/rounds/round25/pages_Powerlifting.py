"""Round 25: powerlifting again, in a raw gym (data and measures of round 18)."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / r) for r in ("round18",)]
import pages1
from pages1 import ch

RED, BLUE, YELLOW, GREEN, CHALK = "#CE1F2B", "#1D56B5", "#F0B414", "#1C8A48", "#F3F0E8"
DARK, FONT = dict(ink="#1B1B1D", muted="#2B2A28"), "Segoe UI Semibold"
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)
WTS = ["1 Up to 60 kg", "2 60 to 70 kg", "3 70 to 80 kg", "4 80 to 90 kg", "5 90 to 100 kg", "6 100 to 110 kg", "7 110 to 125 kg", "8 Over 125 kg"]
kg = lambda m: dict(kind="kpi", m=m, size=36, color=CHALK, align="center", label=False)
best = lambda sex: dict(kind="rank", cols=["Lifter"], m=["Best total (kg)", "Best score (Dots)"], bar="Best total (kg)", title=f"{sex}: the biggest totals, raw", filter=["Sex", [sex]], size=11)


def pages(clean):
    return [
        dict(key="starts", tab="Starts", title="Four million starts", free=[
            [212, 268, 860, 372, dict(ch("columnChart", "Year", "Starts", "Starts in competitions by year, 2026 not complete", years=[1980, 2026], full=True, labels=False), title_size=13)],
            [24, 446, 180, 90, dict(kind="kpi", m="Lifters", size=32, color=YELLOW, label_size=13)],
            [24, 545, 180, 90, txt("A start is one lifter\nin one competition\nand division.", 12)]]),
        dict(key="women", tab="Women", title="Women under the bar", free=[
            [566, 208, 680, 262, dict(ch("lineChart", "Year", "Share of women", "Share of women among the starts, by year", years=[1980, 2026], labels=False), title_size=13, **DARK)],
            [566, 476, 370, 84, txt("In 2014 the starts of women in the USA\nrose from 5,612 to 25,658. Part of the jump\nmay be better records.", 13, **DARK)]]),
        dict(key="lifts", tab="Three lifts", title="Three lifts", free=[
            [170, 132, 120, 54, kg("Average squat (kg)")], [580, 132, 120, 54, kg("Average bench press (kg)")], [990, 132, 120, 54, kg("Average deadlift (kg)")],
            [450, 394, 640, 248, dict(ch("lineChart", "Weight_band", "Kilos lifted for each kilo of body", "Kilos lifted for each kilo of body, by body weight", series="Sex", filter=["Weight_band", WTS], also=["Sex", ["Men", "Women"]], colors=["Sex", {"Men": YELLOW, "Women": "#F08A7E"}]), title_size=13)],
            [182, 568, 250, 72, txt("Men of 60 to 70 kg lift 6.5 times\ntheir weight, men over 125 kg\n4.7 times.", 12)]]),
        dict(key="raw", tab="Raw", title="Out of the suit", free=[
            [36, 226, 1000, 412, dict(ch("hundredPercentStackedColumnChart", "Year", "Starts", "Share of the starts by equipment", series="Equipment", years=[1980, 2026], labels=False, colors=["Equipment", {"Raw": RED, "Knee wraps": YELLOW, "Suit (single-ply)": BLUE, "Suit (multi-ply)": "#17181A"}]), title_size=13, **DARK)],
            [1056, 462, 206, 90, txt("1995: under 1% lifted raw,\nwithout a supportive suit.\n2025: 64%.", 12, bold=True, **DARK)]]),
        dict(key="strongest", tab="Strongest", title="The strongest, without a suit", free=[
            [262, 250, 370, 390, best("Men")], [650, 250, 370, 390, best("Women")]]),
    ]


P = {"Powerlifting": dict(pages1.P["Powerlifting"], pages=pages, style="chalk_iron")}
