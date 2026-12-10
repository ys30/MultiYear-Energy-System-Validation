"""Diagnose boundary closure without modifying observed data or admitting dispatch."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
def main():
    p=argparse.ArgumentParser();p.add_argument("--input-dir",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True);a=p.parse_args()
    f=list(a.input_dir.rglob("closure_hourly.csv"))
    if len(f)!=1: raise ValueError("Expected unique closure archive")
    d=pd.read_csv(f[0]);d["time"]=pd.to_datetime(d.time,utc=True)
    if d.duplicated(["ba","time"]).any(): raise ValueError("Duplicate boundary keys")
    rows=[];monthly=[];extreme=[]
    for (year,ba),g in d.groupby(["year","ba"]):
        g=g.sort_values("time").set_index("time")
        if not g.index.to_series().diff().dropna().eq(pd.Timedelta(hours=1)).all(): raise ValueError("Noncontiguous annual grid")
        base=g.closure_eligible.astype(str).str.lower().eq("true")
        # All candidate lags scored on identical support; no correction selected.
        candidates={}
        for field in ["NG","TI","raw_value"]:
            for lag in [-2,-1,0,1,2]:
                x=g[["NG","TI","raw_value"]].copy()
                x[field]=x[field].where(base).shift(lag)
                candidates[(field,lag)]=x.NG-x.raw_value-x.TI
        common=base & pd.DataFrame(candidates).notna().all(axis=1)
        for (field,lag),e in candidates.items():
            v=e[common]
            rows.append(dict(year=year,ba=ba,field=field,lag_hours=lag,hours=len(v),mae_mw=v.abs().mean(),bias_mw=v.mean(),admitted=False))
        h=g[base].copy();h["abs_error"]=h.closure_mw.abs()
        for month,k in h.groupby(h.index.month):
            monthly.append(dict(year=year,ba=ba,month=month,hours=len(k),mae_mw=k.abs_error.mean(),bias_mw=k.closure_mw.mean(),max_abs_mw=k.abs_error.max(),negative_other_hours=int(k.other_generation_required_mw.lt(0).sum())))
        extreme.append(h.nlargest(20,"abs_error").reset_index())
    a.output_dir.mkdir(parents=True,exist_ok=True)
    s=pd.DataFrame(rows);s.to_csv(a.output_dir/"lag_diagnostics.csv",index=False)
    pd.DataFrame(monthly).to_csv(a.output_dir/"monthly_closure.csv",index=False)
    pd.concat(extreme).to_csv(a.output_dir/"extreme_hours.csv",index=False)
    print(s.loc[s.groupby(["year","ba"]).mae_mw.idxmin()].to_json(orient="records"))
if __name__=="__main__": main()
