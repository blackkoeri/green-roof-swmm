# Green roofs at PGIMER, Chandigarh

An EPA SWMM model that asks how much rain green roofs could keep out of the storm drains on the PGIMER hospital campus in Sector 12, Chandigarh. It covers 26 rooftops (about 9 hectares) through the 2024 monsoon, 1 June to 1 October.

This was a 7th semester B.Tech major project in civil engineering at Punjab Engineering College, August to December 2025, by a team of two supervised by Mohit Kumar. It is a teaching exercise. The results were never checked against measured flow.

![Rooftops traced in QGIS, shown in brown](docs/pgimer-map.jpg)
*Rooftops traced in QGIS, shown in brown. Base map © OpenStreetMap contributors.*

## How it works

1. The roofs were traced in QGIS to get their areas.
2. Each roof became a fully hard catchment in SWMM, joined to a simple pipe network with one outfall.
3. The model was run with the same rain on bare roofs and on roofs fully covered by green roofs.

| Green roof layer | Setting |
|---|---|
| Surface | 50 mm edge, 80% filled by plants |
| Soil | 80 mm, porosity 0.45, field capacity 0.22, drains at 8 mm/h |
| Drainage mat | 20 mm, 40% open space |

![The roofs and pipes in SWMM](docs/roof-network.jpg)

## Results

The rain record gives daily totals, so the model was run with two rain shapes: each day's rain falling within 6 hours, and spread evenly over 24 hours.

![Flow out of the drains with bare and green roofs](docs/outflow.svg)

| 1 June to 1 October 2024, 624 mm of rain | Bare roofs | Green roofs | Change |
|---|---|---|---|
| Outflow, rain within 6 hours | 44.1 million L | 37.2 million L | −16% |
| Outflow, rain over 24 hours | 40.5 million L | 43.4 million L | +7% |
| Peak flow, rain within 6 hours | 0.538 m³/s | 0.528 m³/s | −2% |
| Peak flow, rain over 24 hours | 0.132 m³/s | 0.135 m³/s | +2% |
| Flooding | None | None | None |

- **Green roofs helped when the rain came in shorter spells.** The soil could dry between storms and take up the next one.
- **They did not help with slow, all-day rain.** The soil stayed wet, and slightly more water reached the drains than from bare roofs.
- **Peak flow barely changed** in either case.

## Limits

- Daily rain can't settle how much green roofs help. Hourly rainfall is needed for a firm answer.
- The pipe network is simplified and is not the real PGIMER drain layout.
- Every roof is assumed to be fully covered.

## Run it

You need [EPA SWMM 5.2](https://www.epa.gov/water-research/storm-water-management-model-swmm) and Python 3.9 or newer. There are no Python packages to install.

```
python run.py
python run.py --pattern burst
python run.py --rain my_rain.csv
```

Each run compares bare roofs with green roofs. Results go to `output/`.

**The 2024 rainfall is not included**, because it may not be free to share. The repository comes with `data/sample_rain.csv`, which is **made-up rain** so the model can run. It will not give the numbers above. To use real data, supply a CSV with the columns `date` and `rain_mm` for daily rain, or `time` and `rain_mm` for hourly rain.

## Files

| Path | What it is |
|---|---|
| `model/bare_roofs.inp` | SWMM model with bare roofs, without the rain |
| `model/green_roofs.inp` | The same model with green roofs, without the rain |
| `run.py` | Adds the rain, runs SWMM and compares the two |
| `data/sample_rain.csv` | Made-up rain for trying the model |
| `tests/` | Checks, run with `python -m unittest discover tests` |
