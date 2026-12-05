"""Extract frozen E3 existing record-year cohort; no physical lineage inference."""
import argparse
import csv
import math
from pathlib import Path
from paper_a1_unmatched_status import URL

def calculate(con):
    return con.execute(f"""
    WITH base AS (
      SELECT year(report_date)::INTEGER yr, plant_id_eia::VARCHAR plant,
        generator_id::VARCHAR generator, operational_status status, capacity_mw::DOUBLE mw
      FROM read_parquet('{URL}') WHERE year(report_date) BETWEEN 2023 AND 2025
    ), pairs AS (
      SELECT 2023 y UNION ALL SELECT 2024
    )
    SELECT y year_a, y+1 year_b, a.yr source_year, a.plant plant_id_eia,
      a.generator generator_id, a.mw capacity_mw,
      CASE WHEN a.yr=y THEN 'only_in_earlier_year' ELSE 'only_in_later_year' END side,
      EXISTS(SELECT 1 FROM base b WHERE b.yr=2*y+1-a.yr AND b.plant=a.plant) plant_present
    FROM pairs JOIN base a ON a.yr IN (y,y+1)
    WHERE a.status='existing' AND NOT EXISTS (
      SELECT 1 FROM base b WHERE b.yr=2*y+1-a.yr AND b.plant=a.plant AND b.generator=a.generator)
    ORDER BY y, side, a.plant, a.generator
    """).fetchall()

def validate(rows):
    assert len(rows)==1203
    assert len({(r[0],r[2],r[3],r[4]) for r in rows})==len(rows)
    assert all(r[3] and r[4] and r[5] is not None and math.isfinite(r[5]) and r[5]>=0 for r in rows)
    assert math.isclose(sum(r[5] for r in rows),15095.9,abs_tol=0.001)
    priority=[r for r in rows if r[7]]
    assert len(priority)==140
    assert math.isclose(sum(r[5] for r in priority),2711.2,abs_tol=0.001)
    lost=[r for r in priority if r[6]=='only_in_earlier_year']
    assert len(lost)==20
    assert math.isclose(sum(r[5] for r in lost),1214.1,abs_tol=0.001)
    return sorted(priority,key=lambda r:(r[6]!='only_in_earlier_year',-r[5],r[0],r[3],r[4]))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output-dir',type=Path,required=True)
    args=p.parse_args()
    import duckdb
    rows=calculate(duckdb.connect())
    priority=validate(rows)
    args.output_dir.mkdir(parents=True,exist_ok=True)
    for name,data in [('e3_existing_cohort',rows),('e3_priority_queue',priority)]:
        with (args.output_dir/(name+'.csv')).open('w',newline='') as f:
            w=csv.writer(f)
            w.writerow(['year_a','year_b','source_year','plant_id_eia','generator_id','capacity_mw','side','plant_present'])
            w.writerows(data)
    print(f'Validated {len(rows)} existing records; {len(priority)} priority records; physical lineage unresolved')

if __name__=='__main__':
    main()
