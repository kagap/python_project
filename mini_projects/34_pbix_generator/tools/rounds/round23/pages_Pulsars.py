"""Round 23: the pulsars."""
import pandas as pd
from pages1 import ch

KIND = {"Ordinary": "#46F08A", "Fast: under 30 ms": "#FFE45C", "Magnetar": "#FF7B4A"}
ECHO = {"1 One pulsar": "#C8741A", "2 Two or three": "#FFB347", "3 Four or more": "#FFF1C9"}
TEL = {"FAST, China": "#FFFFFF", "Parkes, Australia": "#4FA8E8", "Arecibo, Puerto Rico": "#F2B84B", "Green Bank, USA": "#6FD6A8", "MeerKAT, South Africa": "#F0787A", "Molonglo, Australia": "#A9C8F5", "Fermi and its targets": "#B58CF0", "Other searches": "#6C849C"}
T = lambda text, size, ink, **k: dict(kind="text", title="", text=text, size=size, ink=ink, card="none", **k)
G = "#46F08A"


def pages(clean):
    d = pd.read_csv(clean / "pulsars.csv", keep_default_na=False, low_memory=False)
    p = d[d.Turn_ms.ne("")].assign(p=lambda q: q.Turn_ms.astype(float)).sort_values("p")
    fast, slow = list(p.Pulsar[:9]), list(p.Pulsar[-9:])
    return [
        dict(key="screen", tab="Screen", free=[
            [50, 110, 920, 554, dict(kind="map", cell="Pulsar", m=["Turn (log)", "Slowing (log)"], series="Kind", title="", ranges=[[-3, 2], [-22.5, -9]], colors=KIND, filter=["On_screen", ["Yes"]], axes=False, legend=False, ink="#8FE8B2", card="none")],
            [1022, 80, 238, 76, dict(kind="kpi", title="", m="Pulsars", size=48, color=G, font="Consolas", align="center", label=False, card="none")],
            [1014, 184, 256, 196, T("Each dot is a dead star that\nspins and sweeps us with a\nbeam, like a lighthouse.\n \nSix in ten of the fast ones\nhave a known partner. Of the\nordinary ones, 1 in 39.", 14, "#1C2626")]]),
        dict(key="rhythm", tab="Rhythm", title="Two rhythms", free=[
            [40, 116, 1200, 316, dict(ch("areaChart", "Period_step", "Pulsars", "", years=[-3, 2], labels=False, filter=["Kind", list(KIND)]), axes=False, legend=False, ink="#1C2626", card="none")],
            [30, 492, 330, 120, dict(kind="kpi", title="", m="Under 30 milliseconds", size=88, color="#FFE9C2", font="Bahnschrift", label=False, card="none")],
            [34, 612, 330, 84, T("pulsars turn in less than\n30 milliseconds", 17, "#FFE9C2", bold=True)],
            [400, 502, 580, 190, T("Every pulsar starts fast and slows down, so most of them\nneed 0.2 to 2 seconds for a turn. The small hump on the left\nis the surprise: old stars that took gas from a partner\nand were wound up again.\n \nThe paper is stretched: each step to the right is a longer turn.", 14, "#FFE9C2")]]),
        dict(key="radar", tab="Radar", free=[
            [57, 52, 620, 620, dict(kind="map", cell="Radar_cell", m=["Sideways (kpc)", "Away from the centre (kpc)"], series="Echo", title="", ranges=[[-15, 15], [-15, 15]], colors=ECHO, filter=["Echo", list(ECHO)], axes=False, legend=False, ink="#FFD08A", card="none")],
            [738, 150, 530, 150, dict(kind="kpi", title="", m="Median distance (light years)", size=130, color="#FFB347", font="Bahnschrift", label=False, card="none")],
            [742, 306, 520, 150, T("light years. The Sun is in the middle of the tube and the centre of\nthe Milky Way is below it. Each ring is 16,300 light years wide.\nWe see the near side of the galaxy best: far pulsars are too faint.", 14.5, "#F1E3C6")],
            [742, 470, 250, 220, T("Dim dot: one pulsar\nBrighter: two or three\nWhite: four or more\n \nA dot is a square of 820 light\nyears. Most distances are\nestimates from a model.", 13.5, "#D8B679")]]),
        dict(key="finds", tab="Finds", title="A photograph of the finds", free=[
            [66, 64, 874, 524, dict(ch("columnChart", "Found_year", "Pulsars", "Pulsars by the year of the paper that announced them", series="Telescope", colors=["Telescope", TEL], years=[1967, 2027], labels=False), ink="#CFE6FA", card="none", title_size=13)]]),
        dict(key="records", tab="Records", free=[
            [38, 404, 440, 280, dict(kind="rank", cols=["Pulsar"], m=["Turns a second", "Year found"], bar="Turns a second", title="", filter=["Pulsar", fast], size=13, ink="#1C2626", card="none")],
            [534, 404, 440, 280, dict(kind="rank", cols=["Pulsar"], m=["Seconds for a turn", "Year found"], bar="Seconds for a turn", title="", filter=["Pulsar", slow], size=13, ink="#1C2626", card="none")],
            [1012, 40, 256, 420, T("While the slowest pulsar\nturns once, the fastest\nturns 54,361 times.\n \nEight of the nine slowest\nwere announced in 2021\nor later: a slow tick is\neasy to miss in a short look.", 16, "#F1EBD6")]]),
    ]


