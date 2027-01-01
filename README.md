# Green roofs at PGIMER, Chandigarh

An EPA SWMM model that asks how much rain green roofs could keep out of the storm drains on the PGIMER hospital campus in Sector 12, Chandigarh. It covers 26 rooftops (about 9 hectares) and seven monsoons of hourly rain, June to September 2011 to 2017.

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

![Flow out of the drains with bare and green roofs, 2011 to 2017](docs/outflow.svg)

Outflow is in million litres and peak flow in m³/s.

| Year | Rain | Outflow, bare | Outflow, green | Change | Peak, bare | Peak, green | Change |
|---|---|---|---|---|---|---|---|
| 2011 | 796 mm | 58.9 | 49.1 | −17% | 0.52 | 0.44 | −15% |
| 2012 | 711 mm | 53.0 | 47.1 | −11% | 0.80 | 0.54 | −32% |
| 2013 | 814 mm | 58.9 | 49.1 | −17% | 0.69 | 0.45 | −35% |
| 2014 | 326 mm | 23.4 | 19.5 | −17% | 0.41 | 0.20 | −51% |
| 2015 | 526 mm | 38.3 | 30.5 | −20% | 0.87 | 0.50 | −43% |
| 2016 | 482 mm | 33.6 | 24.4 | −27% | 0.54 | 0.20 | −62% |
| 2017 | 478 mm | 35.1 | 27.8 | −21% | 0.93 | 0.72 | −22% |
| All years | 4134 mm | 301.2 | 247.3 | −18% | | | |

- **Green roofs cut the outflow in every year**, by 11% to 27%.
- **They cut the highest flow too**, by 15% to 62%.
- **No drains flooded** in either case.
- **Hourly rain matters.** With each day's rain spread evenly over 24 hours, the soil gets little time to dry, and the same seven monsoons show 5% more outflow instead of 18% less.

## Limits

- These are simulated results, not checked against measured flow.
- The pipe network is simplified and is not the real PGIMER drain layout.
- Every roof is assumed to be fully covered.
- Five days of rain are missing from the 2017 record and were counted as dry.

## Run it

You need [EPA SWMM 5.2](https://www.epa.gov/water-research/storm-water-management-model-swmm) and Python 3.9 or newer. There are no Python packages to install.

```
python run.py
python run.py --pattern burst
python run.py --rain my_rain.csv
```

Each run compares bare roofs with green roofs. Results go to `output/`.

**The rainfall record is not included**, because it may not be free to share. The repository comes with `data/sample_rain.csv`, which is **made-up rain** so the model can run. It will not give the numbers above. To use real data, supply a CSV with the columns `date` and `rain_mm` for daily rain, or `time` and `rain_mm` for hourly rain.

## Files

| Path | What it is |
|---|---|
| `model/bare_roofs.inp` | SWMM model with bare roofs, without the rain |
| `model/green_roofs.inp` | The same model with green roofs, without the rain |
| `run.py` | Adds the rain, runs SWMM and compares the two |
| `data/sample_rain.csv` | Made-up rain for trying the model |
| `tests/` | Checks, run with `python -m unittest discover tests` |
