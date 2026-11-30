# 17 - Back-transform coefficients and confidence intervals

## Category
Statistical analysis - O4

## Plan step
Statistical analysis step 11 (O4)

## Objective
Back-transform coefficient estimates and confidence intervals and calculate unbiased estimates where required.

## Implementation
- Work under `src/o4/calc/`.
- Apply the inverse of the selected SWE transformation to coefficient estimates and intervals.
- Correct or document retransformation bias with an unbiased estimate method appropriate to the fitted model.
- Store transformed-scale and back-transformed values in `results/res4.json`.

## Acceptance criteria
- Back-transformed estimates and confidence intervals are both reported.
- The retransformation method is explicit.
- Unbiased estimates are identified separately from naive transformed inverse estimates.
- HAC-adjusted uncertainty remains reflected in the reported intervals.
