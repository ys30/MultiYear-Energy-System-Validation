# D20b.10 ARCO radiation timestamp audit
Google ARCO README https://github.com/google-research/arco-era5/blob/main/README.md confirms exact store gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3, UTC, hourly 0.25-degree grid, ssrd parameter 169 J m^-2 and era5_sfc_rad.cfg. Google Earth Engine ERA5 documentation https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_HOURLY supports original ERA5 hour-ending accumulation convention; Earth Engine is a separate product. ECMWF ARCO product guide https://confluence.ecmwf.int/pages/viewpage.action?navigatingVersions=true&pageId=699689269 describes valid_time homogenization for a different store, not proof of Google ARCO transformation. Current PV midpoint t-30min and divide by 3600 are consistent with original convention, not yet directly verified for exact Google store. Next: inspect exact variable metadata and upstream transformation, compare matched hourly SSRD values with original ERA5 including midnight and daylight transition. Verify EIA hourly label separately. No model changes or new LP. Historical manifests 314693 negative records out of 3556560, min >= -.25 J/m2; not evidence of timestamp alignment.

## Direct store diagnostic (D20b.10.2)
Run 48108272093 succeeded; artifact 16190565587, independently recomputed ZIP SHA256 d777041be3f743cdc0fe81caefdd93481ceed68164fd885b5cad5199044696c0 matches API. Actual metadata: ssrd units J m**-2; time_attrs empty; encoding hours since 1900-01-01 00:00:00, proleptic_gregorian; dimensions time 1323648, latitude 721, longitude 1440; xarray 2026.12.0, pvlib 0.11.2. Eight 72-hour samples, two locations (35,-119 and 31,-99), February/August 2024/2025. Pooled diagnostics:

| Shift min | Positive SSRD >3600 J/m2 at elevation below -6 deg | Correlation |
|---:|---:|---:|
| -60 | 6 | 0.955601015674437 |
| -30 | 0 | 0.9729202496413728 |
| 0 | 12 | 0.9661279830887003 |
| 30 | 18 | 0.9361500723599168 |
| 60 | 36 | 0.8846857375043711 |

Both diagnostics favor the existing -30 minute midpoint among tested shifts. Descriptive daylight plausibility only, not proof of accumulation bounds or EIA alignment; no independent original ERA5 comparison. No new LP or changes to frozen results. Artifact expires 2027-03-08.
