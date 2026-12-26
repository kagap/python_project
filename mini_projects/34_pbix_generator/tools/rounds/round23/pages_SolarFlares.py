"""Round 23: solar flares."""
from pages1 import ch

DEEP, HOT, SUN, PALE = "#1C0433", "#E8205C", "#FFC828", "#FFF6AA"
B = "Bahnschrift"
TOP = ["AR 4366, Jan 2026", "AR 3664, May 2024", "AR 2192, Oct 2014", "AR 1515, Jun 2012", "AR 3615, Mar 2024", "AR 3663, May 2024", "AR 0375, Jun 2003", "AR 0656, Aug 2004", "AR 0808, Sep 2005", "AR 1967, Jan 2014"]


def kpi(m, size, color, align="left"):
    return dict(kind="kpi", m=m, size=size, color=color, font=B, label=False, align=align)


def text(t, size, ink, **kw):
    return dict(kind="text", text=t, size=size, ink=ink, font=B, **kw)


def pages(clean):
    return [
        dict(key="giants", tab="Giants", free=[
            [176, 150, 330, 230, kpi("X flares", 128, DEEP)],
            [170, 440, 330, 110, text("Only 0.4% of all flares, but 31%\nof the X-ray energy that all\nflares sent to the satellites.", 14, DEEP, bold=True)],
            [640, 40, 610, 640, dict(kind="map", cell="Flare", m=["Time", "Strength"], series="Power", colors={"X 1 to 5": "#FF9A3C", "X 5 to 10": PALE, "X10 and more": "#FFFFFF"}, filter=["Class", ["X"]], title="Every X flare: strength (1 = X1.0) by year", title_size=12, ink="#FFFFFF", muted="#FFFFFF", ranges=[[1994, 2028], [0, 26]])]]),
        dict(key="cycles", tab="Cycles", free=[
            [120, 170, 1130, 530, dict(ch("areaChart", "Month", "M and X flares in a month", "", series="Star", colors=["Star", {"Sun": DEEP}], labels=False), legend=False, ink=DEEP, muted=DEEP)],
            [330, 110, 220, 60, kpi("M and X flares, cycle 23", 34, "#FFFFFF")], [330, 162, 260, 30, text("M and X flares, August 1996 to 2008", 11, "#FFFFFF")],
            [690, 110, 220, 60, kpi("M and X flares, cycle 24", 34, "#FFFFFF")], [690, 162, 260, 30, text("2008 to 2019", 11, "#FFFFFF")],
            [990, 40, 220, 60, kpi("M and X flares, cycle 25", 34, PALE)], [990, 92, 260, 30, text("since December 2019", 11, PALE)]]),
        dict(key="belts", tab="Belts", free=[
            [120, 110, 860, 590, dict(kind="map", cell="Cell", m=["Quarter", "Latitude"], series="Many", colors={"1 to 4 flares": "#C2389A", "5 to 19 flares": "#FFA53A", "Over 19 flares": "#FFFFFF"}, filter=["Belt", ["North", "South"]], title="C, M and X flares by quarter and degrees from the equator", title_size=12, ink="#FFFFFF", muted="#FFFFFF", ranges=[[1994, 2028], [-42, 42]])],
            [1075, 40, 190, 110, kpi("Middle distance 2010", 66, DEEP)], [1075, 150, 190, 60, text("from the equator\nin 2010", 13, DEEP, bold=True)],
            [1075, 240, 190, 110, kpi("Middle distance 2017", 66, DEEP)], [1075, 350, 190, 60, text("in 2017, at the end\nof the cycle", 13, DEEP, bold=True)]]),
        dict(key="hidden", tab="Hidden", free=[
            [150, 100, 1090, 296, dict(ch("clusteredColumnChart", "Year_no", "B flares", "Weak B flares found in a year", series="Class", filter=["Class", ["B"]], colors=["Class", {"B": DEEP}], years=[1994, 2027], labels=False), title_size=13, legend=False, ink=DEEP, muted=DEEP)],
            [150, 436, 1090, 190, dict(ch("areaChart", "Year_no", "Glow before a flare", "X-ray glow of the Sun just before a flare (median, C1 = 1)", years=[1994, 2027], labels=False), title_size=13, ink="#FFFFFF", muted="#FFFFFF")],
            [160, 634, 1080, 60, text("In a busy year the Sun itself shines brighter than a B flare, so the small ones cannot be seen: 37 in 2024, 2,207 in 2016.", 14, "#FFFFFF", bold=True)]]),
        dict(key="regions", tab="Regions", free=[
            [130, 110, 640, 580, dict(ch("clusteredBarChart", "Region", "M and X flares", "M and X flares by active region, ten busiest", filter=["Region", TOP], colors=["Region", {r: "#FFFFFF" if i else SUN for i, r in enumerate(TOP)}]), title_size=12, ink="#FFFFFF", muted="#FFFFFF")],
            [880, 460, 300, 150, kpi("Most big flares of one region", 100, DEEP, "center")],
            [860, 610, 340, 80, text("big flares in two weeks from one\ngroup of sunspots, early in 2026", 14, DEEP, bold=True, align="center")],
            [900, 110, 330, 130, text("5% of the regions with a number made 54% of the big flares that have one.", 17, "#FFFFFF", bold=True)]]),
    ]


