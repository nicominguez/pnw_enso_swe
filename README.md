```mermaid
flowchart TD
    A["001 - Fetch (O1)<br/>SNOTEL, NOAA PSL (the sources)"]
    B["002 - Condensate and aggregate by month (O2)<br/>station-months -> station-winters"]
    C["003 - Invalid rows (O2)<br/>drop any station with less than 5 SWE or ENSO"]
    D["004 - Aggregate by binning (O2)<br/>stations -> Zone-elevation bands"]
    E["005 - Condensate and aggregate by stations within cell (O2)"]
    F["006 - Invalid cells (O2)<br/>add 'invalid' flag to any cell with less than 20 points"]
    G["007 - Transform (O3)<br/>SWE -> log(1+SWE)"]
    H["008 - HAC (O3)<br/>observe station/season progression and correlation per cell - choose HAC parameters"]
    I["009 - Results (O3)<br/>back-transform and plot coefficient intervals"]

    A --> B --> C --> D --> E --> F --> G --> H --> I
```
