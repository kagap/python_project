"""Round 16: read one monthly BTS zip (python read_flights.py MONTH, run from the folder that holds raw/) into a pickle of the needed columns."""
import sys, zipfile, pandas as pd, warnings; warnings.filterwarnings("ignore")
m=sys.argv[1]; z=zipfile.ZipFile(f"raw/bts/2025_{m}.zip"); n=[x for x in z.namelist() if x.endswith(".csv")][0]
use=["Month","DayOfWeek","FlightDate","Reporting_Airline","Origin","OriginCityName","OriginStateName","Dest","CRSDepTime","DepDelay","ArrDelay","ArrDelayMinutes","ArrDel15","DepDel15","Cancelled","CancellationCode","Diverted","Distance","CarrierDelay","WeatherDelay","NASDelay","SecurityDelay","LateAircraftDelay"]
d=pd.read_csv(z.open(n),usecols=use,dtype={"CancellationCode":str}); d.to_pickle(f"raw/bts/{m}.pkl"); print(m,len(d),d.Cancelled.sum(),round(d.ArrDel15.mean(),4))
