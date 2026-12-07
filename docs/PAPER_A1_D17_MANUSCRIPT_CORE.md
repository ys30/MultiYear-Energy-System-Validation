# When Does Physics-Informed Weather Improve Power System Modeling? Regional Heterogeneity, Error Propagation, and Multi-Year Dispatch Reconstruction

D20a revision following second-round internal simulated review. Author metadata, final bibliography verification, rendered figure inspection and permanent archive pending.

## Abstract
Physically informed renewable generation profiles do not necessarily improve historical dispatch reconstruction. We combine multi-year generator inventories, hourly generation observations, weather-informed renewable profiles and conditional PyPSA dispatch experiments. Across seven balancing authorities, 24 of 49 mapped region–fuel combinations satisfy a strict candidate screen. In a harmonized five-fuel subsystem, physical profiles increase equal-weight reconstruction error by 37.2–43.6% in CISO but reduce it by 6.1–12.7% in ERCO across matched windows in 2024 and 2025. The reversal persists under alternative error metrics and exclusion of coal from scoring. Historical amplitude scaling improves equal-weight errors relative to physical profiles but worsens MW-scale errors in ERCO and increases artificial boundary supply in all four region-year averages. An outcome-informed renewable constraint reduces equal-weight five-fuel error by 27.5–28.8%; thermal-only improvements depend strongly on weighting and region. Separate storage experiments show sensitivity to assumed thermal cost ordering. These results motivate joint assessment of renewable profiles, dispatch structure and boundary consistency. The experiments are retrospective conditional reconstructions, not independent forecasts.

## Introduction
Weather-derived renewable generation profiles are important inputs to electricity system models. Their utility depends on both temporal representation and the accuracy of simulated output. Staffell and Pfenninger (2016) demonstrate geographically varying reanalysis biases and the usefulness of calibration for European wind generation. Such evidence motivates regional evaluation rather than assuming that one correction transfers uniformly. Separately, Poncelet et al. (2016) show that temporal and operational representation can affect dispatch results in energy-system planning models. These studies motivate examining renewable inputs together with the optimization structure in which they are used.

PV validation likewise shows that irradiance quality alone does not guarantee accurate plant output; empirical corrections and plant representation matter (Pfenninger and Staffell, 2016). More recently, Pflugfelder et al. (2024) used German turbine-level observations to demonstrate spatially heterogeneous wind-output biases and the benefits of spatial correction. Our BA-level amplitude adjustment is deliberately simpler and does not identify local meteorological biases. We instead examine whether profile improvements translate into conditional dispatch improvements under common model assumptions.

For the contiguous United States, Campbell et al. (2024) provide hourly wind and solar profiles for 1980–2022 using a fixed 2020 fleet and separately validate generation with evolving monthly inventories. Their validation identifies regional differences in wind bias, including opposite directions in California and Texas. Our study complements this dataset-oriented work by examining how alternative renewable inputs interact with conditional fuel-level dispatch in 2024–2025; it does not benchmark against their dataset or attribute differences to a common cause.

The WIND Toolkit (Draxl et al., 2015) emphasizes application-specific validation of wind time series, including temporal correlations and ramping characteristics. PLUSWIND (Millstein et al., 2023) provides hourly plant-level estimates from ERA5, MERRA-2 and HRRR for 2018–2021. PLUSWIND's technical validation reports geographically heterogeneous wind-generation errors, including ERA5 underestimation in CAISO. This is directionally consistent with our CISO wind discrepancy but does not establish a shared mechanism across different periods, fleets and conversion methods. PLUSWIND also includes density- and loss-adjusted estimates, whereas our simplified wind kernel does not explicitly correct air density. These resources motivate evaluating renewable inputs in the context of their intended application. Neither dataset is used as an experimental input or benchmark here.

Open transmission-scale models such as PyPSA-Eur (Hörsch et al., 2018) and PyPSA-USA (Tehranchi et al., 2026) provide broader contexts for operational and planning studies. Network resolution is itself an important modeling choice in systems with substantial wind and solar generation (Frysztacki et al., 2021). The present study does not reproduce those network models; instead it deliberately holds a simplified regional dispatch structure constant to compare renewable input alternatives. This design trades operational realism for a controlled comparison and cannot establish the accuracy of network-constrained dispatch.

