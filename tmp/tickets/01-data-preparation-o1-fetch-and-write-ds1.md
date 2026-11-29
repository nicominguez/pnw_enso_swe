# 01 - Fetch SNOTEL and ENSO data and write ds1

## Category
Data preparation - O1

## Plan step
Data preparation step 1

## Objective
Fetch station metadata and monthly AWDB WTEQ, TAVG, and PRCP observations for HUC2-17 and elevations from 500 through 4,500 m, and monthly NOAA PSL Nino 3.4 data. Convert WTEQ and PRCP to mm and TAVG to degrees C when needed, then write an overwrite-ready station-month dataset to `data/ds1.csv`.

## Implementation
- Work in `src/o1/ds1.py`.
- Preserve the station-month grain and explicit units in column names.
- Include the initial ds1 variables: `station_name`, `month`, `year`, `TAVG`, `PRCP`, `SWE`, `latitude`, `longitude`, `elevation_m`, `huc6`, and `enso`.
- A fetch operation must overwrite `data/ds1.csv`; it must not append or merge stale rows.

## Acceptance criteria
- `data/ds1.csv` is produced at station-month grain for the eligible HUC2-17 and elevation range.
- SWE/PRCP are in mm and TAVG is in degrees C or remain clearly unit-explicit.
- Station metadata and monthly Nino 3.4 values are retained and joinable to observations.
- Re-running the fetch overwrites rather than incrementally appending to `ds1.csv`.
