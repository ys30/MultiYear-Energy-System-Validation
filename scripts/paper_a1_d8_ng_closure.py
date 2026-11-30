"""Fetch independent EIA930 NG and test signed observed boundary closure."""
import argparse,os,json,time,urllib.parse,urllib.request
from pathlib import Path
import pandas as pd
import numpy as np
BAS=["AZPS","CISO","ERCO","IPCO","PACW","PNM","PSCO"]
def fetch(year,key):
    params=[("api_key",key),("frequency","hourly"),("data[0]","value"),("facets[type][]","NG"),("start",f"{year}-01-01T00"),("end",f"{year}-12-31T23"),("length","5000"),("sort[0][column]","period"),("sort[0][direction]","asc"),("sort[1][column]","respondent"),("sort[1][direction]","asc")]+[("facets[respondent][]",b) for b in BAS]
    rows=[];total=None
    while total is None or len(rows)<total:
        url="https://api.eia.gov/v2/electricity/rto/region-data/data/?"+urllib.parse.urlencode(params+[("offset",str(len(rows)))])
        for attempt in range(4):
            try:
                with urllib.request.urlopen(url,timeout=60) as r: payload=json.load(r)
                break
            except Exception:
                if attempt==3: raise RuntimeError("EIA NG request failed") from None
                time.sleep(2**attempt)
        response=payload["response"];n=int(response["total"])
        if total is not None and n!=total: raise ValueError("Pagination total changed")
        total=n;page=response["data"]
        if not page: raise ValueError("Empty NG page")
        rows.extend(page)
    d=pd.DataFrame(rows)
    d["time"]=pd.to_datetime(d.period,utc=True)
    if not d.type.eq("NG").all() or set(d.respondent)!=set(BAS) or not d.time.dt.year.eq(year).all() or d.duplicated(["respondent","time"]).any(): raise ValueError("Invalid NG source keys")
    return d
def main():
    p=argparse.ArgumentParser();p.add_argument("--boundary",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True);a=p.parse_args()
    key=os.environ["EIA_API_KEY"]
    raw=pd.concat([fetch(y,key) for y in (2024,2025)],ignore_index=True)
    a.output_dir.mkdir(parents=True,exist_ok=True)
    raw.to_csv(a.output_dir/"ng_source.csv",index=False)
    n=raw[["respondent","time","value"]].rename(columns={"respondent":"ba","value":"NG"})
    n["NG"]=pd.to_numeric(n.NG,errors="coerce")
    d=pd.read_csv(a.boundary);d["time"]=pd.to_datetime(d.time,utc=True)
    z=d.merge(n,on=["ba","time"],how="left",validate="one_to_one")
    z["closure_eligible"]=z.eligible & np.isfinite(z.NG)
    z["closure_mw"]=(z.NG-z.raw_value-z.TI).where(z.closure_eligible)
    z["observed_other_mw"]=(z.NG-z.SUN-z.WND).where(z.closure_eligible)
    z["admitted"]=False
    z.to_csv(a.output_dir/"closure_hourly.csv",index=False)
    h=z[z.closure_eligible].copy();h["abs_error"]=h.closure_mw.abs()
    s=h.groupby(["year","ba"]).agg(hours=("time","size"),bias_mw=("closure_mw","mean"),mae_mw=("abs_error","mean"),max_abs_mw=("abs_error","max"),within_1mw=("abs_error",lambda x:int((x<=1).sum()))).reset_index()
    s.to_csv(a.output_dir/"closure_summary.csv",index=False);print(s.to_json(orient="records"))
if __name__=="__main__": main()
