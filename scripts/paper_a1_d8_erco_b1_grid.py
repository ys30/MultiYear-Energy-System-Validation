"""Prespecified B1 candidate grid; no test-year observations or fitting."""
import argparse
from pathlib import Path
import itertools
import pandas as pd
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    rows=[]
    for i,(coal,gas,nuclear,order) in enumerate(itertools.product(
        [.80,.90,1.0],[.70,.85,1.0],[.85,.95,1.0],["coal_first","gas_first"])):
        rows.append(dict(candidate=f"B1_{i:03d}",coal_cap=coal,gas_cap=gas,nuclear_cap=nuclear,
                         coal_cost=35 if order=="coal_first" else 50,
                         gas_cost=50 if order=="coal_first" else 35,
                         training_year=2024,validation_year=2025,admitted=False))
    a.output_dir.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(a.output_dir/"candidate_grid.csv",index=False)
    print(f"{len(rows)} prespecified candidates; no fitting performed")
if __name__=="__main__": main()
