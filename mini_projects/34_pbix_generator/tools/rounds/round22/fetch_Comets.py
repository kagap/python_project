"""Round 22: every comet of the JPL Small-Body Database, one request. python fetch_Comets.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "Comets"
RAW.mkdir(parents=True, exist_ok=True)
F = "spkid,full_name,pdes,name,prefix,class,e,a,q,i,om,w,ad,per_y,tp_cal,first_obs,last_obs,n_obs_used,data_arc,condition_code,diameter,H,M1,M2,K1,moid,t_jup,epoch_cal,orbit_id,producer"
r = urllib.request.Request(f"https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields={F}&sb-kind=c", headers={"User-Agent": "data-portfolio/1.0"})
b = urllib.request.urlopen(r, timeout=120).read()
(RAW / "comets.json").write_bytes(b)
print(len(b))
