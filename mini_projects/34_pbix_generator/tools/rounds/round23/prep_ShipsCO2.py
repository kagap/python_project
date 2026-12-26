"""Round 23: the clean table of the ships. python -I prep_ShipsCO2.py RAW_DIR CLEAN_DIR"""
import re
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

warnings.filterwarnings("ignore")
import numpy as np
import openpyxl
import pandas as pd

WANT = {"imo": "IMO Number", "ship": "Name", "type": "Ship type", "tech": "Technical efficiency", "ice": "Ice Class", "fuel": "Total fuel consumption [m tonnes]", "co2": "Total CO₂ emissions [m tonnes]",
        "between": "CO₂ emissions from all voyages between ports under a MS jurisdiction [m tonnes]", "out": "CO₂ emissions from all voyages which departed from ports under a MS jurisdiction [m tonnes]", "into": "CO₂ emissions from all voyages to ports under a MS jurisdiction [m tonnes]",
        "berth": "CO₂ emissions which occurred within ports under a MS jurisdiction at berth [m tonnes]", "port": "CO₂ emissions which occurred within ports under a MS jurisdiction [m tonnes]", "ch4": "Total CH₄ emissions [m tonnes]", "eq": "Total CO₂eq emissions [m tonnes]",
        "hours": "Annual Total time spent at sea [hours]|Time spent at sea [hours]", "kgnm": "Annual average CO₂ emissions per distance [kg CO₂ / n mile]|CO₂ emissions per distance [kg CO₂ / n mile]",
        "gt": "Annual average CO₂ emissions per transport work (mass) [g CO₂ / m tonnes · n miles]|CO₂ emissions per transport work (mass) [g CO₂ / m tonnes · n miles]",
        "gp": "Annual average CO₂ emissions per transport work (pax) [g CO₂ / pax · n miles]|CO₂ emissions per transport work (pax) [g CO₂ / pax · n miles]"}


def year(a):
    f, y = a
    out = []
    for w in openpyxl.load_workbook(f, read_only=True).worksheets:
        rows = w.iter_rows(values_only=True)
        next(rows), next(rows)
        head = list(next(rows))
        at = {k: next((head.index(n) for n in v.split("|") if n in head), None) for k, v in WANT.items()}
        t = pd.DataFrame([[r[i] if i is not None else None for i in at.values()] for r in rows], columns=list(at))
        out.append(t.assign(y=y, sheet="Partial" if "Partial" in w.title else "Full", missing=",".join(k for k, i in at.items() if i is None)))
    return pd.concat(out)


def load(raw):
    with ProcessPoolExecutor(8) as ex:
        d = pd.concat(ex.map(year, [(raw / f"mrv_{y}.xlsx", y) for y in range(2018, 2026)]), ignore_index=True)
    for c in ("fuel", "co2", "between", "out", "into", "berth", "port", "ch4", "eq", "hours", "kgnm", "gt", "gp"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d


if __name__ == "__main__":
    RAW, CLEAN = Path(sys.argv[1]) / "ShipsCO2", Path(sys.argv[2])
    d = load(RAW)
    d["type"] = d.type.replace({"Passenger ship (Cruise Passenger ship)": "Passenger ship", "Other ship types (Offshore)": "Offshore ship"})
    wrong = d.ship.eq("STELLA HOPE") & d.y.eq(2018)                    # 315,479 tonnes in 1,733 hours: 182 tonnes an hour, not possible
    d = d[~wrong].copy()
    d["rule"] = d.tech.str.extract(r"^(EEDI|EEXI|EIV)")[0].map({"EEDI": "1 New design rule (EEDI)", "EEXI": "2 Older ship, checked (EEXI)", "EIV": "3 Older ship, estimate (EIV)"}).fillna("Not stated")
    kn = d.co2 * 1000 / d.kgnm.where(d.kgnm > 0) / d.hours.where(d.hours > 0)
    ok = d.hours.between(500, 8784) & kn.between(4, 30)               # the averages use ships with 500 hours at sea or more and a possible speed
    t = pd.DataFrame({"Ship": d.ship.astype(str).str.strip(), "Imo": "IMO " + d.imo.astype(str), "Ship_type": d.type, "Year_no": d.y, "Report": d.sheet.map({"Full": "Whole year", "Partial": "Part of a year"}), "Design": d.rule,
                      "Co2_t": d.co2.round(1), "Berth_t": d.berth.round(1), "Eq_t": d["eq"].round(1), "Hours_sea": d.hours.round(0), "Kg_mile": d.kgnm.where(ok).round(1), "Speed_kn": kn.where(ok).round(2), "G_tonne_mile": d["gt"].where(ok & d["gt"].between(0.5, 2000)).round(2)})
    t["Group"] = np.where(t.Ship_type == "Container ship", "Container ships", "All other ships")
    t.to_csv(CLEAN / "ships.csv", index=False)
    print(len(t), t.groupby("Year_no").Co2_t.sum(), t.isna().sum().to_dict())
