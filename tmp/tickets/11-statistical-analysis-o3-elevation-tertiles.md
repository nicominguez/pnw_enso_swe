# 11 - Calculate elevation tertile cut-points

## Category
Statistical analysis - O3

## Plan step
Statistical analysis step 4

## Objective
Calculate global elevation tertile cut-points once from unique eligible stations.

## Implementation
- Work under `src/o3/calc/`.
- Derive tertile boundaries from unique eligible stations.
- Use the resulting cut-points in cell assignment and record them in `results/res3.json`.

## Acceptance criteria
- Cut-points are derived once, before HUC6 group application.
- The calculation does not weight stations by repeated station-seasons.
- The cut-points are retained as study results, not invented in plotting code.