This study investigates three linked questions. First, does replacing a historical climatology with physically informed renewable profiles consistently improve conditional dispatch reconstruction across regions? Second, does a historical amplitude correction transfer across years and improve both profile and dispatch errors? Third, do conclusions persist when the evaluation emphasizes absolute MW error, normalized fuel errors and artificial boundary supply? These questions are complementary to prior renewable-profile validation and operational-detail studies; we do not claim that the literature has never examined these relationships.

We combine explicit inventory and generation compatibility screening across seven US balancing authorities with a harmonized five-fuel conditional dispatch comparison in CISO and ERCO. Using PyPSA (Brown et al., 2018), we compare climatology, hybrid physical profiles, historically scaled profiles and outcome-informed renewable constraints under common sensitivity settings. The contribution is an empirical comparison of regional error direction, metric dependence and boundary consistency within a bounded retrospective design, not a new forecasting algorithm or a validated national grid model.

## Methods

### Data sources and temporal harmonization
Hourly signed generation observations (U.S. EIA, Hourly Electric Grid Monitor) were retrieved from the EIA v2 electricity/rto/fuel-type-data endpoint for AZPS, CISO, ERCO, IPCO, PACW, PNM and PSCO over the UTC calendar years 2024 and 2025. Retrieval used sorted offset pagination (5,000 records per page), with checks for changing totals, duplicate respondent–timestamp–fuel keys and unexpected years. Nonfinite observations were excluded from valid-hour counts; missing observations were not replaced by zeros. Annual stock was taken from the archived national PUDL-derived operable inventory comparison (run 46208957269), using earlier and later capacity columns for 2024 and 2025. Technology classes were mapped to coal, natural gas, nuclear, wind, solar, hydro and oil; batteries and pumped storage were separated. Annual nameplate capacity is not hourly availability.

### Eligibility and common support
For region b, fuel f and year y, coverage is the number of finite observed hours divided by 8,784 (2024) or 8,760 (2025). Annual target eligibility requires coverage >= 0.95, positive mapped stock and equality of matched and valid hour counts. Strict eligibility additionally requires no observed output above mapped stock. Paired eligibility requires both years to pass. Negative observations are retained and counted separately. The screen is retrospective and does not establish full-grid validity. Coverage threshold sensitivity at 0.90, 0.95, 0.98 and 0.99 concerns target eligibility rather than the complete strict gate.

### Weather and renewable profiles
Hourly weather was extracted from the public ARCO ERA5 0.25-degree Zarr store (gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3), using annual fleet-associated grid coordinates. The underlying ERA5 reanalysis is described by Hersbach et al. (2020); that reference does not independently establish the ARCO radiation timestamp convention. Inputs comprise 100-m zonal and meridional wind, 2-m temperature and surface downward solar radiation. Extraction checks finite values and unique grid-hour keys. The physical wind kernel computes hub-height speed as hypot(u100,v100)*(h/100)^alpha, with primary alpha=1/7 and sensitivity values 0.10 and 0.20. Representative rating-compatible power curves are interpolated piecewise linearly with right-continuous discontinuities and zero output outside the curve domain. The kernel does not explicitly model wakes or air-density correction.

The PV kernel rejects raw radiation below -1, clips remaining negative values to zero, divides by 3600 and evaluates solar geometry at the timestamp minus 30 minutes. This follows the documented ERA5 hourly accumulation convention (ECMWF, ERA5 data documentation); the exact Google ARCO store transformation and timestamp metadata remain to be verified. Temperature is converted from Kelvin to Celsius. Erbs decomposition and plane-of-array irradiance use albedo 0.20. Single-axis tracking uses axis tilt 0 degrees and axis azimuth 0 degrees, 60-degree maximum rotation, backtracking and ground coverage ratio 0.35; fixed, dual-axis and equal-weight east–west configurations are supported. Cell temperature is ambient temperature plus 0.03 times plane-of-array irradiance. AC capacity factor is clip(0.96*r_DC/AC*G_POA/1000*max(0,1-0.004*(T_cell-25)),0,1). These are simplified physical kernels, not detailed plant simulations. Missing or incompatible plant parameters are audited rather than silently extrapolated. D5 compares proxy and physical profiles on identical covered fleets against BA-level net generation; the reference is not measured covered-fleet output. D20 and D25 apply multipliers 0.80 and 0.75 to PV2; D25 is exploratory.

