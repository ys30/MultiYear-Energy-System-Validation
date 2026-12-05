"""D8 capacity boundary inventory; classification is not availability admission."""
import argparse
from pathlib import Path
import pandas as pd
import numpy as np
BAS={"AZPS","CISO","ERCO","IPCO","PACW","PNM","PSCO"}
def classify(t):
    t=t.lower()
    if "pumped storage" in t: return "pumped_storage"
    if "batter" in t: return "battery"
    if "nuclear" in t: return "nuclear"
    if "hydroelectric" in t: return "conventional_hydro"
    if "wind" in t: return "wind"
    if "solar photovoltaic" in t: return "solar_pv"
    if "solar thermal" in t: return "solar_thermal"
    if any(x in t for x in ("natural gas","coal","petroleum","other gases")): return "fossil_candidate"
    if any(x in t for x in ("biomass","wood","municipal solid waste","landfill gas","geothermal")): return "other_generation_candidate"
    return "unresolved"
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input-dir",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    f=list(a.input_dir.rglob("e4_op_stock_by_ba_technology.csv"))
    if len(f)!=1: raise ValueError("Missing unique stock archive")
    d=pd.read_csv(f[0])
    d=d[(d.year_a==2024)&(d.year_b==2025)&d.ba.isin(BAS)]
    if d.duplicated(["ba","technology","category"]).any(): raise ValueError("Duplicate stock")
    rows=[]
    for y,col in [(2024,"earlier_mw"),(2025,"later_mw")]:
        g=d.groupby(["ba","technology"])[col].sum().reset_index(name="capacity_mw")
        g["year"]=y
        g["boundary_class"]=g.technology.map(classify)
        g["admitted"]=False
        if set(g.ba)!=BAS or not np.isfinite(g.capacity_mw).all() or g.capacity_mw.lt(0).any(): raise ValueError("Invalid stock")
        if abs(g.capacity_mw.sum()-d[col].sum())>1e-5: raise ValueError("Stock conservation failure")
        rows.append(g)
    z=pd.concat(rows,ignore_index=True)
    a.output_dir.mkdir(parents=True,exist_ok=True)
    z.to_csv(a.output_dir/"boundary_technology.csv",index=False)
    s=z.groupby(["year","ba","boundary_class"]).capacity_mw.sum().reset_index()
    s.to_csv(a.output_dir/"boundary_classes.csv",index=False)
    print(s.to_json(orient="records"))
if __name__=="__main__": main()
