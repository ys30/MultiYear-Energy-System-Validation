# D17 metric sensitivity and figure archive
Metric audit run 47692193009 artifact 16004604830; figure archive run 47692222738 artifact 16005980590 (42 files, eight figures in three formats, automated format checks passed, visual review pending).
288 reused LPs, 48384 scenario-hours, 1152 group metrics. No new optimization. All underlying scenarios remain admitted=false. Means over three windows and six configurations per BA/year.

## All-fuel capacity-weighted NRMSE
| BA/year | climatology | hybrid | scaled | observed |
|---|---:|---:|---:|---:|
| CISO 2024 | .08210560 | .1672370 | .1023152 | .01624365 |
| CISO 2025 | .07093020 | .1749660 | .1146730 | .01733309 |
| ERCO 2024 | .1499216 | .1254820 | .1273841 | .08853032 |
| ERCO 2025 | .1462112 | .1125909 | .1130874 | .07894936 |

Physical versus climatology regional reversal survives all four metrics (equal NRMSE, capacity-weighted NRMSE, mean fuel RMSE MW, MAE MW) and exclusion of coal from scoring, for both years at aggregate level. This is not a claim about every individual window. Capacity-weighted NRMSE equals sum of fuel RMSE divided by sum of fuel capacities; it is not normalized RMSE of summed dispatch. Within a fixed BA/year/group, it is proportional to mean fuel RMSE MW, not independent corroboration.

## Thermal mean fuel RMSE MW
| BA/year | climatology | hybrid | scaled | observed |
|---|---:|---:|---:|---:|
| CISO 2024 | 857.2058 | 1454.658 | 996.9061 | 338.8451 |
| CISO 2025 | 807.3149 | 1549.621 | 1152.226 | 367.8255 |
| ERCO 2024 | 4882.690 | 4560.681 | 4632.540 | 4341.666 |
| ERCO 2025 | 4751.688 | 4285.241 | 4412.928 | 4085.751 |

Observed diagnostic reduces thermal mean MW RMSE by 54.4–60.5% in CISO and 11.1–14.0% in ERCO. Equal-weight thermal NRMSE reduction remains 4.6–6.2%. Do not generalize the latter to absolute errors. Similar observed thermal equal-NRMSE does not imply similar absolute errors or comparable full-system performance.

All-fuel mean MW RMSE hybrid/scaled: CISO 2024 2126.703/1301.111; CISO 2025 2284.167/1497.047; ERCO 2024 3692.301/3748.269; ERCO 2025 3496.051/3511.469. Scaling improves equal-weight all-fuel NRMSE in both regions but worsens mean MW RMSE and MAE in ERCO both years. D16 boundary supply also increases relative to hybrid in all four BA/year means.

## Superseding manuscript wording
The regional reversal persisted under alternative error metrics and exclusion of coal from scoring. An outcome-informed renewable constraint reduced equal-weight five-fuel NRMSE by 27.5–28.8%. Thermal-only improvements depended strongly on weighting: equal-weight NRMSE decreased by 4.6–6.2%, whereas mean fuel RMSE in MW decreased by 54.4–60.5% in CISO and 11.1–14.0% in ERCO. Historical amplitude scaling improved equal-weight aggregate error but increased MW-scale errors in ERCO and artificial boundary supply in all four region-year averages. These retrospective conditional diagnostics do not identify causal error components or establish independent forecasting skill.

Use this wording in preference to metric-general interpretations of D16. Full manuscript integration and visual review remain pending.