### Conditional dispatch and transfer
The common single-bus PyPSA (Brown et al., 2018) linear program includes coal, gas, nuclear, solar and wind. The hourly target is the contemporaneous observed sum of these five fuels, not demand or an independent forecast. Minimize the sum over hours of marginal generation costs plus 10,000 times artificial boundary supply and sink, subject to sum of fuel dispatch plus supply minus sink equaling the target, nonnegative dispatch and fuel-specific upper bounds. Thermal upper bounds are annual stock times availability (0.70, 0.85 or 1.00); coal/gas costs are 35/50 or 50/35, nuclear 10 and renewables zero, in hypothetical USD/MWh. No transmission, storage, unit commitment or ramp constraints are included in this common subsystem. Three first-168-hour windows in February, May and August of each year are matched across CISO and ERCO.

Renewable bounds use 2024 month-hour observed capacity-factor climatology, hybrid physical output plus uncovered stock times climatology, amplitude-scaled hybrid profiles, or observed-generation constraints. The multiplicative coefficient minimizes squared error between capacity-normalized hybrid and observed profiles (alpha=sum(x*y)/sum(x*x)); fit on the other two windows in 2024 and freeze all three 2024 windows for 2025 transfer. Scaled output is clipped to zero and annual stock. The 2024 climatology includes evaluated hours and 2025 is retrospectively screened. Observed bounds use max(0, observed), preserving signed observations in the target and scoring. Observed generation is not true available power. Boundary slack is a feasibility device, not measured unserved energy.

Separate ERCO storage experiments use cyclic storage, power equal to 5% of peak raw demand, 0/2/4/8-hour durations, 90% charging and discharging efficiency, and hypothetical coal/gas cost pairs 35/50, 40/45, 45/45 and 50/35. These experiments use eight seasonal windows and are distinct from the common five-fuel subsystem.

### Evaluation and software
D5 profile NRMSE divides RMSE by mean observed BA generation in the window. Dispatch NRMSE divides fuel-specific RMSE by annual mapped fuel capacity. These magnitudes are not directly comparable. Primary dispatch scoring averages fuel NRMSE equally, with arithmetic means across matched windows and settings. Sensitivities include mean fuel RMSE in MW, MAE, sum of fuel RMSE divided by sum of capacity, and coal-excluded scoring. Capacity-weighted NRMSE is proportional to mean fuel RMSE within fixed region/year/group and is not independent corroboration. Configurations are sensitivity settings, not independent replicates; results are descriptive. Four-window pooled D9 results are reported separately from three-window arithmetic means. Historical logs identify pvlib 0.11.2 for D5 and PyPSA 0.35.2, Linopy 0.10.1 and HiGHS 1.16.1 for the common dispatch and observed diagnostic. Exact historical script identity, complete environment locks and permanent data archive remain pending.

## Results

### Eligibility and scope (Fig. 2)
Of 49 region–fuel combinations, 24 (49.0%) pass the paired strict screen, 17 are blocked and eight lack a joined screen record. The latter does not establish structural zero generation. CISO and ERCO each have six strict fuels, but their sixth fuels differ (oil and hydro, respectively). Their common five fuels therefore define the harmonized comparison. Screening establishes compatibility with annual stock and coverage requirements, not actual availability or full-grid validity.

### ERCO weather and storage sensitivity (Figs. 3–4)
In the matched six-fuel ERCO subsystem, 2025 mean NRMSE decreases from 0.144107 to 0.121889 under combined physical weather. Separately, the D9 four-window pooled result decreases from 0.147547 to 0.124322 (15.74%); the pooled result is not the matched-window figure estimate. In 2024, the D9 wind-only pooled score is lower than the combined score, so adding physical solar is not uniformly beneficial. In separate eight-window storage experiments, combined weather with 8-hour storage yields mean discharge of 20,849 MWh under the coal-first 35/50 cost pair, approximately 2,984 MWh under 40/45 and 45/45, and 12,424 MWh under 50/35. These are modeled window means, not measured storage behavior. Equal-cost dispatch may be nonunique. The storage experiment is distinct from the common five-fuel comparison.

