# HAC approach for the cell-season models

## Study context

Each cell has one observation per season: log-transformed cell-average peak
SWE, seasonal Niño 3.4, and a centered linear year trend. A cell may have
roughly 20 to 46 usable seasons. HAC settings are intended to be common across
cells and chosen before reviewing effect estimates.

## Findings from primary sources

- The statsmodels `cov_hac` implementation is for one time series with
  consecutive, equally spaced observations. Its documented default lag count is
  `floor(4 * (T / 100) ** (2 / 9))`; its default kernel is Bartlett and its
  default small-sample correction is enabled.
  [statsmodels `cov_hac` documentation](https://www.statsmodels.org/stable/generated/statsmodels.stats.sandwich_covariance.cov_hac.html)
- For robust covariance results, statsmodels uses a normal reference
  distribution by default (`use_t=False` when unspecified); the HAC options
  include a lag count, Bartlett or uniform kernel, and a small-sample
  correction.
  [statsmodels `get_robustcov_results` documentation](https://www.statsmodels.org/stable/generated/statsmodels.regression.linear_model.RegressionResults.get_robustcov_results.html)
- The original Newey–West paper introduced a positive semi-definite
  heteroskedasticity- and autocorrelation-consistent covariance estimator.
  [Newey & West (1987), *Econometrica* 55(3), 703–708](https://doi.org/10.2307/1913610)
- The cited lag formula is a practical rule of thumb, not a universally optimal
  bandwidth for every cell. Applying it with different `T` values yields
  different integer lags while still using one prespecified common rule: at
  `T=20` it gives 2; at `T=46` it gives 3.
- The equally-spaced requirement matters for these data. If a cell lacks some
  winters and its available rows are compressed together, `cov_hac` treats
  observations separated by multiple calendar years as adjacent rows. Such a
  series does not meet the documented assumption.

## Recommendation

Use ordinary least squares per supported cell, then Newey–West HAC with the
statsmodels Bartlett kernel, the same sample-size lag rule for all cells,
small-sample covariance correction enabled, and the asymptotic normal
reference distribution. Record each cell's actual observation count and
resulting lag. Do not select settings by searching for favorable coefficients
or intervals.

Before adopting this in the plan, resolve missing calendar seasons: either
implement a calendar-gap-aware HAC calculation using actual winter-year
distances, or require contiguous seasons for cells receiving HAC intervals.
The standard statsmodels `cov_hac` function should not be applied to a
compressed series with gaps. In either case, the 20-season reporting floor is
not a guarantee of reliable small-sample inference; describe intervals
cautiously.

## Sources

- [statsmodels `cov_hac` documentation](https://www.statsmodels.org/stable/generated/statsmodels.stats.sandwich_covariance.cov_hac.html)
- [statsmodels `get_robustcov_results` documentation](https://www.statsmodels.org/stable/generated/statsmodels.regression.linear_model.RegressionResults.get_robustcov_results.html)
- [Newey & West (1987), DOI 10.2307/1913610](https://doi.org/10.2307/1913610)
