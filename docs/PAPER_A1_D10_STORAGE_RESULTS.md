# D10 weather-storage sensitivity
Dispatch run 47179641099: 96 optimal LPs. Frozen evaluation run 47434995330, job 145397762806: success, 128 paired windows including 32 D9 baselines, 21504 scenario-hours. Equal-weight mean of eight window-level six-fuel capacity-normalized RMSEs, not pooled annual RMSE.
| Scenario | 0h | 2h | 4h | 8h |
|---|---:|---:|---:|---:|
|control|.1519196487|.1519950702|.1519950702|.1519950702|
|wind|.1351132956|.1356301562|.1354725606|.1356128949|
|solar|.1476387138|.1482556743|.1487233298|.1489735515|
|combined|.1330844816|.1334787841|.1337078938|.1335560577|
All 12 nonzero duration/scenario mean errors increase relative to their own zero-storage case. Combined remains best at each duration. No simultaneous charge/discharge above 1e-6 MW in 16128 storage scenario-hours. All balance checks passed; boundary supply/sink changes zero.
8h mean discharge MWh control 560.3641, wind 14335.0614, solar 19796.6831, combined 20848.9983. Combined/control ratio 37.2, descriptive sensitivity not observed storage demand. Combined 2h/4h/8h mean curtailment MWh 2386.8482/1676.6537/1565.2711; 2-to-8h reduction 34.42%. Zero-storage curtailment not yet reconstructed.
8h mean thermal (COL+NG+NUC) generation changes MWh control +131.4434, wind +2830.2438, solar +4643.6664, combined +3238.3813. Combined charge 25739.5041, discharge 20848.9983, loss 4890.5058, other generation net change implied by balance +1652.1245 MWh. Do not attribute to curtailment until availability accounting is reconstructed. Combined storage-by-weather interaction in mean NRMSE at 2/4/8h +.0003188810/+.0005479907/+.0003961547.
Storage is hypothetical, power 5% of window peak observed demand, cyclic SOC, 90% each-way efficiency, perfect foresight, simplified marginal costs and one-bus model. No actual storage calibration, investment value, emissions, reliability or causal inference. No empirical admission. Next: reconstruct frozen zero-storage availability and curtailment, technology energy decomposition, residual-load variation and SOC saturation.
