"""ERCO six-fuel conditional dispatch baseline with explicit signed boundary slack.
Not a validated operational model. Renewable profiles use 2024 calendar climatology.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import pypsa
FUELS=["COL","NG","NUC","SUN","WAT","WND"]
COST={"COL":35,"NG":50,"NUC":10,"SUN":0,"WAT":5,"WND":0}
def main():
    p=argparse.ArgumentParser()
    for name in ["fuel","gate","closure","output"]: p.add_argument("--"+name+"-dir",type=Path,required=True)
    p.add_argument("--selected-dir",type=Path)
    p.add_argument("--weather-dir",type=Path,required=True)
    p.add_argument("--scenario",choices=["control","wind","solar","combined"],required=True)
    p.add_argument("--storage-hours",type=int,choices=[0,2,4,8],required=True)
    p.add_argument("--cost-case",choices=["S1","S2","S3"],required=True)
    a=p.parse_args()
    def read(root,name):
        f=list(root.rglob(name))
        if len(f)!=1: raise ValueError("Expected unique "+name)
        return pd.read_csv(f[0])
    selected=None
    seasons={12:"DJF",1:"DJF",2:"DJF",3:"MAM",4:"MAM",5:"MAM",6:"JJA",7:"JJA",8:"JJA",9:"SON",10:"SON",11:"SON"}
    if a.selected_dir:
        selected=read(a.selected_dir,"selected_candidate.csv")
        if not selected.eligible.astype(str).str.lower().eq("true").all(): raise ValueError("Ineligible candidate")
        if "season" in selected:
            if len(selected)!=4 or set(selected.season)!=set(seasons.values()): raise ValueError("Invalid seasonal selection")
            selected=selected.set_index("season")
        elif len(selected)!=1: raise ValueError("Expected one annual candidate")
    def parameters(month):
        caps=dict(COL=.85,NG=.85,NUC=.85)
        costs=COST.copy()
        candidate="B0"
        if selected is not None:
            r=selected.loc[seasons[month]] if selected.index.name=="season" else selected.iloc[0]
            candidate=str(r.candidate)
            caps=dict(COL=float(r.coal_cap),NG=float(r.gas_cap),NUC=float(r.nuclear_cap))
            costs.update(COL=float(r.coal_cost),NG=float(r.gas_cost))
            if not all(0<v<=1 for v in caps.values()): raise ValueError("Invalid caps")
        return caps,costs,candidate
    q=read(a.gate_dir,"paired_target_screen.csv").query("ba=='ERCO'").set_index("fueltype").loc[FUELS]
    if not q.paired_strict_candidate.astype(str).str.lower().eq("true").all(): raise ValueError("Candidate gate failed")
    f=read(a.fuel_dir,"fuel_source.csv");f=f[(f.respondent=="ERCO")&f.fueltype.isin(FUELS)].copy()
    f["time"]=pd.to_datetime(f.period,utc=True);f["value"]=pd.to_numeric(f.value,errors="coerce")
    obs=f.pivot(index="time",columns="fueltype",values="value").reindex(columns=FUELS)
    d=read(a.closure_dir,"closure_hourly.csv").query("ba=='ERCO'").copy()
    d["time"]=pd.to_datetime(d.time,utc=True);d=d.set_index("time").sort_index()
    # Fit only on 2024. Calendar climatology is a baseline, not a weather model.
    train=obs[obs.index.year==2024]
    cap=q.stock_mw_train
    cf=train.div(cap).clip(0,1)
    climatology=cf.groupby([cf.index.month,cf.index.hour]).mean()
    w=read(a.weather_dir,"weather_profiles.csv")
    w["time"]=pd.to_datetime(w.time,utc=True)
    weather=w.pivot(index="time",columns="tech",values="hybrid_cf").dropna()
    if not np.isfinite(weather).all().all() or not ((weather>=0)&(weather<=1+1e-7)).all().all(): raise ValueError("Invalid weather profiles")
    if selected is None or selected.index.name=="season": raise ValueError("Frozen annual B1 required")
    rows=[];hourly=[];storage=[]
    for year,split in [(2024,"train"),(2025,"test")]:
        g=d[d.index.year==year].copy()
        g=g[g.closure_eligible.astype(str).str.lower().eq("true")]
        g=g[np.isfinite(g.raw_value)&np.isfinite(g.TI)]
        g=g.loc[g.index.intersection(weather.index)]
        target=g.raw_value+g.TI
        stock=q["stock_mw_"+split]
        profiles=climatology.reindex(pd.MultiIndex.from_arrays([g.index.month,g.index.hour])).set_axis(g.index)
        if profiles.isna().any().any(): raise ValueError("Missing training climatology")
        for tech,k in [("wind","WND"),("solar","SUN")]:
            if a.scenario in [tech,"combined"]: profiles[k]=weather.loc[g.index,tech].clip(0,1)
        for month in [2,5,8,11]:
            caps,costs,candidate=parameters(month)
            costs["COL"],costs["NG"]={"S1":(40,45),"S2":(45,45),"S3":(50,35)}[a.cost_case]
            ix=g.index[g.index.month==month];snap=ix.tz_localize(None)
            if not len(ix): raise ValueError("Empty month")
            n=pypsa.Network();n.set_snapshots(snap);n.add("Bus","ERCO")
            n.add("Load","net_demand",bus="ERCO",p_set=pd.Series(target.loc[ix].values,index=snap))
            for k in FUELS:
                upper=pd.Series(profiles.loc[ix,k].values,index=snap) if k in ["SUN","WND","WAT"] else caps[k]
                n.add("Generator",k,bus="ERCO",p_nom=float(stock[k]),p_max_pu=upper,marginal_cost=costs[k])
            bound=float(target.loc[ix].abs().max()+stock.sum())
            n.add("Generator","boundary_supply",bus="ERCO",p_nom=bound,marginal_cost=10000)
            n.add("Generator","boundary_sink",bus="ERCO",p_nom=bound,sign=-1,marginal_cost=10000)
            if len(ix)!=168 or not (ix[1:]-ix[:-1]==pd.Timedelta(hours=1)).all(): raise ValueError("Incomplete storage window")
            power=float(g.raw_value.loc[ix].max())*.05
            if a.storage_hours: n.add("StorageUnit","battery",bus="ERCO",p_nom=power,max_hours=a.storage_hours,efficiency_store=.9,efficiency_dispatch=.9,cyclic_state_of_charge=True,marginal_cost=.01)
            status,condition=n.optimize(solver_name="highs")
            if status!="ok" or condition!="optimal": raise RuntimeError(str((status,condition)))
            pred=n.generators_t.p.set_axis(ix)
            charge=n.storage_units_t.p_store.battery.set_axis(ix) if a.storage_hours else pd.Series(0.,index=ix)
            discharge=n.storage_units_t.p_dispatch.battery.set_axis(ix) if a.storage_hours else pd.Series(0.,index=ix)
            soc=n.storage_units_t.state_of_charge.battery.set_axis(ix) if a.storage_hours else pd.Series(0.,index=ix)
            balance=pred[FUELS].sum(axis=1)+pred.boundary_supply-pred.boundary_sink+discharge-charge-target.loc[ix]
            if abs(.9*charge.sum()-discharge.sum()/.9)>1e-3: raise ValueError("Cyclic storage energy balance failed")
            available=sum(profiles.loc[ix,k]*stock[k] for k in ["SUN","WND"])
            curtail=available-pred[["SUN","WND"]].sum(axis=1)
            if curtail.min() < -1e-3: raise ValueError("Renewable availability exceeded")
            storage.append(dict(year=year,month=month,scenario=a.scenario,cost_case=a.cost_case,storage_hours=a.storage_hours,power_mw=power,energy_mwh=power*a.storage_hours,charge_mwh=charge.sum(),discharge_mwh=discharge.sum(),loss_mwh=charge.sum()-discharge.sum(),curtailment_mwh=curtail.sum(),boundary_supply_mwh=pred.boundary_supply.sum(),boundary_sink_mwh=pred.boundary_sink.sum(),objective=n.objective,admitted=False))
            if balance.abs().max()>1e-3: raise ValueError("Balance failed")
            h=pred.copy();h["target_mw"]=target.loc[ix];h["year"]=year;h["month"]=month;h["admitted"]=False;h["candidate"]=candidate
            for k in FUELS:
                actual=obs[k].reindex(ix);valid=np.isfinite(actual)
                e=pred.loc[valid,k]-actual[valid]
                rows.append(dict(candidate=candidate,year=year,month=month,fuel=k,hours=int(valid.sum()),mae_mw=e.abs().mean(),rmse_mw=np.sqrt((e**2).mean()),bias_mw=e.mean(),pred_mwh=pred.loc[valid,k].sum(),observed_mwh=actual[valid].sum(),admitted=False))
                h["observed_"+k]=actual
            h["charge_mw"]=charge;h["discharge_mw"]=discharge;h["soc_mwh"]=soc;h["curtailment_mw"]=curtail;h["storage_hours"]=a.storage_hours;h["scenario"]=a.scenario;h["cost_case"]=a.cost_case
            hourly.append(h)
    a.output_dir.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(a.output_dir/"metrics.csv",index=False)
    pd.concat(hourly).to_csv(a.output_dir/"hourly.csv",index_label="time")
    pd.DataFrame(storage).to_csv(a.output_dir/"storage_metrics.csv",index=False)
    print(pd.DataFrame(storage).to_json(orient="records"))
    climatology.to_csv(a.output_dir/"training_climatology.csv")
    print("Completed eight window LPs; no empirical admission")
if __name__=="__main__": main()
