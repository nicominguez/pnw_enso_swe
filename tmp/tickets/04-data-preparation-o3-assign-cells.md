# 04 - Assign station-seasons to HUC6/elevation cells

## Category
Data preparation - O3

## Plan step
Data preparation step 4

## Objective
Assign each station-season to a cell defined by HUC6 watershed and one of three global elevation tertiles.

## Implementation
- Work in `src/o3/ds3.py`.
- Treat HUC6 as a watershed proxy, not a climate zone.
- Calculate the elevation tertile cut-points once from unique eligible stations.
- Apply those same cut-points consistently across all HUC6 groups.
- Keep the output row grain at station-season and carry station and cell identifiers forward.

## Acceptance criteria
- Every eligible station-season is assigned exactly one HUC6/elevation-tertile cell.
- Tertiles are based on unique eligible stations, not repeated station-seasons.
- The same global cut-points are applied across HUC6 groups.
- The station/cell identifiers remain available downstream.
