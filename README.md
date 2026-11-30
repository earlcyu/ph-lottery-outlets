# Are Philippine lotto outlets concentrated in poorer or richer neighborhoods?

By Earl Christian Yu<br/>
Published in November 2026

# Links

- [Full paper](https://docs.google.com/document/d/1n3PbKqhp37V4d2aXd0CinbDopqH9i0nJeQ-0ClixUCs/edit?usp=sharing)
- [Webiste with interactive map](https://earlcyu.github.io/ph-lottery-outlets/)

# Abstract

1. This paper asked: are Philippine lotto outlets concentrated in poorer or richer neighborhoods?
2. The paper used descriptive statistics and a negative binomial regression model to answer the question.
3. Nationally, lotto outlets are concentrated in richer areas: there are 31x more outlets per 100,000 people in the wealthiest quintile (12.7) than the poorest one (0.4).
4. People in poorer areas also live farther from lotto outlets: the median road distance is 11.5 km in poorer areas vs 0.6 km in the richest areas.
5. Most of this gap is explained by where shops and towns are: with urban share and shops held fixed, the wealth rate ratio falls from 2.45 to 1.17, a small lean towards richer places that holds through the spatial refits and outlet sensitivities (1.16 to 1.18).
6. However, Metro Manila paints a different picture: every wealth quintile has 12.5 to 15.2 outlets per 100,000 people and 99% live within 2km to the nearest lotto outlet.
7. Outlets follow commerce, not poverty, so if the lottery is a tax on the poor in the Philippines, the case has to be made on spending, not on access.

# Data

| Data | Source |
| --- | --- |
| Lotto outlets | PCSO Traditional Lotto Outlets Map |
| Wealth | Meta / Data for Good Relative Wealth Index | 
| Population count | PSA 2024 Census of Population, by barangay |
| Population pattern | WorldPop R2025A, constrained, 100 m |
| Urban share | JRC GHSL Degree of Urbanisation |
| Boundaries and codes | OCHA COD-AB Philippines v03, PGC codes |
| Shops | OpenStreetMap (Geofabrik) and Overture Maps places |
| Roads | OpenStreetMap highways |

# Methodology

## Descriptive Statistics 

- A simple way to answer the core research question is to calculate the number of lotto outlets per 100,000 people and compare that number among various wealth quintiles. 
- The wealth quintiles are formed by categorizing the 40,824 RWI tiles into five groups, each with roughly the same population. 
- Since poor areas are sparse and rural, the lowest quintile will likely consist of a lot of tiles while the top quintile will contain fewer tiles.

## Negative Binomial Regression

- This model predicts the count of something and determines if a certain variable is a strong predictor of that count. 
- This study applies the model to determine if wealth is a strong predictor of the count of lotto outlets per person in a given location. 

## Djikstra’s Algorithm

- This algorithm is used to determine the shortest path using real roads to the nearest lotto outlet. 
- People are placed on 100 m population pixels. 
- Each pixel and each outlet is snapped to the nearest road, then one search from all outlets at once gives every location its distance by road to the closest outlet.

## What the methods can and cannot say

- The RWI is a modelled, relative score. It is not an income or a poverty rate, and its per-tile error is large next to differences inside a city.
- Shop mapping in OpenStreetMap and Overture is better in richer, more urban places, so the commerce control is itself uneven.
- Even a perfect outlet map says nothing about how much each household spends on lotto tickets. That entails a separate analysis.

# Results and Discussion

## Lotto outlets are more prevalent in richer areas, but not due to a place’s wealth but their commercial activity. 

- On a national level, while the data shows that lotto outlets are more concentrated in richer areas, the regression model revealed that this phenomenon is not due to wealth but due to commercial presence. 
- Even when zooming into cities, the same pattern happens: after factoring in control variables, the rate ratio drops. 
- This result makes sense seeing that while some lotto outlets are standalone shops, some are situated inside malls or markets where commercial activity happens. 

## In Metro Manila, lotto access is universal.

- Metro Manila deviates heavily from the national result. All wealth quintiles have a median distance of 400 m to the nearest lotto outlet. 
- All wealth quintiles also have more than 10 lotto outlets per 100,000. 
- It is clear that access is not an issue for people in Metro Manila. 
- This picture is not seen at all in the country’s other metro cities, Cebu and Davao which both resemble the national picture more. 

# Limitations
1. The wealth index's own error is not carried through the models.
2. Shop coverage is uneven.
3. 2.4 km tiles are coarse inside cities.
4. The layers come from different years.
5. Urban share cannot tell a town centre from a suburb
6. BARMM is thin
7. Access is not spending.
8. Association, not cause.




## How to reproduce

Needs Python 3.12, `curl`, [tippecanoe](https://github.com/felt/tippecanoe) for the web map (`brew install tippecanoe`), about 1.2 GB of downloads and 5 GB of memory.
Nothing else is installed globally.
The 2024 census workbooks cannot be downloaded by script: fetch the 18 files by hand into `data/manual/popcen2024/` first, as [`docs/data-quality.md`](docs/data-quality.md#getting-the-files) describes.

```bash
git clone https://github.com/earlcyu/ph-lottery-outlets.git
cd ph-lottery-outlets
./run_all.sh              # every phase below, in order
./run_all.sh --refresh    # same, but pull fresh PCSO, OpenStreetMap and Overture snapshots

./01_collect_data.sh      # downloads into data/raw/ (reuses them unless --refresh)
./02_build_tables.sh      # tile and barangay tables in data/derived/
./03_analyse.sh           # runs the five notebooks: tables, charts and maps in results/
./04_build_map.sh         # web map tiles in docs/map/data/
.venv/bin/python src/04_build_map/serve_map.py   # the site at http://localhost:8000/, the map at /map/
```

Each phase checks that the outputs it reads exist and names the phase to run if they do not, so the analysis can be rerun without collecting the data again.
The phases share one small helper, `src/shared/setup.sh`, which makes the local virtual environment and checks for tippecanoe.
Set `PYTHON=/path/to/python3.12` if `python3.12` is not on your path.
A run reuses anything already in `data/raw/`, so on the same downloads it reproduces the committed tables byte for byte; the table build takes about 2 minutes and the analysis about 10 minutes.
A `--refresh` run picks up a newer PCSO map, OpenStreetMap and Overture, so expect the counts to move.

The web map reads PMTiles files by HTTP range requests, so neither it nor the site opens from `file://`; `serve_map.py` is a small range-aware server for `docs/`.
The story site is hand-written HTML with no build step, and its numbers are typed in from `results/tables/`, so a rerun that moves the tables needs the site updated by hand.
Outlet points appear only in a local build of the map: PCSO's outlet list is never committed.

GitHub Pages serves the site from the `main` branch and the `/docs` folder (Settings, Pages, Deploy from a branch).

## Pipeline

The code sits in one folder per phase under [`src/`](src/), named after the phase script at the repo root that runs it.
The analysis is five narrative notebooks in [`notebooks/`](notebooks/), committed with their outputs; their logic lives as functions in [`src/03_analyse/`](src/03_analyse/), which the notebooks import.
Shared helpers, including the Atlas Grid chart style, are in [`src/shared/`](src/shared/).

| Phase script | Step | Script | Writes |
|---|---|---|---|
| `01_collect_data.sh` | Download every source | [`download_sources.sh`](src/01_collect_data/download_sources.sh), [`download_overture_places.py`](src/01_collect_data/download_overture_places.py) | `data/raw/` (gitignored) |
| `02_build_tables.sh` | Read and check the 2024 census workbooks | [`read_census_2024.py`](src/02_build_tables/read_census_2024.py) | `data/work/`, `data/derived/popcen2024_validation.json` |
| | Shop points and roads from OpenStreetMap | [`extract_osm_shops_and_roads.py`](src/02_build_tables/extract_osm_shops_and_roads.py) | `data/work/` (gitignored) |
| | Barangays, 2024 census join, population and urban share on 100 m pixels, shops and roads per barangay | [`build_barangays.py`](src/02_build_tables/build_barangays.py) | `data/work/`, `data/derived/barangays_summary.json` |
| | Parse PCSO GPS text, check it against the address, place outlets without coordinates | [`place_pcso_outlets.py`](src/02_build_tables/place_pcso_outlets.py) | `data/work/` (outlet rows), `data/derived/pcso_geocoding.json` |
| | Tile and barangay tables, quality tables | [`build_tables.py`](src/02_build_tables/build_tables.py) | `data/derived/` |
| `03_analyse.sh` | Outlets per 100,000 by wealth quintile, distributions, the PCSO CY2023 check | [`notebooks/01_descriptives.ipynb`](notebooks/01_descriptives.ipynb) | `results/tables/`, `results/figures/` |
| | National count models | [`notebooks/02_count_models.ipynb`](notebooks/02_count_models.ipynb) | `data/work/` (model rows) |
| | Within cities: Metro Manila, Metro Cebu and Metro Davao, side by side with the national results | [`notebooks/03_within_cities.ipynb`](notebooks/03_within_cities.ipynb) | `results/tables/`, `results/figures/` |
| | Road distance to the nearest outlet by wealth quintile | [`notebooks/04_road_distance.ipynb`](notebooks/04_road_distance.ipynb) | `results/tables/` |
| | Static choropleth maps of outlet density beside wealth | [`notebooks/05_maps.ipynb`](notebooks/05_maps.ipynb) | `results/figures/` |
| | The PCSO background charts (Background) and the Results figures (Results) | [`pcso_background.py`](src/03_analyse/pcso_background.py), [`results_figures.py`](src/03_analyse/results_figures.py) | `results/figures/` |
| `04_build_map.sh` | Web map vector tiles | [`build_map_tiles.py`](src/04_build_map/build_map_tiles.py) | `docs/map/data/` |
| | Web map colours, from `map_layers.py` | [`write_web_palette.py`](src/04_build_map/write_web_palette.py) | `docs/map/palette.js` |

## Licence

Code is MIT licensed (see [LICENSE](LICENSE)).
The data keep their own licences, listed in the [paper](https://docs.google.com/document/d/1n3PbKqhp37V4d2aXd0CinbDopqH9i0nJeQ-0ClixUCs/edit?usp=sharing)'s data table, and the committed tables, figures and map tiles are built from them.
The wealth values come from the Relative Wealth Index, which is CC BY-NC 4.0, so anything built on them is for non-commercial use with attribution.
