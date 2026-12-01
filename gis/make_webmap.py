"""Builds the interactive map for GitHub Pages: docs/index.html (Leaflet through folium).
Run after make_layers.py."""
import json, os
import geopandas as gpd, folium
from branca.element import Element, MacroElement, Template

HERE = os.path.dirname(os.path.abspath(__file__))
L = os.path.join(HERE, 'out', 'layers'); DOCS = os.path.join(HERE, 'docs'); os.makedirs(DOCS, exist_ok=True)
S1 = json.load(open(os.path.join(HERE, 'out', 'stage1_summary.json')))
S2 = json.load(open(os.path.join(HERE, 'out', 'stage2_summary.json')))

d = gpd.read_file(os.path.join(L, 'districts_scored.geojson'))
d['geometry'] = d.geometry.simplify(0.004, preserve_topology=True).set_precision(0.0001)
s = gpd.read_file(os.path.join(L, 'candidate_sites.geojson'))
tr = gpd.read_file(os.path.join(L, 'cyclone_tracks_64kt.geojson'))
bay = gpd.read_file(os.path.join(L, 'bay_shoreline.geojson'))
inf = gpd.read_file(os.path.join(L, 'strategic_infrastructure.geojson'))
cat = gpd.read_file(os.path.join(L, 'site_catchments.geojson'))
cat['geometry'] = cat.geometry.set_precision(0.00001)
bay['geometry'] = bay.geometry.simplify(0.001).set_precision(0.0001)

BLUES = ['#eff3ff', '#c6dbef', '#9ecae1', '#6baed6', '#3182bd', '#08519c']  # sequential, one hue


def ramp(v, lo, hi):
    if v is None: return '#dddddd'
    i = int((v - lo) / (hi - lo + 1e-9) * (len(BLUES) - 1) + 0.5)
    return BLUES[max(0, min(len(BLUES) - 1, i))]


def wind_col(w):
    return '#fdae6b' if w < 64 else '#f16913' if w < 90 else '#d94801' if w < 110 else '#8c2d04'


m = folium.Map(location=[23.7, 90.3], zoom_start=7, tiles=None, control_scale=True)
folium.TileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',
                 attr='Esri, HERE, Garmin, OpenStreetMap contributors', name='Light map', max_zoom=16).add_to(m)
folium.TileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', attr='OpenStreetMap contributors', name='Street map', show=False).add_to(m)
folium.TileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                 attr='Esri, Maxar, Earthstar Geographics', name='Satellite', show=False).add_to(m)

fields = ['name', 'rank', 'score', 'grp_need', 'grp_people', 'grp_commerce', 'grp_build', 'pop2022', 'cyc_n34', 'cyc_n64',
          'cz_class', 'coast_km', 'Z', 'rank_coastal']
alias = ['District', 'Rank (64)', 'Score', 'Need', 'People', 'Commerce', 'Buildability', 'Population 2022', 'Cyclones 34 kt+ within 100 km',
         'Cyclones 64 kt+ within 100 km', 'Coastal zone', 'Sea km', 'BNBC Z', 'Rank in coastal zone']
dd = d.copy(); dd['pop2022'] = dd.pop2022.map(lambda v: f'{int(v):,}')
for col, label, show in [('score', 'District score (all criteria)', True), ('grp_need', 'Need: cyclone, surge, climate', False),
                         ('grp_people', 'People', False), ('grp_commerce', 'Commerce', False), ('grp_build', 'Buildability', False)]:
    lo, hi = d[col].min(), d[col].max()
    folium.GeoJson(dd, name=label, show=show,
                   style_function=lambda f, col=col, lo=lo, hi=hi: {'fillColor': ramp(f['properties'][col], lo, hi), 'color': '#ffffff', 'weight': 0.8, 'fillOpacity': 0.85},
                   highlight_function=lambda f: {'weight': 2.5, 'color': '#222222'},
                   tooltip=folium.GeoJsonTooltip(fields=fields, aliases=alias, localize=True, sticky=True)).add_to(m)