### Regional reversal (Figs. 5–7)
The original six-fuel 2025 matched-window mean NRMSE changes from 0.270519 to 0.336120 in CISO and from 0.144107 to 0.121889 in ERCO. Scaling yields 0.296106 and 0.117228, respectively. Because these subsystems differ in fuel composition, we repeat the comparison using a common five-fuel model. Across the twelve year-setting means per BA, both hybrid and scaled contrasts relative to climatology retain the regional direction, although individual windows need not do so. In 2024, the descriptive range of hybrid-minus-climatology equal-weight NRMSE across individual window-setting combinations was 0.018625 to 0.129855 in CISO and -0.024561 to 0.013079 in ERCO (D13i frozen summary). These extrema are not confidence intervals.

Table: Common five-fuel mean capacity-weighted NRMSE (three windows and six settings per region-year).

| Region-year | Climatology | Hybrid | Scaled | Observed constraint |
|---|---:|---:|---:|---:|
| CISO 2024 | 0.082106 | 0.167237 | 0.102315 | 0.016244 |
| CISO 2025 | 0.070930 | 0.174966 | 0.114673 | 0.017333 |
| ERCO 2024 | 0.149922 | 0.125482 | 0.127384 | 0.088530 |
| ERCO 2025 | 0.146211 | 0.112591 | 0.113087 | 0.078949 |

Hybrid profiles increase equal-weight NRMSE by 37.2% and 43.6% in CISO and reduce it by 6.1% and 12.7% in ERCO. Capacity-weighted changes are +103.7%, +146.7%, -16.3% and -23.0%, respectively. Mean fuel RMSE, MAE and coal-excluded scoring retain the aggregate reversal; weighted NRMSE and mean fuel RMSE are algebraically related, not independent evidence.

### Transfer and metric-dependent error propagation
Frozen 2024 amplitude coefficients for 2025 are 0.647334 (CISO solar), 2.403395 (CISO wind), 0.837253 (ERCO solar) and 0.951829 (ERCO wind). In 2025 CISO, profile NRMSE decreases from 0.178708 to 0.102247 for solar and from 0.368629 to 0.233787 for wind after scaling, but remains above climatology (0.043939 and 0.175832). ERCO solar improves from 0.071414 to 0.060725 while wind changes from 0.061663 to 0.062033. These are capacity-normalized profile errors, not D5 mean-generation-normalized errors. Scaling improves equal-weight dispatch NRMSE relative to hybrid in all four region-year means but worsens MW RMSE and MAE in both ERCO years. Artificial boundary supply also increases in all four means.

| Region-year | Hybrid supply | Scaled supply |
|---|---:|---:|
| CISO 2024 | 6946.58 | 9604.35 |
| CISO 2025 | 256.27 | 389.38 |
| ERCO 2024 | 5877.51 | 19172.69 |
| ERCO 2025 | 2391.73 | 3940.82 |

Values are mean MWh per 168-hour scenario-window, not annual totals or measured unserved energy.

### Outcome-informed diagnostic (Fig. 8)
Observed renewable bounds reduce equal-weight five-fuel NRMSE by 27.5–28.8% relative to climatology. Thermal equal-weight NRMSE decreases by 4.6–6.2%, remaining 0.220–0.226. Thermal mean fuel RMSE in MW instead decreases by 54.4–60.5% in CISO and 11.1–14.0% in ERCO, with remaining errors of 339–368 MW and 4086–4342 MW. CISO solar observations include 112 and 186 negative hours in 2024 and 2025; converting only the diagnostic upper bounds to nonnegative values changes the bound by 4097 and 8412 MWh, while signed observations remain in targets and scoring. The diagnostic is not a forecast or a guaranteed error lower bound.

## Discussion

