# 07 - Add log1p SWE dimension to ds3

## Category
Data preparation - O3

## Plan step
Data preparation step 7

## Objective
Add the log-transformed cell-season mean SWE as a dimension in `data/ds3.csv`.

## Implementation
- Work in `src/o3/ds3.py`.
- Calculate `log1pSWE_mm` as `log1p(cell_SWE_c)` after the cell-season mean SWE is calculated.
- Write the transformed dimension to `data/ds3.csv` while retaining the original `cell_SWE_c` values.

## Acceptance criteria
- `data/ds3.csv` includes a `log1pSWE_mm` column.
- For each non-missing `cell_SWE_c`, `log1pSWE_mm` equals its natural-log `log1p` transform.
- Missing `cell_SWE_c` values remain missing in `log1pSWE_mm`.
- Existing dataset columns and station-season row grain are preserved.
