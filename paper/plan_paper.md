# Suggested changes

1. Don't make any changes without exlpicit permission.

2. Stick by one single paper structure of `\section{}` and `\paragraph{}` and don't change it. Suggested:
  - Title
  - Abstract
  - Introduction
  - Data and methods
    - Data sources
    - Methods
  - Seasonal condensation
    - Plot 1
    - Seasonal aggregation
    - Invalid measurements
    - Effective sample size
  - Cell stratification
    - Cell definition and cell-season
    - SWE mean by cell
    - Invalid measurements
    - Plot 2
    - Time trend
  - Coefficient estimation
    - SWE transformation
    - Seasonal completeness and cell support
    - Standard errors
    - Model and inference
    - Results table
    - Plot 3
  - Conclusion

3. Don't repeat plots or tables anywhere in the paper.

4. For the current 'Results', 'Discussion' and 'Limitations' sections, check and implement important remarks in the actual paper structure. For example, is the limitations repeating what was mentioned in the Abstract or Introduction? Can it be concisely and scientifcally summarized in the Conclusion?

5. Check every single number cited with the repo. Confirm there are no missing values.

6. Analyze the following suggestions and always prompt be about any inconsistencies. Critize and evaluate each one. Question if (1) it actually needs to be fixed, (2) if the code exists or needs to be created, and (3) what the implementation within the study should be:
  # Manuscript revisions
  
  ## Blocking errors
  - `\todo` undefined (no todonotes); 14 calls break compilation.
  - Duplicate labels `fig:swe_enso_station` and `fig:season_swe_enso`; same PNGs included twice; `enso_swe_station` and `enso_swe_cell` are the same image. Keep one copy of each, in Results.
  - `\cite{enso_climate}` has no `\bibitem`.
  - Methods: unclosed parenthesis, "Resuling", trailing "bias-correction TODO".
  - Study period contradiction: 1981/82–2025/26 (45 winters) in abstract vs 1980/81–2025/26 (46) in Methods.
  ## Scientific problems
  - Research question (does the association differ across watersheds/elevations?) is never tested, yet the Discussion interprets differences. Test it or drop it.
  - Elevation gradient (median ≈ −15.0% low, −7.5% mid, −5.5% high) is unreported. Add a formal comparison and the physical expectation.
  - No pooled model: the 43 cells share one Niño series. Fit a pooled model with cell intercepts/trends, ENSO × elevation interaction, and season-clustered or Driscoll–Kraay errors; add a season-block bootstrap and FDR control (Wilks 2016).
  - Roster turnover (+0.522 mm/yr, p=0.003; one cell shifts 5.42 points) is diagnosed then kept. Use a station-fixed-effects model.
  - Bias correction in text (exp(β − V/2)) does not match the table (e.g. 170703-1, 170102-1). Drop the correction and delete the "max x%" TODO.
  - Interval contradiction: t(n−3) vs normal (`use_t=False`) vs "HAC t interval". Pick one; under t(42), 170703-2 includes zero, so report 23–24.
  - HAC is weakly justified (DW median 1.95, lag-1 ≈ 0). Justify on heteroskedasticity, show OLS/HC3, note small-sample size distortion, fix "consecutive" for cells with gaps (40/42/44 seasons).
  - "Peak SWE" is likely the max of five monthly readings, truncated at 1 April. Use daily AWDB data or 1 April SWE, or quantify the bias.
  - log(1+SWE) is likely unnecessary (min cell mean 105.8 mm). Report the minimum cell-season value; use log(SWE) if no near-zeros.
  - Methods say the transformation "stabilizes" variance, but Breusch–Pagan still rejects (325.6 → 169.2). Write "reduces".
  - Causal vocabulary leaks ("effect" in map caption, "global warming" in Methods) against the Limitations. Use "association" throughout.
  - Missing checks: PDO, leave-one-winter-out (2015, 1983, 1998), El Niño/La Niña asymmetry, DJF/NDJ window, ±0.5 °C phase thresholds in Figure 2.
  - Introduction: uncited "ENSO is not the best predictor" claim, ungrammatical circulation sentence, thin PNW literature (add Mote et al. 2018, ENSO/PDO snowpack studies; verify).
  - Deduplicate stations by ID, not name; define "eligible".
  ## Unfinished items
  - Time-trend median across cells: in Results; move to Methods and fill.
  - Homoscedasticity before/after: in Results; fill.
  - Station/season F-tests: deliberately omitted; delete TODO.
  - Station-set stability criterion/decision: in Results; move to Methods and finalize.
  - DW summary: state number of cells with autocorrelation.
  - HAC lags L, rule, max points: L=3, floor(4(T/100)^(2/9)), max 45; fill.
  - t vs normal "confirm implementation": resolve.
  - Bias-correction max change: moot if correction dropped.
  - Justify 20-season threshold: reduce to one sentence.
  - U/S flags in cell table: implement or delete.
  - Data/code availability: add URL/DOI.
  ## Redundancy
  - Cell definition paragraph: cut-points, 43/60, "HUC6 is a proxy" each appear twice (and again in Limitations).
  - "SWE mean by cell": last sentence restates the first.
  - "40–45 seasons, filter removes nothing" appears 4+ times; "ten cells ≤2 stations" 3 times.
  - Pooled correlation (−0.142 → −0.145) and 484.5 vs 560.1 mm repeated verbatim; cut or move to a supplement.
  - "Independence across seasons not assumed" stated twice.
  - Log-transform rationale repeated in Methods and SWE transformation.
  - Spatial-dependence disclaimer repeated five times; keep Methods and Limitations only.
  - Table 1 lists unused variables; the Introduction diagram promises TAVG/PRCP mediation. Replace with two sentences or analyze them.
  - Table 3 is superseded by DW diagnostics; cut or merge with Table 2.
  - Cell table: "Seasons" and "Points" are identical; drop one and add mean cell SWE (mm).
  ## Structure and flow
  - Methods are scattered across four sections and mixed with results. Rebuild: Data → Seasonal aggregation → Cell definition → Model and inference → Sensitivity analyses.
  - Undefined jargon (condensation, stratification, DS1–DS3). Use standard names or drop the diagram.
  - Results start with diagnostics. Order: main estimates, elevation gradient, sensitivity, diagnostics.
  - Discussion contains results and restated methods and lacks mechanism, prior-work comparison, and an elevation-gradient explanation.
  - "Northern" is unsupported: strongest estimates are in 1707–1709 and 1711, weakest in 1704–1705 and 1712.
  - Monthly autocorrelation does not justify seasonal aggregation; seasonality does. Rewrite the "therefore".
  - Effective-sample-size paragraph motivates a joint clustered model, not per-cell models.
  ## Terminology and notation
  - Winter/season/cell–season/station–season/points used interchangeably. Define once.
  - Estimand called coefficient/estimate/association/effect. Use "association".
  - Terciles labeled 1/2/3, low/mid/high, "tercile 1". Use low/mid/high.
  - Maps use exp(β), table uses percent. Use percent in both.
  - "Niño" mixes raw UTF-8 and `Ni\~no`. Standardize.
  - Cut filler ("rough approximate bound", "restricting the analysis to complete five-observation windows").
  ## Additions
  - Effect sizes in mm for +1.5 °C El Niño and −1 °C La Niña winters.
  - Distribution of station record lengths.
  - Flag column in cell table (support, stations, sensitivity shift).
  - Abstract: replace "no global model was formulated" with the elevation-gradient result.
  - Conclusion: stop repeating the abstract; state what remains unresolved.
  ## Priority
  Fix compile errors and the bias-correction/interval contradictions first. Then address the research question, pooled model, elevation gradient, and roster fix.