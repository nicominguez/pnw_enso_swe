# 08 - Measure temporal autocorrelation change after condensation

## Category
Statistical analysis - O2

## Plan step
Statistical analysis step 2

## Objective
Compare Pearson r before and after month-to-season condensation with the lagged pairing.

## Implementation
- Work under `src/o2/calc/`.
- Calculate Pearson r in the station-month dataset and Pearson r after condensation to station-seasons.
- Preserve the one-month lagged ENSO-to-SWE pairing in both calculations where applicable.
- Record the monthly-versus-seasonal autocorrelation/association comparison in `results/res2.json`.

## Acceptance criteria
- Before/after Pearson r values are both reported.
- The lagged temporal pairing is documented and consistently applied.
- The result distinguishes temporal condensation from the reduction or removal of autocorrelation.