A = lambda c: f"AVERAGE({{T}}[{c}])"
P = {"Pulsars": dict(csv="pulsars.csv", pages=pages, title="Pulsars: 4,503 dead stars that keep time", style="oscilloscope", rows="Sum rows", dims="Pulsar,Kind,Telescope,Home,Partner,Found_year,On_screen,Echo",
    about="", source="", m=["Pulsars=COUNTROWS({T})|#,0", 'Under 30 milliseconds=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Kind] = "Fast: under 30 ms"))|#,0', f"Turn (log)={A('Log_period')}|0.00", f"Slowing (log)={A('Log_slowing')}|0.00", f"Sideways (kpc)={A('Radar_x')}|0.0", f"Away from the centre (kpc)={A('Radar_y')}|0.0",
       "Median distance (light years)=ROUND(MEDIAN({T}[Light_years]), -2)|#,0", "Turns a second=MAX({T}[Turns_per_s])|0.0", "Seconds for a turn=MAX({T}[Turn_ms]) / 1000|0.0", "Year found=MIN({T}[Found_year])|0", "Median age (years)=MEDIAN({T}[Age_years])|#,0", "Median field (billion gauss)=MEDIAN({T}[Field_bn_gauss])|#,0"])}
P["Pulsars"]["about"] = ("What is counted: the 4,503 pulsars of version 2.9.0 of the ATNF Pulsar Catalogue, with finds since 1968. A pulsar is the core of a dead star, a neutron star, that spins and sends out a beam. The list holds what telescopes have found, not what is out there: near and bright pulsars are found first. "
    "Screen: 2,898 pulsars where both the turn and a positive slowing down are measured. The dashed lines show the age that follows from these two numbers; it is a rough guide, not a birthday. Both axes grow by factors of ten. "
    "Fast means a turn in under 30 milliseconds (868 pulsars, 534 of them with a known partner). Magnetar means the types AXP or SGR of the catalogue (25). Ordinary is all the rest with a known turn (3,547, 90 with a known partner). For 63 no turn is given. "
    "Rhythm: 4,440 pulsars in steps of a tenth on the logarithm of the turn. Radar: 4,175 of the 4,429 pulsars with a distance lie on the screen, within 15 kiloparsecs as seen from above; the median uses all 4,429. Most distances come from a model of the gas between the stars and can be wrong by a lot. "
    "Finds: the year is the year of the paper in the reference of the name, not the night of the discovery, and 2026 is not complete. The telescope comes from the first survey in the list of the catalogue; Fermi and its targets means pulsars found by the Fermi satellite or by radio telescopes at places where it saw gamma rays, and Other searches holds small and mixed searches. "
    "Records: the fastest is J1748-2446ad with 716.36 turns a second, the slowest J0901-4046 with 75.89 seconds for a turn.")
P["Pulsars"]["source"] = ("ATNF Pulsar Catalogue, version 2.9.0, CSIRO Australia Telescope National Facility, https://www.atnf.csiro.au/research/pulsar/psrcat/, retrieved on 24 December 2026. The public catalogue names no data licence and asks users to cite: Manchester, R. N., Hobbs, G. B., Teoh, A. and Hobbs, M., Astron. J., 129, 1993-2006 (2005). "
    "Prepared: one query for all pulsars, positions in the galaxy moved so that the Sun is in the middle, logarithms, groups by kind and by telescope added.")
