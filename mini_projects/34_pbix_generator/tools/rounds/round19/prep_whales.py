"""Round 19: whales and dolphins, counts of OBIS records. python -I prep_whales.py RAW OUT"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])
NAMES = """Megaptera novaeangliae=Humpback whale|Phocoena phocoena=Harbour porpoise|Balaenoptera physalus=Fin whale|Balaenoptera acutorostrata=Common minke whale|Tursiops truncatus=Common bottlenose dolphin|Delphinus delphis=Common dolphin|Physeter macrocephalus=Sperm whale|Mesoplodon densirostris=Blainville's beaked whale|Orcinus orca=Killer whale|Grampus griseus=Risso's dolphin|Eschrichtius robustus=Grey whale|Stenella coeruleoalba=Striped dolphin|Eubalaena glacialis=North Atlantic right whale|Balaenoptera musculus=Blue whale|Stenella frontalis=Atlantic spotted dolphin|Eubalaena australis=Southern right whale|Balaenoptera borealis=Sei whale|Globicephala melas=Long-finned pilot whale|Leucopleurus acutus=Atlantic white-sided dolphin|Lagenorhynchus albirostris=White-beaked dolphin|Balaena mysticetus=Bowhead whale|Globicephala macrorhynchus=Short-finned pilot whale|Pseudorca crassidens=False killer whale|Delphinapterus leucas=Beluga|Phocoenoides dalli=Dall's porpoise|Balaenoptera edeni=Eden's whale|Sousa sahulensis=Australian humpback dolphin|Stenella attenuata=Pantropical spotted dolphin|Hyperoodon ampullatus=Northern bottlenose whale|Stenella longirostris=Spinner dolphin|Tursiops aduncus=Indo-Pacific bottlenose dolphin|Orcaella heinsohni=Australian snubfin dolphin|Steno bredanensis=Rough-toothed dolphin|Ziphius cavirostris=Cuvier's beaked whale|Tursiops erebennus=Tamanend's bottlenose dolphin|Sagmatias obliquidens=Pacific white-sided dolphin|Eubalaena japonica=North Pacific right whale|Kogia sima=Dwarf sperm whale|Sotalia guianensis=Guiana dolphin|Lissodelphis borealis=Northern right whale dolphin|Sousa plumbea=Indian Ocean humpback dolphin|Balaenoptera bonaerensis=Antarctic minke whale|Cephalorhynchus commersonii=Commerson's dolphin|Sagmatias australis=Peale's dolphin|Cephalorhynchus hectori=Hector's dolphin|Kogia breviceps=Pygmy sperm whale|Orcaella brevirostris=Irrawaddy dolphin|Mesoplodon bidens=Sowerby's beaked whale|Peponocephala electra=Melon-headed whale|Lagenorhynchus obscurus=Dusky dolphin|Sousa chinensis=Indo-Pacific humpback dolphin|Caperea marginata=Pygmy right whale|Cephalorhynchus heavisidii=Heaviside's dolphin|Feresa attenuata=Pygmy killer whale|Berardius bairdii=Baird's beaked whale|Lagenodelphis hosei=Fraser's dolphin|Pontoporia blainvillei=Franciscana|Phocoena sinus=Vaquita|Mesoplodon layardii=Strap-toothed whale|Stenella clymene=Clymene dolphin|Monodon monoceros=Narwhal|Mesoplodon europaeus=Gervais' beaked whale|Hyperoodon planifrons=Southern bottlenose whale|Berardius arnuxii=Arnoux's beaked whale|Mesoplodon grayi=Gray's beaked whale|Cephalorhynchus eutropia=Chilean dolphin|Platanista gangetica=South Asian river dolphin|Neophocaena phocaenoides=Indo-Pacific finless porpoise|Sotalia fluviatilis=Tucuxi|Phocoena spinipinnis=Burmeister's porpoise|Neophocaena asiaeorientalis=Narrow-ridged finless porpoise|Lissodelphis peronii=Southern right whale dolphin|Mesoplodon mirus=True's beaked whale|Tasmacetus shepherdi=Shepherd's beaked whale|Balaenoptera omurai=Omura's whale|Balaenoptera ricei=Rice's whale|Sousa teuszii=Atlantic humpback dolphin|Inia geoffrensis=Amazon river dolphin|Phocoena dioptrica=Spectacled porpoise|Delphinus capensis=Long-beaked common dolphin|Mesoplodon stejnegeri=Stejneger's beaked whale|Mesoplodon hotaula=Deraniyagala's beaked whale|Mesoplodon hectori=Hector's beaked whale|Balaenoptera brydei=Bryde's whale|Mesoplodon carlhubbsi=Hubbs' beaked whale|Sagmatias obscurus=Dusky dolphin|Tursiops australis=Burrunan dolphin|Mesoplodon traversii=Spade-toothed whale|Mesoplodon peruvianus=Pygmy beaked whale|Mesoplodon ginkgodens=Ginkgo-toothed beaked whale|Mesoplodon bowdoini=Andrews' beaked whale|Berardius minimus=Sato's beaked whale|Indopacetus pacificus=Longman's beaked whale|Mesoplodon eueu=Ramari's beaked whale"""
NAMES = dict(q.split("=") for q in NAMES.split("|"))
GROUP = {"Balaenopteridae": "Rorquals", "Balaenidae": "Right and grey whales", "Neobalaenidae": "Right and grey whales", "Eschrichtiidae": "Right and grey whales", "Physeteridae": "Sperm whales", "Kogiidae": "Sperm whales", "Ziphiidae": "Beaked whales",
         "Delphinidae": "Ocean dolphins", "Phocoenidae": "Porpoises", "Monodontidae": "Beluga and narwhal", "Iniidae": "River dolphins", "Platanistidae": "River dolphins", "Pontoporiidae": "River dolphins"}
RED = {"CR": "1 Critically endangered", "EN": "2 Endangered", "VU": "3 Vulnerable"}
kinds = [k for k in json.load(open(RAW / "whales/kinds.json", encoding="utf-8")) if k.get("taxonRank") == "Species" and k["records"] > 0]
data = json.load(open(RAW / "whales/species.json", encoding="utf-8"))
rows = []
for k in kinds:
    b = dict(Whale=NAMES.get(k["species"], k["species"]), Latin=k["species"], Family=k["family"], Group=GROUP[k["family"]], Teeth="With baleen" if k["family"] in ("Balaenopteridae", "Balaenidae", "Neobalaenidae", "Eschrichtiidae") else "With teeth", Red_list=RED.get(k.get("category"), "4 No threatened class given"))
    v = data[str(k["taxonID"])]
    rows += [dict(b, Part="Place", Lon=o, Lat=a, N_count=n) for o, a, n in v["grid"]] + [dict(b, Part="Year", Year_seen=y["year"], N_count=y["records"]) for y in v["years"] if y["year"]]
x = pd.DataFrame(rows)
x["Year_seen"] = x.Year_seen.astype("Int64")
x["Decade"] = (x.Year_seen // 10 * 10).astype("Int64")
x["Period"] = pd.cut(x.Year_seen.astype(float), [0, 1899, 1949, 1974, 1999, 2009, 2019, 2030], labels=["1 Before 1900", "2 1900 to 1949", "3 1950 to 1974", "4 1975 to 1999", "5 2000 to 2009", "6 2010 to 2019", "7 Since 2020"]).astype(object).fillna("No year in this row")
s = 4
la, lo = np.floor(x.Lat / s) * s + s / 2, np.floor(x.Lon / s) * s + s / 2
x["Cell"] = np.where(x.Part == "Place", la.astype(str) + " / " + lo.astype(str), "No place in this row")
x["Cell_lat"], x["Cell_lon"] = la, lo
p = x[x.Part == "Place"]
x["Cell_group"] = x.Cell.map(p.groupby(["Cell", "Group"]).N_count.sum().reset_index().sort_values("N_count").drop_duplicates("Cell", keep="last").set_index("Cell").Group).fillna("No place in this row")
x["Zone"] = pd.cut(x.Lat, [-91, -60, -40, -23.5, 0, 23.5, 40, 60, 91], labels=["8 South of 60 S", "7 40 to 60 S", "6 Tropic to 40 S", "5 Tropics, south", "4 Tropics, north", "3 Tropic to 40 N", "2 40 to 60 N", "1 North of 60 N"]).astype(object).fillna("No place in this row")
x.to_csv(OUT / "whales.csv", index=False, encoding="utf-8", lineterminator="\n")
y = x[x.Part == "Year"]
p = x[x.Part == "Place"]
print(x.shape, p.N_count.sum(), y.N_count.sum(), p.Cell.nunique(), p.groupby("Cell").Cell_group.first().value_counts().to_dict(), "unnamed", set(x.Latin) - set(NAMES))
print(p.groupby("Group").N_count.sum().to_dict(), y.groupby("Year_seen").N_count.sum().nlargest(12).to_dict(), y.groupby("Period").N_count.sum().to_dict())
print(p.groupby("Zone").N_count.sum().to_dict(), p.groupby("Red_list").agg(n=("N_count", "sum"), s=("Whale", "nunique")).to_dict("index"))
print(y.pivot_table(index="Decade", columns="Whale", values="N_count", aggfunc="sum")[["Sperm whale", "Blue whale", "Fin whale", "Humpback whale", "Killer whale"]].dropna(how="all").tail(14))
print(p.groupby("Whale").Cell.nunique().nlargest(8).to_dict())
