# When Does Physics-Informed Weather Improve Power System Modeling? Regional Heterogeneity, Error Propagation, and Multi-Year Dispatch Reconstruction

Working manuscript core, not a replacement for an unlocated earlier full draft. Bibliography, author metadata and visual review pending.

## Abstract
Physically informed renewable generation profiles do not necessarily improve historical dispatch reconstruction. We combine multi-year generator inventories, hourly generation observations, weather-informed renewable profiles and conditional PyPSA dispatch experiments. Across seven balancing authorities, 24 of 49 mapped region–fuel combinations satisfy a strict candidate screen. In a harmonized five-fuel subsystem, physical profiles increase equal-weight reconstruction error by 37.2–43.6% in CISO but reduce it by 6.1–12.7% in ERCO across matched windows in 2024 and 2025. The reversal persists under alternative error metrics and exclusion of coal from scoring. Historical amplitude scaling improves equal-weight errors relative to physical profiles but worsens MW-scale errors in ERCO and increases artificial boundary supply in all four region-year averages. An outcome-informed renewable constraint reduces equal-weight five-fuel error by 27.5–28.8%; thermal-only improvements depend strongly on weighting and region. Separate storage experiments show sensitivity to assumed thermal cost ordering. These results motivate joint assessment of renewable profiles, dispatch structure and boundary consistency. The experiments are retrospective conditional reconstructions, not independent forecasts.

## Introduction
Weather-derived renewable profiles provide temporally resolved inputs for power system optimization. However, matching observed net generation requires more than meteorological fidelity: fleet scope, reporting conventions, operational constraints and system boundaries also matter. We examine whether physical profiles improve conditional historical reconstruction consistently across regions, whether historical amplitude correction transfers across years, and how conclusions change with structural and evaluation assumptions. Novelty claims remain provisional pending verified literature review.

## Methods
Inventory and hourly observations are harmonized using explicit generator and region–fuel keys. The strict candidate screen requires paired annual coverage of at least 95%, positive mapped stock and no observed above-stock hours. Missing records are not structural zeros. Candidate status does not constitute empirical admission.

The common subsystem includes coal, gas, nuclear, solar and wind. For each hour the target is the sum of contemporaneous observed generation across these fuels. Dispatch plus artificial boundary supply minus artificial boundary sink equals that target. Thermal availability is varied over 0.70, 0.85 and 1.00; coal/gas marginal costs are 35/50 or 50/35, nuclear 10 and renewables zero in hypothetical USD/MWh units. Boundary slack costs 10000. The common subsystem has no storage, network or unit commitment. Three 168-hour windows in February, May and August of each year are matched across CISO and ERCO.

Renewable upper bounds use climatology, hybrid physical profiles, historical amplitude-scaled profiles or observed generation. Hybrid profiles combine modeled covered capacity with climatology for uncovered capacity. Scaling fits a multiplicative least-squares coefficient on capacity-normalized profiles, using leave-one-window-out fitting in 2024 and frozen 2024 coefficients in 2025. Climatology includes evaluated 2024 hours; 2025 is retrospective, not untouched holdout. Observed-generation bounds use max(0, observed); signed observations remain in targets and scoring. Observed generation is not true available power.

For each fuel/window/configuration, RMSE is normalized by annual mapped capacity. The primary metric averages fuel NRMSE equally. Sensitivity metrics include mean fuel RMSE in MW, MAE and capacity-weighted NRMSE (sum of fuel RMSE divided by sum of fuel capacity), plus scoring without coal. The weighted metric is proportional to mean fuel RMSE within a fixed region/year/group. Parameter settings are not independent replicates. Separate ERCO storage experiments use cyclic storage, 90% charge and discharge efficiency and hypothetical cost orderings; they are not part of the common subsystem.

## Results
### Data eligibility (Fig. 2)
Of 49 region–fuel pairs, 24 pass the strict candidate screen, 17 are blocked and eight are not reported. These counts describe data compatibility, not validated full-grid dispatch.

### Weather and storage (Figs. 3–4)
In ERCO, four-window pooled six-fuel NRMSE in 2025 decreases from .147547 to .124322 with combined physical weather. This differs from the three-window arithmetic means used in the regional comparison. In separate eight-window storage experiments, mean 8-hour storage discharge under combined weather is 20849 MWh under S0, 2984 under S1/S2 and 12424 under S3. These are modeled responses to hypothetical cost assumptions, not observed storage behavior.

### Regional reversal and scaling (Figs. 5–7)
In original six-fuel matched subsystems, 2025 mean error changes from .144107 to .121889 in ERCO and .270519 to .336120 in CISO. Scaling yields .117228 and .296106 respectively. These original subsystems differ in fuel composition. Under the common five-fuel design, the reversal persists across all twelve year-setting means per BA for both hybrid and scaled profiles relative to climatology, but not necessarily every window. In the four region-year means, capacity-weighted NRMSE changes from .082106 to .167237, .070930 to .174966, .149922 to .125482 and .146211 to .112591 (CISO 2024/25, ERCO 2024/25). All four scoring metrics and coal-excluded scoring retain the aggregate reversal.

### Observed diagnostic and metric dependence (Fig. 8)
Observed bounds reduce equal-weight five-fuel NRMSE by 27.5–28.8% relative to climatology. Thermal equal-weight NRMSE decreases by 4.6–6.2%, remaining .220–.226. In contrast, thermal mean fuel RMSE in MW decreases by 54.4–60.5% in CISO and 11.1–14.0% in ERCO. Residual absolute errors remain 339–368 MW and 4086–4342 MW respectively. CISO solar has 112 and 186 negative observation hours in the two years; only diagnostic bounds are converted, by 4097 and 8412 MWh. Scaling worsens mean MW error in ERCO relative to hybrid despite improving equal-weight NRMSE. Artificial boundary supply increases with scaling relative to hybrid in all four region-year averages; this slack is not observed unserved energy.

## Discussion
The regional reversal is robust to scoring choices within the tested windows and model configurations, but cannot be generalized to all regions or hours. Profile discrepancies against net generation may reflect meteorology, curtailment, inventory scope or reporting conventions. The observed diagnostic is outcome-informed and does not isolate causal contributions or guarantee an error lower bound. Persistent thermal errors motivate improved operational representation, but the experiments do not identify which omitted constraints dominate. Equal-weight and MW-scale metrics answer different questions, especially for small-capacity fuels. Joint reporting of error and artificial boundary slack is essential because lower error need not imply lower slack. The simplified conditional model cannot establish independent forecasting skill, market outcomes, reliability or national full-grid validity.

## Conclusion
Physical renewable inputs improve conditional reconstruction in ERCO but worsen it in CISO in the tested matched windows. Historical amplitude correction is metric-dependent, and observed renewable constraints leave residual thermal errors. Data screening, region-specific profile evaluation, structural sensitivity and multiple scoring metrics should accompany interpretation of weather-informed dispatch.

## Review gates
Power systems: verify target and slack equations, cost and storage parameters against scripts; no full-grid claims.
Climate: verify physical profile provenance and scaling; omit unverified scaled wind correlation.
Statistics: distinguish pooled and window means, no pseudo-replication, no causal decomposition.
Reproducibility: verify bibliography, source versions, artifact retention, author metadata, eight rendered figures and full manuscript integration.
Evidence: D14 ledger, D15 integration, D16 frozen results, D17 metric results. Figure archive run 47692222738 artifact 16005980590. No external peer review or empirical admission.
