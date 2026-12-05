"""D7.2 provisional capacity input audit; no empirical dispatch admission."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
BAS={"AZPS","CISO","ERCO","IPCO","PACW","PNM","PSCO"}
THERMAL={"Natural Gas Fired Combined Cycle","Natural Gas Fired Combustion Turbine","Natural Gas Steam Turbine","Natural Gas Internal Combustion Engine","Conventional Steam Coal","Petroleum Liquids","Petroleum Coke","Other Gases"}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input-dir",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    files=list(a.input_dir.rglob("e4_op_stock_by_ba_technology.csv"))
    if len(files)!=1: raise ValueError("Missing or ambiguous stock archive")
    d=pd.read_csv(files[0])
    d=d[(d.year_a==2024)&(d.year_b==2025)&d.ba.isin(BAS)]
    if d.duplicated(["ba","technology","category"]).any(): raise ValueError("Duplicate stock keys")
    if not np.isfinite(d[["earlier_mw","later_mw"]]).all().all() or d[["earlier_mw","later_mw"]].lt(0).any().any(): raise ValueError("Invalid capacity")
    rows=[]
    for year,col in [(2024,"earlier_mw"),(2025,"later_mw")]:
        g=d.groupby(["ba","technology"])[col].sum().reset_index(name="capacity_mw")
        g["year"]=year
        g["class"]=np.where(g.technology.isin(THERMAL),"thermal_candidate",np.where(g.technology.eq("Onshore Wind Turbine"),"wind",np.where(g.technology.eq("Solar Photovoltaic"),"solar","excluded_pending_review")))
        rows.append(g)
    out=pd.concat(rows,ignore_index=True)
    if set(out.ba)!=BAS: raise ValueError("Incomplete BA coverage")
    out["admitted"]=False
    a.output_dir.mkdir(parents=True,exist_ok=True)
    out.to_csv(a.output_dir/"capacity_by_technology.csv",index=False)
    s=out.groupby(["year","ba","class"]).capacity_mw.sum().reset_index()
    s.to_csv(a.output_dir/"capacity_class_summary.csv",index=False)
    print(s.to_json(orient="records"))
if __name__=="__main__": main()
