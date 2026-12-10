# D13 regional evidence freeze

## Provenance
D13a 47495801819; D13b 47549689725; D13c 47555088334; exceptions 47556667105; signed boundary 47557243167; D13d 47570541721; D13e 47577798515; D13f 47587640705; D13g 47590899485; D13h 47592091639; D13i 47592483665. All completed successfully. No empirical admission.

## Data gate
Seven BAs, 49 mapped BA-fuel pairs: 24 strict candidates, 17 blocked, 8 not reported. Missing is not structural zero. CISO hydro blocked by one 46 MW above-stock observation. Six complete matched windows (Feb/May/Aug 2024/25), 1008 hours per BA. November excluded for incomplete CISO support. Signed omitted boundary cannot be attributed to storage.

## Regional six-fuel dispatch
Equal-weight fuel/window capacity-normalized RMSE:
| BA | year | climatology | physical | scaled |
|---|---:|---:|---:|---:|
| CISO | 2024 | .288024 | .339835 | .304339 |
| CISO | 2025 | .270519 | .336120 | .296106 |
| ERCO | 2024 | .147154 | .137917 | .137236 |
| ERCO | 2025 | .144107 | .121889 | .117228 |

Original regional configurations differ in fuel set, thermal availability and target boundary. Within each configuration, physical-minus-control signs persist across six windows and all 12 leave-one-window-out summaries. These are descriptive, not confidence intervals.

## Profile mechanism and transfer
2025 profile NRMSE (climatology / physical / scaled):
CISO wind .175832/.368629/.233787; solar .043939/.178708/.102247.
ERCO wind .143976/.061663/.062033; solar .088358/.071414/.060725.
2024 frozen scaling factors: CISO wind 2.403395 solar .647334; ERCO wind .951829 solar .837253.
CISO wind observed exceeds hybrid profile in 504/504 hours before and 463/504 after scaling. Mean bias -2192.553344 to -1147.189988 MW. Correlation .714123 to .715741 versus climatology .362435. CISO solar physical bias +2297.219493 MW; observed generation is not available power, so positive bias may include real curtailment. Scaling is retrospective empirical correction, not physical validation. 2024 climatology includes held-out windows; 2025 previously inspected, not untouched confirmation.
CISO 2024 boundary supply 0/74.991269/466.606655 MWh for control/physical/scaled; all 2025 boundary supply/sink zero in D13h.

## Common five-fuel sensitivity
216 LP, 36288 scenario-hours, 1080 fuel metrics. Common COL NG NUC SUN WND; target contemporaneous observed five-fuel sum; no storage; thermal availability .70/.85/1.0; coal-first and gas-first; three weather profiles. All balance checks pass.
Annual three-window mean contrasts (physical-control / scaled-control):
| BA | year | availability | order | physical | scaled |
|---|---:|---:|---|---:|---:|
| CISO | 2024 | 0.7 | coal | 0.066782 | 0.020887 |
| CISO | 2024 | 0.7 | gas | 0.089533 | 0.041551 |
| CISO | 2024 | 0.85 | coal | 0.062175 | 0.019323 |
| CISO | 2024 | 0.85 | gas | 0.072761 | 0.023935 |
| CISO | 2024 | 1 | coal | 0.058005 | 0.016759 |
| CISO | 2024 | 1 | gas | 0.065615 | 0.019111 |
| CISO | 2025 | 0.7 | coal | 0.07986 | 0.030844 |
| CISO | 2025 | 0.7 | gas | 0.086566 | 0.035589 |
| CISO | 2025 | 0.85 | coal | 0.078572 | 0.030636 |
| CISO | 2025 | 0.85 | gas | 0.083382 | 0.030044 |
| CISO | 2025 | 1 | coal | 0.077756 | 0.030035 |
| CISO | 2025 | 1 | gas | 0.084282 | 0.029526 |
| ERCO | 2024 | 0.7 | coal | -0.011942 | -0.012383 |
| ERCO | 2024 | 0.7 | gas | -0.016017 | -0.017509 |
| ERCO | 2024 | 0.85 | coal | -0.012747 | -0.014086 |
| ERCO | 2024 | 0.85 | gas | -0.00895 | -0.009567 |
| ERCO | 2024 | 1 | coal | -0.014438 | -0.017361 |
| ERCO | 2024 | 1 | gas | -0.004001 | -0.001448 |
| ERCO | 2025 | 0.7 | coal | -0.026499 | -0.028735 |
| ERCO | 2025 | 0.7 | gas | -0.022268 | -0.022197 |
| ERCO | 2025 | 0.85 | coal | -0.028664 | -0.033038 |
| ERCO | 2025 | 0.85 | gas | -0.019685 | -0.018783 |
| ERCO | 2025 | 1 | coal | -0.02873 | -0.036426 |
| ERCO | 2025 | 1 | gas | -0.015697 | -0.018606 |
All 12 annual parameter combinations per BA retain the respective sign for both contrasts. Individual windows need not retain sign. This controls selected model assumptions, not all regional differences. No causal regional effect, independent forecast, full BA dispatch, actual market cost, reliability or annual extrapolation claims.
