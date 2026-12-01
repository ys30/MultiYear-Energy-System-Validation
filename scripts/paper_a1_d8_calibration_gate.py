"""Screen fuel targets for temporal calibration; never infer availability or admit dispatch."""
import argparse
from pathlib import Path
import pandas as pd
import numpy as np
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input-dir",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    p.add_argument("--min-coverage",type=float,default=.95)
    a=p.parse_args()
    if not 0<a.min_coverage<=1: raise ValueError("Invalid coverage threshold")
    def read(name):
        f=list(a.input_dir.rglob(name))
        if len(f)!=1: raise ValueError("Expected unique "+name)
        return pd.read_csv(f[0])
    m=read("fuel_missingness.csv").rename(columns={"fuel":"fueltype"})
    s=read("stock_fuel_diagnostics.csv")
    keys=["year","ba","fueltype"]
    if m.duplicated(keys).any() or s.duplicated(keys).any(): raise ValueError("Duplicate fuel keys")
    d=m.merge(s,on=keys,how="left",validate="one_to_one")
    d["expected"]=d.year.map({2024:8784,2025:8760})
    d["coverage"]=d.valid/d.expected
    d["target_eligible"]=d.coverage.ge(a.min_coverage)&d.stock_mw.gt(0)&d.hours.eq(d.valid)
    d["capacity_consistent"]=d.stock_mw.gt(0)&d.above_stock_hours.eq(0)
    d["strict_candidate"]=d.target_eligible&d.capacity_consistent
    d["admitted"]=False
    fields=["ba","fueltype","coverage","target_eligible","stock_mw","above_stock_hours","strict_candidate"]
    train=d[d.year.eq(2024)][fields]
    test=d[d.year.eq(2025)][fields]
    q=train.merge(test,on=["ba","fueltype"],how="outer",suffixes=("_train","_test"),validate="one_to_one")
    q["paired_target_eligible"]=q.target_eligible_train.eq(True)&q.target_eligible_test.eq(True)
    q["paired_strict_candidate"]=q.strict_candidate_train.eq(True)&q.strict_candidate_test.eq(True)
    q["admitted"]=False
    # Only 2024 diagnostics may inform parameter selection; 2025 is target screening only.
    t=d[d.year.eq(2024)&d.strict_candidate][["ba","fueltype","stock_mw","p95_ratio","observed_mean_stock_ratio"]].copy()
    t["parameter_status"]="diagnostic_not_availability"
    t["admitted"]=False
    a.output_dir.mkdir(parents=True,exist_ok=True)
    d.to_csv(a.output_dir/"annual_target_screen.csv",index=False)
    q.to_csv(a.output_dir/"paired_target_screen.csv",index=False)
    t.to_csv(a.output_dir/"training_only_diagnostics.csv",index=False)
    sensitivity=[]
    for threshold in [.90,.95,.98,.99]:
        z=d.copy()
        z["eligible"]=z.coverage.ge(threshold)&z.stock_mw.gt(0)&z.hours.eq(z.valid)
        u=z.pivot(index=["ba","fueltype"],columns="year",values="eligible").reindex(columns=[2024,2025])
        for (ba,fuel),v in u.iterrows():
            sensitivity.append(dict(threshold=threshold,ba=ba,fueltype=fuel,train_eligible=bool(v[2024]==True),test_eligible=bool(v[2025]==True),paired_eligible=bool(v[2024]==True and v[2025]==True),admitted=False))
    pd.DataFrame(sensitivity).to_csv(a.output_dir/"coverage_threshold_sensitivity.csv",index=False)
    print(q.to_json(orient="records"))
if __name__=="__main__": main()
