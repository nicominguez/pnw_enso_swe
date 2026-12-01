Both lists are below. The first is ordered by how badly each item will hurt you in review.

## Suggested changes

**Will not compile or will print wrong**
- **`\todo` macro:** it is not defined in the preamble, and you use it 17 times. Add `\newcommand{\todo}[1]{\textbf{[TODO: #1]}}`.
- **Bibliography:** it prints an empty heading plus a numbered "Referencias" section, and its entries are in Spanish ("consultado el", "s. f.", "y"). Delete the `\section`/`\renewcommand{\refname}{}` hack, use the plain `thebibliography` heading "References", and translate to "accessed 13 Nov 2026", "n.d." and "and".
- **Unmatched parenthesis:** "period (1980/81--2025/26, explored," never closes.
- **Typo:** "Resuling" should be "Resulting". "sampede-pass" in the figure filename should be "stampede".
- **Table of 43 rows:** `\todo{one row per cell}` cannot fit in a floating `[ht]` table. Use `longtable`, or put the full table in an appendix and show a summary in the text.

**Contradictions between sections**
- **Study period:** 1980/81--2025/26 is 46 winters, but everything else says 45 (Table 3, "40–45 seasons", "n=45"). Fix the period or the counts.
- **Methods paragraph:** it says OLS of SWE on Niño 3.4 only, but your model includes a linear time term. It also says "bias-correction TODO", although the estimation section now defines the correction. Replace that with a short description and a cross-reference.
- **The unsupported flag is vacuous:** every occupied cell has 40–45 seasons, so the "fewer than 20" flag never fires, yet your cell-support paragraph and table caption define it that way. You also say empty combinations are "not explicitly labeled as unsupported". Pick one meaning (for example "no stations in this combination") or drop the flag.
- **Stale placeholder:** "20 to \todo{max} points" is now known to be 40 to 45, so the degrees of freedom are 37 to 42.
- **Duplicated figures:** "40–45 distinct seasons" appears in both the effective-sample paragraph and the retention paragraph. State it once.
- **Contradictory claims in the cell retention paragraph:** the "at least 20" rule removes nothing, and you justify it twice. Either justify it once, as a precaution fixed in advance with 17 residual degrees of freedom, or drop it from the main text. It also claims a cell with many stations carries "no more information" than a cell with one. That is false, because more stations reduce noise in the cell mean. Say instead that it adds no independent winters.

**Statistical claims to fix**
- **Ratio of means versus ratio of geometric means:** your table caption says $\hat R_c$ is the multiplicative change in "cell-mean SWE". With heteroskedastic errors, $\exp(\beta)$ is the ratio of conditional geometric means of $1+\mathrm{SWE}$, and it equals the ratio of means only if the error distribution does not depend on Niño 3.4. Reword the caption or state the assumption.
- **The $-\hat V/2$ correction:** with HAC standard errors of a typical size, it is probably negligible. Report how little it changes the estimates, or the section reads as ceremony.
- **Pooled correlation:** your before/after exclusion check uses pooled *r* (−0.142 to −0.145). Pooled *r* mixes between-station differences. Also report the per-cell slope before and after, since that is your estimand.
- **"Modest association":** back this up with a number. Pooled $r=-0.145$ means about 2% of variance explained, and you have it already.
- **"SWE values are large relative to one millimetre":** the $e^\beta$ approximation weakens in the lowest-SWE cells. Report the smallest cell mean.
- **"Cells whose SWE differs by an order of magnitude":** it has no number behind it. Give the range of cell means.
- **HAC details:** Newey–West, Bartlett, the small-sample correction and the $t(n-3)$ reference all came from my draft, not your code. Check that they match what you actually ran in statsmodels (`cov_type`, `maxlags`, `use_correction`, `use_t`).
- **Effective-sample paragraph:** the reason is within-cell. Stations in a cell share the same Niño value and sit close together. Neighbouring-subregion dependence is not why you aggregate.
- **Multiplicity:** with 43 intervals at 95%, you expect about two to exclude the null by chance. Say it.

