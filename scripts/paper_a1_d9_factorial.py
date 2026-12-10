"""Matched 2x2 weather replacement effects; exploratory, no empirical admission."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
FUELS=["COL","NG","NUC","SUN","WAT","WND"]
MODELS=["control","wind","solar","combined"]
def main():
    p=argparse.ArgumentParser()
    for k in ["dispatch","gate","output"]: p.add_argument("--"+k+"-dir",type=Path,required=True)
    a=p.parse_args()
    def read(root,name):
        fs=list(root.rglob(name))
        if len(fs)!=1: raise ValueError("Expected unique "+name+" in "+str(root))
        return pd.read_csv(fs[0])
    q=read(a.gate_dir,"paired_target_screen.csv").query("ba=='ERCO'").set_index("fueltype")
    models={}
    for m in MODELS:
        h=read(a.dispatch_dir/("d9-dispatch-"+m),"hourly.csv")
        h["time"]=pd.to_datetime(h.time,utc=True)
        if h.time.duplicated().any() or not h.admitted.astype(str).str.lower().eq("false").all(): raise ValueError("Invalid input")
        models[m]=h.set_index("time").sort_index()
    b=models["control"]
    if len(b)!=1344: raise ValueError("Unexpected common support")
    for h in models.values():
        if not h.index.equals(b.index): raise ValueError("Support mismatch")
        for k in ["target_mw"]+["observed_"+k for k in FUELS]:
            if not np.allclose(h[k],b[k],equal_nan=True): raise ValueError("Observation mismatch")
        if not np.isfinite(h[FUELS+["boundary_supply","boundary_sink"]]).all().all(): raise ValueError("Nonfinite dispatch")
    rows=[];boundary=[]
    for year in [2024,2025]:
        for month in [0,2,5,8,11]:
            mask=(b.index.year==year)&((b.index.month==month) if month else True)
            for m,h in models.items():
                g=h.loc[mask]
                boundary.append(dict(year=year,month=month,scenario=m,hours=len(g),supply_mwh=g.boundary_supply.sum(),sink_mwh=g.boundary_sink.sum(),admitted=False))
                for k in FUELS:
                    v=g[[k,"observed_"+k]].dropna()
                    if v.empty: raise ValueError("Empty support")
                    e=v[k]-v["observed_"+k]
                    cap=q.loc[k,"stock_mw_train" if year==2024 else "stock_mw_test"]
                    rows.append(dict(year=year,month=month,scenario=m,fuel=k,hours=len(v),nrmse=np.sqrt((e**2).mean())/cap,bias_mw=e.mean(),pred_mwh=v[k].sum(),observed_mwh=v["observed_"+k].sum(),admitted=False))
    s=pd.DataFrame(rows)
    agg=s.groupby(["year","month","scenario"],as_index=False).nrmse.mean().assign(fuel="ALL")
    t=pd.concat([s[["year","month","scenario","fuel","nrmse"]],agg]).pivot(index=["year","month","fuel"],columns="scenario",values="nrmse").reset_index()
    t["wind_vs_control"]=t.wind-t.control
    t["solar_vs_control"]=t.solar-t.control
    t["combined_vs_control"]=t.combined-t.control
    t["wind_main"]=((t.wind-t.control)+(t.combined-t.solar))/2
    t["solar_main"]=((t.solar-t.control)+(t.combined-t.wind))/2
    t["interaction"]=t.combined-t.wind-t.solar+t.control
    t["admitted"]=False
    a.output_dir.mkdir(parents=True,exist_ok=True)
    s.to_csv(a.output_dir/"fuel_metrics.csv",index=False)
    t.to_csv(a.output_dir/"factorial_effects.csv",index=False)
    pd.DataFrame(boundary).to_csv(a.output_dir/"boundary_metrics.csv",index=False)
    print(t.query("month==0 or fuel=='ALL'").to_json(orient="records"))
if __name__=="__main__": main()
