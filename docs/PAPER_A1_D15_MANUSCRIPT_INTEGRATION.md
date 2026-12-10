# D15 manuscript integration blueprint
Working title: When Does Physics-Informed Weather Improve Power System Modeling? Multi-Year Data Harmonization and Regional Dispatch Sensitivity

## Proposed abstract (results-grounded draft)
Physically informed renewable generation profiles are increasingly used in power system models, but greater physical detail does not guarantee better reconstruction of observed dispatch. We develop a multi-year data harmonization and conditional dispatch evaluation framework combining generator inventories, hourly generation observations, renewable profiles and PyPSA optimization. Across seven balancing authorities, only 24 of 49 mapped region–fuel combinations satisfy the strict candidate screen. In six matched weekly windows spanning 2024–2025, weather-informed dispatch produces opposite changes in reconstruction error in ERCO and CISO. In the three 2025 windows, mean capacity-normalized fuel-level RMSE decreases from 0.1441 to 0.1219 in ERCO but increases from 0.2705 to 0.3361 in CISO. Historical amplitude correction reduces the respective errors to 0.1172 and 0.2961, without eliminating the regional reversal. The reversal persists in year-specific window means across six harmonized thermal availability and cost-order settings per region and year. Separate storage experiments reveal substantial sensitivity of modeled discharge to assumed thermal cost ordering. These findings motivate explicit data quality screening, regional profile diagnostics and structural sensitivity analysis before interpreting weather-informed dispatch results. The evaluation is conditional on contemporaneous observed system boundaries and is not an independent forecast.

## Results sequence
1. Inventory and hourly consistency: Fig 2; distinguish national inventory audit from seven-BA fuel gate.
2. ERCO weather integration: Fig 3; D9 four-window pooled metrics separate from D13 three-window means.
3. Storage and cost: Fig 4; eight-window means, hypothetical costs and cyclic storage.
4. Regional reversal: Fig 5; matched windows, different original six-fuel boundaries.
5. Profile transfer: Fig 6; observed generation proxy, historical scaling, boundary slack tradeoff.
6. Common subsystem: Fig 7; 216 LP, 1080 fuel metrics, 12 year-setting means per BA.

## Four internal reviewer perspectives (simulated, not external peer review)
| Perspective | Major concern | Required action | Status |
|---|---|---|---|
| Power system modeling | Outcome-conditioned targets, simplified thermal dispatch, no network or commitment | Explicitly define target equations, slack, capacity and costs; avoid forecast/market claims | Evidence available; manuscript pending |
| Climate and renewable modeling | Generation is not available power; scaling may absorb curtailment and fleet scope | Distinguish profile discrepancy from physical error; show bias and above-profile hours; avoid causal attribution | D13f-h evidence available |
| Statistics | Small number of windows, dependent scenarios, retrospective test | Report descriptive paired contrasts and LOO ranges; avoid pseudo-replication and untouched-holdout claims | D13e/i evidence available |
| Data engineering and reproducibility | Missing fuel records, stock mismatch, temporary artifacts | Document exact keys, strict gate, signed boundary, source versions, hashes and durable archival plan | D14 manifest available; archival pending |

## Caption scope
Fig 1 conceptual framework; Fig 2 49 candidate pairs, not admission; Fig 3 ERCO three windows per year; Fig 4 eight windows pooled, combined weather; Fig 5 six matched windows; Fig 6 three 2025 windows, observed generation reference; Fig 7 year-specific three-window means, common five-fuel target, six settings per year.

## Remaining blockers
Latest complete manuscript not located. This is a new integration blueprint, not a revision of an inspected manuscript. Reference novelty and DOI verification, visual figure review, author metadata, durable archive and journal formatting remain pending. Use D14 evidence ledger for numerical checks. No external review claimed.