fg = folium.FeatureGroup(name='Cyclone tracks, 64 kt and over (IBTrACS 1970-2024)', show=True)
for _, r in tr.iterrows():
    folium.PolyLine([(y, x) for x, y in r.geometry.coords], color=wind_col(r.wind_kt), weight=2.5, opacity=0.9,
                    tooltip=f"{r.storm}: {int(r.wind_kt)} kt on this leg, peak {int(r.vmax_kt)} kt").add_to(fg)
fg.add_to(m)
folium.GeoJson(bay, name='Bay of Bengal shoreline', style_function=lambda f: {'color': '#1f78b4', 'weight': 2}).add_to(m)

fi = folium.FeatureGroup(name='Seaports, airports, EPZs', show=True)
sym = {'seaport': ('#33a02c', 'Seaport'), 'international airport': ('#6a3d9a', 'Airport'), 'EPZ': ('#b15928', 'EPZ'), 'economic zone': ('#b15928', 'Economic zone')}
for _, r in inf.iterrows():
    c, t = sym[r.type]
    folium.CircleMarker([r.lat, r.lon], radius=5, color='#ffffff', weight=1.5, fill_color=c, fill_opacity=1,
                        tooltip=f"{r['name']} ({t}, {r.status})").add_to(fi)
fi.add_to(m)

fc = folium.FeatureGroup(name='Site catchments (2 km walk; part within 3 km of the Bay)', show=False)
for _, r in cat.iterrows():
    folium.GeoJson(r.geometry.__geo_interface__, style_function=lambda f, part=r.part: {
        'color': '#08519c', 'weight': 1, 'fillColor': '#08519c', 'fillOpacity': 0.10 if 'walk' in part else 0.30},
        tooltip=f"{r['name']}: {r.part}, {int(r.people):,} people").add_to(fc)
fc.add_to(m)

folium.GeoJson(gpd.read_file(os.path.join(L, 'entry_plot.geojson')), name='Astha plot (140 x 140 m)',
               style_function=lambda f: {'color': '#d7301f', 'weight': 2, 'fillOpacity': 0.15}, tooltip='Astha plot, representative, 140 x 140 m').add_to(m)
fs = folium.FeatureGroup(name='Candidate sites (stage 2)', show=True)
for _, r in s.sort_values('score').iterrows():
    astha = r['id'] == 'S1'
    html = (f"<b>{r['name']}</b><br>Rank {int(r['rank'])} of {len(s)}, score {r.score:.1f}<br>"
            f"Need {r.grp_need:.0f} | Commerce {r.grp_commerce:.0f} | Build {r.grp_build:.0f}<br>"
            f"People within 2 km: {int(r.pop_2km):,}<br>of whom within 3 km of the Bay: {int(r.exposed_pop):,}<br>"
            f"Bay {r.bay_km:.1f} km, city centre {r.cbd_km:.1f} km, port/EPZ {r.jobs_km:.1f} km<br>"
            f"Ground {r.ground_m:.0f} m, BNBC Z {r.Z}")
    folium.CircleMarker([r.lat, r.lon], radius=11 if astha else 7, color='#ffffff', weight=2,
                        fill_color='#d7301f' if astha else '#252525', fill_opacity=1,
                        tooltip=f"{r['name']}: rank {int(r['rank'])}, score {r.score:.1f}", popup=folium.Popup(html, max_width=320)).add_to(fs)
fs.add_to(m)
folium.LayerControl(collapsed=True).add_to(m)
m.fit_bounds([[20.6, 88.0], [26.7, 92.7]], padding_top_left=(330, 10))

