"""Round 25: the trees of Paris again, in cut paper (data, measures and texts of round 17)."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / r) for r in ("round18",)]
import ast
from pages1 import ch

# round17/gen.py starts from the command line, so only its dict P is read
SRC = ast.parse((Path(__file__).resolve().parents[1] / "round17" / "gen.py").read_text(encoding="utf-8"))
ns = {}
for q in SRC.body:
    if isinstance(q, ast.FunctionDef) and q.name in ("ratio", "share_all") or isinstance(q, ast.Assign) and getattr(q.targets[0], "id", "") == "P":
        exec(compile(ast.Module([q], []), "round17", "exec"), ns)
old = ns["P"]["ParisTrees"]

COBALT, GREEN, CORAL, LEMON, BLACK, STONE = "#1F48B8", "#1E8548", "#DB4632", "#F2BC0C", "#17161A", "#BDB7A9"
KIND = {"Plane": COBALT, "Horse chestnut": CORAL, "Lime": LEMON, "Maple": GREEN, "Pagoda tree": BLACK}
MORE = ["Cherry and plum", "Oak", "Ash", "Hackberry", "Pine", "Pear", "Hornbeam", "Turkish hazel"]
TALL = ["Poplar", "Plane", "Horse chestnut", "Black locust", "Lime", "Pagoda tree", "Pine", "Maple", "Elm", "Hackberry", "Turkish hazel", "Oak", "Ash", "Yew", "Honey locust", "Hornbeam", "Pear", "Cherry and plum", "Apple"]   # all kinds with over 2,000 trees
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)
on = dict(ink="#FFFFFF", muted="#FFFFFF")


def nth(i):
    return f"{i}{'st' if i == 1 else 'nd' if i == 2 else 'rd' if i == 3 else 'th'} district"


def pages(clean):
    kinds, cities = list(KIND) + MORE, [nth(i) for i in range(1, 21)]
    return [
        dict(key="paris", tab="Paris", title="Paris, leaf by leaf", free=[
            [196, 14, 880, 592, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Main_tree", title="", ranges=[[2.215, 2.475], [48.805, 48.915]], colors=dict(KIND, **{"Another tree": STONE}), axes=False, legend=False)],
            [905, 196, 130, 64, dict(kind="kpi", m="Trees", size=24, color=BLACK, label_size=12)],
            [905, 536, 245, 70, txt("A dot is a block of about 200 metres,\nin the colour of its most common tree.", 11)]]),
        dict(key="kinds", tab="Kinds", title="One tree in five is a plane", free=[
            [820, 112, 430, 486, dict(ch("clusteredBarChart", "Tree", "Trees", "The 13 most common kinds, trees", filter=["Tree", kinds], units=1, colors=["Tree", dict({k: STONE for k in MORE}, **KIND)]), title_size=13)],
            [36, 92, 760, 28, txt("The bigger the leaf, the more trees: its area is the number of all trees of the kind.", 12)]]),
        dict(key="districts", tab="Districts", title="Plane or chestnut?", free=[
            [30, 76, 590, 530, dict(ch("clusteredBarChart", "District", ["Share of plane trees", "Share of horse chestnuts"], "Share of the trees of the 20 districts", filter=["District", cities], sort=["m", "Share of plane trees", "Descending"]))]]),
        dict(key="height", tab="Height", title="Poplars reach highest", free=[
            [340, 92, 500, 512, dict(ch("clusteredBarChart", "Tree", "Average height (m)", "Average height in metres, all kinds with over 2,000 trees", filter=["Tree", TALL], colors=["Tree", dict({t: STONE for t in TALL}, Poplar=GREEN, Plane=COBALT)]), title_size=12)],
            [862, 216, 390, 268, dict(ch("clusteredColumnChart", "Height_band", "Trees", "Trees by height", filter=["Height_band", ["1 Up to 5 m", "2 6 to 10 m", "3 11 to 15 m", "4 16 to 20 m", "5 21 to 25 m", "6 Over 25 m"]], units=1), title_size=12)],
            [862, 504, 380, 90, txt("Of all measured trees, 1,095 are\nover 25 metres: one in 183.", 15, bold=True)]]),
        dict(key="giants", tab="Giants", title="181 trees with a title", free=[
            [24, 384, 450, 212, dict(ch("clusteredBarChart", "Tree", "Remarkable trees", "Remarkable trees by kind", filter=["Remarkable", ["Yes"]], also=["Tree", ["Plane", "Beech", "Oak", "Horse chestnut", "Ginkgo", "Cedar", "Sequoia"]], units=1, colors=["Tree", {t: LEMON for t in ["Plane", "Beech", "Oak", "Horse chestnut", "Ginkgo", "Cedar", "Sequoia"]}]), **on)],
            [532, 84, 715, 514, dict(kind="rank", cols=["Tree", "District", "Address"], m=["Widest girth (cm)", "Tallest (m)"], bar="Widest girth (cm)", title="The trees the city calls remarkable, by girth", filter=["Remarkable", ["Yes"]], size=11)]]),
    ]


CHESTNUT = 'Share of horse chestnuts=DIVIDE(CALCULATE(SUM({T}[Trees_count]), {T}[Tree] = "Horse chestnut"), SUM({T}[Trees_count]))|0.0%'
P = {"ParisTrees": dict(old, pages=pages, style="herbier", m=old["m"] + [CHESTNUT])}
