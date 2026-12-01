// Builds HSEA26-3N2AH3_Site_Selection_GIS.docx from the study outputs (then converted to PDF).
const fs = require('fs'), path = require('path');
const L = require('./lib.js');
const G = path.resolve(__dirname, '..');
const S1 = JSON.parse(fs.readFileSync(G + '/out/stage1_summary.json'));
const S2 = JSON.parse(fs.readFileSync(G + '/out/stage2_summary.json'));
const csv = f => { const t = fs.readFileSync(f, 'utf8').trim().split('\n'); const h = t[0].split(','); return t.slice(1).map(l => { const v = []; let cur = '', q = false; for (const ch of l) { if (ch === '"') q = !q; else if (ch === ',' && !q) { v.push(cur); cur = ''; } else cur += ch; } v.push(cur); const o = {}; h.forEach((k, i) => o[k] = v[i]); return o; }); };
const D = csv(G + '/out/districts_scored.csv');
const S = csv(G + '/out/sites_scored.csv');
const SHOW = { Chittagong: 'Chattogram', Barisal: 'Barishal', Comilla: 'Cumilla', Jessore: 'Jashore', Bogra: 'Bogura' };
const nm = d => SHOW[d] || d;
const f0 = x => Number(x).toLocaleString('en-US', { maximumFractionDigits: 0 });
const f1 = x => Number(x).toFixed(1);
const pc = x => Math.round(100 * x) + '%';
const { p, h1, h2, b, table, fig, make, sp } = L;
const FIG = G + '/out/figures/';
const dims = f => { const buf = fs.readFileSync(f); return [buf.readUInt32BE(16), buf.readUInt32BE(20)]; };
const F = (f, cap, w) => fig(FIG + f, dims(FIG + f), cap, w);

const mc1 = S1.monte_carlo, pert = mc1['perturbed (Dirichlet, alpha = 20 x base weight)'], rnd = mc1['random (flat Dirichlet)'], cz = mc1['within coastal zone (19 districts)'];
const mc2 = S2.monte_carlo, p2 = mc2['perturbed (alpha = 20 x base)'], r2 = mc2['random (flat Dirichlet)'];
const ch = D.find(r => r.district === 'Chittagong'), dh = D.find(r => r.district === 'Dhaka'), cx = D.find(r => r.district === "Cox's Bazar");
const s1 = S.find(r => r.id === 'S1');
const second = S.find(r => r.rank === '2');
const alt1 = S1.alternative_weights, alt2 = S2.alternative_weights, strips = S2.coastal_strip_width;

const C = [];
C.push(h1('Site Selection: Why South Halishahar'));
C.push(p(`Astha is a cyclone shelter for 22,883 people that pays for itself as a school, a mall and four towers of flats. A site has to satisfy three conditions together: cyclones and storm surge must reach it, enough people must live within walking distance, and the commercial part must find buyers and tenants. A fourth condition, that the ground and the earthquake zone allow the structure to be built at a fair cost, works against most sites that satisfy the first three. This study tests South Halishahar, Chattogram, against the rest of Bangladesh on all four conditions with open data, in two stages: the 64 districts first, then nine candidate sites inside the leading districts. The criteria, their weights and the candidate sites were fixed before any score was computed. The weights were then varied 10,000 times to see whether the answer depends on them.`));
C.push(h2('1. Criteria, weights and data'));
C.push(p('Each criterion is scaled from 0 (worst district) to 1 (best district); population, density and city population are scaled on a logarithmic scale so that Dhaka does not flatten every other district. The district score is the weighted sum, out of 100.'));
C.push(table([
  ['Group and weight', 'Criterion', 'Weight', 'Data (period)'],
  ['Need 40%', 'Cyclones within 100 km, weighted by intensity, (v/34 kt) squared summed over storms', '15%', 'IBTrACS v04r01, NOAA (1970-2024)'],
  ['', 'Surge exposure: coastal zone class, distance to the sea, share of land at or below 5 m', '10%', 'Coastal Zone Policy 2005; Natural Earth; Copernicus DEM 90 m'],
  ['', 'Present climate: wettest month rain; annual maximum 10 m wind', '5% + 5%', 'NASA POWER (2005-2024)'],
  ['', 'Projected change: days at or above 35 C; wettest day', '5%', 'CMIP6 MRI-AGCM3-2-S, 20 km (2031-2050 against 1995-2014)'],
  ['People 25%', 'Population; density', '15% + 10%', 'BBS Population and Housing Census 2022'],
  ['Commerce 20%', 'People living in cities of over 100,000', '10%', 'BBS Census 2022, urban area report'],
  ['', 'Seaports, international airports, EPZs and economic zones', '10%', 'CPA, Mongla and Payra port authorities, CAAB, BEPZA, BEZA'],
  ['Buildability 15%', 'BNBC 2020 seismic zone coefficient Z (lower is better)', '10%', 'BNBC 2020 Table 6.2.15'],
  ['', 'Ground class from the physiographic map (stiffer is better)', '5%', 'Brammer (1996), SRDI; read at district level'],
], [1500, 4300, 1000, 2838]));
C.push(sp(60));
C.push(p('The need criteria carry the largest weight because the shelter is the reason the building exists; a building of this size in a district that cyclones do not reach would be a mall with an empty basement. Buildability carries 15%, and Chattogram loses on it: its seismic coefficient is 0.28 against 0.12 in the south-west, and its coastal plain is soft. The design answers both (Occupancy IV, special walls and frames, 361 bored piles to 98 m), which is why they are costs in the score and not reasons to leave.'));

