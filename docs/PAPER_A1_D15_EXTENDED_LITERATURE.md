# D15d extended literature audit
Targeted search, not systematic review. Seven additional records (five papers and two technical documents).

| Source | Locator | Implication |
|---|---|---|
| Critical review of renewable generation datasets and their implications for European power system models | https://www.sciencedirect.com/science/article/abs/pii/S136403212100890X | Seven datasets compared, including ramp rates and optimized mixes; downstream sensitivity is not itself novel |
| Pflugfelder et al. (2024), A novel approach to generate bias-corrected regional wind infeed timeseries based on reanalysis data | https://doi.org/10.1016/j.apenergy.2024.122890 | Regional bias and temporal transfer already investigated using about 23000 German turbines |
| Grochowicz et al. (2024), Using power system modelling outputs to identify weather-induced extreme events in highly renewable systems | https://doi.org/10.1088/1748-9326/ad374a | Weather, storage and optimization interactions already investigated over four decades |
| Long-term patterns of European PV output using 30 years of validated hourly reanalysis and satellite data | https://doi.org/10.1016/j.energy.2016.08.060 | PV data source comparison and spatial calibration established |
| Accuracy, robustness and comprehensibility – Challenges in bottom-up energy system models (2026) | https://doi.org/10.1371/journal.pclm.0000890 | Climate input consistency and resolution are established modeling concerns |
| PyPSA-Eur Validation | https://pypsa-eur.readthedocs.io/en/latest/validation/ | Historical dispatch validation and renewable overestimation documented |
| PyPSA-USA Generators & Storage Units | https://pypsa-usa.readthedocs.io/en/stable/data-generators.html | Interchangeable renewable input datasets supported; interface integration not novel |

## Narrowed contribution
Compare climatology, physical and historically scaled renewable profiles against observed fuel-level conditional dispatch reconstruction, with matched ERCO/CISO windows and common five-fuel structural sensitivity. Opposite signs are descriptive results for these regions and settings, not causal effects or general laws. Prior work establishes both input bias and downstream model sensitivity; no first-study claim is justified.

## Recommended strengthening (not executed)
Use observed renewable generation as a diagnostic upper-bound profile in the common five-fuel model, holding target, stock and costs fixed. This is an outcome-informed diagnostic, not an achievable forecast or guaranteed error lower bound. Compare thermal-only errors and boundary slack, and distinguish renewable fit from thermal allocation error. Preserve frozen D13 results and label this post hoc. Before execution verify nonnegative observed renewable generation and stock consistency; do not silently clip or fill.

## Remaining
12 cumulative records across D15c/d, including two technical documents. Full text bibliography and broader search for direct historical dispatch comparisons remain pending. Latest manuscript not inspected. No new experiment executed.
