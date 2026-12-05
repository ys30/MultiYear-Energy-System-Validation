"""Compare cost cases on identical support; no empirical admission."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
FUELS=["COL","NG","NUC","SUN","WAT","WND"]
def main():
    p=argparse.ArgumentParser()
    for k in ["baseline","storage","cost","gate","output"]: p.add_argument("--"+k+"-dir",type=Path,required=True)
    a=p.parse_args()
    def read(root,name):
        f=list(root.rglob(name))
        if len(f)!=1: raise ValueError("Expected unique "+name+" in "+str(root))
        return pd.read_csv(f[0])
    q=read(a.gate_dir,"paired_target_screen.csv").query("ba=='ERCO'").set_index("fueltype")
    rows=[];ref=None
    for cost,(coal,gas) in {"S0":(35,50),"S1":(40,45),"S2":(45,45),"S3":(50,35)}.items():
        for m in ["control","wind","solar","combined"]:
            for d in [0,2,4,8]:
                root=(a.baseline_dir/f"d9-dispatch-{m}" if d==0 else a.storage_dir/f"d10-{m}-{d}h") if cost=="S0" else a.cost_dir/f"d12-{cost}-{m}-{d}h"
                h=read(root,"hourly.csv")
                h["time"]=pd.to_datetime(h.time,utc=True)
                h=h.set_index("time").sort_index()
                if len(h)!=1344 or h.index.duplicated().any() or not h.admitted.astype(str).str.lower().eq("false").all(): raise ValueError("Invalid support")
                cols=["target_mw"]+["observed_"+k for k in FUELS]
                if ref is None: ref=h[cols].copy()
                if not h.index.equals(ref.index) or not np.allclose(h[cols],ref,equal_nan=True): raise ValueError("Support mismatch")
                for k in ["charge_mw","discharge_mw"]:
                    if k not in h:
                        if d!=0: raise ValueError("Missing storage")
                        h[k]=0.
                if not np.isfinite(h[FUELS+["charge_mw","discharge_mw","boundary_supply","boundary_sink","target_mw"]]).all().all(): raise ValueError("Nonfinite dispatch")
                if (h[FUELS+["charge_mw","discharge_mw","boundary_supply","boundary_sink"]]<-1e-6).any().any(): raise ValueError("Negative dispatch")
                if (h[FUELS].sum(axis=1)+h.boundary_supply-h.boundary_sink+h.discharge_mw-h.charge_mw-h.target_mw).abs().max()>1e-3: raise ValueError("Balance")
                for (y,mo),g in h.groupby([h.index.year,h.index.month]):
                    if len(g)!=168: raise ValueError("Incomplete window")
                    stock=q["stock_mw_train" if y==2024 else "stock_mw_test"]
                    errors=[np.sqrt(((g[k]-g["observed_"+k])**2).mean())/stock[k] for k in FUELS]
                    if not np.isfinite(errors).all(): raise ValueError("Missing score")
                    energy=g[FUELS].sum()
                    charge=g.charge_mw.sum();discharge=g.discharge_mw.sum()
                    if abs(.9*charge-discharge/.9)>1e-3: raise ValueError("Cyclic balance")
                    obj=energy.COL*coal+energy.NG*gas+energy.NUC*10+energy.WAT*5+(g.boundary_supply.sum()+g.boundary_sink.sum())*10000+.01*discharge
                    rows.append(dict(cost=cost,scenario=m,duration=d,year=y,month=mo,nrmse=np.mean(errors),**{k:energy[k] for k in FUELS},coal_gas=energy.COL+energy.NG,charge_mwh=charge,discharge_mwh=discharge,loss_mwh=charge-discharge,boundary_supply=g.boundary_supply.sum(),boundary_sink=g.boundary_sink.sum(),objective=obj,simultaneous_hours=int(((g.charge_mw>1e-6)&(g.discharge_mw>1e-6)).sum()),admitted=False))
    r=pd.DataFrame(rows)
    if len(r)!=512: raise ValueError("Expected 512 cases")
    keys=["cost","scenario","year","month"]
    metrics=["nrmse"]+FUELS+["coal_gas","discharge_mwh","loss_mwh","boundary_supply","boundary_sink","objective"]
    z=r[r.duration==0][keys+metrics]
    paired=r.merge(z,on=keys,suffixes=("","_zero"),validate="many_to_one")
    for k in metrics: paired["delta_"+k]=paired[k]-paired[k+"_zero"]
    # Renewable dispatch change equals avoided curtailment at fixed availability.
    paired["avoided_curtailment_mwh"]=paired.delta_SUN+paired.delta_WND
    ctrl=paired[paired.scenario=="control"][["cost","duration","year","month","discharge_mwh","nrmse"]]
    paired=paired.merge(ctrl,on=["cost","duration","year","month"],suffixes=("","_control"),validate="many_to_one")
    paired["weather_discharge_difference"]=paired.discharge_mwh-paired.discharge_mwh_control
    paired["weather_nrmse_difference"]=paired.nrmse-paired.nrmse_control
    summary=paired.groupby(["cost","scenario","duration"],as_index=False)[metrics+["delta_"+k for k in metrics]+["avoided_curtailment_mwh","weather_discharge_difference","weather_nrmse_difference"]].mean()
    loo=[]
    for (cost,d),g in paired[paired.scenario=="combined"].groupby(["cost","duration"]):
        for i,x in g.iterrows():
            t=g.drop(i)
            loo.append(dict(cost=cost,duration=d,excluded_year=x.year,excluded_month=x.month,mean_discharge_difference=t.weather_discharge_difference.mean(),mean_nrmse_difference=t.weather_nrmse_difference.mean(),admitted=False))
    a.output_dir.mkdir(parents=True,exist_ok=True)
    paired.to_csv(a.output_dir/"paired_cost.csv",index=False)
    summary["admitted"]=False
    summary.to_csv(a.output_dir/"summary.csv",index=False)
    pd.DataFrame(loo).to_csv(a.output_dir/"leave_one_window_out.csv",index=False)
    print(summary[summary.scenario=="combined"].to_json(orient="records"))
if __name__=="__main__": main()
