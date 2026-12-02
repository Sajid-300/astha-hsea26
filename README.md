# astha-hsea26
When a cyclone hits Chattogram, the power fails first. Astha is a school and mall that turns into a shelter for 22,883 people under four 40-storey towers, and runs on its own sun and battery for 86 hours. Here are the ETABS model, cyclone replays, simulations and hand checks behind our Holcim Structural Excellence Awards 2026 entry (application HSEA26-3N2AH3).

## What is here

| Folder | What it holds | How to run |
|---|---|---|
| `etabs/` | ETABS 23.3.2 final model R10 (`HSEA26-3N2AH3_ETABS-Model.e2k`) and the service-sway copy (stiffness x 1.4) | ETABS: File > Import > .e2k, then Run Analysis, Concrete Frame Design, Shear Wall Design (ACI 318-14 module for BNBC 2020 Sec. 8.3.8) |
| `simulations/replay.py`, `replay.js` | Cyclone replay (Sitrang 2022, Mocha 2023, Hamoon 2023, Remal 2024) and 10-year rain-tank run on ERA5 weather from the Open-Meteo archive | `python replay.py` (standard library) or `node replay.js`; output matches `replay_results.json` |
| `simulations/01_...py` to `20_...py` | The simulation videos below (18 is in `gis/`), each a short Python script; `make_reel.sh` and `make_highlights.py` join them | `pip install -r requirements.txt`, then `python 01_earthquake_wind.py` and so on (needs ffmpeg) |
| `simulations/data/` | Inputs the scripts read: ETABS R10 exports, ERA5 weather for the four cyclones and 2015-2024 daily rain, the design weather year, the ray-traced facade zones, storey heights | read by the scripts |
| `videos/` | The rendered videos (1280 x 720, 28 to 44 s each), the full reel `Astha_All_Simulations.mp4` and a short `Astha_Highlights.mp4` | any video player |
| `estimation/` | Material estimation of the structure: report and workbook with live formulas (quantities from model R10, 2026 prices with sources) | Excel or LibreOffice |
| `checks/make_manual_checks.py` | Builds the hand-check workbook: material estimate and embodied carbon, capital cost, funding, paybacks, drift, wind, debris, junction plates, piles, shelter, energy | `pip install openpyxl` then `python make_manual_checks.py` |
| `checks/etabs_checks.py` | Reads the ETABS report tables and works out periods, base shears, sway, drifts, torsion and stability | needs the ETABS report text export; results in `etabs_checks.json` |
| `gis/` | Site study: all 64 districts scored on cyclone history, surge exposure, climate (past, present, CMIP6 to 2050), population, commerce, seismic zone and ground, then nine coastal sites compared; weights varied 10,000 times. Interactive map `gis/docs/index.html`, report, ArcGIS Pro script for the `.mpkx`, StoryMap script | `python gis/score_districts.py` then `score_sites.py`; see `gis/README.md` |

## The simulation videos

Each video replays a calculation that is already in the submitted documents, so every number on screen can be traced to a page of the entry. Where a script adds an assumption (for example an hourly shape scaled to an annual total), the video says so in its source line.

