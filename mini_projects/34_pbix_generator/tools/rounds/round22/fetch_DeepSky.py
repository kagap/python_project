"""Round 22: Galaxy Zoo votes and the spectra of the Sloan Digital Sky Survey, data release 18. python fetch_DeepSky.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "DeepSky"
RAW.mkdir(parents=True, exist_ok=True)
U = "https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch?"
ZOO = """SELECT z.specobjid, z.ra, z.dec, z.nvote, z.p_el, z.p_cw, z.p_acw, z.p_edge, z.p_dk, z.p_mg, z.spiral, z.elliptical, s.z as redshift, s.zWarning as warning, s.class,
p.modelMag_u - p.extinction_u as u, p.modelMag_g - p.extinction_g as g, p.modelMag_r - p.extinction_r as r
FROM zooSpec z LEFT JOIN SpecObjAll s ON s.specobjid = z.specobjid LEFT JOIN PhotoObjAll p ON p.objid = s.bestobjid WHERE z.ra >= {} AND z.ra < {}"""
FLAGS = """t01_smooth_or_features_a01_smooth t01_smooth_or_features_a02_features_or_disk t02_edgeon_a04_yes t03_bar_a06_bar t03_bar_a07_no_bar t04_spiral_a08_spiral t05_bulge_prominence_a10_no_bulge t05_bulge_prominence_a11_just_noticeable t05_bulge_prominence_a12_obvious
t05_bulge_prominence_a13_dominant t07_rounded_a16_completely_round t07_rounded_a17_in_between t07_rounded_a18_cigar_shaped t08_odd_feature_a19_ring t08_odd_feature_a20_lens_or_arc t08_odd_feature_a21_disturbed t08_odd_feature_a22_irregular t08_odd_feature_a24_merger
t08_odd_feature_a38_dust_lane t10_arms_winding_a28_tight t10_arms_winding_a29_medium t10_arms_winding_a30_loose t11_arms_number_a31_1 t11_arms_number_a32_2 t11_arms_number_a33_3 t11_arms_number_a34_4 t11_arms_number_a36_more_than_4""".split()
CUTS = [0, 140, 170, 200, 230, 361]
Q = {f"zoo_{i}": ZOO.format(a, b) for i, (a, b) in enumerate(zip(CUTS, CUTS[1:]))}
Q |= {f"gz2_{i}": "SELECT specobjid, total_classifications, total_votes, " + ", ".join(f + "_flag" for f in FLAGS) + f" FROM zoo2MainSpecz WHERE ra >= {a} AND ra < {b}" for i, (a, b) in enumerate(((0, 180), (180, 361)))}
Q["spectra"] = "SELECT class, floor(z*10) as zbin, count(*) as n, max(z) as zmax FROM SpecObj WHERE zWarning = 0 GROUP BY class, floor(z*10)"
Q["count_zoo"] = "SELECT count(*) as n FROM zooSpec"
Q["count_gz2"] = "SELECT count(*) as n FROM zoo2MainSpecz"
for k, q in Q.items():
    t = time.time()
    b = urllib.request.urlopen(urllib.request.Request(U + urllib.parse.urlencode({"format": "csv", "cmd": " ".join(q.split())}), headers={"User-Agent": "data-portfolio/1.0"}), timeout=280).read()
    (RAW / f"{k}.csv").write_bytes(b)
    print(k, len(b), b.count(b"\n") - 2, round(time.time() - t), "s", b[-30:] if len(b) < 60 else "", flush=True)
    time.sleep(1)
