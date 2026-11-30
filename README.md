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

1. Install Python 3.12, curl and tippecanoe (brew install tippecanoe). You also need about 1.2 GB of disk for downloads and 5 GB of memory.
2. Clone the repository:
```bash
git clone https://github.com/earlcyu/ph-lottery-outlets.git
cd ph-lottery-outlets
```
3. Download the 18 PSA 2024 census workbooks by hand into `data/manual/popcen2024/`, following `docs/data-quality.md`. PSA blocks scripted downloads, so this is the only manual step.
4. Run the whole pipeline:
```bash
./run_all.sh
```
5. Preview the site and the map:
```bash
.venv/bin/python src/04_build_map/serve_map.py
```

## Licence

```
Code is MIT licensed (see [LICENSE](LICENSE)).
The data keep their own licences, listed in the [paper](https://docs.google.com/document/d/1n3PbKqhp37V4d2aXd0CinbDopqH9i0nJeQ-0ClixUCs/edit?usp=sharing)'s data table, and the committed tables, figures and map tiles are built from them.
The wealth values come from the Relative Wealth Index, which is CC BY-NC 4.0, so anything built on them is for non-commercial use with attribution.
```