**Structure and naming**
- **Missing sections:** the paper has no Results, Discussion, Limitations or Conclusions. Methods are spread across sections 3 to 5, and the "Coefficient estimation" section mixes methods with results. Limitations should include the HUC6 proxy, non-random station siting, the linear-trend assumption and the association-only framing. Add a data and code availability statement for the Kaggle dataset.
- **Terminology:** use one of "condensation"/"aggregation", not both (the diagram and section say condensation, the text says aggregation). Use "tercile", not "tertile". Use "watershed (HUC6)" for what you call "zone" in the title, the table and the todos. Use "Niño 3.4" for the variable and "ENSO" for the phenomenon.
- **Title:** "descriptive effect" is self-contradictory ("effect" implies causation). Use "association between ENSO and SWE by watershed and elevation".
- **Abbreviations:** SNOTEL, NRCS, AWDB, PSL and HUC are never expanded. Expand them at first use.
- **Units and rounding:** write "500--4{,}500~m", and round the cut-points to "1{,}477 m" and "1{,}881 m". Three decimals on a station elevation is false precision.
- **Implementation detail:** cut the sentence about cell values "repeating across member station–season rows and being collapsed before fitting". It is pipeline mechanics, not science.
- **Captions:** Figure 2 and 3 captions argue ("so each cell model requires a temporal term") instead of describing. Move the argument to the text.
- **Citations:**
  - **Unused reference:** `imap` is never cited, so remove it or cite it.
  - **Mismatch:** `enso_climate` is a page on the Oceanic Niño Index, but the paper uses the monthly Niño 3.4 anomaly. Cite the index you actually use.
  - **Weak support:** `mote2008` is a paper on spring snowpack decline, which is weak support for "most SNOTEL stations were installed around 1980". Verify it.
  - **Introduction:** it still has the two uncited claims and no prior ENSO–snowpack work.
- **Remaining raw typos:** the raw 0.76 at both lags for raw SWE is still unexplained in Table 2. Verify it.

**Paragraph names (current → proposed)**
- Dataset → Data sources
- Methods → Analytical overview
- Condensation → Monthly autocorrelation
- Aggregation → Seasonal aggregation
- Invalid measurements (condensation section) → Completeness criterion
- Effective sample size → Effective sample size and unit of analysis
- Stratification → Cell definition (and add the missing period)
- SWE mean by cell → Cell-season aggregation
- Invalid measurements (stratification section) → Cell retention criterion
- Time trend → Temporal trend
- SWE transformation → Variance-stabilizing transformation
- Standard errors → HAC standard errors
- Model and back-transformation → Model specification and back-transformation
- Section "Seasonal condensation" → "Seasonal aggregation"
- Section "Coefficient estimation" → "Model estimation"
- Section "Referencias" → "References"

"Invalid measurements" is the worst name here. Those station-seasons are not invalid, they are incomplete, and the second one is not about measurements at all.

## All todos

**Resolvable now from what you already have**
- **`bias-correction TODO` (Methods, raw text, not `\todo`):** replace it with the correction from the estimation section and a cross-reference.
- **`\todo{max}` (HAC paragraph):** the maximum is 45, and 40 to 45 points per cell.
- **`\todo{criteria}` for the unstable flag, in the cell-support paragraph and the table caption:** you already know ten cells have two or fewer stations, which is a natural, defensible criterion set before looking at estimates.
- **Retention-threshold justification:** use the degrees-of-freedom argument above (three parameters, 17 residual degrees of freedom at 20 points). All cells exceed 40, so it is a precaution.

**Need computation**
- **Station-set stability (4):**
  - **Variance shares:** share of variance and F-test *p*-values for station and season.
  - **Alignment criterion:** the criterion for aligned stations.
  - **Loss and change:** stations and points lost, and the change in coefficients.
  - **Decision:** whether to keep the full set or restrict it.
- **Durbin–Watson summary across cells** and the number of cells with evidence of autocorrelation.
- **HAC bandwidth $L$** and its **selection rule**.
- **Implementation confirmation** (kernel, correction, degrees of freedom).
- **Back-transformation correction size** ("at most x%").
- **Median temporal trend across cells, with spread.**
- **Homoscedasticity test results** before and after the transformation.
- **Table body:** one row per cell, 43 rows.

**Need writing**
- **Figure 2 caption** (`\todo{Describe: peak SWE by winter with the mean Niño 3.4 value}`).
- **Abstract:** written from the verified study scope and results.

## Critical review and disposition

The draft was checked against `data/ds1.csv`--`data/ds3.csv`, `data/coeff.csv`,
`results/res2.json`--`results/res4.json`, and the corresponding calculation
code. The manuscript and the closely related plot outputs have been revised.

