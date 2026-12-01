# 14 - Test whether represented stations shift toward snowier sites

## Category
Statistical analysis - O4

## Plan step
Statistical analysis step 8 (O4)

## Objective
Assess whether the stations represented over time shift toward higher- or lower-SWE sites, which could change the observed SWE support and affect the SWE~ENSO signal.

## Implementation
- Work under `src/o4/calc/`.
- Estimate each station's typical SWE from its observed station-seasons in `data/ds3.csv`.
- For each season, calculate the mean typical SWE of the stations represented, then test its linear trend using HAC standard errors.
- Report the slope in mm/year, significance test, and interpretation. This describes the retained DS3 roster; it does not measure station-seasons excluded by the fewer-than-five-observations filter.
- Decompose the variance in station-season `log1p(SWE_mm)` with additive station and season fixed effects. Report each effect's incremental and partial R-squared descriptively; do not report independent-row F-test p-values for the repeated panel.
- Run the separate within-cell station-set sensitivity in `src/o4/calc/measure_station_set_sensitivity.py`, retaining stations present in at least 90% of the seasons available in their cell. Compare trend-adjusted Niño 3.4 coefficients with the full station set and report the support lost.
- Store station-versus-season results in `results/res4.json`.

## Acceptance criteria
- The analysis uses station, season, and SWE values from `data/ds3.csv`.
- The test evaluates whether the represented roster's mean station SWE climatology trends up or down over time.
- The report includes a descriptive station/season variance decomposition and explicitly explains why independent-row F-test p-values are not reported.
- The report includes the slope, test convention, significance, and explicit interpretation linked to possible effects on the SWE~ENSO signal.