### Physical fidelity versus reconstruction accuracy
The regional reversal persists under harmonized fuel composition, alternative thermal assumptions and scoring choices at the region-year level. This supports a bounded conclusion: more physically detailed renewable inputs need not improve conditional dispatch reconstruction. The comparison does not isolate meteorological error from curtailment, inventory scope, reporting conventions or omitted operational constraints. The D5 same-covered-fleet comparison still uses BA-level net generation as reference. Accordingly, profile error is not a direct measure of meteorological fidelity.

### Calibration and objective dependence
Amplitude correction can reduce systematic profile discrepancies while changing the feasible dispatch set. The observed metric dependence and increased boundary supply demonstrate that an improvement in equal-weight error does not imply improvement in absolute MW error or boundary consistency. The general importance of selecting suitable error measures is discussed by Hyndman and Koehler (2006); their proposed MASE is not used here. Small-capacity fuels can have disproportionate influence on equal-weight normalized metrics. Both normalized and absolute errors should be reported alongside boundary slack. The retrospective transfer is not independent forecasting validation; the 2024 climatology also includes evaluated hours.

### Structural uncertainty
The outcome-informed renewable constraint provides a diagnostic of reconstruction under a different feasible set, not causal decomposition of renewable and thermal errors. Residual thermal errors motivate richer operational models but do not identify which omitted constraints dominate. Prior work on storage and generation mix (Hittinger and Azevedo, 2015) motivates caution about interpreting storage operation independently of the marginal generation mix; we do not estimate emissions. The separate storage experiment illustrates sensitivity to hypothetical marginal-cost ordering, not actual storage dispatch or market behavior.

### Limitations and implications
Only two BAs enter the harmonized dispatch comparison, with three matched weeks per year and six sensitivity settings per window. These settings are not independent replicates; results are descriptive and cannot establish population-level significance or nationwide generalization. Annual nameplate stock is not hourly availability. The target is contemporaneous observed five-fuel generation, not independent demand; the single-bus LP omits transmission, commitment and ramp constraints. Artificial slack is not observed unserved energy. Future work should use independently held-out periods, additional regions, plant-level availability and curtailment information, and network-constrained dispatch. 

## Conclusion
Physical renewable inputs improve conditional reconstruction in ERCO but worsen it in CISO in the tested matched windows. Historical amplitude correction is metric-dependent, and observed renewable constraints leave residual thermal errors. Data screening, region-specific profile evaluation, structural sensitivity and multiple scoring metrics should accompany interpretation of weather-informed dispatch.

## Data and code availability
The research branch contains workflow definitions, scripts and frozen evidence ledgers. Key runs: fuel intake 47549689725, national stock 46208957269, stock gate 47555088334, common dispatch 47592483665, observed diagnostic 47674884382, metric audit 47692193009 and figure archive 47692222738. GitHub Actions artifacts are temporary; permanent DOI and complete historical input archive are pending. This statement is provisional, not a claim of permanent public availability.

## Review gates
Power systems: verify target and slack equations, cost and storage parameters against scripts; no full-grid claims.
Climate: verify physical profile provenance and scaling; omit unverified scaled wind correlation.
Statistics: distinguish pooled and window means, no pseudo-replication, no causal decomposition.
Reproducibility: verify bibliography, source versions, artifact retention, author metadata, eight rendered figures and full manuscript integration.
Evidence: D14 ledger, D15 integration, D16 frozen results, D17 metric results. Figure archive run 47692222738 artifact 16005980590. No external peer review or empirical admission.

## References — verified subset, not final bibliography
- Staffell, I., Pfenninger, S. (2016). Using bias-corrected reanalysis to simulate current and future wind power output. Energy 114, 1224–1239. https://doi.org/10.1016/j.energy.2016.08.068
- Poncelet, K., Delarue, E., Six, D., Duerinck, J., D'haeseleer, W. (2016). Impact of the level of temporal and operational detail in energy-system planning models. Applied Energy 162, 631–643. https://doi.org/10.1016/j.apenergy.2015.10.100
- Brown, T., Hörsch, J., Schlachtberger, D. (2018). PyPSA: Python for Power System Analysis. Journal of Open Research Software 6(1), 4. https://doi.org/10.5334/jors.188
Verification: first two publisher records and PyPSA official recommended citation checked in D18d. Existing 25-record register retained separately; remaining records require verification and integration.

