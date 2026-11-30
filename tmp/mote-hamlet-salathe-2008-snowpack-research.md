# Mote, Hamlet & Salathé (2008): Washington Cascades spring snowpack

## Why this paper is relevant

Mote, Hamlet, and Salathé assess long-term changes in April 1 snow water
equivalent (SWE) in the Washington Cascades and Olympics, and carefully test
how sampling, elevation, temperature, precipitation, and Pacific climate
variability affect the result. It is useful methodological context for this
project, but its trend estimand is not the same as the project's SWE–ENSO
association.

**Primary source:** P. Mote, A. Hamlet, and E. Salathé, “Has spring snowpack
declined in the Washington Cascades?”, *Hydrology and Earth System Sciences*,
12, 193–206 (2008),
[full article](https://hess.copernicus.org/articles/12/193/2008/).
Page citations below refer to the journal pagination.

## Main findings

- The authors estimate a roughly **15–35% decline** in April 1 SWE from
  mid-century to 2006. The range reflects different starting years and
  observational/model estimates. Declines were generally larger at low
  elevations and smaller, sometimes positive, at high elevations (pp. 193,
  204–205).
- Their preferred observational record begins in 1944, when lower-elevation
  snow-course coverage was more representative. For 1944–2006 the unweighted
  trend was about **−28%**; elevation-area weighting increased it to about
  **−35%** (pp. 200–201).
- Temperature was the principal contributor to the long-term decline, while
  precipitation explained much of the year-to-year variation. They supported
  this with a temperature/precipitation regression and a VIC simulation with
  precipitation variability held fixed (pp. 198, 202–204).
- Several independent diagnostics had the same warming-consistent pattern:
  storage efficiency (April 1 SWE divided by November–March precipitation)
  fell by about **28%**; the low-/high-elevation SWE ratio fell from about
  **0.42 to 0.33** (pp. 203–204).
- Natural Pacific variability mattered but did not explain the whole decline.
  November–March North Pacific Index (NPI) correlated 0.54 with SWE; removing
  its regression component changed the estimated decline from about −24% to
  −16% (p. 205). NPI is sensitive to both ENSO and PDO variability; this is
  not a direct estimate of the Niño 3.4 effect.
- The authors concluded that regional warming played a significant, likely
  dominant role, but did **not** quantify the fraction attributable to
  greenhouse gases at this regional scale (pp. 193–194, 205–206).

## Procedures worth borrowing or adapting

1. **Treat vertical sampling as a representativeness problem.** The estimated
   median elevation of April 1 SWE was only 640 m; half of SWE was below
   1,241 m and 90% below 1,743 m. The former band was represented by only nine
   snow courses in their 1944–2006 series (p. 201). They constructed 60 m
   elevation bands and used a cumulative area-altitude profile to compare
   unweighted and area-weighted regional SWE (pp. 200–201).
2. **Stress-test the analysis period and site selection.** They repeated
   regional estimates across start years and course-selection cutoffs. An
   eligible course had data by the cutoff, data after 2003, and at least 80%
   completeness. Less than 7% missing data were infilled iteratively by
   regression against the most-correlated available course (pp. 200–202).
3. **Use independent evidence to separate climate drivers.** Their model was
   `SWE(t) = SWE0 + aT*T(t) + aP*P(t) + ε(t)` using November–March temperature
   and precipitation. They compared observed SWE, regression-based
   reconstructions, and VIC simulations including a fixed-precipitation
   experiment (pp. 198, 202–203). This made clear which conclusions concern
   interannual variability and which concern long-term trends.
4. **Use normalized and elevation-contrast diagnostics.** SWE/precipitation
   and low-/high-elevation SWE ratios provided checks on the regression and
   model results (pp. 203–204). These diagnostics are useful when a raw SWE
   trend could reflect precipitation changes or shifting station support.
5. **Account for serial dependence and smoothing choices.** The authors used
   two-sided t-tests at p<0.05 after estimating effective degrees of freedom
   from autocorrelation (p. 195). Their plotted loess smoother used α=0.6 and
   partial reflection at endpoints (p. 194). These are historical choices to
   assess, not defaults that need to be copied.
6. **Cross-check point observations with a spatially complete model, while
   preserving scale caveats.** Their 1/8° VIC simulation used daily gridded
   precipitation and maximum/minimum temperature for 1915–2003. Median
   observed/model correlation across evaluated courses was about 0.80, but
   notable site-level trend mismatches remained (pp. 195–198). Point snow
   courses and gridded cells are not interchangeable supports.

## Fit to the current SWE–ENSO project

The project plan targets an association between antecedent November–March
Niño 3.4 and peak SNOTEL SWE observed December–April, within HUC2-17. It
fetches monthly SNOTEL SWE, temperature, and precipitation plus NOAA PSL
Niño 3.4, then condenses observations to station-seasons and analyzes cells
defined by HUC6 and global elevation tertiles
([plan](./plan.md), [configuration](../config/initial_filter.json)).

- **Primary estimand differs.** Mote et al. estimate long-term changes in
  regional April 1 snow storage and attribute climate contributions. This
  project estimates a seasonal SWE–ENSO association. Their 15–35% decline
  should not be presented as an expected ENSO coefficient or as a current
  SNOTEL-network estimate.
- **Elevation stratification is directly relevant, but area weights answer a
  different question.** The project's HUC6-by-elevation-tertile cells can
  reveal whether the ENSO relationship varies with elevation. Tertiles are
  station-based groups, however, not area-representative elevation bands.
  If the intended inference is about basin-area snow storage rather than the
  eligible station network, assess terrain-area weighting and gaps in
  elevation coverage. The paper's result that weighting changed the trend
  from −28% to −35% illustrates that this choice can matter.
- **Keep temperature and precipitation as mechanism/sensitivity analyses.**
  The current plan retains seasonal TAVG and PRCP summaries, while its primary
  target is SWE~ENSO. Mote et al.'s separation of temperature and precipitation
  supports checking whether ENSO's association persists with these covariates
  or changes across elevation. Such adjusted coefficients answer a different
  question from the total ENSO association; do not describe them as causal
  effects without a causal design.
- **Separate ENSO from broader Pacific variability.** The paper's NPI combines
  sensitivity to ENSO and PDO-related circulation. Its NPI adjustment is a
  useful reminder to distinguish climate-mode variability from a long-term
  trend, but it does not substitute for the project's explicit Niño 3.4
  predictor. Avoid treating NPI and Niño 3.4 as interchangeable.
- **Prioritize station coverage and temporal support checks.** The project
  already plans selection-bias checks, station-season stability tests,
  temporal diagnostics, and HAC estimation
  ([selection-bias note](./selection-bias-research.md),
  [HAC note](./hac-research.md)). Mote et al. reinforce reporting how
  eligibility, missing seasons, start year, and elevation affect the result.
  In particular, HAC inference should respect missing calendar winters rather
  than treating a compressed sequence as equally spaced.
- **Do not import their area-average procedure unchanged.** Their snow-course
  infilling, station-selection rules, 60 m hypsometry, and gridded VIC
  validation were designed for reconstructing regional snow storage. The
  current project uses a modern SNOTEL sample, different temporal coverage,
  and different response variable; those procedures require a new
  justification before adoption.

## Bottom line

The most transferable lesson is to test how elevation representation,
station selection, time period, climate covariates, and serial dependence
change the estimate. The paper provides strong historical evidence that
warming-shaped elevation patterns affected Washington Cascades SWE, but it
does not quantify the current ENSO effect sought by this project.