C.push(h2('2. Stage 1: the 64 districts'));
const top10 = D.slice(0, 10);
C.push(table([['Rank', 'District', 'Score', 'Need', 'People', 'Commerce', 'Build']].concat(top10.map(r => [r.rank, nm(r.district), f1(r.score), f1(r.grp_need), f1(r.grp_people), f1(r.grp_commerce), f1(r.grp_build)])), [800, 2400, 1200, 1300, 1300, 1300, 1338]));
C.push(sp(60));
C.push(...F('fig1_district_score.png', 'Figure 1. District score, with the tracks of every cyclone that reached 64 kt near Bangladesh since 1970 (IBTrACS).', 13.5));
C.push(p(`Chattogram ranks first with ${f1(ch.score)}. It is the only district that is strong in every group except buildability: ${ch.cyc_n34} cyclones of 34 kt or more and ${ch.cyc_n64} of 64 kt or more passed within 100 km of it since 1970, including the 1991 cyclone at 127 kt; it has ${f0(ch.pop2022)} people, the second city of the country (${f0(ch.urban_pop)} in cities) and the port that handles most of the country's sea trade, with two EPZs and two economic zones. Dhaka (${f1(dh.score)}) has more people and money but ${dh.cyc_n64} cyclones of 64 kt within 100 km and no coast. Cox's Bazar (${f1(cx.score)}) has the strongest need of the three but a fifth of Chattogram's city population and little commerce to carry the cost.`));
C.push(...F('fig2_groups.png', 'Figure 2. The four groups. Chattogram is near the top in need, people and commerce, and weak in buildability.', 16));

C.push(h2('3. Does the answer depend on the weights?'));
C.push(p(`Two tests were run. First, eight alternative weight sets were fixed with the base set (table below). Second, 10,000 weight sets were drawn at random, once close to the base weights and once with any weights at all (flat Dirichlet), and the district ranked first was counted each time (Figure 3).`));
const altRows = [['Weight set (need/people/commerce/build)', 'First', 'Second', 'Third', 'Chattogram']];
for (const [k, v] of Object.entries(alt1)) altRows.push([k, nm(v.top5[0]), nm(v.top5[1]), nm(v.top5[2]), String(v.chittagong_rank)]);
C.push(table(altRows, [3400, 1600, 1600, 1600, 1438]));
C.push(sp(60));
C.push(...F('fig3_sensitivity.png', 'Figure 3. Share of 10,000 random weight sets in which each district ranks first.', 15));
C.push(p(`With weights close to ours Chattogram is first in ${pc(pert.first_place_share.Chittagong)} of runs and in the top three in ${pc(pert.chittagong_top3_share)}. Dhaka takes most of the remaining first places, and it does so in the weight sets that give the hazard criteria little weight: with equal group weights, people-led weights, or no hazard weight at all (the last line of the table), Dhaka is first and Chattogram second. With any weights at all, Dhaka is first in ${pc(rnd.first_place_share.Dhaka)} of runs and Chattogram in ${pc(rnd.first_place_share.Chittagong)}. We report this as it is: Dhaka beats Chattogram only when the analysis stops asking where cyclones strike, which is the question the shelter answers. Limited to the 19 districts of the Coastal Zone Policy, the districts where a cyclone shelter belongs, Chattogram is first in ${pc(cz.perturbed.first_place_share.Chittagong)} of runs with weights near ours and in ${pc(cz.random.first_place_share.Chittagong)} with any weights; its median rank is ${cz.random.chittagong_median_rank} in both.`));

