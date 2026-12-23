"""Round 20: film permits of New York."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

CA = {"Television": "#F0468A", "Theatre": "#8B5CF6", "Film": "#1FA2D6", "Commercial": "#F5A300", "Still photos": "#3DB55B", "Web": "#FF7043", "Documentary": "#0F8B8D", "Student": "#A3A800", "Music video": "#9AA0B8"}
BO = {"Manhattan": "#F5A300", "Brooklyn": "#F0468A", "Queens": "#8B5CF6", "Bronx": "#3DB55B", "Staten Island": "#1FA2D6"}
LE = ["#3DB55B", "#1FA2D6", "#8B5CF6", "#F0468A", "#F5A300"]
RAIN = ["#F0468A", "#FF7043", "#F5A300", "#A3A800", "#3DB55B", "#0F8B8D", "#1FA2D6", "#4B6BFB", "#8B5CF6", "#C44DDB"]
SH = ["Permit_type", ["Shooting"]]
TV = ["Category", ["Television"]]
cats = lambda *n: {k: CA[k] for k in n}


def pages(clean):
    d = pd.read_csv(clean / "film.csv", keep_default_na=False, dtype=str)
    di = list(d[d.Set_name.eq("Permit: district")].District.value_counts().index[:16])
    st = list(d[d.Set_name.eq("Permit: street")].Street.value_counts().index[:18])
    owner = d[d.Set_name.eq("Permit: street")].groupby("Street").Borough.first()
    db = d[d.Set_name.eq("Permit: district")].groupby("District").Borough.first()
    hours = [f"{h:02d}h" for h in range(24)]
    cat = ["Category", CA]
    main = ["Television", "Film", "Commercial", "Still photos", "Web"]
    return [
        dict(key="overview", tab="On set", kpi=["Permits", "Permits to shoot", "Television share", "Brooklyn share", "Start from 4 to 8 am"], prec=["Television share", "Brooklyn share", "Start from 4 to 8 am"], rows=[
            [1.25, [[1, ch("columnChart", "Month", "Permits", "Permits by month of the start: the strikes of 2023 emptied the streets", series="Category", colors=cat, labels=False)]]],
            [1, [[1.1, ch("clusteredBarChart", "Category", "Permits", "What they were for", colors=cat, units=1)], [1, ch("clusteredBarChart", "Borough", "Permits", "By borough", colors=["Borough", BO], units=1)], [0.9, ch("donutChart", "Permit_type", "Permits", "Kind of permit")]]]]),
        dict(key="strike", tab="The strike", title="The strikes of 2023", rows=[
            [1, [[1, ch("lineChart", "Month", "Permits to shoot", "Television stopped, advertising went on", series="Category", filter=["Category", ["Television", "Film", "Commercial"]], colors=["Category", cats("Television", "Film", "Commercial")], labels=False)]]],
            [0.8, [[1, heat("Year_text", "Month_name", "Permits to shoot", "Permits to shoot television, by month: 401 in March 2023, 22 in September", [4, 12], first=60, size=12, filter=TV)]]]]),
        dict(key="boroughs", tab="Places", title="Where they shoot", rows=[
            [1, [[1.15, ch("clusteredBarChart", "District", "Permits in the district", "The sixteen districts with the most shoots", filter=["District", di], colors=["District", {x: BO[db[x]] for x in di}], units=1)],
                 [1, [ch("hundredPercentStackedBarChart", "Borough", "Permits to shoot", "What each borough is used for", series="Category", filter=["Category", main], colors=["Category", cats(*main)], labels=False), ch("columnChart", "Year_text", "Permits to shoot", "Shoots by year (2026 to 23 September)", series="Borough", colors=["Borough", BO], labels=False)]]]]]),
        dict(key="streets", tab="Streets", title="The busiest streets", rows=[
            [1, [[1, ch("clusteredBarChart", "Street", "Permits on the street", "Eighteen streets with the most shoots, coloured by borough", filter=["Street", st], colors=["Street", {x: BO[owner[x]] for x in st}], units=1)],
                 [1.1, rank(["Street"], ["Permits on the street", "Television on the street", "Films on the street", "Adverts on the street"], "Permits on the street", "The 250 busiest streets", filter=["Set_name", ["Permit: street"]])]]]]),
        dict(key="clock", tab="Call time", title="When the day starts", rows=[
            [1, [[1, ch("clusteredColumnChart", "Start_hour", "Permits to shoot", "Hour when the permit to shoot starts", filter=["Start_hour", hours], colors=["Start_hour", {h: RAIN[i * 10 // 24] for i, h in enumerate(hours)}], units=1)]]],
            [1, [[1.3, heat("Weekday", "Start_hour", "Permits to shoot", "Day of the week and hour of the start", [7, 24], first=60, size=8, filter=["Start_hour", hours])], [1, ch("hundredPercentStackedBarChart", "Category", "Permits", "How long a permit lasts", series="Length", filter=["Length", ["1 Up to 12 hours", "2 12 to 16 hours", "3 16 to 24 hours", "4 1 to 3 days", "5 Over 3 days"]], colors=["Length", dict(zip(["1 Up to 12 hours", "2 12 to 16 hours", "3 16 to 24 hours", "4 1 to 3 days", "5 Over 3 days"], LE))], labels=False)]]]]),
    ]


of = lambda s, *f: "CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Set_name] = \"" + s + "\")" + "".join(f', KEEPFILTERS({{T}}[{c}] = "{v}")' for c, v in f) + ")"
SHOOT = ("Permit_type", "Shooting")
P = {"FilmSetsNYC": dict(csv="film.csv", pages=pages, title="Film sets of New York since 2023", style="backlot", rows="Permit rows", dims="Category,Kind,Borough,Permit_type,District,Street,Weekday,Start_hour,Length,Year_text,Set_name", date="Date",
    about="Permits of the Mayor's Office of Media and Entertainment that start between 1 January 2023 and 23 September 2026: 20,665 of them. A permit is needed when a crew wants a street, a pavement or a park for itself. Work in a studio, or with a hand-held camera and no blocked street, needs none, so this is not all filming in the city. One production has many permits, one for each place and day, and the names of the productions are not published. A fifth of the permits are for theatres that move scenery in and out, not for a camera; permits to shoot leave them out, and rigging too. The writers' strike lasted from 2 May to 27 September 2023 and the actors' strike from 14 July to 9 November 2023; the dates are added here, the data only shows fewer permits. In the source 439 permits have no start and ten rows are damaged; both are left out. A permit can cover several streets and districts and then counts once in each, so these add up to more than the number of permits. The district is the community board and its short name was added here. Only the 250 busiest streets are kept. The hours are those on the permit: crews arrive then, the cameras may roll later.",
    source="Film Permits, Mayor's Office of Media and Entertainment, NYC Open Data (data.cityofnewyork.us, tg4x-b46p), retrieved on 23 December 2026; the page names no licence, NYC Open Data is open to everyone to use. Prepared: streets and community boards split, hours, weekdays and lengths added.",
    m=["Permits=" + of("Permit") + "|#,0", "Permits to shoot=" + of("Permit", SHOOT) + "|#,0", "Television share=DIVIDE(" + of("Permit", SHOOT, ("Category", "Television")) + ", " + of("Permit", SHOOT) + ")|0.0%", "Brooklyn share=DIVIDE(" + of("Permit", SHOOT, ("Borough", "Brooklyn")) + ", " + of("Permit", SHOOT) + ")|0.0%",
       'Start from 4 to 8 am=DIVIDE(CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Set_name] = "Permit"), KEEPFILTERS({T}[Permit_type] = "Shooting"), KEEPFILTERS({T}[Start_hour] IN {"04h", "05h", "06h", "07h"})), ' + of("Permit", SHOOT) + ")|0.0%",
       "Permits on the street=" + of("Permit: street") + "|#,0", "Television on the street=" + of("Permit: street", ("Category", "Television")) + "|#,0", "Films on the street=" + of("Permit: street", ("Category", "Film")) + "|#,0", "Adverts on the street=" + of("Permit: street", ("Category", "Commercial")) + "|#,0",
       "Permits in the district=" + of("Permit: district") + "|#,0", "Average length (hours)=AVERAGE({T}[Hours_long])|0.0"])}
