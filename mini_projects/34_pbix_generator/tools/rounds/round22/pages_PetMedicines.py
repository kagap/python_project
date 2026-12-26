"""Round 22: reports on medicines for animals."""
import pandas as pd
from pages1 import ch
from pages2 import heat

AN = {"Dogs": "#E8743B", "Cats": "#8E44AD", "Cattle": "#1E9E6A", "Horses": "#2E86DE", "People": "#D6336C", "Other animals": "#0E8A98", "Not given": "#9AA9AD"}
AN1 = {f"{i + 1} {k}": v for i, (k, v) in enumerate(AN.items())}
KIND = {"1 Side effect": "#D6336C", "2 Did not work": "#2E86DE", "3 Both": "#8E44AD", "4 Fault of the product": "#E0A100", "5 Other": "#9AA9AD"}
CLASS = {"1 Against parasites": "#E8743B", "2 Joints and inflammation": "#2E86DE", "3 Skin and itching": "#D6336C", "4 Against infections": "#1E9E6A", "5 Nerves, pain, anaesthesia": "#8E44AD", "6 Stomach and diabetes": "#E0A100", "7 Hormones": "#0E8A98", "8 Other": "#9AA9AD"}
OUT = {"1 Died": "#4A2C4D", "2 Put to sleep": "#8E44AD", "3 Recovered with lasting effects": "#E0A100", "4 Still ill": "#E8743B", "5 Recovered": "#1E9E6A"}
SUBS = ["Spinosad", "Milbemycin", "Ivermectin", "Pyrantel", "Moxidectin", "Selamectin", "Fluralaner", "Sarolaner", "Afoxolaner", "Lotilaner", "Carprofen", "Oclacitinib", "Bedinvetmab", "Praziquantel"]
SIGNS = ["Vomiting", "Not eating", "Diarrhoea", "Lethargy", "Seizure", "High liver values", "Hair loss", "Itching", "Allergic shock", "Unsteady walk", "Swelling at the injection", "Death or euthanasia"]
LINE = {"Vomiting": "#E8743B", "Not eating": "#1E9E6A", "High liver values": "#E0A100", "Seizure": "#8E44AD", "Heartworm not stopped": "#2E86DE"}
HUMAN = {"Accidental contact": "#D6336C", "Skin rash": "#E8743B", "Eye irritation": "#2E86DE", "Pain at the injection": "#8E44AD", "Numb feeling": "#0E8A98", "Nausea": "#1E9E6A", "Swelling at the injection": "#8E44AD", "Headache": "#E0A100", "Bleeding at the injection": "#8E44AD", "Vomiting": "#1E9E6A"}
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "petmedicines.csv", keep_default_na=False, low_memory=False)
    d["N"] = d.N.astype(int)
    breeds = list(d[d.Part.eq("Breed")].nlargest(16, "N").Breed)
    pal = list(AN.values())[:6]
    hum = list(d[d.Part.eq("Substance") & d.Animal.eq("5 People")].groupby("Substance").N.sum().nlargest(12).index)
    real = ["Animal", list(AN1)[:6]]
    return [
        dict(key="overview", tab="Waiting room", kpi=["Reports", "Dogs among the animals", "Reports of side effects", "Reports that it did not work", "Reports about people"], prec=["Dogs among the animals"], rows=[
            [1, [[1.05, dict(kind="map", cell="Dot", m=["Paw x", "Paw y"], series="Animal", title="Every dot is 500 reports, coloured by who was affected: a dog's world", ranges=[[-104, 104], [-86, 78]], colors=AN1)],
                 [1, [ch("clusteredBarChart", "Animal", "Reports", "Reports by who was affected, if given", filter=real, colors=["Animal", AN1], units=1), ch("columnChart", "Year_no", "Reports", "Reports by year and kind (2026 to June)", series="Kind", filter=["Part", ["Report"]], colors=["Kind", KIND], years=[1986, 2027], **L)]]]]]),
        dict(key="medicines", tab="Medicines", title="What the animals were given", rows=[
            [1, [[1, ch("columnChart", "Year_no", "Reports by class", "Reports by class of medicine: those against parasites lead every year since 2000", series="Class", filter=["Part", ["Class"]], colors=["Class", CLASS], years=[1999, 2027], **L)]]],
            [1.15, [[1, heat("Substance", "Year_text", "Share of the reports of the year", "Share of all reports of the year that name the substance: spinosad was in half of them in 2013", [14, 17], filter=["Substance", SUBS], also=["Year_text", [f"Y{y}" for y in range(2010, 2027)]], size=9, first=100)]]]]),
        dict(key="signs", tab="Signs", title="What the owners and vets saw", rows=[
            [1, [[1, heat("Sign", "Animal_name", "Share with the sign", "Share of the side effect reports of each animal that name the sign", [12, 4], filter=["Sign", SIGNS], also=["Animal_name", ["Dogs", "Cats", "Cattle", "Horses"]], size=11, first=170)],
                 [1, ch("lineChart", "Age_no", "Share at this age", "Dogs by age in years: puppies vomit, old dogs have seizures and stop eating", series="Sign", filter=["Sign", list(LINE)], also=["Animal", ["1 Dogs"]], colors=["Sign", LINE], years=[0, 17], **L)]]]]),
        dict(key="breeds", tab="Breeds", title="Sixteen breeds of dogs", rows=[
            [1, [[1, ch("clusteredBarChart", "Breed", "Reports of the breed", "Side effect reports: the sixteen breeds with the most", filter=["Breed", breeds], colors=["Breed", {b: pal[i % 6] for i, b in enumerate(breeds)}], units=1)],
                 [1.55, heat("Breed", "Sign", "Share in the breed", "Share of the breed's reports that name the sign", [16, 6], filter=["Breed", breeds], also=["Sign", ["Vomiting", "Seizure", "Itching", "High liver values", "Allergic shock", "Lethargy"]], size=10, first=140)]]]]),
        dict(key="people", tab="People", title="People, and how it ended", rows=[
            [1.15, [[1, ch("clusteredBarChart", "Sign", "Reports with the sign", "When a person was affected: mostly accidental contact", filter=["Sign", list(HUMAN)], also=["Animal", ["5 People"]], colors=["Sign", HUMAN], units=1)],
                 [1, ch("clusteredBarChart", "Substance", "Reports with the substance", "Substances in the reports about people", filter=["Substance", hum], also=["Animal", ["5 People"]], colors=["Substance", {s: pal[i % 6] for i, s in enumerate(hum)}], units=1)]]],
            [0.85, [[1, ch("hundredPercentStackedBarChart", "Animal_name", "Reports", "How it ended, if known: the worst outcome in the report", series="Outcome", filter=["Outcome", list(OUT)], also=["Animal_name", ["Dogs", "Cats", "Cattle", "Horses", "People"]], colors=["Outcome", OUT], **L)]]]]),
    ]


