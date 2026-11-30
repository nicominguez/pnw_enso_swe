# 20 - Write the O4 coefficient table

## Category
Statistical analysis - O4

## Plan step
Statistical analysis step 11

## Objective
Write one back-transformed HAC estimate and confidence interval per zone/elevation cell.

## Implementation
- Work in `src/o4/coeff.py`.
- Read the per-cell back-transformed ENSO effects from `results/res4.json`.
- Write `data/coeff.csv` with columns `zone`, `elevation_tercile`, `estimation`, `CI lower bound`, and `CI upper bound`.
- Use HUC6 for `zone`, the global elevation tertile for `elevation_tercile`, and the same back-transformed percent-change scale for the estimate and interval.

## Acceptance criteria
- The CSV has the specified columns and one row per fitted cell.
- Zone and elevation-tertile values identify each row's cell.
- The estimate and both HAC-adjusted confidence bounds are on the back-transformed scale.
