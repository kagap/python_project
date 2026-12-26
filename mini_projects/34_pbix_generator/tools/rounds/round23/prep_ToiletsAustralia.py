"""Round 23: the clean table of the toilets of Australia. python -I prep_ToiletsAustralia.py RAW_DIR CLEAN_DIR"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

RAW, CLEAN = Path(sys.argv[1]) / "ToiletsAustralia", Path(sys.argv[2])
SHORT = {"New South Wales": "New South Wales", "Victoria": "Victoria", "Queensland": "Queensland", "South Australia": "South Australia", "Western Australia": "Western Australia", "Tasmania": "Tasmania", "Northern Territory": "Northern Territory", "Australian Capital Territory": "Canberra (ACT)", "Jervis Bay Territory": "New South Wales"}


def states():
    b = (RAW / "ne/ne_50m_admin_1_states_provinces.dbf").read_bytes()
    n, head, size = struct.unpack("<IHH", b[4:12])
    cols, p, o = {}, 32, 1
    while b[p] != 13:
        cols[b[p:p + 11].split(b"\0")[0].decode()] = (o, b[p + 16]); o += b[p + 16]; p += 32
    val = lambda i, c: b[head + i * size + cols[c][0]:][:cols[c][1]].decode("utf8").strip("\0 ")
    s, p, out = (RAW / "ne/ne_50m_admin_1_states_provinces.shp").read_bytes(), 100, {}
    for i in range(n):
        ln = struct.unpack(">I", s[p + 4:p + 8])[0] * 2
        if val(i, "iso_a2") == "AU" and val(i, "name") in SHORT:
            q = p + 8
            np_, npt = struct.unpack("<II", s[q + 36:q + 44])
            part = list(struct.unpack(f"<{np_}I", s[q + 44:q + 44 + 4 * np_])) + [npt]
            xy = np.frombuffer(s, "<f8", npt * 2, q + 44 + 4 * np_).reshape(-1, 2)
            out.setdefault(SHORT[val(i, "name")], []).extend(xy[a:z] for a, z in zip(part, part[1:]))
        p += 8 + ln
    return out


def inside(rings, x, y):
    r = np.zeros(len(x), bool)
    for g in rings:
        for (x1, y1), (x2, y2) in zip(g[:-1], g[1:]):
            if y1 != y2:
                r ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    return r


def ball(lon, lat):
    a, b = np.radians(lon), np.radians(lat)
    return np.c_[np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)] * 6371.0


arc = lambda c: 2 * 6371.0 * np.arcsin(np.minimum(1, c / 2 / 6371.0))
n1, n2 = np.radians([-18.0, -36.0])                             # Albers equal area, so that every square of the map has the same size
N = (np.sin(n1) + np.sin(n2)) / 2
C = np.cos(n1) ** 2 + 2 * N * np.sin(n1)
rho = lambda la: np.sqrt(C - 2 * N * np.sin(la)) / N


def albers(lon, lat):
    t, r = N * np.radians(np.asarray(lon) - 134), rho(np.radians(np.asarray(lat)))
    return 6371 * r * np.sin(t), 6371 * (rho(np.radians(-27.0)) - r * np.cos(t))


def back(x, y):
    X, Y = x / 6371, rho(np.radians(-27.0)) - y / 6371
    r, t = -np.hypot(X, Y), np.arctan2(-X, -Y)
    return 134 + np.degrees(t / N), np.degrees(np.arcsin((C - (r * N) ** 2) / 2 / N))


ST = states()
e = json.loads((RAW / "osm.csv").read_text(encoding="utf8"))["elements"]
T = [x["tags"] for x in e]
g = lambda k: pd.Series([t.get(k, "") for t in T])
d = pd.DataFrame({"lon": [x.get("lon", x.get("center", {}).get("lon")) for x in e], "lat": [x.get("lat", x.get("center", {}).get("lat")) for x in e], "access": g("access"), "fee": g("fee"), "wc": g("wheelchair"), "wc2": g("toilets:wheelchair"), "baby": g("changing_table"), "disp": g("toilets:disposal")})
print("all", len(d), "without position", d.lon.isna().sum())
OPEN = {"": "Not stated", "yes": "Open to all", "permissive": "Open to all", "customers": "For customers"}
print("left out", d[~d.access.isin(list(OPEN))].access.value_counts().to_dict())
d = d[d.access.isin(list(OPEN))].reset_index(drop=True)
d["State"] = ""
for s, r in ST.items():
    d.loc[d.State.eq("") & inside(r, d.lon.values, d.lat.values), "State"] = s
v = np.concatenate([np.concatenate(r) for r in ST.values()]); vs = np.concatenate([[s] * sum(map(len, r)) for s, r in ST.items()])
c, i = cKDTree(ball(*v.T)).query(ball(d.lon, d.lat))
o = d.State.eq("")
print("nearest coast used", (o & (c < 100)).sum(), "far islands left out", (o & (c >= 100)).sum())
d.loc[o, "State"] = np.where(c < 100, vs[i], "far")[o]
d = d[d.State.ne("far")].reset_index(drop=True)
b = ball(d.lon, d.lat); tree = cKDTree(b)
near = np.full(len(d), np.nan); k = 2
while np.isnan(near).any():                                  # the next toilet at another place: over 100 metres away
    k *= 4; m = np.isnan(near)
    q = tree.query(b[m], k=min(k, len(d)))[0]
    q[q < .1] = np.inf; q = q.min(1); near[m] = np.where(np.isfinite(q), q, np.nan)
d["km"] = arc(near)
YN = lambda s, half: s.map({"yes": "1 Yes", "designated": "1 Yes", "room": "1 Yes", "limited": half, "no": "3 No"}).fillna("Not stated")
B = [0, 1, 5, 20, 50, 1e9]; BN = ["1 Under 1 km", "2 1 to 5 km", "3 5 to 20 km", "4 20 to 50 km", "5 Over 50 km"]
t = pd.DataFrame({"Part": "Toilet", "State": d.State, "Access": d.access.map(OPEN), "Payment": d.fee.map({"no": "Free", "yes": "Paid"}).fillna("Not stated"), "Wheelchair": YN(d.wc, "2 Partly"), "Baby_table": YN(d.baby, "2 Partly"),
                  "System": np.select([d.disp.eq("flush"), d.disp.eq("pitlatrine"), d.disp.ne("")], ["Flush", "Pit", "Other"], "Not stated"), "Next_toilet": pd.cut(d.km, B, labels=BN, right=False).astype(str), "Km_next": d.km.round(3), "Lon": d.lon.round(4), "Lat": d.lat.round(4)})
KM = 60
x, y = albers(d.lon, d.lat)
have = pd.Series(1, pd.MultiIndex.from_arrays([np.floor(x / KM).astype(int), np.floor(y / KM).astype(int)])).groupby(level=[0, 1]).sum()
gx, gy = (q.ravel() for q in np.meshgrid(range(-40, 40), range(-40, 40)))
lo, la = back((gx + .5) * KM, (gy + .5) * KM)
land = np.zeros(len(gx), bool); own = np.array([""] * len(gx), object)
for s, r in ST.items():
    q = inside(r, lo, la); land |= q; own[q] = s
sq = pd.DataFrame({"gx": gx, "gy": gy, "State": own, "n": [int(have.get(k, 0)) for k in zip(gx, gy)]})
print("coast squares with toilets but centre at sea", (~land & (sq.n > 0)).sum(), sq.n[~land].sum())
home = pd.Series(d.State.values, pd.MultiIndex.from_arrays([np.floor(x / KM).astype(int), np.floor(y / KM).astype(int)])).groupby(level=[0, 1]).agg(lambda q: q.mode()[0])
sq["State"] = [s or home.get(k, "") for s, k in zip(sq.State, zip(sq.gx, sq.gy))]
sq = sq[land | (sq.n > 0)]                                   # a square of the coast counts when its centre is on land or a toilet is in it
cell = pd.DataFrame({"Part": "Square", "State": sq.State, "Square": [f"Square {a}, {b}" for a, b in zip(sq.gx, sq.gy)], "East": (sq.gx + .5) * KM, "North": (sq.gy + .5) * KM, "In_square": sq.n, "Square_band": np.select([sq.n == 0, sq.n < 5, sq.n < 50], ["1 No toilet", "2 One to 4", "3 5 to 49"], "4 50 or more")})
# the point of the mainland that is farthest from a mapped toilet, on a grid of 5 km
hx, hy = (q.ravel() for q in np.meshgrid(np.arange(-2300, 2300, 5.0), np.arange(-2000, 2000, 5.0)))
lo, la = back(hx, hy)
km = arc(tree.query(ball(lo, la))[0])
far = np.argsort(-km)
ok = np.zeros(len(far), bool); own = np.array([""] * len(far), object)
for s, r in ST.items():
    q = inside(r, lo[far], la[far]); ok |= q; own[q] = s
f = far[ok]; s_ = own[ok]
print("pole", km[f[0]], lo[f[0]], la[f[0]], s_[0]); [print("  best in", s, km[f[s_ == s][0]].round(1), lo[f[s_ == s][0]].round(2), la[f[s_ == s][0]].round(2)) for s in set(s_)]
pole = pd.DataFrame([{"Part": "Farthest point", "State": s, "Km_far": round(float(km[f[s_ == s][0]]), 1), "Lon": round(float(lo[f[s_ == s][0]]), 2), "Lat": round(float(la[f[s_ == s][0]]), 2)} for s in ST])
print(pole.to_string())
out = pd.concat([t, cell, pole])
for c in ("State", "Access", "Payment", "Wheelchair", "Baby_table", "System", "Next_toilet", "Square", "Square_band"):
    out[c] = out[c].fillna("(all)")
out["In_square"] = out.In_square.astype("Int64")
out.to_csv(CLEAN / "ToiletsAustralia.csv", index=False)
print(len(t), len(cell), cell.Square_band.value_counts().to_dict())
for c in ("State", "Access", "Payment", "Wheelchair", "Baby_table", "System", "Next_toilet"):
    print(t[c].value_counts().to_dict())
for c in ("Payment", "Wheelchair", "Baby_table", "System"):
    print(pd.crosstab(t.State, t[c]).to_string())
print(t.groupby("State").Km_next.describe().to_string()); print(t.nlargest(8, "Km_next").to_string())
print(cell.groupby("State").In_square.agg(["size", lambda q: (q == 0).mean()]))