- Pfenninger, S., Staffell, I. (2016). Long-term patterns of European PV output using 30 years of validated hourly reanalysis and satellite data. Energy 114, 1251–1265. https://doi.org/10.1016/j.energy.2016.08.060
- Pflugfelder, Y., Kramer, H., Weber, C. (2024). A novel approach to generate bias-corrected regional wind infeed timeseries based on reanalysis data. Applied Energy 361, 122890. https://doi.org/10.1016/j.apenergy.2024.122890
- Hersbach, H., et al. (2020). The ERA5 global reanalysis. Quarterly Journal of the Royal Meteorological Society 146, 1999–2049. https://doi.org/10.1002/qj.3803
D18d.2: these three existing register entries checked against publisher records; full ERA5 author list pending final bibliography formatting.

- Hörsch, J., Hofmann, F., Schlachtberger, D., Brown, T. (2018). PyPSA-Eur: An open optimisation model of the European transmission system. Energy Strategy Reviews 22, 207–215. https://doi.org/10.1016/j.esr.2018.08.012
- Frysztacki, M. M., Hörsch, J., Hagenmeyer, V., Brown, T. (2021). The strong effect of network resolution on electricity system models with high shares of wind and solar. Applied Energy 291, 116726. https://doi.org/10.1016/j.apenergy.2021.116726
- Tehranchi, K., Barnes, T., Frysztacki, M., Azevedo, I. M. L. (2026). Costs and benefits of transmission investments in the United States under different policy scenarios. Environmental Research Letters 21, 194039. https://doi.org/10.1088/1748-9326/aea586
D18d.3 provenance: Hörsch publisher and KIT repository; Frysztacki PyPSA-Eur publications listing; Tehranchi official PyPSA-USA recommended citation (publisher metadata still pending; omit issue number). IEEE 2022 network resolution validation DOI 10.1109/OSMSES54027.2022.9769123 abstract checked; full author metadata pending, not yet cited in manuscript. Two new candidate records (Hörsch and Frysztacki); Tehranchi and IEEE already in register.

- Hyndman, R. J., Koehler, A. B. (2006). Another look at measures of forecast accuracy. International Journal of Forecasting 22(4), 679–688. https://doi.org/10.1016/j.ijforecast.2006.03.001 (author publication record checked in D19).
- Hittinger, E. S., Azevedo, I. M. L. (2015). Bulk energy storage increases United States electricity system emissions. Environmental Science & Technology 49(5), 3203–3210. https://doi.org/10.1021/es505027p (prior register metadata; not freshly checked).
- ECMWF. ERA5 data documentation. https://confluence.ecmwf.int/pages/viewpage.action?pageId=185081924 (checked in D19; not Google ARCO store metadata).
- U.S. Energy Information Administration. Hourly Electric Grid Monitor. https://www.eia.gov/electricity/930-content/about.html (prior source locator; not freshly checked).

- Campbell, A. M., Bracken, C., Underwood, S., Voisin, N. (2024). A Multi-Decadal Hourly Coincident Wind and Solar Power Production Dataset for the Contiguous United States. Scientific Data 11, 1121. https://doi.org/10.1038/s41597-024-03894-w
D20b.2: R28 publisher Methods, Data Records and Technical Validation inspected; R16 publisher metadata and abstract rechecked; R07 publisher highlights support spatial bias correction, but interannual transfer wording removed pending passage verification.

- Draxl, C., Clifton, A., Hodge, B.-M., McCaa, J. (2015). The Wind Integration National Dataset (WIND) Toolkit. Applied Energy 151, 355–366. https://doi.org/10.1016/j.apenergy.2015.03.121
- Millstein, D., Jeong, S., Ancell, A., Wiser, R. (2023). A database of hourly wind speed and modeled generation for US wind plants based on three meteorological models. Scientific Data 10, 883. https://doi.org/10.1038/s41597-023-02804-w
D20b.3: R29 publisher abstract and DOE Wind Data Hub checked; R30 publisher Methods and Technical Validation excerpts, PubMed and LBNL metadata checked on 2026-12-07; https://www.nature.com/articles/s41597-023-02804-w ; https://pubmed.ncbi.nlm.nih.gov/38065988/. No external dataset used in experiments.
