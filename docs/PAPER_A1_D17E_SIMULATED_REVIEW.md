# D17e simulated pre-submission review
Internal simulated review of D17 manuscript core and prior frozen evidence/audits; not external peer review, not review of an unavailable full manuscript or rendered figures. Overall major revision. Subjective scores R1 8, R2 7.5, R3 7, R4 7.5 /10.

## R1 power systems
Major: define contemporaneous observed five-fuel sum as target, not demand forecast; explicitly state single-bus LP, no network, unit commitment or ramp constraints. Artificial boundary supply is not observed unserved energy. Separate ERCO storage experiment from common subsystem. Keep conditional reconstruction framing. No new LP required.

## R2 climate and renewables
Major: document ARCO ERA5 product and physical kernels, distinguish modeled covered fleet from BA net generation, distinguish amplitude and timing errors. Do not attribute differences uniquely to meteorology or curtailment. Verify radiation convention and historical code identity. Omit unverified scaled wind correlation. 2025 transfer is retrospective, not untouched holdout.

## R3 statistics
Major: D5 denominator mean observed generation versus D13–17 annual capacity; never compare absolute NRMSE across stages. Three windows per BA/year, six configurations are sensitivity settings not independent replicates. Report region-year means and window-level ranges, not inferential confidence from configuration counts. Paired screening uses both years; 2024 climatology includes evaluated hours. Capacity-weighted NRMSE proportional to mean fuel RMSE within fixed stock; not independent corroboration. Correct Fig3 scope: three matched windows, not D9 four-window pooled result. Retain metric-dependent scaling and thermal diagnostic interpretation. No causal decomposition.

## R4 reproducibility
Major: archive pinned inputs, exact historical source commits and recovered dependency versions; distinguish logged ZIP digest from independently recomputed CSV hash. Verify PUDL table, EIA retrieval dates, seven remaining weather manifests, source metadata and curve catalog. Verify all references and visually inspect eight figures. Complete full manuscript, author metadata and durable archive before submission. Do not claim complete independent reproduction.

## Revision order
P0 manuscript claim/metric/figure-scope correction; P0 full methods integration and data limitations; P0 bibliography and figure visual checks; P0 permanent artifact archive and author metadata. P1 descriptive window-level table using existing outputs if needed; no new optimization unless a specific unresolved claim requires it. P2 optional future external-region and independent forecast experiments, not necessary for bounded retrospective paper.
Acceptance: every numerical claim tied to frozen evidence, figure captions match actual support, all admitted=false, no unsupported full-grid/forecast/causal claims. No experiment rerun or manuscript edits in this review commit.
