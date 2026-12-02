# D9 B3 weather integration protocol

Status: proposed experiment; no empirical admission.

B0/B1/B2 use 2024 calendar climatology. B3 isolates replacement of wind and solar availability profiles, holding thermal parameters, demand, interchange, stock and hydro climatology fixed. Use frozen B1 as the primary thermal configuration; B2 is a secondary sensitivity, not selected by 2025 scores.

## Input contract
- UTC timestamp, BA, technology, modeled MW, covered capacity MW, source run and model version.
- Unique BA/technology/timestamp; finite nonnegative modeled output; positive covered capacity; modeled output no greater than covered capacity within numerical tolerance.
- Preserve original signed observations for scoring. Do not use contemporaneous observed generation to construct availability.
- Do not silently extrapolate partial fleet MW to total BA stock. Report covered fraction and compare only matched fleet or explicitly label capacity-factor transfer as a separate sensitivity.
- Missing weather is excluded on common support, not replaced with zero.

## Design
Use the eight frozen D5 windows (February, May, August, November of 2024 and 2025) first. Restrict ERCO B1 and weather-driven alternatives to identical timestamps and stock scope. The D5 PV derates 0.80 and 0.75 were explored on these windows; treat them as exploratory sensitivities, not independent validation. Include unscaled PV as primary physics case. Compare wind-only, solar-only and combined replacements. Report six-fuel capacity-normalized RMSE, signed bias, boundary supply/sink, and coverage. Aggregate by year and window; no annual extrapolation from sampled weeks.

Full-year B3 requires independently audited annual weather and fleet coverage. A new held-out period is needed for confirmatory model selection after 2025 comparisons. Observed load and interchange make this conditional historical reconstruction, not prospective forecasting.
