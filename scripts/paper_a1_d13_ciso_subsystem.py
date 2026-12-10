"""Outcome-conditioned CISO subsystem; never full BA dispatch or forecast."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import pypsa
F=["COL","NG","NUC","OIL","SUN","WND"]
COST=dict(COL=35,NG=50,NUC=10,OIL=80,SUN=0,WND=0)
def main():
    p=argparse.ArgumentParser()
    for k in ["fuel","gate","boundary","weather","output"]: p.add_argument("--"+k+"-dir",type=Path,required=True)
    a=p.parse_args()
    def read(root,name):
        fs=list(root.rglob(name))
        if len(fs)!=1: raise ValueError("Expected unique "+name)
        return pd.read_csv(fs[0])
    q=read(a.gate_dir,"paired_target_screen.csv").query("ba=='CISO'").set_index("fueltype").loc[F]
    assert q.paired_strict_candidate.eq(True).all()
    f=read(a.fuel_dir,"fuel_source.csv").query("respondent=='CISO' and fueltype in @F").copy()
    f["time"]=pd.to_datetime(f.period,utc=True)
    f["value"]=pd.to_numeric(f.value,errors="coerce").replace([np.inf,-np.inf],np.nan)
    obs=f.pivot(index="time",columns="fueltype",values="value").reindex(columns=F)
    train=obs[obs.index.year==2024].div(q.stock_mw_train).clip(0,1)
    clim=train.groupby([train.index.month,train.index.hour]).mean()
    b=read(a.boundary_dir,"ciso_signed_boundary.csv")
    b["time"]=pd.to_datetime(b.time,utc=True);b=b.set_index("time")
    fs=list(a.weather_dir.rglob("paired.csv"))
    assert len(fs)==8
    w=pd.concat([pd.read_csv(x) for x in fs]).query("ba=='CISO'").copy()
    w["time"]=pd.to_datetime(w.time,utc=True)
    assert not w.duplicated(["time","tech"]).any()
    rows=[];hours=[];audit=[]
    for month in [2,5,8]:
        prepared=[]
        for year,split in [(2024,"train"),(2025,"test")]:
            ix=pd.date_range(f"{year}-{month:02d}-01",periods=168,freq="h",tz="UTC")
            actual=obs.reindex(ix)
            stock=q["stock_mw_"+split]
            target=actual.sum(axis=1,min_count=len(F))
            boundary=b.reindex(ix)
            profiles=clim.reindex(pd.MultiIndex.from_arrays([ix.month,ix.hour])).set_axis(ix)
            ok=np.isfinite(actual).all(axis=1)&target.ge(0)&boundary.closure_eligible.eq(True)&np.isfinite(boundary.target)&np.isfinite(profiles).all(axis=1)
            hybrid={}
            for tech,k in [("wind","WND"),("solar","SUN")]:
                g=w[w.tech.eq(tech)].set_index("time").reindex(ix)
                cap=float(stock[k])
                valid=np.isfinite(g.modeled_mw)&np.isfinite(g.covered_capacity_mw)&g.covered_capacity_mw.gt(0)&g.covered_capacity_mw.le(cap+.001)&g.modeled_mw.ge(-1e-6)&g.modeled_mw.le(g.covered_capacity_mw+.001)
                ok &= valid
                hybrid[k]=(g.modeled_mw+(cap-g.covered_capacity_mw).clip(lower=0)*profiles[k])/cap
                audit.append(dict(year=year,month=month,tech=tech,valid_hours=int(valid.sum()),stock_mw=cap,covered_max=g.covered_capacity_mw.max(),admitted=False))
            audit.append(dict(year=year,month=month,tech="joint",valid_hours=int(ok.sum()),admitted=False))
            prepared.append((year,ix,actual,stock,target,boundary,profiles,hybrid,bool(ok.all())))
        if not all(x[-1] for x in prepared): continue
        for year,ix,actual,stock,target,boundary,profiles,hybrid,_ in prepared:
            snap=ix.tz_localize(None)
            for scenario in ["control","wind","solar","combined"]:
                n=pypsa.Network();n.set_snapshots(snap);n.add("Bus","CISO")
                n.add("Load","conditional_target",bus="CISO",p_set=pd.Series(target.values,index=snap))
                for k in F:
                    upper=.85
                    if k in ["SUN","WND"]:
                        use=scenario=="combined" or scenario=={"SUN":"solar","WND":"wind"}[k]
                        upper=pd.Series((hybrid[k] if use else profiles[k]).clip(0,1).values,index=snap)
                    n.add("Generator",k,bus="CISO",p_nom=float(stock[k]),p_max_pu=upper,marginal_cost=COST[k])
                bound=float(target.abs().max()+stock.sum())
                n.add("Generator","boundary_supply",bus="CISO",p_nom=bound,marginal_cost=10000)
                n.add("Generator","boundary_sink",bus="CISO",p_nom=bound,sign=-1,marginal_cost=10000)
                status,condition=n.optimize(solver_name="highs")
                if (status,condition)!=("ok","optimal"): raise RuntimeError(str((status,condition)))
                pred=n.generators_t.p.set_axis(ix)
                assert (pred[F].sum(axis=1)+pred.boundary_supply-pred.boundary_sink-target).abs().max()<=.001
                h=pred.copy()
                h["target_mw"]=target;h["omitted_mw"]=boundary.target-target
                h["year"]=year;h["month"]=month;h["scenario"]=scenario;h["admitted"]=False
                for k in F:
                    e=pred[k]-actual[k]
                    rows.append(dict(year=year,month=month,scenario=scenario,fuel=k,nrmse=float(np.sqrt((e**2).mean())/stock[k]),bias_mw=e.mean(),admitted=False))
                    h["observed_"+k]=actual[k]
                hours.append(h)
    a.output_dir.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(audit).to_csv(a.output_dir/"support_audit.csv",index=False)
    print(pd.DataFrame(audit).to_string(index=False))
    if hours:
        pd.concat(hours).to_csv(a.output_dir/"hourly.csv",index_label="time")
        m=pd.DataFrame(rows);m.to_csv(a.output_dir/"metrics.csv",index=False)
        print(m.groupby(["year","scenario"]).nrmse.mean().to_string())
    else: print("No matched complete windows; no dispatch executed")
if __name__=="__main__": main()
