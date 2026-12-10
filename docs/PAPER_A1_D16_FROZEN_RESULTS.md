# D16 frozen observed-generation diagnostic
Successful runs: 47674884382 (artifact 15998761567), 47675698999 (artifact 15998851527). 72 new LPs; combined 288 LPs, 48384 scenario-hours, 1440 fuel metrics, 360 paired fuel records. Identical observed targets and fuel observations verified within 0.001 MW; balance within 0.001 MW; admitted=false throughout.

## Results (window and configuration arithmetic means, not annual pooled errors)
| BA/year | climatology | hybrid | scaled | observed |
|---|---:|---:|---:|---:|
| CISO 2024 | .186041 | .255186 | .209635 | .134052 |
| CISO 2025 | .187562 | .269298 | .218674 | .136004 |
| ERCO 2024 | .184606 | .173256 | .172547 | .133353 |
| ERCO 2025 | .185060 | .161470 | .158763 | .131810 |

Thermal-only (COL NG NUC):
| BA/year | climatology | hybrid | scaled | observed |
|---|---:|---:|---:|---:|
| CISO 2024 | .237922 | .259362 | .247301 | .2231846 |
| CISO 2025 | .239346 | .266210 | .252446 | .2262997 |
| ERCO 2024 | .232877 | .234774 | .232415 | .2222545 |
| ERCO 2025 | .230989 | .224757 | .223685 | .2196834 |

Renewable-only observed means .0003528691, .0005601288, approximately zero, approximately zero respectively. CISO solar negative observations 112/186 hours in 2024/2025, signed sums -4097/-8412 MWh. Only diagnostic upper bound converted to max(0, observed); raw signed target and evaluation retained.

Boundary supply mean MWh per 168-hour scenario:
| BA/year | climatology | hybrid | scaled | observed |
|---|---:|---:|---:|---:|
| CISO 2024 | 0 | 6946.579899 | 9604.350588 | 150.990000 |
| CISO 2025 | 0 | 256.274293 | 389.383724 | 0 |
| ERCO 2024 | 0 | 5877.508585 | 19172.692011 | 3230.472222 |
| ERCO 2025 | 0 | 2391.726142 | 3940.821727 | 590.011111 |
All boundary sink means zero.

## Manuscript abstract insertion
An outcome-informed diagnostic using observed renewable generation as a nonnegative dispatch upper bound reduced mean five-fuel reconstruction error by 27.5–28.8% relative to climatology, whereas thermal-only errors decreased by only 4.6–6.2%. Historical amplitude scaling reduced aggregate error relative to the physical profiles but increased artificial boundary supply in all four region-year averages.

## Results and discussion insertion
The diagnostic nearly eliminated renewable reconstruction error, yet thermal-only mean capacity-normalized RMSE remained 0.220–0.226. These results indicate that renewable input fidelity alone is insufficient for accurate conditional dispatch reconstruction under the tested structural assumptions. The residual is not a causal decomposition or evidence identifying particular omitted constraints. Small fuel capacities can amplify normalized errors. Boundary supply is artificial model slack, not observed unserved energy. No independent forecast, full-grid validation or empirical admission is established.

## Figure 8
fig8_observed_diagnostic.pdf/svg/png in paired evaluation artifact. Group means over three windows and six structural settings per BA/year; equal fuel weights within each group. Observed diagnostic uses contemporaneous outcome information and is post hoc, not a guaranteed error lower bound. Figure generated successfully; visual inspection pending. Latest full manuscript not inspected; these are insertion-ready passages, not a claim of completed manuscript revision.
