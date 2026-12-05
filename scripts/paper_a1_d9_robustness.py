"""Exploratory robustness on frozen B3 dispatch artifacts."""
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
        if len(fs)!=1: raise ValueError("Expected unique "+name)
        return pd.read_csv(fs[0])
    q=read(a.gate_dir,"paired_target_screen.csv").query("ba=='ERCO'").set_index("fueltype")
    models={}
    for m in MODELS:
        h=read(a.dispatch_dir/("d9-dispatch-"+m),"hourly.csv")
        h["time"]=pd.to_datetime(h.time,utc=True)
        if h.time.duplicated().any() or not h.admitted.astype(str).str.lower().eq("false").all(): raise ValueError("Invalid input")
        models[m]=h.set_index("time").sort_index()
    b=models["control"]
    cols=FUELS+["boundary_supply","boundary_sink"]
    for h in models.values():
        if not h.index.equals(b.index): raise ValueError("Support mismatch")
        if not np.allclose(h[["target_mw"]+["observed_"+k for k in FUELS]],b[["target_mw"]+["observed_"+k for k in FUELS]],equal_nan=True): raise ValueError("Observation mismatch")
        if not np.isfinite(h[cols]).all().all(): raise ValueError("Nonfinite dispatch")
    if len(b)!=1344 or not b.groupby([b.index.year,b.index.month]).size().eq(168).all(): raise ValueError("Unexpected windows")
    inter=models["combined"][cols]-models["wind"][cols]-models["solar"][cols]+b[cols]
    balance=inter[FUELS].sum(axis=1)+inter.boundary_supply-inter.boundary_sink
    if balance.abs().max()>0.0041: raise ValueError("Interaction balance failed")
    rows=[];summary=[]
    for year in [2024,2025]:
        cap=q["stock_mw_train" if year==2024 else "stock_mw_test"]
        for month in [0,2,5,8,11]:
            mask=(b.index.year==year)&((b.index.month!=month) if month else True)
            scores={}
            for m,h in models.items():
                g=h.loc[mask]
                scores[m]=float(np.mean([np.sqrt(((g[k]-g["observed_"+k])**2).mean())/cap[k] for k in FUELS]))
            if not np.isfinite(list(scores.values())).all(): raise ValueError("Nonfinite score")
            rows.append(dict(year=year,excluded_month=month,hours=int(mask.sum()),**scores,combined_delta=scores["combined"]-scores["control"],admitted=False))
            ix=(inter.index.year==year)&((inter.index.month==month) if month else True)
            for k in cols:
                v=inter.loc[ix,k]
                summary.append(dict(year=year,month=month,component=k,hours=len(v),signed_mwh=v.sum(),absolute_mwh=v.abs().sum(),max_abs_mw=v.abs().max(),admitted=False))
    a.output_dir.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(a.output_dir/"leave_one_window_out.csv",index=False)
    pd.DataFrame(summary).to_csv(a.output_dir/"dispatch_interactions.csv",index=False)
    inter.assign(balance_mw=balance,admitted=False).to_csv(a.output_dir/"hourly_interactions.csv",index_label="time")
    print(pd.DataFrame(rows).to_json(orient="records"))
    print(pd.DataFrame(summary).query("month==0").to_json(orient="records"))
if __name__=="__main__": main()
