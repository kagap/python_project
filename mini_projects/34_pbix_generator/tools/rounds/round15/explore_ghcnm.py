"""Unpack NOAA GHCN-M v4 (monthly mean temperature) and look at the stations: which big cities have a long record."""
import tarfile
import numpy as np
import pandas as pd

S = "C:/Users/Kamil/AppData/Local/Temp/claude/8623ec700f36ec7e/1fbf58bd-8fad-498e-8fe0-7c8f5d1741d0/scratchpad/data/pbi15/raw"
t = tarfile.open(f"{S}/ghcnm_tavg.tar.gz")
print([(m.name, m.size) for m in t.getmembers()])
for m in t.getmembers():
    if m.name.endswith(".dat") or m.name.endswith(".inv"):
        t.extract(m, f"{S}/ghcnm", filter="data")
