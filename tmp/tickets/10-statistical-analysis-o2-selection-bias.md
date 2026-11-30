# 10 - Explore snow levels in filtered station-seasons

## Category
Statistical analysis - O2

## Plan step
Statistical analysis step 3

## Objective
Explore whether station-seasons removed by the existing observation-count filter are associated with unusually high or low observed SWE.

## Implementation
- Work under `src/o2/calc/`.
- Compare observed monthly SWE readings from filter-excluded and retained station-seasons, using retained readings from the same station and calendar month as the reference.
- For each station-month stratum with at least 20 retained readings, calculate the retained SWE 10th and 90th percentiles. Report the fractions of excluded and retained readings below and above those thresholds; mark strata below the minimum as unavailable.
- Write the descriptive results and observation counts to `results/res2.json`.

## Acceptance criteria
- Low- and high-tail rates for excluded and retained readings are reported using the station-month reference thresholds.
- The result is exploratory only: it includes no significance test and does not claim to prove randomness or characterize unobserved SWE.
