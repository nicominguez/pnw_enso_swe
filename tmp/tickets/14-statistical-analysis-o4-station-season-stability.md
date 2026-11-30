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
- Store station-versus-season results in `results/res4.json`.

## Acceptance criteria
- The analysis uses station, season, and SWE values from `data/ds3.csv`.
- The test evaluates whether the represented roster's mean station SWE climatology trends up or down over time.
- The report includes the slope, test convention, significance, and explicit interpretation linked to possible effects on the SWE~ENSO signal.