top = S1['top10'][:5]; mc1 = S1['monte_carlo']; mc2 = S2['monte_carlo']; rk2 = S2['ranking']
rows1 = ''.join(f"<tr><td>{i+1}</td><td>{({'Chittagong': 'Chattogram', 'Barisal': 'Barishal'}).get(t['district'], t['district'])}</td><td>{t['score']:.1f}</td></tr>" for i, t in enumerate(top))
rows2 = ''.join(f"<tr><td>{i+1}</td><td>{t['name']}</td><td>{t['score']:.1f}</td></tr>" for i, t in enumerate(rk2[:5]))
w1 = S1['weights']; w2 = S2['weights']
cz = mc1['within coastal zone (19 districts)']
panel = f"""
<div id="panel">
<h1>Why South Halishahar</h1>
<p class="sub">Astha, HSEA26-3N2AH3. Site study in two stages, weights fixed before scoring.</p>
<h2>Stage 1: all 64 districts</h2>
<p>Need 40% (cyclones since 1970, surge exposure, rain and wind 2005-2024, CMIP6 change to 2050), people 25%, commerce 20%, buildability 15%.</p>
<table>{rows1}</table>
<p>Chattogram ranks first. With 10,000 sets of random weights around ours it is first in {mc1['perturbed (Dirichlet, alpha = 20 x base weight)']['first_place_share']['Chittagong']*100:.0f}% of runs; Dhaka takes most of the rest, and only when the weights stop caring about cyclones. Inside the 19 coastal districts Chattogram is first in {cz['perturbed']['first_place_share']['Chittagong']*100:.0f}% of runs and in {cz['random']['first_place_share']['Chittagong']*100:.0f}% even with any weights at all.</p>
<h2>Stage 2: nine sites</h2>
<p>Need 40% (people within a 2 km walk who live within 3 km of the Bay), commerce 35%, buildability 25%.</p>
<table>{rows2}</table>
<p>South Halishahar is first in {mc2['perturbed (alpha = 20 x base)']['first_place_share'].get('South Halishahar (Astha)', 0)*100:.0f}% of runs with weights around ours.</p>
<p class="src">Data: IBTrACS v04r01 (NOAA), NASA POWER, Open-Meteo (CMIP6 MRI-AGCM3-2-S, Copernicus DEM), BBS Census 2022, WorldPop 2025, BNBC 2020, geoBoundaries, Natural Earth. Code and inputs: <a href="https://github.com/Sajid-300/astha-hsea26/tree/main/gis">gis/</a>.</p>
</div>
<style>
#panel{{position:absolute;top:10px;left:54px;z-index:999;width:300px;max-height:calc(100% - 40px);overflow:auto;background:#fff;
padding:12px 14px;border-radius:6px;box-shadow:0 1px 6px rgba(0,0,0,.25);font:13px/1.4 Georgia,'Times New Roman',serif;color:#222}}
#panel h1{{font-size:18px;margin:0 0 2px}} #panel h2{{font-size:14px;margin:10px 0 4px}} #panel .sub{{color:#555;margin:0 0 6px}}
#panel table{{border-collapse:collapse;width:100%}} #panel td{{padding:1px 4px;border-bottom:1px solid #eee}} #panel td:last-child{{text-align:right}}
#panel .src{{font-size:11px;color:#555}}
@media (max-width:700px){{#panel{{width:calc(100% - 90px);max-height:40%}}}}
</style>"""
m.get_root().html.add_child(Element(panel.replace('{#', '{ #')))
legend = """<div style="position:absolute;bottom:24px;right:10px;z-index:999;background:#fff;padding:8px 10px;border-radius:6px;
box-shadow:0 1px 6px rgba(0,0,0,.25);font:12px Georgia,serif;color:#222">
<b>District score</b><br>""" + ''.join(f'<span style="display:inline-block;width:18px;height:10px;background:{c}"></span>' for c in BLUES) + \
"""<br>low &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; high<br><b>Cyclone wind</b><br>
<span style="color:#fdae6b">&#9644;</span> under 64 &nbsp;<span style="color:#f16913">&#9644;</span> 64-89 kt &nbsp;<span style="color:#d94801">&#9644;</span> 90-109 &nbsp;<span style="color:#8c2d04">&#9644;</span> 110+<br>
<span style="color:#d7301f">&#9679;</span> Astha, South Halishahar &nbsp;<span style="color:#252525">&#9679;</span> other sites<br>
<span style="color:#33a02c">&#9679;</span> seaport &nbsp;<span style="color:#6a3d9a">&#9679;</span> airport &nbsp;<span style="color:#b15928">&#9679;</span> EPZ or economic zone</div>"""
m.get_root().html.add_child(Element(legend))
m.get_root().header.add_child(Element('<title>Astha site study</title>'))
m.save(os.path.join(DOCS, 'index.html'))
print('saved', os.path.getsize(os.path.join(DOCS, 'index.html')))
