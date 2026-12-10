"""D7.2 isolated covered-fleet dispatch sensitivity; not empirical reliability."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import pypsa

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--profiles",type=Path,required=True)
    p.add_argument("--capacity",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    p.add_argument("--bas",nargs="+",default=["ERCO","CISO","PNM","AZPS","IPCO","PACW","PSCO"])
    p.add_argument("--availability",type=float,default=.85)
    p.add_argument("--storage-hours",type=float,default=0)
    p.add_argument("--storage-power-fraction",type=float,default=.05)
    a=p.parse_args()
    if a.storage_hours<0 or not 0<a.storage_power_fraction<=1: raise ValueError("Invalid storage parameters")
    if not 0<a.availability<=1: raise ValueError("Invalid availability")
    d=pd.read_csv(a.profiles)
    c=pd.read_csv(a.capacity)
    d=d[d.ba.isin(a.bas)].copy()
    d.time=pd.to_datetime(d.time,utc=True).dt.tz_localize(None)
    keys=["year","month","ba","scenario"]
    if d.duplicated(keys+["time"]).any(): raise ValueError("Duplicate profile keys")
    cols=["demand_mw","wind_mw","solar_mw"]
    if not np.isfinite(d[cols]).all().all() or d[cols].lt(0).any().any(): raise ValueError("Invalid profile")
    rows=[]
    for (year,month,ba,scenario),g in d.groupby(keys):
        g=g.sort_values("time").set_index("time")
        stock=c[(c.year==year)&(c.ba==ba)].set_index("class").capacity_mw
        if stock.index.has_duplicates or not {"thermal_candidate","wind","solar"}.issubset(stock.index): raise ValueError("Invalid stock")
        if not np.isfinite(stock).all() or stock.lt(0).any(): raise ValueError("Invalid stock values")
        if a.storage_hours and (len(g)!=168 or not g.index.to_series().diff().iloc[1:].eq(pd.Timedelta(hours=1)).all()): continue
        n=pypsa.Network()
        n.set_snapshots(g.index)
        n.add("Bus","BA")
        n.add("Load","demand",bus="BA",p_set=g.demand_mw)
        for tech in ("wind","solar"):
            avail=g[tech+"_mw"]
            cap=float(stock[tech])
            if cap<=0 or avail.max()>cap+1e-5: raise ValueError(f"Profile exceeds stock {year} {ba} {tech}")
            n.add("Generator",tech,bus="BA",p_nom=cap,p_max_pu=avail/cap,marginal_cost=0)
        n.add("Generator","thermal",bus="BA",p_nom=float(stock.thermal_candidate),p_max_pu=a.availability,marginal_cost=50)
        n.add("Generator","boundary_slack",bus="BA",p_nom=float(g.demand_mw.max()),marginal_cost=10000)
        if a.storage_hours:
            n.add("StorageUnit","battery",bus="BA",p_nom=float(g.demand_mw.max())*a.storage_power_fraction,max_hours=a.storage_hours,efficiency_store=.9,efficiency_dispatch=.9,cyclic_state_of_charge=True,marginal_cost=.01)
        status,condition=n.optimize(solver_name="highs")
        if status!="ok" or condition!="optimal": raise RuntimeError(f"Solver {status} {condition}")
        dispatch=n.generators_t.p
        battery=n.storage_units_t.p["battery"] if a.storage_hours else pd.Series(0.,index=g.index)
        if (dispatch.sum(axis=1)+battery-g.demand_mw).abs().max()>1e-4: raise ValueError("Balance error")
        rows.append(dict(year=year,month=month,ba=ba,scenario=scenario,availability=a.availability,storage_hours=a.storage_hours,storage_discharge_mwh=battery.clip(lower=0).sum(),storage_charge_mwh=-battery.clip(upper=0).sum(),hours=len(g),thermal_mwh=dispatch.thermal.sum(),boundary_slack_mwh=dispatch.boundary_slack.sum(),curtailment_mwh=(g.wind_mw+g.solar_mw-dispatch.wind-dispatch.solar).sum(),objective=float(n.objective),admitted=False))
    out=pd.DataFrame(rows)
    expected=len(a.bas)*8*6
    if a.storage_hours:
        expected=int(d.groupby(keys).size().eq(168).sum())
    if len(out)!=expected: raise ValueError("Incomplete LP cohort")
    a.output_dir.mkdir(parents=True,exist_ok=True)
    out.to_csv(a.output_dir/"dispatch_sensitivity.csv",index=False)
    metrics=["thermal_mwh","boundary_slack_mwh","curtailment_mwh","objective"]
    base=out[out.scenario=="control"].drop(columns="scenario")
    paired=out.merge(base,on=["year","month","ba"],suffixes=("","_base"),validate="many_to_one")
    if len(paired)!=len(out) or not paired.hours.eq(paired.hours_base).all(): raise ValueError("Unpaired dispatch support")
    for m in metrics: paired[m+"_delta"]=paired[m]-paired[m+"_base"]
    paired.to_csv(a.output_dir/"paired_dispatch.csv",index=False)
    for axis in ("ba","year","month"):
        s=paired.groupby([axis,"scenario"])[[m+"_delta" for m in metrics]].mean().reset_index()
        s.to_csv(a.output_dir/f"dispatch_{axis}.csv",index=False)
        print(axis,s.to_json(orient="records"))
    print(out.groupby("scenario")[["thermal_mwh","boundary_slack_mwh","curtailment_mwh","objective"]].mean().to_json())
if __name__=="__main__": main()
