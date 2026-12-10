"""Frozen D9/D10 mechanism accounting, not causal or operational validation."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
FUELS=["COL","NG","NUC","SUN","WAT","WND"]
def main():
    p=argparse.ArgumentParser()
    for k in ["baseline","storage","weather","gate","output"]: p.add_argument("--"+k+"-dir",type=Path,required=True)
    a=p.parse_args()
    def read(root,name):
        fs=list(root.rglob(name))
        if len(fs)!=1: raise ValueError("Expected unique "+name)
        return pd.read_csv(fs[0])
    def hourly(root):
        h=read(root,"hourly.csv")
        h["time"]=pd.to_datetime(h.time,utc=True)
        if h.time.duplicated().any() or not h.admitted.astype(str).str.lower().eq("false").all(): raise ValueError("Invalid hourly input")
        return h.set_index("time").sort_index()
    q=read(a.gate_dir,"paired_target_screen.csv").query("ba=='ERCO'").set_index("fueltype")
    w=read(a.weather_dir,"weather_profiles.csv")
    w["time"]=pd.to_datetime(w.time,utc=True)
    w=w.pivot(index="time",columns="tech",values="hybrid_cf")
    rows=[]
    for m in ["control","wind","solar","combined"]:
        root=a.baseline_dir/("d9-dispatch-"+m)
        b=hourly(root)
        c=read(root,"training_climatology.csv")
        c=c.set_index(list(c.columns[:2]))
        for duration in [2,4,8]:
            h=hourly(a.storage_dir/f"d10-{m}-{duration}h")
            if not h.index.equals(b.index) or len(h)!=1344: raise ValueError("Support mismatch")
            for (year,month),g in h.groupby([h.index.year,h.index.month]):
                z=b.loc[g.index]
                if len(g)!=168 or not np.allclose(g.target_mw,z.target_mw): raise ValueError("Window mismatch")
                stock=q["stock_mw_train" if year==2024 else "stock_mw_test"]
                cf=c.reindex(pd.MultiIndex.from_arrays([g.index.month,g.index.hour])).set_axis(g.index)
                for tech,k in [("wind","WND"),("solar","SUN")]:
                    if m in [tech,"combined"]: cf[k]=w.loc[g.index,tech].clip(0,1)
                available=sum(cf[k]*stock[k] for k in ["SUN","WND"])
                cur0=available-z[["SUN","WND"]].sum(axis=1)
                cur1=available-g[["SUN","WND"]].sum(axis=1)
                if not np.isfinite(cur0).all() or min(cur0.min(),cur1.min()) < -1e-3 or not np.allclose(cur1,g.curtailment_mw,atol=1e-3,rtol=0): raise ValueError("Curtailment audit failed")
                delta=(g[FUELS]-z[FUELS]).sum()
                loss=(g.charge_mw-g.discharge_mw).sum()
                boundary=(g.boundary_supply-z.boundary_supply-g.boundary_sink+z.boundary_sink).sum()
                if abs(delta.sum()+boundary-loss)>.168: raise ValueError("Energy decomposition failed")
                avoided=cur0.sum()-cur1.sum()
                if abs(delta.SUN+delta.WND-avoided)>.001: raise ValueError("Renewable decomposition failed")
                power=float(g.soc_mwh.max())
                residual=g.target_mw-available
                rows.append(dict(year=year,month=month,scenario=m,duration=duration,**{"delta_"+k:delta[k] for k in FUELS},loss_mwh=loss,boundary_delta_mwh=boundary,curtailment_zero_mwh=cur0.sum(),curtailment_storage_mwh=cur1.sum(),avoided_curtailment_mwh=avoided,discharge_mwh=g.discharge_mw.sum(),soc_max_mwh=power,residual_std_mw=residual.std(),residual_ramp_abs_mean_mw=residual.diff().abs().mean(),admitted=False))
    r=pd.DataFrame(rows)
    if len(r)!=96: raise ValueError("Expected 96 windows")
    a.output_dir.mkdir(parents=True,exist_ok=True)
    r.to_csv(a.output_dir/"energy_decomposition.csv",index=False)
    s=r.groupby(["scenario","duration"],as_index=False).mean(numeric_only=True).drop(columns=["year","month"])
    s.to_csv(a.output_dir/"summary.csv",index=False)
    print(s.to_json(orient="records"))
if __name__=="__main__": main()
