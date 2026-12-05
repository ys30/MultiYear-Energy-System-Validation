"""D8 signed interchange common-support audit; no dispatch admission."""
import argparse
from pathlib import Path
import pandas as pd
import numpy as np
BAS={"AZPS","CISO","ERCO","IPCO","PACW","PNM","PSCO"}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--observed-dir",type=Path,required=True)
    p.add_argument("--demand-dir",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    f=list(a.observed_dir.rglob("reconciled.csv"))
    if len(f)!=1: raise ValueError("Expected one observed archive")
    d=pd.read_csv(f[0]);d["time"]=pd.to_datetime(d.period,utc=True)
    d=d[d.ba.isin(BAS)&d.series.isin(["SUN","WND","TI"])&d.time.dt.year.isin([2024,2025])]
    if d.duplicated(["ba","time","series"]).any(): raise ValueError("Duplicate observed keys")
    w=d.pivot(index=["ba","time"],columns="series",values="api").reset_index()
    rows=[]
    for year in (2024,2025):
        for ba in sorted(BAS):
            f=list(a.demand_dir.rglob(f"e4_demand_{ba}_{year}.csv"))
            if len(f)!=1: raise ValueError("Missing unique demand file")
            x=pd.read_csv(f[0]);x["time"]=pd.to_datetime(x.period,utc=True)
            if not x.respondent.eq(ba).all(): raise ValueError("BA mismatch")
            x=x.set_index("time").reindex(pd.date_range(f"{year}-01-01",f"{year+1}-01-01",freq="h",inclusive="left",tz="UTC"))
            x.index.name="time";x=x.reset_index();x["ba"]=ba
            q=x[["ba","time","raw_value","qc_flag"]].merge(w,on=["ba","time"],how="left",validate="one_to_one")
            q["year"]=year
            q["eligible"]=q.qc_flag.eq("observed") & q.raw_value.gt(0) & np.isfinite(q[["raw_value","SUN","WND","TI"]]).all(axis=1)
            # EIA TI convention: positive net exports, negative net imports.
            q["net_import_mw"]=-q.TI
            q["other_generation_required_mw"]=(q.raw_value+q.TI-q.SUN-q.WND).where(q.eligible)
            q["admitted"]=False
            rows.append(q)
    z=pd.concat(rows,ignore_index=True)
    if len(z)!=122808: raise ValueError("Annual grid mismatch")
    a.output_dir.mkdir(parents=True,exist_ok=True)
    z.to_csv(a.output_dir/"signed_boundary_hourly.csv",index=False)
    h=z[z.eligible]
    s=h.groupby(["year","ba"]).agg(hours=("time","size"),net_import_mwh=("net_import_mw","sum"),other_required_mwh=("other_generation_required_mw","sum"),negative_required_hours=("other_generation_required_mw",lambda x:int((x<0).sum()))).reset_index()
    s.to_csv(a.output_dir/"signed_boundary_summary.csv",index=False)
    print(s.to_json(orient="records"))
if __name__=="__main__": main()
