# Manuscript evidence ledger (D14f)
Status: evidence ledger prepared; manuscript text and visual layout audit pending.
Figure bundle run 47598401301, artifact 15965483120, 28 verified source/figure files plus manifest and provenance.

| Claim | Evidence | Required qualification |
|---|---|---|
| 24/49 strict candidates; 17 blocked; 8 not reported | D13c 47555088334, Fig 2 | Candidate is not admission; missing is not zero |
| ERCO weather reduces 2025 six-fuel pooled NRMSE .147547 to .124322 | D9 47169526470 | Four 168-hour windows, pooled hourly RMSE per fuel, not annual |
| ERCO matched-window 2025 mean .144107 to .121889 | D13e/h, Fig 3/5 | Three windows, arithmetic mean of fuel/window NRMSE; do not mix with D9 |
| CISO matched-window 2025 mean .270519 to .336120 | D13e/h, Fig 5 | Conditional six-fuel subsystem; different boundary from ERCO |
| CISO scaled .296106, ERCO scaled .117228 in 2025 | D13h 47592091639 | Retrospective transfer, not independent forecast |
| CISO 2025 wind profile .368629 to .233787 after scaling | D13g 47590899485, Fig 6 | Still worse than climatology .175832; generation is not availability |
| Opposite signs across 12 year-setting means per BA | D13i 47592483665, Fig 7 | Both raw and scaled; not every window; no independent replicates |
| 8h storage discharge S0 20848.998319, S1/S2 2983.962676, S3 12423.598877 MWh | D12 47489704562, Fig 4 | Eight-window mean, combined weather, hypothetical costs |
| 8h avoided curtailment 1645.639862 MWh/window | D12 | Modeled available renewable energy, not observed curtailment |
| 2024 CISO boundary supply rises 74.991269 to 466.606655 MWh after scaling | D13h | Error improvement does not imply feasibility improvement |

## Mandatory wording checks
- Use "year-specific window mean" rather than annual performance for D13.
- Use conditional reconstruction, not independent forecasting, full-grid validation, causal regional attribution or reliability assessment.
- Do not describe 2025 as untouched holdout; 2024 climatology includes evaluated windows.
- Distinguish profile error against observed generation from physical availability error.
- Report equal-weight capacity normalization and small-capacity fuel sensitivity.
- Report storage and cost assumptions, cyclic SOC, boundary slack and equal-cost degeneracy.
- Do not count parameter settings as independent observations or LOO ranges as confidence intervals.
- No empirical admission or national extrapolation.
- Verify exact correlation after scaling against raw artifact before quoting; omit if unverified.
- Figure 3 uses six matched windows across two years; Figure 4 uses eight windows across two years.

## Remaining checks
Actual manuscript file must be located or supplied before line-by-line text audit. Verify bibliography and DOI, captions, rendered layout, author metadata, data/code availability, artifact retention and final submission archive. File signature checks are not visual review.