| Item | Decision and implementation |
|---|---|
| Undefined `\todo`, unmatched parenthesis, “Resuling,” and stale placeholders | Required attention. Replaced the placeholders with results or scope limits, corrected the prose, and confirmed no `\todo` remains. No `\todo` macro was needed. |
| Bibliography heading/language and references | Required attention. Use the normal English `thebibliography` heading; cite the actual NOAA PSL Niño 3.4 series, add Cayan (1996) for prior western U.S. snowpack/climate work, retain Mote et al. (2008) only for Cascade snowpack trends, and remove the uncited iMap and mismatched ONI page. The unsupported station-installation claim was removed. |
| Study period and sample count | Resolved from the data. Eligible seasons are winter-ending years 1982--2026 (45 winters, 1981/82--2025/26), not 46 winters beginning in 1980/81. December 1980--April 2026 describes the source-record window, not the analyzed complete-season span. |
| Model versus methods paragraph | Required attention. Equation and prose now both include the linear time term; the earlier “bias-correction TODO” is replaced with the estimand actually produced by `src/o4/calc/measure_hac_parameters.py`. |
| Back-transformation and ratio language | The proposed $-\hat V/2$ adjustment was not adopted: it is not the implemented estimand. The code reports $100\{\exp(\hat\beta)-1\}$, an exact percent change in $1+$ cell-mean SWE on the modeled scale, not a ratio of arithmetic SWE means. The paper does not call it bias-corrected. |
| Empty/unsupported/unstable flags | Dropped the flags rather than inventing an “unstable” category. There are 17 empty combinations with no estimate; all 43 occupied cells have 40--45 seasons and pass the existing 20-season floor. Station counts are shown directly, including ten cells with at most two stations. |
| Cell support threshold | Kept the implemented 20-season floor as a nonbinding minimum; it removes no data. Reported cell support is 40--45 seasons. More stations improve the precision of the cell mean but do not add independent winters. |
| HAC implementation and degrees of freedom | Verified against the `statsmodels` call: Newey--West/Bartlett, lag rule $\lfloor4(T/100)^{2/9}\rfloor$, three lags for each observed cell, small-sample covariance correction enabled, and normal inference (`use_t=False`). The suggested $t(n-3)$ description was rejected because it does not match the implementation. |
| Residual and variance diagnostics | Re-ran the Durbin--Watson summary with the trend term used in the model code. Median DW is 1.95 (range 1.61--2.34); no formal “evidence” count is claimed from a heuristic threshold. The Koenker studentized Breusch--Pagan statistics are 325.6 (raw) and 169.2 (log1p), with both tests rejecting constant variance. |
| Trend and SWE scale | Reported median cell time coefficient $-0.0055$ log points/year (IQR $-0.0105$ to $-0.0025$), and the cell-average SWE range 105.8--1,420.6 mm. “Modest” is quantified by the estimate distribution and the pooled $r=-0.145$; the pooled correlation is explicitly not treated as the cell estimand. |
| Incomplete-window filter | Kept the observed pooled correlation check but described it as descriptive. Did not report per-cell slopes on incomplete seasonal maxima because incomplete windows have fewer opportunities to capture a peak and therefore do not measure the same outcome. |
| Station-set stability | Added `src/o4/calc/measure_station_set_sensitivity.py` and its test. An exploratory within-cell 90%-presence subset removes 2,104/10,963 station-season rows (19.2%); all 43 slopes remain negative, median absolute effect change is 0.07 percentage points, and the maximum is 5.42 points in 170601--tercile 1. The full station set remains primary; the cell-specific sensitivity is reported as a limitation. |
| Station/season variance shares and F tests | Added a descriptive additive fixed-effects decomposition of station-season $\log(1+\mathrm{SWE})$. Report incremental shares of total variance and conditional partial $R^2$ for station and season effects. Do not report independent-row F-test $p$-values: repeated stations and shared, potentially serially dependent seasons invalidate that reference distribution. |
| Multiplicity and dependence | Added the nominal 2.2-of-43 reference under the all-null/independence condition and stated that neighboring-cell estimates are not independent and intervals are unadjusted. |
| Table and manuscript structure | Added all 43 coefficient rows in a multipage `longtable`; added separate Results, Discussion, Limitations, and Conclusion sections, plus Data and code availability. |
| Terminology, abbreviations, and units | Standardized on HUC6 watershed, elevation tercile, seasonal Niño 3.4, and SWE/ENSO definitions; expanded NRCS, AWDB, NOAA, PSL, and HUC at first use; rounded displayed elevations to meters. |
| Figures | Captions describe the plotted data. The monthly plot remains station-level; the seasonal plots use the HUC6 171100/elevation-tercile 1 cell mean per the current plotting code. Corrected the relationship plot x-axis to “Seasonal Niño 3.4 anomaly (°C)”. Removed the embedded “temporal term is needed” argument, translated the monthly annotations to English, corrected `sampede` to `stampede` in the output path, and updated the test. |
| Remaining limitations | No spatial dependence model or multiplicity correction was added; the paper identifies the HUC6 proxy, non-random station siting, changing station roster, linear-trend assumption, and association-only interpretation as limitations. |