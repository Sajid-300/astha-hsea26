# Site study: why South Halishahar

A two-stage GIS study of where Astha should stand. Stage 1 scores all 64 districts of Bangladesh. Stage 2 compares nine candidate sites inside the leading districts. Weights, criteria and candidate sites were fixed before any score was computed, and the weights were then varied 10,000 times.

**StoryMap:** https://arcg.is/1KPrey2
**Interactive map:** https://sajid-300.github.io/astha-hsea26/gis/docs/ (also `docs/index.html`).
**Report:** `report/HSEA26-3N2AH3_Site_Selection_GIS.pdf`.
**ArcGIS Pro:** `arcgis/build_astha_site_map.py` builds the map and writes `HSEA26-3N2AH3_Site_Selection.mpkx`.
**StoryMap script:** `storymap/STORYMAP.md`.

## Result

| Stage | First | Second | Third | How stable |
|---|---|---|---|---|
| 64 districts (need 40, people 25, commerce 20, build 15) | Chattogram 70.4 | Dhaka 66.7 | Cox's Bazar 58.4 | first in 61% of 10,000 weight sets near ours. Within the 19 coastal districts: 89%, and 60% with any weights |
| 9 sites (need 40, commerce 35, build 25) | South Halishahar 75.2 | North Kattali 72.8 | Patenga 67.3 | first in 66% of weight sets near ours (North Kattali 24%); first under 5 of 6 alternative sets; Agrabad moves ahead if the surge strip is widened to 5 km or with fully random weights |

Dhaka beats Chattogram only in weight sets that give the cyclone criteria little weight. That is reported in full in `out/stage1_summary.json` and in the report.

## Run it

```
pip install geopandas pandas numpy matplotlib folium
python score_districts.py     # stage 1 -> out/districts_scored.*, out/stage1_summary.json
python score_sites.py         # stage 2 -> out/sites_scored.*, out/stage2_summary.json
python make_layers.py         # map layers -> out/layers/*.geojson
python make_webmap.py         # docs/index.html
python make_figures.py        # out/figures/*.png
```

`video/18_gis_site_story.py` renders the site-story video (`out/video/18_GIS_Site_Story.mp4`, about 75 s): cyclones 1970-2024, observed climate 1981-2024 at four cities (ERA5), people 2015-2030 (WorldPop, projected after the census), projected climate to 2050 (CMIP6) and the final scores.

`make_bay_coast.py` rebuilds the Bay shoreline from the Natural Earth coastline. `report/make_report.js` rebuilds the report (Node, `docx` package).

## Inputs (`raw/`, `data/`)

Each file names its source and the date it was read (1 December 2026).

| File | What | Source |
|---|---|---|
| `bgd_adm0/2/3.geojson` | Boundaries: country, 64 districts, upazilas and thanas | geoBoundaries (gbOpen) |
| `ne_coast.geojson`, `bay_coast.geojson` | Coastline; Bay shoreline with the estuaries cut at their mouths | Natural Earth 10 m |
| `population_2022.txt`, `cities_2022.txt` | District population and area; cities over 100,000 | BBS Population and Housing Census 2022 |
| `ibtracs_district.json`, `tracks_64kt.json` | Cyclones within 100 km of each district, 1970-2024; tracks of storms of 64 kt and over | IBTrACS v04r01, NOAA NCEI |
| `power_district.json` | Rain, maximum temperature and wind, 1981-2024 (only 2005-2024 used) | NASA POWER monthly API |
| `cmip6_points.json` | Hot days, rain and wettest day, 1995-2014 and 2031-2050, at six points | Open-Meteo Climate API, MRI-AGCM3-2-S |
| `elev_district.json` | Mean ground level and share of land at or below 5 m | Open-Meteo Elevation API (Copernicus DEM 90 m) |
| `site_inputs.json` | Site catchment population, coastal-strip population, cyclone counts, ground level | WorldPop API v3 (2025, 100 m); IBTrACS; SRTM 30 m through OpenTopoData |
| `tracks_34kt.json` | Every storm of 34 kt or more near Bangladesh, 1970-2024 (for the video) | IBTrACS v04r01 |
| `era5_points.json` | Yearly mean temperature, hot days, rain and wettest day, 1981-2024, at Chattogram, Dhaka, Khulna, Rajshahi | ERA5 through Open-Meteo |
| `cmip6_annual_points.json` | The same, yearly, 2015-2050 | Open-Meteo Climate API, MRI-AGCM3-2-S |
| `worldpop_district_2015_2030.json` | People in each district, 2015-2030 (projected after the census) | WorldPop API v3 |
| `data/infrastructure.csv` | Seaports, international airports, EPZs, economic zones | port authorities, CAAB, BEPZA, BEZA |
| `data/candidate_sites.csv` | The nine stage 2 points | fixed by the team before scoring |

Seismic coefficients (BNBC 2020 Table 6.2.15), the coastal zone classes (Coastal Zone Policy 2005) and the ground classes (physiographic regions, Brammer 1996) are written out in `score_districts.py`.

## Limits

- The entry's plot is a representative plot. We placed it on an open parcel in South Halishahar seen on satellite imagery (22.3112 N, 91.7824 E); ownership is not checked. Move the point in `data/candidate_sites.csv` and rerun stage 2 if the team fixes another parcel.
- Existing cyclone shelters are not scored: OpenStreetMap lists only 287 shelters nationwide, far fewer than exist (`raw/osm_shelters.geojson` is kept for reference).
- On this coast, the Natural Earth shoreline is accurate to about 1 km.
- The NASA POWER grid is 0.5 degree, so neighbouring districts share values.
- The projection uses one CMIP6 model, so it shows one possible future, not a range.
- IBTrACS winds before about 1990 are sparse. The 1970 Bhola cyclone has no wind values, so it is not counted.