C.push(h2('4. Stage 2: nine sites'));
C.push(p('Nine points were fixed before scoring: seven along the Chattogram coast from Kumira to Banshkhali, and the best-placed town of the second and third coastal districts, Cox\'s Bazar and Barishal. The drawings of the entry show an assumed representative plot of 140 by 140 m. For this study we placed it on an open parcel in South Halishahar ward that is visible on current satellite imagery (22.3112 N, 91.7824 E), in dense housing west of the Port Connecting Road; its ownership has not been checked. It is 1.9 km from the Bay by the Natural Earth shoreline and about 2.4 km from the water\'s edge on the imagery, against "about 3 km" in the entry, and its ground is about 6 m above sea level.'));
C.push(table([
  ['Group and weight', 'Criterion', 'Weight'],
  ['Need 40%', 'People within a 2 km walk of the site who live within 3 km of the Bay (WorldPop 2025, 100 m)', '25%'],
  ['', 'Distance to the Bay: 1-5 km scores 1; under 1 km falls to 0.3 (wave attack); beyond 5 km falls to 0 at 20 km', '10%'],
  ['', 'Cyclone index within 100 km (IBTrACS 1970-2024)', '5%'],
  ['Commerce 35%', 'People within 5 km (buyers and tenants)', '10%'],
  ['', 'Distance to the city centre (0 km scores 1, 15 km scores 0)', '10%'],
  ['', 'Distance to the nearest port, EPZ or economic zone (jobs, flat buyers)', '10%'],
  ['', 'Distance to an international airport (relief flights, supply)', '5%'],
  ['Buildability 25%', 'BNBC 2020 seismic zone coefficient', '10%'],
  ['', 'Ground level (2 m scores 0, 10 m scores 1; SRTM 30 m)', '10%'],
  ['', 'Fewer people within 500 m (a 2 ha plot is easier to assemble)', '5%'],
], [1700, 6638, 1300]));
C.push(sp(60));
C.push(table([['No.', 'Site', 'Score', 'People 2 km', 'of whom near the Bay', 'Bay km', 'Centre km', 'Port/EPZ km', 'Ground m']].concat(S.map(r => [r.rank, r.name.replace(' (Astha)', ''), f1(r.score), f0(r.pop_2km), f0(r.exposed_pop), f1(r.bay_km), f1(r.cbd_km), f1(r.jobs_km), f0(r.ground_m)])),
  [650, 2000, 800, 1150, 1250, 850, 950, 1050, 938]));
C.push(sp(60));
C.push(...F('fig4_sites_chattogram.png', 'Figure 4. The seven Chattogram sites with their 2 km walk-in catchments; the darker part lies within 3 km of the Bay.', 11));
C.push(...F('fig5_site_scores.png', 'Figure 5. Site scores split by group.', 15));
C.push(p(`South Halishahar ranks first with ${f1(s1.score)}, ahead of ${second.name} (${f1(second.score)}). Within a 2 km walk it has ${f0(s1.pop_2km)} people, ${f0(s1.exposed_pop)} of them in the strip within 3 km of the Bay that a surge reaches first; this is the shelter's catchment, and only North Kattali matches it. Unlike North Kattali it is ${f1(s1.cbd_km)} km from Agrabad and ${f1(s1.jobs_km)} km from the Chattogram EPZ, so the flats and the mall sit in the strongest property market on the coast. Agrabad itself has the best commerce score but lies ${f1(S.find(r => r.id === 'S2').bay_km)} km from the Bay, so almost none of its catchment is in the surge strip. Patenga is closer to the sea, but its catchment is smaller and it lies 2 km from the runway, where height limits are tighter. Cox's Bazar town has the need but not the market or the jobs, and Barishal is 50 km from the open Bay.`));
const s2alt = [['Test', 'First', 'Second', 'South Halishahar']];
for (const [k, v] of Object.entries(alt2)) s2alt.push([k, v.order[0].replace(' (Astha)', ''), v.order[1].replace(' (Astha)', ''), String(v.S1_rank)]);
for (const [k, v] of Object.entries(strips)) s2alt.push(['base weights, ' + k, v.order[0].replace(' (Astha)', ''), v.order[1].replace(' (Astha)', ''), String(v.order.indexOf('South Halishahar (Astha)') + 1)]);
C.push(table(s2alt, [3800, 2200, 2200, 1438]));
C.push(sp(60));
const s5 = strips['5 km coastal strip'];
const altLose = Object.entries(alt2).filter(([k, v]) => v.S1_rank !== 1).map(([k, v]) => `${k} (${v.order[0]} first)`);
C.push(p(`South Halishahar stays first under ${Object.keys(alt2).length - altLose.length} of the ${Object.keys(alt2).length} alternative weight sets${altLose.length ? '; the exception is ' + altLose.join(', ') + ', which rewards higher ground and fewer neighbours' : ''}. It also stays first with a 2 km or 3 km coastal strip. With a 5 km strip ${s5.order[0]} moves ahead, because Agrabad's catchment then counts as surge-exposed although Agrabad lies almost 5 km from the Bay; we keep 3 km, close to the distance at which the entry sets its own design surge, and show the 5 km result so the reader can judge it. With 10,000 random weight sets near ours South Halishahar is first in ${pc(p2.first_place_share['South Halishahar (Astha)'] || 0)} of runs and in the top two in ${pc(p2.S1_top2_share)}; North Kattali takes most of the rest. With any weights at all, which treats the distance to the city centre as just as important as the people at risk, Agrabad is first in ${pc(r2.first_place_share['Agrabad'] || 0)} of runs, South Halishahar in ${pc(r2.first_place_share['South Halishahar (Astha)'] || 0)} and Anwara in ${pc(r2.first_place_share['Anwara'] || 0)}. The site is the best compromise between the people a shelter must reach and the market that pays for it, and it is not the winner on every single criterion.`));

