# Astha site study: StoryMap script

Build this in ArcGIS StoryMaps (New story > Start from scratch). Every block below is in order: a heading, the text to paste, and what to place under it. Images are in `gis/out/figures/`. Map layers are in `gis/out/layers/` (add them to a web map in ArcGIS Online: Content > New item > GeoJSON, then open in Map Viewer), or publish the `.mpkx` from ArcGIS Pro (Share > Web Map).

---

## Cover

**Title:** Why South Halishahar

**Subtitle:** Astha, a cyclone shelter for 22,883 people that pays for itself. How we chose where to build it.

**Cover image:** `fig1_district_score.png` (or a photo of the Halishahar coast of your own).

---

## 1. The question

When a cyclone hits Chattogram, the power fails first. Astha is a school, a mall and four towers of flats that turns into a shelter, so it only works in a place that cyclones and storm surge reach, where many people live within walking distance, and where the flats and the mall can find buyers and tenants. It also has to be buildable at a fair cost, and that pulls the other way: the coast is soft ground and Chattogram is in earthquake Zone 3.

We tested South Halishahar against the whole country on all four conditions, with open data. Every weight and every candidate site was fixed before we computed a single score.

**Place:** a short sidecar or a two-column block with the four conditions: Need 40%, People 25%, Commerce 20%, Buildability 15%.

---

## 2. Where cyclones strike

Since 1970, 17 cyclones of 64 knots or more have tracked through the sea and land around Bangladesh. The 1991 cyclone reached 127 knots off Chattogram. Fifteen cyclones of 34 knots or more passed within 100 km of Chattogram, five of them at hurricane force.

**Place:** web map, layers *Cyclone tracks 64 kt+* and *Bay of Bengal shoreline*, zoomed to Bangladesh. Pop-ups on the tracks give storm, year and wind.

---

## 2b. How things have changed, and where they are heading

Fifty-five years of cyclones, forty years of weather, the people of every district from 2015 to 2030, and one high-resolution climate model to 2050. The cyclones keep coming to the same coast, the north-west gets hotter first, and Chattogram keeps growing.

**Place:** the video `18_GIS_Site_Story.mp4` (StoryMaps: + > Video > upload, or link the copy in the GitHub `gis/out/video` folder).

---

## 3. Stage 1: all 64 districts

Eleven criteria in four groups scored every district from 0 to 100: cyclone history, surge exposure, present rain and wind (2005-2024), projected change to 2050, population, density, city population, ports, airports and EPZs, the BNBC 2020 seismic coefficient and the ground.

Chattogram ranks first with 70.4. Dhaka (66.7) has more people and money but almost no cyclones. Cox's Bazar (58.4) has the strongest need but little commerce to carry the cost.

**Place:** web map, layer *District score*, with the pop-up showing the four group scores. Under it, `fig2_groups.png` with the caption: Chattogram is near the top in need, people and commerce, and weak in buildability.

---

## 4. Does it depend on the weights?

We re-ran the scoring 10,000 times with random weights. With weights close to ours, Chattogram is first in 61% of runs and in the top three in 94%. Dhaka takes most of the other first places, but only in weight sets that give the cyclone criteria little weight.

That is the honest result, and it is the argument for the site: Dhaka beats Chattogram only when the analysis stops asking where cyclones strike, which is the question a cyclone shelter answers. Within the 19 coastal districts, Chattogram is first in 89% of runs, and in 60% even with completely random weights.

**Place:** `fig3_sensitivity.png`.

---

## 5. Stage 2: nine sites

Inside the leading districts we compared nine points: seven on the Chattogram coast from Kumira to Banshkhali, Cox's Bazar town and Barishal city. The most important test is people at risk who could reach the building. We counted everyone within a 2 km walk who lives within 3 km of the Bay, using WorldPop 2025 at 100 m.

South Halishahar ranks first with 75.2, ahead of North Kattali (72.8) and Patenga (67.3). The plot is an open parcel in South Halishahar picked from satellite imagery, about 2 km from the Bay. 124,004 people live within a 2 km walk, and 103,102 of them live in the strip the surge reaches first. The site is 3.2 km from Agrabad and 1.8 km from the Chattogram EPZ, so the flats and the mall sit in the strongest property market on the coast. Agrabad has more commerce, but almost none of its catchment is near the Bay.

**Place:** `fig4_sites_chattogram.png`, or the web map zoomed to Chattogram with *Candidate sites* and *Site catchments* turned on. Then `fig5_site_scores.png`.

---

## 6. How sure are we?

South Halishahar stays first under five of the six alternative weight sets; a buildability-led set prefers North Kattali, which stands on higher ground. It stays first with a 2 km or 3 km coastal strip; with a 5 km strip Agrabad moves ahead, because its catchment then counts as at risk even though Agrabad is almost 5 km from the sea. With random weights close to ours, South Halishahar is first in 66% of runs and in the top two in 90%. It is the best balance between the people a shelter must reach and the market that pays for it, not the winner on every single criterion.

---

## 7. What the site asks of the building

- **Surge:** the open undercroft at L01 lets the 8.6 m design surge pass, and the first occupied floor is at +12.0 m.
- **Earthquake:** Zone 3, Z = 0.28. The shelter is designed as Occupancy IV, and drift is 0.0044 against a limit of 0.010.
- **Ground:** soft coastal plain, answered by a piled raft on 361 bored piles to 98 m.
- **Airport:** Shah Amanat International Airport is 7 km away, so the towers need CAAB height clearance.

---

## 8. Data and code

IBTrACS v04r01 (NOAA); NASA POWER; Open-Meteo CMIP6 (MRI-AGCM3-2-S) and Copernicus DEM; SRTM 30 m; BBS Population and Housing Census 2022; WorldPop 2025; BNBC 2020; Coastal Zone Policy 2005; geoBoundaries; Natural Earth.

Interactive map, inputs and scripts: github.com/Sajid-300/astha-hsea26 (folder `gis`). ArcGIS Pro package: `HSEA26-3N2AH3_Site_Selection.mpkx`.

**Place:** an embed of the GitHub Pages map (`https://sajid-300.github.io/astha-hsea26/gis/docs/`, once Pages is switched on) or a button linking to it.
