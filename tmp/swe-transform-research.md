# Interpreting the SWE log1p transformation

## What the transformation can and cannot justify

- Transformations are classically motivated by whether the transformed
  response better supports the assumed additive, approximately normal,
  constant-variance model. Box and Cox explicitly separate the roles of
  normality, homoscedasticity, and additivity; the marginal response histogram
  alone is not the whole diagnostic.
  [Box & Cox (1964), *An Analysis of Transformations*](https://doi.org/10.1111/j.2517-6161.1964.tb00553.x)
- SWE being right-skewed is plausible, but this project's data have not been
  assessed here. Do not claim that skewness requires a log transform without
  examining the conditional fit/residual behavior. The relative-effect
  estimand is an independent, prespecifiable reason to use a log scale.
- `log1p(mean(SWE))` and `mean(log1p(SWE))` are different estimands. Because
  `log1p` is concave, Jensen's inequality gives
  `log1p(mean(SWE)) >= mean(log1p(SWE))`, with equality only in special cases.
  The former models the log of the cell's arithmetic mean peak SWE; the latter
  models the mean station-level transformed SWE.
- For a model of `log1p(cell_mean_SWE_mm)`, a one-degree increase in Niño 3.4
  with slope `beta` multiplies `1 + cell_mean_SWE_mm` by `exp(beta)`.
  Therefore `100 * expm1(beta)` is exactly the percent change in
  `1 + cell_mean_SWE_mm` under the fitted log-linear relationship. It is not
  exactly the percent change in SWE itself, especially near zero. The `+1`
  refers to one millimeter because the unit is fixed before transformation.
- This coefficient interpretation does not claim an unbiased estimate of the
  arithmetic mean SWE from back-transformed fitted log outcomes. Retransforming
  conditional log predictions to estimate original-scale means is a separate
  problem; Duan's paper develops a smearing estimator for that purpose.
  [Duan (1983), *Smearing Estimate: A Nonparametric Retransformation Method*](https://doi.org/10.1080/01621459.1983.10478017)

## Recommendation for this study

If the target remains the association with **cell-average peak SWE**, the
coherent order is:

1. Calculate each station-season's peak SWE in millimeters.
2. Average those raw station-season peaks equally within each cell-season.
3. Model `log1p(cell-season mean peak SWE in mm)`.
4. Report `100 * expm1(beta)` and transformed interval endpoints as percent
   change in `(1 + cell-average peak SWE in mm)`, not as an exact percent change
   in SWE.

The defensible primary rationale is a relative-effect scale that supports
comparison across cells with different baseline SWE. Skewness/residual
stabilization can be a supporting rationale only if the observed residual
diagnostics support it. State the transformed estimand plainly; do not claim
that log transformation makes results unbiased on the original SWE scale.
