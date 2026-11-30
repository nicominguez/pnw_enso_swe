# 18 - Plot Stampede Pass monthly SWE and ENSO

## Category
Plotting - O2

## Plan step
Plotting step 2

## Objective
Create the monthly Stampede Pass SWE/ENSO comparison plot.

## Implementation
- Work under `src/o2/graphs/`.
- Use matplotlib and Stampede Pass station-month data from November 2023 through April 2026.
- Show the complete monthly series in gray and highlight December-April months for seasons 2024, 2025, and 2026 with distinct colors and shaded spans.
- Annotate each season's peak SWE and mean lagged ENSO.
- Save `images/o2/swe_enso_monthly_stampede-pass.png`.

## Acceptance criteria
- The plot is written at `images/o2/swe_enso_monthly_stampede-pass.png`.
- The axes and units clearly identify SWE and ENSO.
- The plot reflects the lagged monthly pairing used in the study.
- The 2024, 2025, and 2026 winter seasons are individually shaded and labeled.
- Each season highlights its SWE and ENSO series, with peak SWE and mean ENSO annotations.
