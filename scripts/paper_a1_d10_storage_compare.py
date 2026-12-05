"""Compare frozen D9 and D10 on identical support; no empirical admission."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
FUELS=["COL","NG","NUC","SUN","WAT","WND"]
MODELS=["control","wind","solar","combined"]
def main():
    p=argparse.ArgumentParser()
    for k in ["baseline","storage","gate","output"]: p.add_argument("--"+k+"-dir",type=Path,required=True)
    a=p.parse_args()
    def read(root,name):
        fs=list(root.rglob(name))
        if len(fs)!=1: raise ValueError("Expected unique "+name+" in "+str(root))
        return pd.read_csv(fs[0])
    def hourly(root):
        h=read(root,"hourly.csv")
        h["time"]=pd.to_datetime(h.time,utc=True)
        if h.time.duplicated().any() or not h.admitted.astype(str).str.lower().eq("false").all(): raise ValueError("Invalid input")
        h=h.set_index("time").sort_index()
        if len(h)!=1344 or not h.groupby([h.index.year,h.index.month]).size().eq(168).all(): raise ValueError("Invalid support")
        return h
    q=read(a.gate_dir,"paired_target_screen.csv").query("ba=='ERCO'").set_index("fueltype")
    rows=[];fuel=[]
    reference=hourly(a.baseline_dir/"d9-dispatch-control")
    for m in MODELS:
        for duration in [0,2,4,8]:
            h=hourly(a.baseline_dir/("d9-dispatch-"+m) if duration==0 else a.storage_dir/f"d10-{m}-{duration}h")
            if not h.index.equals(reference.index): raise ValueError("Support mismatch")
            cols=["target_mw"]+["observed_"+k for k in FUELS]
            if not np.allclose(h[cols],reference[cols],equal_nan=True): raise ValueError("Observation mismatch")
            for year in [2024,2025]:
                cap=q["stock_mw_train" if year==2024 else "stock_mw_test"]
                for month in [2,5,8,11]:
                    g=h[(h.index.year==year)&(h.index.month==month)]
                    scores=[]
                    for k in FUELS:
                        e=g[k]-g["observed_"+k]
                        score=np.sqrt((e**2).mean())/cap[k]
                        scores.append(score)
                        fuel.append(dict(year=year,month=month,scenario=m,duration=duration,fuel=k,nrmse=score,bias_mw=e.mean(),generation_mwh=g[k].sum(),admitted=False))
                    if not np.isfinite(scores).all(): raise ValueError("Invalid score")
                    charge=g.charge_mw if duration else pd.Series(0.,index=g.index)
                    discharge=g.discharge_mw if duration else pd.Series(0.,index=g.index)
                    if not np.isfinite(charge).all() or not np.isfinite(discharge).all(): raise ValueError("Invalid storage")
                    if min(charge.min(),discharge.min()) < -1e-6: raise ValueError("Negative storage flow")
                    balance=g[FUELS].sum(axis=1)+g.boundary_supply-g.boundary_sink+discharge-charge-g.target_mw
                    if balance.abs().max()>1e-3: raise ValueError("Balance failed")
                    rows.append(dict(year=year,month=month,scenario=m,duration=duration,nrmse=np.mean(scores),thermal_mwh=g[["COL","NG","NUC"]].sum().sum(),boundary_supply_mwh=g.boundary_supply.sum(),boundary_sink_mwh=g.boundary_sink.sum(),charge_mwh=charge.sum(),discharge_mwh=discharge.sum(),loss_mwh=charge.sum()-discharge.sum(),simultaneous_hours=int(((charge>1e-6)&(discharge>1e-6)).sum()),simultaneous_mwh=np.minimum(charge,discharge).sum(),curtailment_mwh=g.curtailment_mw.sum() if duration else np.nan,admitted=False))
    s=pd.DataFrame(rows)
    keys=["year","month","scenario"]
    metrics=["nrmse","thermal_mwh","boundary_supply_mwh","boundary_sink_mwh"]
    base=s.query("duration==0")[keys+metrics]
    paired=s.merge(base,on=keys,suffixes=("","_zero"),validate="many_to_one")
    for k in metrics: paired["delta_"+k]=paired[k]-paired[k+"_zero"]
    ctrl=paired.query("scenario=='control'")[["year","month","duration"]+["delta_"+k for k in metrics]]
    paired=paired.merge(ctrl,on=["year","month","duration"],suffixes=("","_control"),validate="many_to_one")
    for k in metrics: paired["interaction_"+k]=paired["delta_"+k]-paired["delta_"+k+"_control"]
    if len(paired)!=128: raise ValueError("Expected 128 scenarios")
    a.output_dir.mkdir(parents=True,exist_ok=True)
    paired.to_csv(a.output_dir/"paired_storage.csv",index=False)
    pd.DataFrame(fuel).to_csv(a.output_dir/"fuel_metrics.csv",index=False)
    summary=paired.groupby(["scenario","duration"],as_index=False)[["nrmse","charge_mwh","discharge_mwh","loss_mwh","simultaneous_hours","simultaneous_mwh"]+["delta_"+k for k in metrics]+["interaction_"+k for k in metrics]].mean()
    summary["admitted"]=False
    summary.to_csv(a.output_dir/"summary.csv",index=False)
    print(summary.to_json(orient="records"))
if __name__=="__main__": main()
