# 09 - Measure selection bias in the ds2 season filter

## Category
Statistical analysis - O2

## Plan step
Statistical analysis step 3

## Objective
Determine whether dropping incomplete station-seasons disproportionately removes snowy seasons.

## Implementation
- Work under `src/o2/calc/`.
- Count remaining rows and stations after filtering.
- Compare Pearson r before and after dropping seasons with fewer than five SWE or ENSO observations.
- Write row, station, and Pearson-bias measurements to `results/res2.json`.

## Acceptance criteria
- Before and after row and station counts are reported.
- Pearson r is compared across the full and filtered datasets.
- The artifact includes enough support information to confirm whether only snowy seasons are being removed.