def s(part, *f):
    return f'CALCULATE(SUM({{T}}[N]), KEEPFILTERS({{T}}[Part] = "{part}")' + "".join(", " + x for x in f) + ")"


K = lambda c, v: f'KEEPFILTERS({{T}}[{c}] = "{v}")'
SIDE = 'KEEPFILTERS({T}[Kind] IN {"1 Side effect", "3 Both"})'
P = {"PetMedicines": dict(csv="petmedicines.csv", pages=pages, title="Pets and their medicines: 1.38 million reports", style="vetclinic", rows="Sum rows", dims="Animal,Kind,Class,Substance,Sign,Outcome,Breed,Year_no,Age_no,Part",
    about="Reports that owners, vets and companies sent to the Food and Drug Administration of the United States about medicines for animals, from January 1987 to June 2026: 1,378,854. A report does not prove that the medicine caused the problem. The animal may have been ill before, may have had several medicines, or the same thing would have happened without any. The numbers do not say how dangerous a medicine, a substance or a breed is: a medicine that many animals take gets many reports, a new or much discussed one gets more, and nobody knows here how many animals took it. Please do not stop or choose a treatment because of this report; ask a vet. One report may be about one animal or a whole herd, and each counts once. 148,574 reports, nearly all of them about faults of a product such as a broken package, name no animal. A report that names two substances, classes or signs counts under both, so these do not add up. Spellings were joined by hand: vomiting and emesis are one sign, and a substance is found by its name inside the text of the source; the classes come from the ATCvet code. Shares by sign use only reports about side effects, those that also say the medicine did not work included. Age is that given in the report, breeds are dogs of one breed only. Between animals, ages and breeds the medicines differ, and so do the signs. The dots of the paw only count; the place of a dot has no meaning. The year 2026 ends in June.",
    source="openFDA, Animal and Veterinary Drug Adverse Events, U.S. Food and Drug Administration, https://open.fda.gov/apis/animalandveterinary/event/, files of 21 December 2026, retrieved on 24 December 2026, public domain (CC0 1.0). The FDA does not endorse this report and asks not to use the data for decisions on medical care. Prepared: 159 files read, reports counted by year, animal, substance, class, sign, breed and age, similar terms joined.",
    m=["Reports=" + s("Report") + "|#,0", "Dogs among the animals=DIVIDE(" + s("Report", K("Animal", "1 Dogs")) + ", " + s("Report", 'KEEPFILTERS({T}[Animal] <> "7 Not given")') + ")|0.0%", "Reports of side effects=" + s("Report", SIDE) + "|#,0",
       "Reports that it did not work=" + s("Report", 'KEEPFILTERS({T}[Kind] IN {"2 Did not work", "3 Both"})') + "|#,0", "Reports about people=" + s("Report", K("Animal", "5 People")) + "|#,0", "Paw x=AVERAGE({T}[Dot_x])|0", "Paw y=AVERAGE({T}[Dot_y])|0",
       "Reports by class=" + s("Class") + "|#,0", "Reports with the substance=" + s("Substance") + "|#,0", "Share of the reports of the year=DIVIDE(" + s("Substance") + ", " + s("Report", "REMOVEFILTERS({T}[Substance])") + ")|0%",
       "Reports with the sign=" + s("Sign") + "|#,0", "Share with the sign=DIVIDE(" + s("Sign", SIDE) + ", " + s("Report", SIDE, "REMOVEFILTERS({T}[Sign])") + ")|0.0%", "Share at this age=DIVIDE(" + s("Age sign") + ", " + s("Age", "REMOVEFILTERS({T}[Sign])") + ")|0.0%",
       "Reports of the breed=" + s("Breed") + "|#,0", "Share in the breed=DIVIDE(" + s("Breed sign") + ", " + s("Breed", "REMOVEFILTERS({T}[Sign])") + ")|0.0%"])}
