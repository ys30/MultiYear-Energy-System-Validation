# D9 factorial evaluation and robustness

Primary comparison: B3 combined versus matched B1 control, separately for the four 168-hour windows in each year. The pooled within-year six-fuel capacity-normalized RMSE is a sampled-window metric, not annual RMSE. Report each fuel and the equal-weight six-fuel aggregate. Preserve signed bias and boundary supply/sink. No admission.

Secondary comparisons: wind and solar main effects averaged across the other factor; interaction is combined minus wind minus solar plus control. Negative error differences indicate improvement. An interaction in RMSE may arise from the nonlinear metric itself; inspect hourly signed dispatch differences before attributing it to dispatch mechanisms.

Robustness: report four window-level differences per year, wins/ties/losses (absolute tolerance 1e-9), and leave-one-window-out pooled RMSE recomputed from hourly errors, not averages of window RMSE. Report both years separately. Four windows per year are insufficient for strong population-level inference; do not treat hourly observations as independent replicates. No confirmatory p-values or annual extrapolation.

For energy propagation, calculate signed hourly dispatch interaction by fuel and boundary components; check that their signed sum is zero within balance tolerance. Report absolute and signed interaction magnitudes separately. Any nonzero dispatch interaction is conditional on the simplified model and solver tie allocation, not a real-world causal estimate.

2024 climatology uses the entire training year, including sampled windows; 2025 is a temporal comparison already examined during earlier exploratory work, not an untouched test. Physical PV is unscaled in the primary experiment. Do not choose derating or seasonal parameters based on these results and call the same windows independent validation.

Source runs: 47153989454 (first dispatch matrix), 47159889287 (same-run factorial workflow). Do not mix runs without checking inputs, code and identical common support.
