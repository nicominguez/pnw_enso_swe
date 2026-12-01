# ENSO and SWE in the Pacific Northwest

This project explores how seasonal ENSO (Niño 3.4) anomalies relate to SNOTEL peak snow water equivalent (SWE) across HUC-6 watersheds and station-elevation bands.

## Pipeline

```mermaid
flowchart LR
    S[Sources<br/>SNOTEL AWDB + NOAA PSL Niño 3.4]
    S -->|O1| D1[DS1<br/>station-month data]
    D1 -->|O2| D2[DS2<br/>station-season data]
    D2 -->|O3| D3[DS3<br/>cell-season data]
    D3 -->|O4| D4[Results<br/>coefficient estimates]
```

## Files

| File | Description |
| --- | --- |
| [`data/ds1.csv`](data/ds1.csv) | Monthly station observations |
| [`data/ds2.csv`](data/ds2.csv) | Station-season data |
| [`data/ds3.csv`](data/ds3.csv) | Cell-season data |
| [`data/coeff.csv`](data/coeff.csv) | Coefficient estimates and CI |
| [`src/`](src/) | Pipeline and calculation scripts |
| [`results/`](results/) | Calculation summaries |
| [`paper/paper.pdf`](paper/paper.pdf) | Project report |

Dataset: [ENSO and SWE by zone and elevation (PNW)](https://www.kaggle.com/datasets/nicomnguez/enso-and-swe-by-zone-and-elevation-pnw).

## Running

```bash
pip install -r requirements.txt
# Data preparation
python -m src.o1.ds1
python -m src.o2.ds2
python -m src.o3.ds3

# Statistical analysis
python -m src.o1.calc.summarize_ds1
python -m src.o2.calc.measure_temporal_autocorrelation
python -m src.o2.calc.measure_selection_bias
python -m src.o4.calc.measure_selection_bias
python -m src.o4.calc.measure_homoscedasticity
python -m src.o4.calc.measure_station_season_stability
python -m src.o4.calc.measure_station_set_sensitivity
python -m src.o4.calc.measure_support_and_durbin_watson
python -m src.o4.calc.measure_hac_parameters
python -m src.o4.coeff

# Plotting
python -m src.o2.graphs.monthly_swe_enso
python -m src.o2.graphs.seasonal_relationships
```
