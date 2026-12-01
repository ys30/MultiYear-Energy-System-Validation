"""Diagnose fuel reporting patterns without zero imputation."""
import argparse
from pathlib import Path
import pandas as pd
import numpy as np
def main():
    p=argparse.ArgumentParser();p.add_argument("--fuel-dir",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True);a=p.parse_args()
    f=list(a.fuel_dir.rglob("fuel_source.csv"))
    if len(f)!=1: raise ValueError("Expected unique fuel archive")
    d=pd.read_csv(f[0]);d["time"]=pd.to_datetime(d.period,utc=True);d["year"]=d.time.dt.year;d["value"]=pd.to_numeric(d.value,errors="coerce").replace([np.inf,-np.inf],np.nan)
    rows=[];patterns=[]
    for (year,ba),g in d.groupby(["year","respondent"]):
        idx=pd.date_range(f"{year}-01-01",f"{year+1}-01-01",freq="h",inclusive="left",tz="UTC")
        w=g.pivot(index="time",columns="fueltype",values="value").reindex(idx)
        for fuel in w:
            v=w[fuel];others=w.drop(columns=fuel)
            rows.append(dict(year=year,ba=ba,fuel=fuel,valid=int(v.notna().sum()),nonzero=int((v.notna() & v.ne(0)).sum()),missing=int(v.isna().sum()),first=str(v.first_valid_index()),last=str(v.last_valid_index()),complete_without_fuel=int(others.notna().all(axis=1).sum()),complete_all=int(w.notna().all(axis=1).sum())))
        for pattern,count in w.notna().apply(lambda r: "|".join(r.index[r]),axis=1).value_counts().items():
            patterns.append(dict(year=year,ba=ba,reported_fuels=pattern,hours=int(count)))
    a.output_dir.mkdir(parents=True,exist_ok=True)
    s=pd.DataFrame(rows);s.to_csv(a.output_dir/"fuel_missingness.csv",index=False);pd.DataFrame(patterns).to_csv(a.output_dir/"fuel_patterns.csv",index=False)
    print(s.to_json(orient="records"))
if __name__=="__main__": main()