| Video | What it shows | Basis |
|---|---|---|
| 01 Earthquake and wind | First three mode shapes of the towers and the storey drifts against the limits: earthquake drift 0.0044 (limit 0.010), wind 0.0019 at service stiffness, sway H/668 | ETABS R10 exports |
| 02 Cyclone replay | Battery charge, solar output and the rain tank hour by hour through four real cyclones; the battery never falls below 45% | ERA5 weather, same model as `replay.py` |
| 03 Rainwater harvesting | Ten real years of daily rain through the 300 m3 tank: about 4,853 m3 a year, 19.4% of the non-drinking demand | ERA5 daily rain 2015-2024 |
| 04 Energy year | Demand against sun, wind and biogas, week by week: sun and wind 27.9% of 6,001 MWh, 28.7% with biogas | annual totals from Sustainability Metrics sections 8 and 9; hourly shapes assumed |
| 05 Daylight and sun | The 24 facade sectors of each tower, their window rule, and which sectors the sun reaches on 21 June and 21 December | ray-traced facade zones; NOAA sun equations |
| 06 Fire evacuation | 2,543 people leave a full shelter floor: about 2.8 minutes on a hall floor (12 stairs), about 5 on a mall floor (4 stairs) | SFPE hydraulic method, queue model |
| 07 Shelter air | Louvres and assist fans keep a full floor within 3 K of outdoors and CO2 near 690 ppm as the wind drops | Sustainability Metrics section 5 and Appendix A4 |
| 08 Storm surge | The 8.6 m surge and its waves pass through the open undercroft; the first floor at +12.0 m stays dry, also with 0.5 m of sea-level rise | Sustainability Metrics section 7 and Appendix A5 |
| 09 Biogas | Food waste to gas, power and heat over two weeks, with the engine on standby and gas to the kitchen in a cyclone: 47 MWh of power, 71 MWh of heat a year | Sustainability Metrics sections 8 and 12 |
| 10 Waste | Where 1.78 t of waste a day goes: 82% kept out of landfill | Sustainability Metrics Appendix A6 |
| 11 Heat | Cooling a tower floor of flats through the hottest week: first scheme against the design, 1,611 to 928 MWh a year (-42%) | hourly cooling model of Sustainability Metrics section 4 |
| 12 Noise | Road noise at every tower floor by day and night (57-62 dB(A) at L14-L50) and the levels in the flats (bedroom 25 dB(A) at night) | Sustainability Metrics section 6 |
| 13 Water | A year of water for the flats (mains 94,600 to 52,600 m3, 17,500 m3 of greywater reused), the rain-to-drinking treatment train (first flush, filters, RO/UV on solar and battery), and a full shelter through a 200 mm storm | Sustainability Metrics section 11, Appendix A3 and A13 |
| 14 Fire water | The four roof damper tanks (560 m3) as the fire reserve: two hours at 3,800 L/min leaves 104 m3; gravity zone to L29 through pressure-reducing valves, boosters above | Sustainability Metrics section 14 and Appendix A11 |
| 15 Solar | Annual sun on every facade sector, ray-traced against the other towers; panels only where they earn their place: 1,430 MWh from 1,701 kWp against 1,424 MWh from 4,077 kWp in the first scheme | ray-traced facade model; Sustainability Metrics sections 3 and 8 |
| 16 Wind turbines | Power curve of the Bergey Excel 15, the mean hub wind the 246 MWh design yield implies (about 4.4 m/s), and the four cyclones during which the heads are lowered and output is zero | NREL turbine-models data; ERA5 gusts |
| 17 Safety sensors | One safety network: a cyclone replay (signal timing illustrative), a fire drill and an earthquake drill, with the sensors and automatic actions of the documents | Sustainability Metrics section 15 |
| 18 GIS site story | How the hazards, the weather and the people have changed and where they are heading: every cyclone since 1970, ERA5 weather 1981-2024 at four cities, district population 2015-2030 (projected after the census), CMIP6 projection to 2050, and the resulting district and site scores (in `gis/out/video/`) | IBTrACS, ERA5, WorldPop, CMIP6 MRI-AGCM3-2-S; `gis/video/18_gis_site_story.py` |
| 19 Decarbonisation potential | Carbon over 50 years against the first scheme: structure 88,883 against 68,459 t, grid power 4,000 against 2,681 t a year, battery and panel replacements; 84,265 t (29%) avoided. Then the reductions the submitted figures do not claim: biogas power (about 1,460 t), shorter piles (2,456 t), 50% slag in the frames (about 6,010 t) and, as an illustrative scenario only, a grid whose carbon factor halves over 50 years (about 34,180 t) | Sustainability Metrics sections 1, 9 and 10; Material Estimation |
| 20 Climate stress test 2050 | The design under the climate expected around 2050: flats cooling 928 to 1,058 MWh a year with +1.2 K (still 34% below the first scheme today); a full hall floor 35.2 to 36.4 C on the hottest May afternoon; battery 80 h with the fans at full duty; wave crest +11.52 m by 2100 (SSP5-8.5) against the first floor at +12.0 m; roof sway H/668 to H/606 with 5% stronger winds (H/459 in the Cf 0.8 case, for the wind-tunnel test to settle) | CMIP6 MRI-AGCM3-2-S; IPCC AR6 WGI; Knutson et al. (2020); hourly model of video 11 |

Inputs marked ASSUMED in the documents (soil column, some cost rates, mix proportions) are design assumptions to be replaced by site investigation, trial mixes and quotations.

## Why South Halishahar

We scored all 64 districts on four groups of criteria, with the weights fixed before any score was computed: need (cyclones since 1970, surge exposure, rain and wind, projected change) 40%, people 25%, commerce 20% and buildability 15%. Chattogram ranks first. Within the 19 coastal districts it comes first in 89% of 10,000 weight sets close to ours. Nine sites were then compared. South Halishahar ranks first: 103,102 people within a 2 km walk live within 3 km of the Bay, and the site is 1.8 km from the Chattogram EPZ and 3.2 km from Agrabad. StoryMap: https://arcg.is/1KPrey2 . Interactive map: https://sajid-300.github.io/astha-hsea26/gis/docs/
