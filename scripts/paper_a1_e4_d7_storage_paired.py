"""Compare storage durations on identical complete windows, without empirical admission."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input-dir",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    files=sorted(a.input_dir.rglob("dispatch_sensitivity.csv"))
    if len(files)!=4: raise ValueError("Expected four duration archives")
    d=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
    keys=["year","month","ba","scenario"]
    if set(d.storage_hours)!={0,2,4,8} or d.duplicated(keys+["storage_hours"]).any(): raise ValueError("Invalid duration cohort")
    d=d[d.hours==168].copy()
    if len(d)!=1296 or not d.groupby("storage_hours").size().eq(324).all(): raise ValueError("Incomplete common cohort")
    if not d.admitted.astype(str).str.lower().eq("false").all(): raise ValueError("Unexpected admission")
    if not d.availability.eq(.85).all(): raise ValueError("Availability mismatch")
    metrics=["thermal_mwh","boundary_slack_mwh","curtailment_mwh","objective","storage_charge_mwh","storage_discharge_mwh"]
    if not np.isfinite(d[metrics]).all().all(): raise ValueError("Nonfinite metrics")
    base=d[d.storage_hours==0][keys+metrics]
    z=d.merge(base,on=keys,validate="many_to_one",suffixes=("","_zero"))
    if len(z)!=1296: raise ValueError("Unpaired duration support")
    for m in metrics: z[m+"_delta"]=z[m]-z[m+"_zero"]
    z["storage_loss_mwh"]=z.storage_charge_mwh-z.storage_discharge_mwh
    if (z.storage_loss_mwh < -1e-4).any(): raise ValueError("Negative storage loss")
    control=z[z.scenario=="control"][["year","month","ba","storage_hours"]+[m+"_delta" for m in metrics]]
    z=z.merge(control,on=["year","month","ba","storage_hours"],validate="many_to_one",suffixes=("","_control"))
    for m in metrics: z[m+"_interaction"]=z[m+"_delta"]-z[m+"_delta_control"]
    a.output_dir.mkdir(parents=True,exist_ok=True)
    z.to_csv(a.output_dir/"paired_storage.csv",index=False)
    cols=[m+"_delta" for m in metrics]+[m+"_interaction" for m in metrics]+["storage_loss_mwh"]
    for name,group in [("overall",["storage_hours","scenario"]),("ba",["ba","storage_hours","scenario"])]:
        s=z.groupby(group)[cols].mean().reset_index()
        s.to_csv(a.output_dir/(name+".csv"),index=False)
        if name=="overall": print(s.to_json(orient="records"))
if __name__=="__main__": main()
