# D8 B2 temporal validation

Source: Actions run 46963168462, job 143832606482, artifact d8-erco-b2-validation. Screening: job 143756615968, 220 evaluations. Validation: 24 monthly LPs. All results remain provisional.

| Year | B0 | B1 | B2 |
|---|---:|---:|---:|
| 2024 | 0.1677099395 | 0.1590105887 | 0.1501653048 |
| 2025 | 0.1550601900 | 0.1468762396 | 0.1479763961 |

Metric: arithmetic mean of six technology RMSE values normalized by annual technology nameplate stock. B2 versus B1: training improvement 5.56%, temporal holdout deterioration 0.75%. B2 versus B0: 2025 improvement 4.57%.

| Season | 2024 B1 | 2024 B2 | 2025 B1 | 2025 B2 |
|---|---:|---:|---:|---:|
| DJF | .1581151277 | .1496671122 | .1550431907 | .1388767543 |
| MAM | .1791368133 | .1567742396 | .1626866119 | .1846863559 |
| JJA | .1302814149 | .1252337842 | .1300937099 | .1139069534 |
| SON | .1601701743 | .1601701743 | .1338748575 | .1338748575 |

2025 monthly B2 vs B1: six improvements, three ties, three deteriorations (March-May). Selected seasonal IDs DJF/JJA B1_008, MAM B1_001, SON B1_006. These are effective parameters, not measured physical availability or market costs.

Retain the previously specified B1 primary B3 weather integration baseline. B2 remains a sensitivity; do not construct a hybrid using 2025 performance. The 2025 period is no longer untouched for subsequent model selection. Spring deterioration is consistent with temporal parameter instability, not proof of its cause. No empirical dispatch admission.
