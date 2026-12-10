# D9 B3 frozen results
Dispatch run 47153989454 (32 LPs); evaluation run 47169526470, job 144478734521, both factorial and robustness steps successful. 1344 common hours, 672 per year. Six-fuel equal-weight capacity-normalized RMSE on sampled windows, not annual RMSE.
| Year | Control | Wind | Solar | Combined |
|---|---:|---:|---:|---:|
|2024|0.1663811675|0.1527230064|0.1659497067|0.1531148473|
|2025|0.1475474317|0.1276843001|0.1401396958|0.1243217549|
Combined improves 7.97% and 15.74%, respectively; all eight windows improve. All eight leave-one-window-out contrasts remain negative: 2024 range -0.0169999528 to -0.0061212424; 2025 -0.0250391629 to -0.0220014913.
2025 control/combined by fuel: COL .3346802658/.3175584681; NG .1049139369/.0793234683; NUC .1207067447/.1339043550; SUN .0967556419/.0677689570; WAT .0826593276/.0826437488; WND .1455686731/.0647315319.
Wind main effect 2024/25 -0.0132465102/-0.0178405363; solar -0.0000198099/-0.0053851405; interaction +0.0008233016/+0.0040451906. Hourly signed dispatch interaction balance passes tolerance .0041 MW. 2025 absolute interaction MWh COL 236476.08, NG 229006.08; signed +156674.02 and -144680.39 respectively. Boundary interaction zero does not itself establish zero boundary flow.
Interpretation: weather replacement improves sampled conditional dispatch reconstruction, primarily through wind, with cross-fuel error propagation and nuclear deterioration. Positive RMSE interaction indicates less-than-additive improvement, not necessarily physical antagonism. 2024 in-sample climatology, 2025 previously explored temporal comparison; not untouched validation. Observed demand and interchange supplied, simplified one-bus model, partial fleet climatology fallback, no unit commitment or validated operational availability. No empirical admission, annual extrapolation or causal claim. D10 storage remains a scenario sensitivity, not actual storage reconstruction.
