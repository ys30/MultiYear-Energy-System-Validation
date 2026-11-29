"""D7.1 covered-fleet residual-demand sensitivity, not full BA net load."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--d5-dir",type=Path,required=True)
    p.add_argument("--demand-dir",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    files=sorted(a.d5_dir.rglob("paired.csv"))
    if len(files)!=8: raise ValueError("Expected eight frozen paired files")
    d=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
    d["time"]=pd.to_datetime(d.time,utc=True)
    d["year"]=d.time.dt.year
    d["month"]=d.time.dt.month
    keys=["year","month","ba","time"]
    if d.duplicated(keys+["tech"]).any(): raise ValueError("Duplicate generation keys")
    if set(d.tech)!={"wind","solar"}: raise ValueError("Unexpected technologies")
    w=d[d.tech=="wind"].merge(d[d.tech=="solar"],on=keys,suffixes=("_wind","_solar"),validate="one_to_one")
    demand=[]
    for (year,ba),g in w.groupby(["year","ba"]):
        f=list(a.demand_dir.rglob(f"e4_demand_{ba}_{year}.csv"))
        if len(f)!=1: raise ValueError(f"Missing or ambiguous demand {year} {ba}")
        x=pd.read_csv(f[0]);x["time"]=pd.to_datetime(x.period,utc=True)
        if not x.respondent.eq(ba).all(): raise ValueError("Demand BA mismatch")
        x["ba"]=ba
        demand.append(x[["ba","time","raw_value","qc_flag"]])
    q=w.merge(pd.concat(demand),on=["ba","time"],validate="one_to_one",how="left")
    q["eligible"]=q.qc_flag.eq("observed") & np.isfinite(q.raw_value) & q.raw_value.gt(0)
    cols=["proxy_mw_wind","modeled_mw_wind","proxy_mw_solar","modeled_mw_solar"]
    if not np.isfinite(q[cols]).all().all() or q[cols].lt(0).any().any(): raise ValueError("Invalid modeled generation")
    configs={"control":("proxy_mw_wind","proxy_mw_solar",1),"wind":("modeled_mw_wind","proxy_mw_solar",1),"solar20":("proxy_mw_wind","modeled_mw_solar",.8),"solar25":("proxy_mw_wind","modeled_mw_solar",.75),"combined20":("modeled_mw_wind","modeled_mw_solar",.8),"combined25":("modeled_mw_wind","modeled_mw_solar",.75)}
    rows=[]
    hourly=[]
    for (year,month,ba),g in q.groupby(keys[:3]):
        h=g[g.eligible].sort_values("time")
        if h.empty: raise ValueError("No observed common support")
        base=h.raw_value-h.proxy_mw_wind-h.proxy_mw_solar
        for name,(wind,solar,factor) in configs.items():
            r=h.raw_value-h[wind]-factor*h[solar]
            hourly.append(pd.DataFrame(dict(year=year,month=month,ba=ba,time=h.time,scenario=name,demand_mw=h.raw_value,wind_mw=h[wind],solar_mw=factor*h[solar],residual_mw=r)))
            ramp=r.diff().where(h.time.diff().eq(pd.Timedelta(hours=1)))
            rows.append(dict(year=year,month=month,ba=ba,scenario=name,n=len(h),missing=168-len(h),peak_time=str(h.loc[r.idxmax(),"time"]),base_peak_time=str(h.loc[base.idxmax(),"time"]),residual_peak_mw=r.max(),peak_delta_mw=r.max()-base.max(),observed_peak_mw=h.raw_value.max(),peak_delta_pct_demand=100*(r.max()-base.max())/h.raw_value.max(),residual_energy_mwh=r.sum(),energy_delta_mwh=(r-base).sum(),max_up_ramp_mw=ramp.max(),admitted=False))
    out=pd.DataFrame(rows)
    if len(out)!=336: raise ValueError("Incomplete scenario cohort")
    a.output_dir.mkdir(parents=True,exist_ok=True)
    out.to_csv(a.output_dir/"residual_sensitivity.csv",index=False)
    profiles=pd.concat(hourly,ignore_index=True)
    if profiles.duplicated(keys+["scenario"]).any() or len(profiles)!=out.n.sum(): raise ValueError("Invalid hourly scenario support")
    profiles.to_csv(a.output_dir/"dispatch_profiles.csv",index=False)
    q[keys+["eligible","qc_flag"]].to_csv(a.output_dir/"common_support.csv",index=False)
    wide=out.pivot(index=["year","month","ba"],columns="scenario",values="peak_delta_mw")
    for factor in (20,25):
        wide[f"interaction{factor}"]=wide[f"combined{factor}"]-wide.wind-wide[f"solar{factor}"]
    wide.to_csv(a.output_dir/"peak_interactions.csv")
    for axis in ("ba","year","month"):
        summary=out.groupby([axis,"scenario"]).agg(records=("n","size"),hours=("n","sum"),mean_peak_delta=("peak_delta_mw","mean"),mean_energy_delta=("energy_delta_mwh","mean"),mean_up_ramp=("max_up_ramp_mw","mean")).reset_index()
        summary.to_csv(a.output_dir/f"summary_{axis}.csv",index=False)
        print(axis,summary.to_json(orient="records"))
    print("interaction",wide[["interaction20","interaction25"]].describe().to_json())
    sensitivity=[]
    for excluded in ["none"]+sorted(out.ba.unique()):
        g=out if excluded=="none" else out[out.ba!=excluded]
        s=g.groupby("scenario").agg(records=("n","size"),mean_peak_delta=("peak_delta_mw","mean"),mean_normalized_delta=("peak_delta_pct_demand","mean")).reset_index()
        s["excluded"]=excluded
        sensitivity.append(s)
    s=pd.concat(sensitivity,ignore_index=True)
    s.to_csv(a.output_dir/"normalized_exclusion.csv",index=False)
    print("normalized",s.to_json(orient="records"))
    print(out.groupby("scenario").agg(records=("n","size"),mean_peak_delta=("peak_delta_mw","mean")).to_json())
if __name__=="__main__": main()
