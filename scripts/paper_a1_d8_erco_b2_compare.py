"""Matched-support comparison of frozen ERCO B0/B1/B2 outputs."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
FUELS=["COL","NG","NUC","SUN","WAT","WND"]
def main():
    p=argparse.ArgumentParser()
    for k in ["b0","b1","b2","gate","output"]: p.add_argument("--"+k+"-dir",type=Path,required=True)
    a=p.parse_args()
    def read(root,name):
        f=list(root.rglob(name))
        if len(f)!=1: raise ValueError("Expected unique "+name)
        return pd.read_csv(f[0])
    q=read(a.gate_dir,"paired_target_screen.csv").query("ba=='ERCO'").set_index("fueltype")
    models={}
    for m in ["b0","b1","b2"]:
        h=read(getattr(a,m+"_dir"),"hourly.csv")
        h["time"]=pd.to_datetime(h.time,utc=True)
        if h.time.duplicated().any(): raise ValueError("Duplicate timestamps")
        if not h.admitted.astype(str).str.lower().eq("false").all(): raise ValueError("Unexpected admission")
        models[m]=h.set_index("time").sort_index()
    base=models["b0"]
    for m,h in models.items():
        if not h.index.equals(base.index): raise ValueError("Support mismatch")
        for k in ["target_mw"]+["observed_"+k for k in FUELS]:
            if not np.allclose(h[k],base[k],equal_nan=True): raise ValueError("Observation mismatch")
    season=base.index.month.map({12:"DJF",1:"DJF",2:"DJF",3:"MAM",4:"MAM",5:"MAM",6:"JJA",7:"JJA",8:"JJA",9:"SON",10:"SON",11:"SON"})
    rows=[];boundary=[]
    for scale,groups in [("annual",np.full(len(base),"all")),("season",season),("month",base.index.month)]:
        for year in [2024,2025]:
            for group in sorted(set(groups)):
                mask=(base.index.year==year)&(groups==group)
                for m,h in models.items():
                    g=h.loc[mask]
                    boundary.append(dict(scale=scale,year=year,group=group,model=m,hours=len(g),supply_mwh=g.boundary_supply.sum(),sink_mwh=g.boundary_sink.sum(),admitted=False))
                    for k in FUELS:
                        v=g[["observed_"+k,k]].dropna()
                        if v.empty: raise ValueError("Empty evaluation support")
                        e=v[k]-v["observed_"+k]
                        cap=q.loc[k,"stock_mw_train" if year==2024 else "stock_mw_test"]
                        rows.append(dict(scale=scale,year=year,group=group,model=m,fuel=k,hours=len(v),nrmse=np.sqrt((e**2).mean())/cap,bias_mw=e.mean(),admitted=False))
    s=pd.DataFrame(rows)
    t=s.groupby(["scale","year","group","model"]).nrmse.mean().unstack("model").reset_index()
    t["b2_minus_b1"]=t.b2-t.b1
    t["b2_minus_b0"]=t.b2-t.b0
    t["admitted"]=False
    a.output_dir.mkdir(parents=True,exist_ok=True)
    s.to_csv(a.output_dir/"paired_fuel_metrics.csv",index=False)
    t.to_csv(a.output_dir/"paired_period_metrics.csv",index=False)
    pd.DataFrame(boundary).to_csv(a.output_dir/"paired_boundary.csv",index=False)
    print(t.to_json(orient="records"))
if __name__=="__main__": main()
