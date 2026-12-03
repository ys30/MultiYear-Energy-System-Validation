"""Exploratory covered-fleet replacement; remaining stock uses frozen climatology."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
def main():
    p=argparse.ArgumentParser()
    for k in ["weather","baseline","gate","output"]: p.add_argument("--"+k+"-dir",type=Path,required=True)
    a=p.parse_args()
    def read(root,name):
        fs=list(root.rglob(name))
        if len(fs)!=1: raise ValueError("Expected unique "+name)
        return pd.read_csv(fs[0])
    fs=list(a.weather_dir.rglob("paired.csv"))
    if len(fs)!=8: raise ValueError("Expected eight frozen windows")
    w=pd.concat([pd.read_csv(f).assign(source=str(f.relative_to(a.weather_dir))) for f in fs],ignore_index=True)
    w=w.query("ba=='ERCO'").copy()
    w["time"]=pd.to_datetime(w.time,utc=True)
    w["year"]=w.time.dt.year
    w["month"]=w.time.dt.month
    if set(zip(w.year,w.month))!={(y,m) for y in [2024,2025] for m in [2,5,8,11]}: raise ValueError("Unexpected windows")
    if w.duplicated(["time","tech"]).any(): raise ValueError("Duplicate weather")
    q=read(a.gate_dir,"paired_target_screen.csv").query("ba=='ERCO'").set_index("fueltype")
    h=read(a.baseline_dir,"hourly.csv")
    h["time"]=pd.to_datetime(h.time,utc=True)
    if h.time.duplicated().any(): raise ValueError("Duplicate baseline")
    c=read(a.baseline_dir,"training_climatology.csv")
    c=c.set_index(list(c.columns[:2]))
    rows=[]
    for (year,tech),g in w.groupby(["year","tech"]):
        k={"wind":"WND","solar":"SUN"}[tech]
        cap=float(q.loc[k,"stock_mw_train" if year==2024 else "stock_mw_test"])
        g=g.copy()
        v=g[["modeled_mw","covered_capacity_mw"]].to_numpy()
        if not np.isfinite(v).all() or (v[:,0]<-1e-6).any() or (v[:,1]<=0).any() or (v[:,0]>v[:,1]+1e-3).any(): raise ValueError("Invalid physical availability")
        if (v[:,1]>cap+1e-3).any(): raise ValueError("Covered capacity exceeds stock; reconcile scope")
        cf=c[k].reindex(pd.MultiIndex.from_arrays([g.time.dt.month,g.time.dt.hour])).to_numpy()
        if not np.isfinite(cf).all() or (cf<0).any() or (cf>1).any(): raise ValueError("Invalid climatology")
        g["stock_mw"]=cap
        g["covered_fraction"]=g.covered_capacity_mw/cap
        g["climatology_mw"]=cf*cap
        g["hybrid_mw"]=g.modeled_mw+np.maximum(0,cap-g.covered_capacity_mw)*cf
        g["hybrid_cf"]=g.hybrid_mw/cap
        g["admitted"]=False
        rows.append(g)
    z=pd.concat(rows)
    common=z.pivot(index="time",columns="tech",values="hybrid_cf").dropna().index.intersection(h.time)
    z=z[z.time.isin(common)]
    s=z.groupby(["year","month","tech"],as_index=False).agg(hours=("time","size"),stock_mw=("stock_mw","first"),coverage_min=("covered_fraction","min"),coverage_max=("covered_fraction","max"),physical_mwh=("modeled_mw","sum"),hybrid_mwh=("hybrid_mw","sum"),climatology_mwh=("climatology_mw","sum"))
    if len(s)!=16: raise ValueError("Missing common-support window")
    s["admitted"]=False
    a.output_dir.mkdir(parents=True,exist_ok=True)
    z.to_csv(a.output_dir/"weather_profiles.csv",index=False)
    s.to_csv(a.output_dir/"weather_coverage.csv",index=False)
    print(s.to_json(orient="records"))
if __name__=="__main__": main()
