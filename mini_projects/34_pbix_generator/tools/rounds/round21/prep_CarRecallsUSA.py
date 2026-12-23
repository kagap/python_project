"""Round 21: the clean table of the vehicle recalls in the USA, and a car drawn from one dot per million vehicles. python -I prep_CarRecallsUSA.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "CarRecallsUSA", Path(sys.argv[2])
c = pd.read_csv(RAW / "campaigns.csv", keep_default_na=False, dtype=str)
c = c[c.recall_type == "Vehicle"].reset_index(drop=True)          # one row is one campaign; tires, child seats and loose equipment are left out
assert c.nhtsa_id.is_unique
SYS = {"Air bags": ["AIR BAGS"], "Seats and belts": ["SEAT BELTS", "SEATS", "CHILD SEAT"], "Brakes": ["SERVICE BRAKES, HYDRAULIC", "SERVICE BRAKES, AIR", "SERVICE BRAKES", "SERVICE BRAKES, ELECTRIC", "PARKING BRAKE", "ELECTRONIC STABILITY CONTROL (ESC)", "ELECTRONIC STABILITY CONTROL", "TRACTION CONTROL SYSTEM", "SERVICE BRAKES, HYDRAULIC; AUTOHOLD BRAKE SYSTEM/BRAKE HOLD"],
       "Engine and speed control": ["ENGINE AND ENGINE COOLING", "ENGINE", "VEHICLE SPEED CONTROL", "HYBRID PROPULSION SYSTEM"], "Fuel system": ["FUEL SYSTEM, GASOLINE", "FUEL SYSTEM, DIESEL", "FUEL SYSTEM, OTHER", "FUEL/PROPULSION SYSTEM"], "Electrical system": ["ELECTRICAL SYSTEM", "COMMUNICATION"], "Power train": ["POWER TRAIN"],
       "Steering": ["STEERING"], "Suspension, wheels, tires": ["SUSPENSION", "WHEELS", "TIRES"], "Body, doors, latches": ["STRUCTURE", "LATCHES/LOCKS/LINKAGES"], "Lights, windows, cameras": ["VISIBILITY", "VISIBILITY/WIPER", "EXTERIOR LIGHTING", "INTERIOR LIGHTING", "BACK OVER PREVENTION", "FORWARD COLLISION AVOIDANCE", "LANE DEPARTURE"],
       "Other equipment": ["EQUIPMENT", "EQUIPMENT ADAPTIVE/MOBILITY", "TRAILER HITCHES", "UNKNOWN OR OTHER", "OTHER"]}
sysof = {x: k for k, v in SYS.items() for x in v}
MAKER = (("Ford Motor Co", "Ford"), ("General Motors", "General Motors"), ("Chrysler (FCA", "Chrysler (FCA)"), ("Honda (American", "Honda"), ("Toyota Motor", "Toyota"), ("Nissan North", "Nissan"), ("Volkswagen Group", "Volkswagen"), ("Hyundai Motor America", "Hyundai"), ("Kia America", "Kia"), ("BMW of North", "BMW"), ("Subaru of America", "Subaru"), ("Tesla", "Tesla"),
         ("Mercedes-Benz USA", "Mercedes-Benz"), ("Mazda", "Mazda"), ("Mitsubishi Motors North", "Mitsubishi"), ("Volvo Car", "Volvo Cars"), ("Harley-Davidson", "Harley-Davidson"), ("Daimler Trucks", "Daimler Trucks"), ("Forest River", "Forest River"), ("Porsche Cars", "Porsche"), ("Jaguar Land Rover", "Jaguar Land Rover"), ("PACCAR", "PACCAR"), ("Rivian", "Rivian"))
y = c.report_received_date.str[:4].astype(int)
u = c.potentially_affected.astype(int)
fix, text = c.corrective_action.str.lower(), (c.subject + " " + c.defect_summary + " " + c.consequence_summary).str.lower()
rate = pd.to_numeric(c.completion_rate, errors="coerce")
print("rates over 100", (rate > 100).sum())
rate = rate.where(rate.between(0, 100) & y.between(2015, 2024) & u.gt(0))
bomb = c.component.eq("AIR BAGS") & text.str.contains("inflator") & text.str.contains("ruptur|explo") & y.ge(2008)
sub = c.subject.str.strip().map(lambda s: s)
SHORT = {"81V008000": "Gear lever may slip from Park to Reverse", "96V071000": "Ignition switch may short-circuit", "71V235000": "Engine mounts may break", "81V025000": "Bolts of the rear axle may break", "09V399000": "Cruise control switch may overheat", "05V388000": "Cruise control switch may overheat", "07V336000": "Cruise control switch may overheat",
         "09V388000": "Floor mat may trap the gas pedal", "72V160000": "Flaws in the pins of the shoulder belts", "73V013000": "Gravel may get into the front of the car", "95V103001": "Seat belt buckle button may break", "95V103002": "Seat belt buckle button may break", "84V149000": "Axle shaft and wheel may come off", "69V031000": "Carburetor cam may break and jam the throttle", "72V256000": "Windshield wiper arm may work loose", "04V129000": "Tailgate cables may break", "87V139000": "Fuel line coupling may not hold"}
t = pd.DataFrame({"Part": "Recall", "Recall_no": c.nhtsa_id, "Received": c.report_received_date.str[:10], "Year_no": y, "Decade": (y // 10 * 10).astype(str) + "s", "Maker": c.manufacturer.map(lambda s: next((v for k, v in MAKER if s.startswith(k)), "Another maker")), "Company": c.manufacturer, "System": c.component.map(sysof),
                  "Problem": [SHORT.get(i, s) for i, s in zip(c.nhtsa_id, sub)], "Vehicles_n": u, "Size_band": pd.cut(u, [-1, 99, 999, 9999, 99999, 999999, 1e9], labels=["1 Under 100", "2 100 to 999", "3 1,000 to 9,999", "4 10,000 to 99,999", "5 100,000 to 999,999", "6 A million or more"]).astype(object),
                  "Software": fix.str.contains("software").map({True: "Fixed with software", False: "Fixed another way"}), "Over_the_air": (fix.str.contains(r"over-the-air|over the air|\bota\b") & y.ge(2010)).map({True: "Yes", False: "No"}), "Park_outside": c.fire_risk_when_parked, "Do_not_drive": c.do_not_drive,
                  "Inflator": bomb.map({True: "Exploding inflators", False: "Another problem"}), "Rate": rate, "Fixed_n": (rate * u / 100).round(1), "Rated_n": u.where(rate.notna())})
assert t.System.notna().all(), c.component[t.System.isna()].unique()


def inside(px, py, poly):
    r = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1:
            r = not r
    return r


# the car looks to the right; 100 wide, the wheels are circles
BODY = [(2, 8), (1, 20), (4, 24), (17, 26), (29, 38), (35, 40.5), (57, 40.5), (62, 38.5), (74, 26.5), (92, 23), (98, 18), (99, 8)]
WHEELS = ((21, 7.5), (79, 7.5))
R = 7.0
AT = {"Air bags": (65, 27), "Seats and belts": (47, 28), "Brakes": None, "Engine and speed control": (87, 18), "Fuel system": (10, 14), "Electrical system": (70, 19), "Power train": (50, 9), "Steering": (66, 12), "Suspension, wheels, tires": None, "Body, doors, latches": (38, 18), "Lights, windows, cameras": None, "Other equipment": (8, 23)}


def cost(s, x, y):
    r = min(((x - a) ** 2 + (y - b) ** 2) ** 0.5 for a, b in WHEELS)
    if s == "Brakes":
        return r * 1.0 + (0 if r <= R else 25)
    if s == "Suspension, wheels, tires":
        return abs(r - R) * 1.6 + (0 if r <= R + 3 else 12)
    if s == "Lights, windows, cameras":                                  # the roof line, the windows and both ends of the car
        return min(abs(y - 38.5) * 0.9 + abs(x - 45) * 0.2, abs(x - 98) + abs(y - 19), abs(x - 2) + abs(y - 19)) + (15 if r <= R else 0)
    a, b = AT[s]
    return ((x - a) ** 2 + 1.3 * (y - b) ** 2) ** 0.5 + (30 if r <= R else 0)


want = (t.groupby("System").Vehicles_n.sum() / 1e6).round().astype(int)
N = int(want.sum())


def cells(step):
    out = []
    for j in range(int(45 / step) + 1):
        for i in range(int(102 / step) + 1):
            x, yy = i * step + (step / 2 if j % 2 else 0), j * step * 0.87
            if any((x - a) ** 2 + (yy - b) ** 2 <= R * R for a, b in WHEELS) or (inside(x, yy, BODY) and all((x - a) ** 2 + (yy - b) ** 2 > (R + 1.3) ** 2 for a, b in WHEELS)):
                out.append((round(x, 2), round(yy, 2)))
    return out


step = 3.0
while len(cells(step)) < N:
    step -= 0.002
pts = cells(step)
pts = sorted(pts, key=lambda p: p[0])[len(pts) - N:] if len(pts) > N else pts
names = [s for s in want.index for _ in range(want[s])]
C = {s: [cost(s, *p) for p in pts] for s in want.index}
free, got = set(range(N)), [None] * N
for s in ("Brakes", "Suspension, wheels, tires", "Air bags", "Engine and speed control", "Fuel system", "Seats and belts", "Power train", "Steering", "Electrical system", "Lights, windows, cameras", "Body, doors, latches", "Other equipment"):
    for k in sorted(free, key=lambda k: C[s][k])[:want[s]]:
        got[k] = s
        free.discard(k)
better = True
while better:                                                            # swap two dots as long as the picture gets better
    better = False
    for a in range(N):
        for b in range(a + 1, N):
            if got[a] != got[b] and C[got[a]][b] + C[got[b]][a] < C[got[a]][a] + C[got[b]][b] - 1e-9:
                got[a], got[b], better = got[b], got[a], True
dots = pd.DataFrame({"Part": "Dot", "Dot": [f"Dot {i + 1}" for i in range(N)], "Dot_x": [p[0] for p in pts], "Dot_y": [p[1] for p in pts], "System": got})
assert dots.System.value_counts().to_dict() == want.to_dict()
out = pd.concat([t, dots])
for k in out.columns:
    if out[k].dtype == object or str(out[k].dtype) in ("str", "string"):
        out[k] = out[k].fillna("(dot)")
for k in ("Year_no", "Vehicles_n", "Rated_n"):
    out[k] = out[k].astype("Int64")
out["Received"] = out.Received.where(out.Part.ne("Dot"), "")          # a date column takes no text
out.to_csv(CLEAN / "carrecalls.csv", index=False)
print(len(out), N, round(step, 3), want.to_dict())
print(t.Vehicles_n.sum(), t.Vehicles_n.median(), t.Size_band.value_counts().sort_index().to_dict(), t.groupby("Size_band").Vehicles_n.sum().to_dict())
b = t[t.Inflator.str.startswith("Ex")]
print("inflators", len(b), b.Vehicles_n.sum(), b.groupby("Year_no").Vehicles_n.agg(["size", "sum"]).T.to_string(), b.Maker.value_counts().head(12).to_dict())
print(b.nlargest(12, "Vehicles_n")[["Year_no", "Maker", "Problem", "Vehicles_n", "Rate"]].to_string())
g = t[t.Rate.notna()]
for k in ("System", "Maker", "Size_band", "Inflator", "Software", "Year_no"):
    q = g.groupby(k).agg(n=("Rate", "size"), med=("Rate", "median"), f=("Fixed_n", "sum"), r=("Rated_n", "sum")); q["w"] = q.f / q.r; print(q.sort_values("w").to_string())
print("all", g.Fixed_n.sum() / g.Rated_n.sum(), g.Rated_n.sum(), g.Fixed_n.sum())
m = t.groupby("Maker").agg(n=("Vehicles_n", "size"), u=("Vehicles_n", "sum")).sort_values("u"); print(m.tail(16))
print(t[t.Year_no.ge(2016)].pivot_table(index="Maker", columns="Year_no", values="Recall_no", aggfunc="count").loc[["Ford", "General Motors", "Chrysler (FCA)", "Tesla", "Forest River", "BMW", "Volkswagen", "Mercedes-Benz"]])
print(t.nlargest(20, "Vehicles_n")[["Recall_no", "Year_no", "Maker", "Problem", "Vehicles_n"]].to_string())