BIG = '{T}[Class] IN {{"M", "X"}}'.replace("{{", "{").replace("}}", "}")
C = lambda n: f'CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({{T}}[Class] IN {{"M", "X"}}), KEEPFILTERS({{T}}[Cycle] = "{n}"))'
MID = lambda y: f'CALCULATE(MEDIANX(FILTER({{T}}, {{T}}[Belt] <> "(none)"), ABS({{T}}[Latitude_deg])), KEEPFILTERS({{T}}[Year_no] = {y}))'
P = {"SolarFlares": dict(csv="flares.csv", pages=pages, title="Solar flares: 82,345 bursts since 1995", style="heat_glow", rows="Flares", dims="Class,Cycle,Year_no,Region,Belt", date="Date",
    about="Every flare of the Sun in the science flare report of the US weather agency NOAA, from 3 January 1995 to 13 December 2026: 82,345 flares, seen by twelve GOES satellites as a jump in the X-ray light of the Sun. The letter is the strength at the peak: A, B, C, M and X, each ten times stronger than the one before; X2 is twice X1. Values differ from old news: NOAA removed an old scaling, so classes before 2017 are about 1.4 times higher than first reported. The flare of 28 October 2003 was X17.2 in the first list and is X24.6 here. Four flares, all of 2001 to 2005, were too strong for the detector, so their true strength is higher. Energy is the X-ray energy per square metre from start to end at the satellite, not all energy of the flare; it is missing for 10,870 flares without an end time. Weak flares are undercounted when the Sun is active, because its steady glow hides them. Positions exist only for a part of the flares and come from telescopes on the ground, from other satellites and since 2017 from the X-ray sensor itself; the page Belts uses flares of class C and higher within 45 degrees of the equator. The number of the active region is missing for 1,161 of the 6,073 M and X flares, among them most of September 2017. Solar cycles start in August 1996, December 2008 and December 2019, the usual dates of the minima. Times are UTC.",
    source="GOES XRS L2 flare report, science quality, version 1-0-1, NOAA National Centers for Environmental Information, https://data.ngdc.noaa.gov/platforms/solar-space-observing-satellites/goes/multi/l2/data/xrsf-l2-flrpt_science/, retrieved on 24 December 2026; licence in the file: these data may be redistributed and used without restriction. Prepared: class letter split off, solar cycle, quarter and band of 2 degrees added, positions of two sources joined.",
    m=['X flares=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Class] = "X"))|#,0', 'M and X flares=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Class] IN {"M", "X"}))|#,0', 'B flares=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Class] = "B"))|#,0', 
       f'M and X flares, cycle 23={C("Cycle 23")}|#,0', f'M and X flares, cycle 24={C("Cycle 24")}|#,0', f'M and X flares, cycle 25={C("Cycle 25 (so far)")}|#,0', 'M and X flares in a month=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Class] IN {"M", "X"})) + 0|#,0', "Time=AVERAGE({T}[Year_pos])|0", "Strength=MAX({T}[Strength_x])|0.0", 
       "Quarter=AVERAGE({T}[Cell_x])|0", "Latitude=AVERAGE({T}[Cell_y])|0", f"Middle distance 2010={MID(2010)}|0\u00b0", f"Middle distance 2017={MID(2017)}|0\u00b0", "Glow before a flare=DIVIDE(MEDIAN({T}[Quiet_glow]), 0.000001)|0.0",
       'Most big flares of one region=MAXX(FILTER(VALUES({T}[Region]), {T}[Region] <> "(not given)"), CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Class] IN {"M", "X"})))|0'])}
