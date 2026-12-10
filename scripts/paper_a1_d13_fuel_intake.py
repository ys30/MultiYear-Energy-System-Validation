"""Acquire all reported EIA930 fuel categories for all seven regional BAs; preserve signed values."""
import argparse,os,json,time,urllib.parse,urllib.request
from pathlib import Path
import pandas as pd
import numpy as np
BAS=["AZPS","CISO","ERCO","IPCO","PACW","PNM","PSCO"]
def fetch(year,key):
    params=[("api_key",key),("frequency","hourly"),("data[0]","value"),("start",f"{year}-01-01T00"),("end",f"{year}-12-31T23"),("length","5000"),("sort[0][column]","period"),("sort[0][direction]","asc"),("sort[1][column]","respondent"),("sort[1][direction]","asc"),("sort[2][column]","fueltype"),("sort[2][direction]","asc")]+[("facets[respondent][]",b) for b in BAS]
    rows=[];total=None
    while total is None or len(rows)<total:
        url="https://api.eia.gov/v2/electricity/rto/fuel-type-data/data/?"+urllib.parse.urlencode(params+[("offset",str(len(rows)))])
        for attempt in range(4):
            try:
                with urllib.request.urlopen(url,timeout=60) as r: payload=json.load(r)
                break
            except Exception:
                if attempt==3: raise RuntimeError("Fuel API request failed") from None
                time.sleep(2**attempt)
        response=payload["response"];n=int(response["total"])
        if total is not None and n!=total: raise ValueError("Pagination total changed")
        total=n;page=response["data"]
        if not page: raise ValueError("Empty fuel page")
        rows.extend(page)
    d=pd.DataFrame(rows);d["time"]=pd.to_datetime(d.period,utc=True)
    if set(d.respondent)!=set(BAS) or not d.time.dt.year.eq(year).all() or d.duplicated(["respondent","time","fueltype"]).any(): raise ValueError("Invalid fuel keys")
    return d
def main():
    p=argparse.ArgumentParser();p.add_argument("--closure-dir",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True);a=p.parse_args()
    raw=pd.concat([fetch(y,os.environ["EIA_API_KEY"]) for y in (2024,2025)],ignore_index=True)
    a.output_dir.mkdir(parents=True,exist_ok=True);raw.to_csv(a.output_dir/"fuel_source.csv",index=False)
    raw["year"]=raw.time.dt.year;raw["value"]=pd.to_numeric(raw.value,errors="coerce");raw["valid"]=np.isfinite(raw.value);raw["negative"]=raw.valid & raw.value.lt(0)
    s=raw.groupby(["year","respondent","fueltype"]).agg(records=("time","size"),valid=("valid","sum"),negative=("negative","sum"),signed_mwh=("value",lambda x:x.sum(min_count=1))).reset_index()
    s["expected_hours"]=s.year.map({2024:8784,2025:8760});s["admitted"]=False
    s.to_csv(a.output_dir/"fuel_coverage.csv",index=False)
    f=list(a.closure_dir.rglob("closure_hourly.csv"))
    if len(f)!=1: raise ValueError("Expected unique closure archive")
    d=pd.read_csv(f[0]);d["time"]=pd.to_datetime(d.time,utc=True);d=d[d.ba.isin(BAS)]
    # Require all fuel categories reported in each BA-year, never fill missing with zero.
    rows=[]
    for (year,ba),g in raw.groupby(["year","respondent"]):
        w=g.pivot(index="time",columns="fueltype",values="value")
        h=w.sum(axis=1,min_count=len(w.columns)).rename("fuel_sum_mw").reset_index()
        h["ba"]=ba;h["year"]=year;rows.append(h)
    z=d.merge(pd.concat(rows),on=["year","ba","time"],how="left",validate="one_to_one")
    z["fuel_closure_mw"]=z.fuel_sum_mw-z.NG
    z["admitted"]=False
    z.to_csv(a.output_dir/"fuel_closure_hourly.csv",index=False)
    h=z[np.isfinite(z.fuel_closure_mw)].copy();h["abs_error"]=h.fuel_closure_mw.abs()
    q=h.groupby(["year","ba"]).agg(hours=("time","size"),mae_mw=("abs_error","mean"),bias_mw=("fuel_closure_mw","mean"),max_abs_mw=("abs_error","max")).reset_index()
    q.to_csv(a.output_dir/"fuel_closure_summary.csv",index=False);print(q.to_json(orient="records"))
if __name__=="__main__": main()
