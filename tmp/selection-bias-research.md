# Ticket 09: assessing selection bias from incomplete station-seasons

## Question and current result

Ticket 09 asks whether excluding station-seasons with fewer than five SWE or
paired ENSO observations changes the SWE–ENSO relationship or preferentially
removes snowy seasons.

The current `res2.json` reports 11,264 station-season records before the filter
and 10,963 after it, with Pearson correlations of -0.142168 and -0.145457.
It also compares observed SWE maxima: retained mean/median 560.082/459.74 mm;
excluded mean/median 484.482/421.64 mm. These are useful descriptive
comparisons, but they do not establish that the filter is unbiased or that
incomplete seasons are less snowy.

## Recommended approach

1. **Define the target.** State whether the estimand is the SWE–ENSO association
   among complete station-seasons or among all eligible station-seasons. A
   complete-case result directly describes the first population; generalizing
   it to all seasons requires assumptions about selection.
2. **Describe completeness.** Let `R=1` indicate a station-season has all five
   required SWE observations and five matched ENSO observations. Report
   completeness by ENSO, winter year, station, zone/elevation, and other
   variables observed independently of the missing SWE months. Show counts and
   overlap, not only a test p-value. Rubin's missing-data framework distinguishes
   missing completely at random (MCAR), at random conditional on observed
   information (MAR), and not at random (MNAR); observed data alone cannot
   distinguish MAR from MNAR. [Rubin (1976)](https://doi.org/10.1093/biomet/63.3.581)
3. **Do not interpret the current SWE-support comparison as a direct snowiness
   test.** SWE is summarized as a maximum. A season with fewer observed months
   has fewer chances to observe its true peak, so its observed maximum can be
   lower even if the underlying seasonal peak distribution is identical.
   Comparing those incomplete-season maxima with complete-season maxima
   confounds snowiness with observation coverage.
4. **Use a selection-adjusted sensitivity analysis if the target includes
   incomplete seasons.** Model the probability of being complete using observed
   predictors (including ENSO, calendar year, station/site characteristics,
   and other available quality or weather information). If completeness is
   plausibly MAR conditional on these predictors and there is adequate overlap,
   compare the complete-case estimate with an inverse-probability-weighted
   estimate targeting the eligible station-season population. Inspect
   predicted probabilities, extreme weights, effective sample size, and
   covariate balance. This follows the missingness-weighting approach of
   [Robins, Rotnitzky & Zhao (1994)](https://doi.org/10.1080/01621459.1994.10476818).
5. **Address MNAR explicitly.** Because an unobserved month could contain the
   seasonal SWE peak, MAR is not verifiable here. Add a sensitivity analysis
   varying plausible values or distributions for missing monthly SWE (or use a
   defensible model for monthly SWE and derive seasonal peaks). Do not claim
   absence of bias merely because an observed-data diagnostic is nonsignificant.
   Multiple imputation can be useful under a defensible MAR model, but requires
   uncertainty propagation and sensitivity to MNAR assumptions;
   [Sterne et al. (2009)](https://pmc.ncbi.nlm.nih.gov/articles/PMC2714692/)
   discuss these limitations.
6. **Respect the repeated structure when quantifying uncertainty.** Stations
   recur across winters, and ENSO is shared by all stations in a winter. For
   model-based uncertainty on the complete-case versus adjusted contrast, use
   a method that accounts for dependence by both station and winter (for
   example, a two-way cluster-robust procedure or a corresponding resampling
   scheme), and report the limited number of winter clusters. The multiway
   clustering method is described by
   [Cameron, Gelbach & Miller (2011)](https://doi.org/10.1198/jbes.2010.07136);
   [statsmodels documents its two-group cluster covariance](https://www.statsmodels.org/stable/generated/statsmodels.stats.sandwich_covariance.cov_cluster_2groups.html).

## Suggested ticket 09 reporting

- Eligible, complete, and excluded station-season counts, with reasons and
  coverage counts.
- Completion proportions versus ENSO, winter year, and observed site
  characteristics.
- The complete-case Pearson `r` and the target-population estimate after
  selection adjustment, with dependence-aware uncertainty and weight
  diagnostics.
- A sensitivity analysis for missing SWE months / MNAR assumptions.
- A clear statement that conclusions are about the target and assumptions;
  neither the raw complete-case correlation nor the difference in observed
  maxima alone proves or rules out selection bias.

## Scope note

This recommends analyses for ticket 09; it does not change `res2.json` or
implement new estimators. Any weighting or imputation must be designed around
the chosen estimand and the station-by-winter dependence, rather than added as
an automatic correction.
