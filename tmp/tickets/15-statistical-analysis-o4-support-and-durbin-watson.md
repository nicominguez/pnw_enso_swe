# 15 - Report support counts and Durbin-Watson per cell

## Category
Statistical analysis - O4

## Plan step
Statistical analysis step 9 (O4)

## Objective
Produce station, season, condensation, post-condensation, and Durbin-Watson support summaries.

## Implementation
- Work under `src/o4/calc/`.
- Count stations, seasons, seasons before and after condensation, and total points after condensation.
- Read monthly support from `data/ds1.csv`, station-season support from `data/ds2.csv`, and calculate cell diagnostics from `data/ds3.csv`.
- Calculate Durbin-Watson statistics per cell to justify HAC estimation.
- Keep the analysis within the cell/zone model structure; do not add an unspecified spatial term.
- Store summaries in `results/res4.json`.

## Acceptance criteria
- Counts are reported for stations and seasons before and after condensation.
- Total post-condensation points and per-cell DW statistics are reported.
- The one-model-per-zone structure is preserved.
- The output is sufficient to justify the selected HAC parameters.
