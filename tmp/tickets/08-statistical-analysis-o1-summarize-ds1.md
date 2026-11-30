# 08 - Summarize ds1 dimensions

## Category
Statistical analysis - O1

## Plan step
Statistical analysis step 1

## Objective
Calculate and record initial dimensions for `data/ds1.csv`.

## Implementation
- Work under `src/o1/calc/`.
- Report row count, distinct station count, distinct season count, number of zones, and elevation range.
- Write the study result artifact to `results/res1.json`.

## Acceptance criteria
- Dimensions are calculated from `data/ds1.csv`, not an intermediate in-memory state.
- Station and season counts are distinct counts.
- Elevation range reports minimum and maximum eligible elevation.
- The result values are represented in `results/res1.json`.
