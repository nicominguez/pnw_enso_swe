# 12 - Measure selection bias in the ds3 cell filter

## Category
Statistical analysis - O4

## Plan step
Statistical analysis step 6 (O4)

## Objective
Assess support and Pearson bias introduced by removing low-season-count cells.

## Implementation
- Work under `src/o4/calc/`.
- Report resulting row and station counts.
- Compare Pearson r before and after dropping cells with fewer than 20 distinct cell-seasons.
- Record support/exclusion summaries and bias measurements in `results/res4.json`.

## Acceptance criteria
- Before/after row and station counts are reported.
- Distinct cell-season support is used for filtering.
- Pearson r before and after the filter is reported.
- The result makes clear whether the filter removes only high-SWE or otherwise biased observations.
