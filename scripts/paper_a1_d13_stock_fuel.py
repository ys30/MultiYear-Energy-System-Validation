"""Annual stock versus observed fuel output: diagnostic only, not availability."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
MAP={"NG":"gas","COL":"coal","NUC":"nuclear","WND":"wind","SUN":"solar","WAT":"hydro","OIL":"oil"}
def classify(t):
    t=t.lower()
    if "pumped storage" in t or "batter" in t: return "storage"
    if "natural gas" in t: return "gas"
    if "coal" in t: return "coal"
    if "nuclear" in t: return "nuclear"
    if "wind" in t: return "wind"
    if "solar" in t: return "solar"
    if "hydroelectric" in t: return "hydro"
    if "petroleum" in t: return "oil"
    return "unmapped"
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--stock-dir",type=Path,required=True)
    p.add_argument("--fuel-dir",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    def one(root,name):
        f=list(root.rglob(name))
        if len(f)!=1: raise ValueError("Expected unique "+name)
        return pd.read_csv(f[0])
    s=one(a.stock_dir,"e4_op_stock_by_ba_technology.csv")
    s=s[(s.year_a==2024)&(s.year_b==2025)&s.ba.isin(["AZPS","CISO","ERCO","IPCO","PACW","PNM","PSCO"])].copy()
    s["class"]=s.technology.map(classify)
    stock=[]
    for year,col in [(2024,"earlier_mw"),(2025,"later_mw")]:
        g=s.groupby(["ba","class"])[col].sum().reset_index(name="stock_mw");g["year"]=year;stock.append(g)
    stock=pd.concat(stock,ignore_index=True)
    f=one(a.fuel_dir,"fuel_source.csv")
    f["time"]=pd.to_datetime(f.period,utc=True);f["year"]=f.time.dt.year
    f=f.rename(columns={"respondent":"ba"});f["value"]=pd.to_numeric(f.value,errors="coerce")
    if f.duplicated(["ba","time","fueltype"]).any(): raise ValueError("Duplicate fuel keys")
    f["class"]=f.fueltype.map(MAP)
    h=f[f["class"].notna() & np.isfinite(f.value)].merge(stock,on=["year","ba","class"],how="left",validate="many_to_one")
    h["ratio"]=h.value/h.stock_mw.where(h.stock_mw>0)
    h["above_stock"]=h.ratio.gt(1)
    h["negative"]=h.value.lt(0)
    h["admitted"]=False
    q=h.groupby(["year","ba","fueltype","class"],dropna=False).agg(hours=("value","size"),stock_mw=("stock_mw","first"),signed_mwh=("value","sum"),peak_mw=("value","max"),p95_ratio=("ratio",lambda x:x.quantile(.95)),above_stock_hours=("above_stock","sum"),negative_hours=("negative","sum")).reset_index()
    q["observed_mean_stock_ratio"]=q.signed_mwh/(q.hours*q.stock_mw.where(q.stock_mw>0))
    q["admitted"]=False
    a.output_dir.mkdir(parents=True,exist_ok=True)
    stock.to_csv(a.output_dir/"stock_classes.csv",index=False)
    q.to_csv(a.output_dir/"stock_fuel_diagnostics.csv",index=False)
    f[["year","ba","fueltype","class"]].drop_duplicates().to_csv(a.output_dir/"fuel_mapping_audit.csv",index=False)
    print(q.to_json(orient="records"))
if __name__=="__main__": main()
