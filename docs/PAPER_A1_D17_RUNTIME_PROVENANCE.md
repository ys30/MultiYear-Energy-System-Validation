# D17c.5 runtime provenance
D13i run 47592483665 job 145901821520 and D16 run 47674884382 job 146162264373: installation log lines match exactly in package names and versions. Both report HiGHS 1.16.1 git hash ae2dc9e. D13i workflow requests Python 3.12 on ubuntu-latest; exact patch and runner image not yet verified. The workflow pins pandas, numpy and pypsa but not highspy or transitive dependencies.

## Recovered installation manifest
Derived from successful pip installation log, not a complete pip freeze or hash-locked environment. No rerun performed.
```text
bottleneck==1.6.1
certifi==2026.11.20
cftime==1.6.6.1
click==8.5.1
cloudpickle==3.1.3
contourpy==1.4.0
cycler==0.12.1
dask==2026.11.0
deprecation==2.1.0
fonttools==4.69.1
fsspec==2026.9.0
geopandas==1.1.4
highspy==1.16.1
kiwisolver==1.5.1
linopy==0.10.1
locket==1.0.0
matplotlib==3.11.2
narwhals==2.30.0
netcdf4==1.7.5.1.post1
networkx==3.7
numexpr==2.14.2
numpy==2.1.3
packaging==26.4
pandas==2.2.3
partd==1.4.2
pillow==13.0.0
plotly==7.2.0
polars==2.2.0
polars-runtime-32==2.2.0
pyogrio==0.13.0
pyparsing==3.3.3
pyproj==3.8.0
pypsa==0.35.2
python-dateutil==4.0.0
pytz==2026.6
pyyaml==6.0.4
scipy==1.18.1
seaborn==0.13.2
shapely==2.0.7
toolz==1.2.0
tqdm==4.70.1
tzdata==2026.6
validators==0.36.0
xarray==2026.9.0
```

## Manuscript wording
The common five-fuel dispatch and observed-generation diagnostic were solved with PyPSA 0.35.2, Linopy 0.10.1 and HiGHS 1.16.1. The historical installation manifest is retained alongside workflow provenance. Exact environment reconstruction and numerical rerun have not been demonstrated.

## Inputs
D13i downloads pinned runs 47590899485 (profile transfer), 47570541721 (CISO), 47153989454 (ERCO control), 47555088334 (stock gate). These are run identifiers, not permanent archival identifiers. D5 meteorological product, EIA annual files and retrieval hashes remain to be checked. No empirical admission changes.
