# 02 - Condense station-month observations into station-seasons

## Category
Data preparation - O2

## Plan step
Data preparation step 2

## Objective
Condense station-month observations into station-seasons labelled by winter year.

## Implementation
- Work in `src/o2/ds2.py`.
- For winter year Y, use SWE observations from December 1 of Y-1 through April 1 of Y.
- Pair each SWE observation month with Nino 3.4 from November of Y-1 through March of Y, shifting ENSO one month earlier than the SWE observation month.
- Calculate station-season peak SWE and mean ENSO.
- Retain TAVG and PRCP as QC-only seasonal summaries, plus observation counts and relevant quality flags.
- Condensation changes temporal resolution only; do not treat it as an assumption of reduced autocorrelation.

## Acceptance criteria
- Each output row represents one station-season.
- The winter-year label and one-month-lagged ENSO pairing are correct.
- Peak SWE and mean ENSO are calculated for each eligible station-season.
- `n_SWE_mm`, `n_ENSO_c`, and relevant QC summaries are retained.
