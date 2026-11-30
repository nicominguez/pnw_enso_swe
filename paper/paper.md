# ENSO effect on SWE by zone and elevation in the PNW

## Introduction

- Presentation of study and variable selection
- Dataset generated and sources used
- Objectives for the project

## O1: What points exist?

- Fetch sources within specified study area
- Convert to metric units
- Write station-month dataset at ds1.csv

## O2: What points are valid?

- Condense station-months to station-seasons (plot)
- Aggregate peak SWE, mean ENSO and other dimensions
- Exclude all instances with less than 5 SWE or ENSO measurements
- Write station-season dataset at ds2.csv

## O3: What zones and elevations do we study?

- Label each instance with its corresponding cell (zone and elevation tercile combination)
- Assign cell's SWE mean by seasons and bnumber of stations in a cell
- Exclude cells with less than 20 instances (plot)
- Add transformed SWE as new dimension for interpretability
- Write cell-season dataset at ds3.csv

## O4: What results do we find?

- Use season term in each model to account for general downtrend in SWE
- Study station set's efect on SWE over seasons
- Study station, winter and point counts per cell
- Find global HAC parameters
- Calculate back-transformed, unbiased estimates and intervals (plot)
- Write coefficient estimates and intervals at coeff.csv

## Conclusion / Abstract

- Full spatial analysis required to fit global model and report overall significance
- Findings