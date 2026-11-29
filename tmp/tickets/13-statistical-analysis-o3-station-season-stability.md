# 13 - Test whether the station set changes across seasons

## Category
Statistical analysis - O3

## Plan step
Statistical analysis step 8

## Objective
Assess significance in station versus season membership to identify time-varying station tracking.

## Implementation
- Work under `src/o3/calc/`.
- Test whether the set of stations represented changes over time in a way that may affect the SWE~ENSO signal.
- Separate station identity from season effects and report the chosen significance test.
- Store station-versus-season results in `results/res3.json`.

## Acceptance criteria
- The test uses station and season identifiers from `data/ds3.csv`.
- The result tests whether the set tracked changes over time.
- Interpretation is explicit and linked to possible effects on the SWE~ENSO signal.
