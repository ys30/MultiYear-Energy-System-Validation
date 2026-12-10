"""Audit observed EIA-930 series coverage before D8 empirical admission."""
import argparse
from pathlib import Path
import pandas as pd
import numpy as np
BAS={"AZPS","CISO","ERCO","IPCO","PACW","PNM","PSCO"}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input-dir",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    f=list(a.input_dir.rglob("reconciled.csv"))
    if len(f)!=1: raise ValueError("Expected one reconciled archive")
    d=pd.read_csv(f[0])
    d["time"]=pd.to_datetime(d.period,utc=True)
    d["year"]=d.time.dt.year
    d=d[d.ba.isin(BAS)&d.year.isin([2024,2025])].copy()
    if d.empty or d.duplicated(["ba","series","time"]).any(): raise ValueError("Invalid observed keys")
    d["api"]=pd.to_numeric(d.api,errors="coerce")
    d["finite"]=np.isfinite(d.api)
    d["negative"]=d.finite & d.api.lt(0)
    s=d.groupby(["year","ba","series"]).agg(records=("time","size"),valid=("finite","sum"),negative=("negative","sum"),first=("time","min"),last=("time","max")).reset_index()
    s["expected_hours"]=s.year.map({2024:8784,2025:8760})
    s["coverage"]=s.valid/s.expected_hours
    s["admitted"]=False
    a.output_dir.mkdir(parents=True,exist_ok=True)
    s.to_csv(a.output_dir/"observed_series_coverage.csv",index=False)
    print(s.to_json(orient="records",date_format="iso"))
if __name__=="__main__": main()
