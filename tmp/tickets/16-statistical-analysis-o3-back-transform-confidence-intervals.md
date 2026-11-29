# 16 - Back-transform coefficients and confidence intervals

## Category
Statistical analysis - O3

## Plan step
Statistical analysis step 11

## Objective
Back-transform coefficient estimates and confidence intervals and calculate unbiased estimates where required.

## Implementation
- Work under `src/o3/calc/`.
- Apply the inverse of the selected SWE transformation to coefficient estimates and intervals.
- Correct or document retransformation bias with an unbiased estimate method appropriate to the fitted model.
- Store transformed-scale and back-transformed values in `results/res3.json`.

## Acceptance criteria
- Back-transformed estimates and confidence intervals are both reported.
- The retransformation method is explicit.
- Unbiased estimates are identified separately from naive transformed inverse estimates.
- HAC-adjusted uncertainty remains reflected in the reported intervals.
