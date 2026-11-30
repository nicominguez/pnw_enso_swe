# 16 - Calculate HAC parameters

## Category
Statistical analysis - O4

## Plan step
Statistical analysis step 10 (O4)

## Objective
Calculate HAC parameters for the final SWE~ENSO models.

## Implementation
- Work under `src/o4/calc/`.
- Use statsmodels for the selected model fits and HAC covariance estimation.
- Base parameters on the per-cell temporal support and Durbin-Watson findings.
- Write HAC settings and fitted statistics to `results/res4.json`.

## Acceptance criteria
- The HAC lag/kernel convention is explicit and reproducible.
- Parameters follow the data support; no unsupported spatial adjustment is introduced.
- HAC settings, coefficients, and diagnostics are stored in the result artifact.
