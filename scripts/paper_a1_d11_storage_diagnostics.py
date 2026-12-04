"""Exploratory storage mechanism diagnostics on frozen hourly outputs."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
def main():
    p=argparse.ArgumentParser()
    for k in ["storage","weather","baseline","gate","output"]: p.add_argument("--"+k+"-dir",type=Path,required=True)
    a=p.parse_args()
    def read(root,name):
        f=list(root.rglob(name))
        if len(f)!=1: raise ValueError("Expected unique "+name)
        return pd.read_csv(f[0])
    q=read(a.gate_dir,"paired_target_screen.csv").query("ba=='ERCO'").set_index("fueltype")
    w=read(a.weather_dir,"weather_profiles.csv")
    w["time"]=pd.to_datetime(w.time,utc=True)
    w=w.pivot(index="time",columns="tech",values="hybrid_cf")
    rows=[]
    for m in ["control","wind","solar","combined"]:
        c=read(a.baseline_dir/("d9-dispatch-"+m),"training_climatology.csv")
        c=c.set_index(list(c.columns[:2]))
        for duration in [2,4,8]:
            root=a.storage_dir/f"d10-{m}-{duration}h"
            h=read(root,"hourly.csv")
            h["time"]=pd.to_datetime(h.time,utc=True)
            if h.time.duplicated().any() or len(h)!=1344 or not h.admitted.astype(str).str.lower().eq("false").all(): raise ValueError("Invalid support")
            h=h.set_index("time").sort_index()
            s=read(root,"storage_metrics.csv").set_index(["year","month"])
            for (year,month),g in h.groupby([h.index.year,h.index.month]):
                if len(g)!=168 or not (g.index[1:]-g.index[:-1]==pd.Timedelta(hours=1)).all(): raise ValueError("Incomplete window")
                r=s.loc[(year,month)]
                cap=float(r.energy_mwh);power=float(r.power_mw)
                if min(cap,power)<=0 or abs(cap-power*duration)>1e-5: raise ValueError("Invalid capacity")
                soc=g.soc_mwh/cap
                if not np.isfinite(g[["soc_mwh","charge_mw","discharge_mw"]]).all().all() or soc.min() < -1e-7 or soc.max()>1+1e-7: raise ValueError("SOC bounds")
                prev=np.roll(g.soc_mwh.to_numpy(),1)
                if np.max(np.abs(g.soc_mwh.to_numpy()-prev-.9*g.charge_mw.to_numpy()+g.discharge_mw.to_numpy()/.9))>1e-3: raise ValueError("SOC recursion")
                stock=q["stock_mw_train" if year==2024 else "stock_mw_test"]
                cf=c.reindex(pd.MultiIndex.from_arrays([g.index.month,g.index.hour])).set_axis(g.index)
                for tech,k in [("wind","WND"),("solar","SUN")]:
                    if m in [tech,"combined"]: cf[k]=w.loc[g.index,tech].clip(0,1)
                residual=g.target_mw-sum(cf[k]*stock[k] for k in ["SUN","WND"])
                if not np.isfinite(residual).all(): raise ValueError("Residual missing")
                rows.append(dict(year=year,month=month,scenario=m,duration=duration,discharge_mwh=g.discharge_mw.sum(),equivalent_discharge_cycles=g.discharge_mw.sum()/cap,mean_soc=soc.mean(),full_hours=int((soc>=.99).sum()),empty_hours=int((soc<=.01).sum()),residual_std_mw=residual.std(),mean_abs_ramp_mw=residual.diff().abs().mean(),max_up_ramp_mw=residual.diff().max(),admitted=False))
    r=pd.DataFrame(rows)
    if len(r)!=96: raise ValueError("Expected 96 windows")
    p=r.pivot(index=["year","month","duration"],columns="scenario",values="discharge_mwh")
    p["combined_minus_control"]=p.combined-p.control
    loo=[]
    for d,g in p.groupby(level="duration"):
        for ix in g.index:
            z=g.drop(ix)
            loo.append(dict(duration=d,excluded_year=ix[0],excluded_month=ix[1],mean_difference_mwh=z.combined_minus_control.mean(),ratio_of_sums=z.combined.sum()/z.control.sum() if z.control.sum()>0 else np.nan,admitted=False))
    corr=[]
    for (m,d),g in r.groupby(["scenario","duration"]):
        for k in ["residual_std_mw","mean_abs_ramp_mw","max_up_ramp_mw"]:
            corr.append(dict(scenario=m,duration=d,metric=k,spearman=g[k].rank().corr(g.discharge_mwh.rank()),n=len(g),admitted=False))
    a.output_dir.mkdir(parents=True,exist_ok=True)
    r.to_csv(a.output_dir/"storage_diagnostics.csv",index=False)
    p.to_csv(a.output_dir/"paired_discharge.csv")
    pd.DataFrame(loo).to_csv(a.output_dir/"leave_one_window_out.csv",index=False)
    pd.DataFrame(corr).to_csv(a.output_dir/"exploratory_correlations.csv",index=False)
    print(r.groupby(["scenario","duration"],as_index=False)[["equivalent_discharge_cycles","mean_soc","full_hours","empty_hours"]].mean().to_json(orient="records"))
if __name__=="__main__": main()
