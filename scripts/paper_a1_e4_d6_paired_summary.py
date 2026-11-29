"""D6 paired descriptive analysis of frozen D5 artifacts; no admission or retuning."""
import argparse
from pathlib import Path
import pandas as pd

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input-dir",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    files=sorted((f for f in a.input_dir.rglob("metrics.csv") if f.parent.name=="d5"))
    if len(files)!=8: raise ValueError("Expected eight D5 metrics files")
    d=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
    keys=["year","month","ba"]
    models={"PV2":"PV0","PV2-D20":"PV0","PV2-D25":"PV0","W2":"W0"}
    if len(d)!=336 or d.duplicated(keys+["model"]).any(): raise ValueError("Invalid frozen cohort")
    if set(zip(d.year,d.month))!={(y,m) for y in (2024,2025) for m in (2,5,8,11)}: raise ValueError("Unexpected windows")
    if set(d.model)!=set(models)|set(models.values()): raise ValueError("Unexpected models")
    if not d.groupby(["year","month","model"]).size().eq(7).all(): raise ValueError("Incomplete BA cohort")
    if not (d.n+d.missing).eq(168).all(): raise ValueError("Invalid hour counts")
    if not d.admitted.astype(str).str.lower().eq("false").all(): raise ValueError("Unexpected admission")
    pairs=[]
    for model,base in models.items():
        x=d[d.model==model].merge(d[d.model==base],on=keys,validate="one_to_one",suffixes=("","_base"))
        if len(x)!=56 or not x.n.eq(x.n_base).all(): raise ValueError("Unpaired support")
        x["delta_nrmse"]=x.nrmse-x.nrmse_base
        x["win"]=x.delta_nrmse<0
        x["tie"]=x.delta_nrmse==0
        pairs.append(x[keys+["model","n","missing","delta_nrmse","win","tie"]])
    z=pd.concat(pairs,ignore_index=True)
    a.output_dir.mkdir(parents=True,exist_ok=True)
    z.to_csv(a.output_dir/"paired_deltas.csv",index=False)
    for label,cols in [("overall",["model"]),("year",["model","year"]),("season",["model","month"]),("ba",["model","ba"])]:
        s=z.groupby(cols).agg(records=("win","size"),wins=("win","sum"),ties=("tie","sum"),mean_delta=("delta_nrmse","mean"),median_delta=("delta_nrmse","median")).reset_index()
        s["win_rate"]=s.wins/s.records
        s.to_csv(a.output_dir/(label+".csv"),index=False)
        if label=="overall": print(s.to_json(orient="records"))
    d[(d.model=="PV0") & (d.missing>0)].to_csv(a.output_dir/"missing_support.csv",index=False)

    # Separate cluster resampling axes; exploratory, not joint inference.
    import random
    rng=random.Random(20261128)
    sensitivity=[]
    intervals=[]
    for model,g in z.groupby("model"):
        g=g.assign(window=g.year.astype(str)+"-"+g.month.astype(str))
        sensitivity.append(dict(model=model,axis="complete_case",excluded="incomplete",mean_delta=g.loc[g.missing==0,"delta_nrmse"].mean()))
        for axis in ("ba","window"):
            means=g.groupby(axis).delta_nrmse.mean().tolist()
            for key in sorted(g[axis].unique()):
                sensitivity.append(dict(model=model,axis=axis,excluded=key,mean_delta=g.loc[g[axis]!=key,"delta_nrmse"].mean()))
            draws=sorted(sum(rng.choices(means,k=len(means)))/len(means) for _ in range(10000))
            intervals.append(dict(model=model,axis=axis,clusters=len(means),replicates=10000,seed=20261128,lower=draws[249],upper=draws[9749]))
    pd.DataFrame(sensitivity).to_csv(a.output_dir/"exclusion_sensitivity.csv",index=False)
    pd.DataFrame(intervals).to_csv(a.output_dir/"cluster_bootstrap.csv",index=False)

if __name__=="__main__": main()