C.push(h2('5. What the study asks of the design'));
[
  'Surge. The site is about 2 km from the Bay, inside the strip a major surge floods first, and its ground is only about 6 m above sea level. The open undercroft at L01 and the first occupied floor at +12.0 m answer the 8.6 m design surge (Design Demonstration and Sustainability Metrics, section 7).',
  'Earthquake. Chattogram is Zone 3 (Z = 0.28), the main cost of the choice. The shelter is designed as Occupancy IV with special walls and frames; drift is 0.0044 against 0.010.',
  'Ground. The coastal plain is soft and liquefiable; the piled raft on 361 bored piles to 98 m and the borehole programme to 110 m answer it.',
  'Airport. Shah Amanat International Airport is 7 km away; tower height needs CAAB clearance, already noted in the entry.',
].forEach(t => C.push(b(t)));

C.push(h2('6. Limits'));
[
  'The plot is an open parcel picked from satellite imagery, not a surveyed or acquired one. If the team fixes another parcel, the point in data/candidate_sites.csv is moved and stage 2 rerun (one command).',
  'Existing cyclone shelters were not scored. OpenStreetMap lists only 287 shelters in the whole country, far fewer than exist, so a count from it would mislead; an official shelter list (LGED, CPP) would make a stronger need criterion.',
  'Distances to the Bay use the Natural Earth 10 m coastline with the river estuaries cut at their mouths; its position is good to about 1 km on this coast.',
  'NASA POWER climate is on a 0.5 degree grid, so neighbouring districts share values. Its rain record changes source around 2001, so only 2005-2024 is used.',
  'Projected change uses one 20 km CMIP6 model at six reference points, interpolated to districts; one model is not a projection range. Its weight is 5%.',
  'IBTrACS winds before about 1990 are sparse; the 1970 Bhola cyclone has no wind values and is not counted. This lowers Bhola, Noakhali and Chattogram, not the others.',
  'The ground class is our reading of the physiographic map at district level; it carries 5%.',
  'WorldPop 2025 is a modelled 100 m population grid built on the 2022 census; it is the standard source for catchments of this size.',
].forEach(t => C.push(b(t)));

C.push(h2('7. Data, code and maps'));
C.push(p('All inputs, scripts and outputs are in the gis folder of the repository (github.com/Sajid-300/astha-hsea26), with an interactive map, an ArcGIS Pro map package (HSEA26-3N2AH3_Site_Selection.mpkx) and the script that builds it. Every number in this document is produced by score_districts.py and score_sites.py from the files in gis/raw, each of which names its source and the date it was read (1 December 2026).'));
C.push(p('Sources: NOAA NCEI, IBTrACS v04r01; NASA POWER monthly point API; Open-Meteo Climate API (CMIP6 HighResMIP MRI-AGCM3-2-S) and Elevation API (Copernicus DEM GLO-90); Bangladesh Bureau of Statistics, Population and Housing Census 2022; WorldPop Global2 R2025A; BNBC 2020 Part 6, Tables 6.2.14 and 6.2.15; Coastal Zone Policy 2005; geoBoundaries BGD ADM0 to ADM3; Natural Earth 10 m coastline; BEPZA, BEZA, CAAB and port authority websites for facility locations.', { size: 20 }));

make(C, 'Site Selection (GIS)', G + '/report/HSEA26-3N2AH3_Site_Selection_GIS.docx');
