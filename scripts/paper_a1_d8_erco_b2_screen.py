"""Seasonal training-only merit-order screening equivalent to uncoupled linear dispatch.
Final selected candidate must be independently checked with PyPSA.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
FUELS=["COL","NG","NUC","SUN","WAT","WND"]
def main():
    p=argparse.ArgumentParser()
    for name in ["baseline","grid","gate","output"]: p.add_argument("--"+name+"-dir",type=Path,required=True)
    a=p.parse_args()
    def read(root,name,**kw):
        f=list(root.rglob(name))
        if len(f)!=1: raise ValueError("Expected unique "+name)
        return pd.read_csv(f[0],**kw)
    h=read(a.baseline_dir,"hourly.csv").query("year==2024").copy()
    h["time"]=pd.to_datetime(h.time,utc=True)
    if not len(h) or not h.time.dt.year.eq(2024).all(): raise ValueError("Invalid training data")
    q=read(a.gate_dir,"paired_target_screen.csv").query("ba=='ERCO'").set_index("fueltype")
    cap=q.loc[FUELS,"stock_mw_train"]
    c=read(a.baseline_dir,"training_climatology.csv",index_col=[0,1])
    prof=c.reindex(pd.MultiIndex.from_arrays([h.time.dt.month,h.time.dt.hour])).set_axis(h.index)
    if prof.isna().any().any(): raise ValueError("Missing climatology")
    grid=read(a.grid_dir,"candidate_grid.csv")
    grid=pd.concat([pd.DataFrame([dict(candidate="B0",coal_cap=.85,gas_cap=.85,nuclear_cap=.85,coal_cost=35,gas_cost=50)]),grid],ignore_index=True)
    rows=[]
    for season,months in {"DJF":[12,1,2],"MAM":[3,4,5],"JJA":[6,7,8],"SON":[9,10,11]}.items():
        mask=h.time.dt.month.isin(months).to_numpy()
        for r in grid.itertuples():
            upper={k:prof[k].to_numpy()*cap[k] for k in ["SUN","WND","WAT"]}
            upper.update(COL=np.full(len(h),r.coal_cap*cap.COL),NG=np.full(len(h),r.gas_cap*cap.NG),NUC=np.full(len(h),r.nuclear_cap*cap.NUC))
            cost=dict(SUN=0,WND=0,WAT=5,NUC=10,COL=r.coal_cost,NG=r.gas_cost)
            # Equal-cost renewable allocation is nonunique; use proportional allocation.
            residual=h.target_mw.to_numpy().clip(min=0)
            pred={}
            for price in sorted(set(cost.values())):
                ks=[k for k in FUELS if cost[k]==price]
                total=sum(upper[k] for k in ks)
                served=np.minimum(residual,total)
                for k in ks: pred[k]=np.divide(served*upper[k],total,out=np.zeros(len(h)),where=total>0)
                residual-=served
            errors=[]
            for k in FUELS:
                obs=h["observed_"+k].to_numpy();valid=np.isfinite(obs)&mask
                if not valid.any(): raise ValueError("No observations")
                errors.append(np.sqrt(np.mean((pred[k][valid]-obs[valid])**2))/cap[k])
            rows.append(dict(season=season,candidate=r.candidate,score=float(np.mean(errors)),boundary_supply_mwh=float(residual[mask].sum()),boundary_sink_mwh=float((-h.target_mw[mask].clip(upper=0)).sum()),admitted=False))
    s=pd.DataFrame(rows)
    base=s.loc[s.candidate.eq("B0")].set_index("season").boundary_supply_mwh
    s["eligible"]=s.boundary_supply_mwh.le(s.season.map(base)+1e-3)
    s=s.sort_values(["eligible","score","candidate"],ascending=[False,True,True])
    a.output_dir.mkdir(parents=True,exist_ok=True)
    s.to_csv(a.output_dir/"training_scores.csv",index=False)
    s.groupby("season",sort=False).head(1).merge(grid,on="candidate",suffixes=("","_grid")).to_csv(a.output_dir/"selected_candidate.csv",index=False)
    print(s.groupby("season",sort=False).head(1).to_json(orient="records"))
if __name__=="__main__": main()
