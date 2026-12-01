"""Writes the map layers used by the interactive map, the ArcGIS Pro script and the StoryMap.
Run after score_districts.py and score_sites.py. Output: out/layers/*.geojson"""
import json, os
import pandas as pd, geopandas as gpd
from shapely.geometry import LineString, Point

HERE = os.path.dirname(os.path.abspath(__file__))
RAW, OUT = os.path.join(HERE, 'raw'), os.path.join(HERE, 'out')
L = os.path.join(OUT, 'layers'); os.makedirs(L, exist_ok=True)

# districts and sites (scored)
d = gpd.read_file(os.path.join(OUT, 'districts_scored.geojson'))
SHOW = {'Chittagong': 'Chattogram', 'Barisal': 'Barishal', 'Comilla': 'Cumilla', 'Jessore': 'Jashore', 'Bogra': 'Bogura',
        'Brahamanbaria': 'Brahmanbaria', 'Maulvibazar': 'Moulvibazar', 'Nawabganj': 'Chapai Nawabganj', 'Netrakona': 'Netrokona'}
d.insert(1, 'name', d.district.map(lambda x: SHOW.get(x, x)))
d.to_file(os.path.join(L, 'districts_scored.geojson'), driver='GeoJSON')
s = gpd.read_file(os.path.join(OUT, 'sites_scored.geojson'))
s.to_file(os.path.join(L, 'candidate_sites.geojson'), driver='GeoJSON')

# cyclone tracks, one line per 12-hour segment so wind can be drawn along the track
tr = json.load(open(os.path.join(RAW, 'tracks_64kt.json')))['tracks']
rows = []
for name, yr, vmax, pts in tr:
    label = f"{name.title()} {yr}" if name else f"Cyclone {yr}"
    for a, b in zip(pts[:-1], pts[1:]):
        rows.append({'storm': label, 'year': yr, 'vmax_kt': vmax, 'wind_kt': max(a[2], b[2]),
                     'geometry': LineString([(a[0], a[1]), (b[0], b[1])])})
gpd.GeoDataFrame(rows, crs=4326).to_file(os.path.join(L, 'cyclone_tracks_64kt.geojson'), driver='GeoJSON')

# Bay shoreline, infrastructure
gpd.read_file(os.path.join(RAW, 'bay_coast.geojson')).to_file(os.path.join(L, 'bay_shoreline.geojson'), driver='GeoJSON')
inf = pd.read_csv(os.path.join(HERE, 'data', 'infrastructure.csv'))
gpd.GeoDataFrame(inf, geometry=gpd.points_from_xy(inf.lon, inf.lat), crs=4326).to_file(os.path.join(L, 'strategic_infrastructure.geojson'), driver='GeoJSON')

# walk-in catchments (2 km) and their coastal part (within 3 km of the Bay)
bay = gpd.read_file(os.path.join(RAW, 'bay_coast.geojson')).to_crs(32646).geometry.iloc[0]
rows = []
for _, r in s.iterrows():
    p = gpd.GeoSeries([Point(r.lon, r.lat)], crs=4326).to_crs(32646).iloc[0]
    c = p.buffer(2000, quad_segs=16)
    rows.append({'id': r['id'], 'name': r['name'], 'part': 'walk-in catchment, 2 km', 'people': int(r.pop_2km), 'geometry': c})
    strip = c.intersection(bay.buffer(3000, quad_segs=16))
    if not strip.is_empty:
        rows.append({'id': r['id'], 'name': r['name'], 'part': 'catchment within 3 km of the Bay', 'people': int(r.exposed_pop), 'geometry': strip})
gpd.GeoDataFrame(rows, crs=32646).to_crs(4326).to_file(os.path.join(L, 'site_catchments.geojson'), driver='GeoJSON')
# the entry plot, 140 x 140 m, centred on the South Halishahar point
s1 = s[s['id'] == 'S1'].to_crs(32646).geometry.iloc[0]
from shapely.geometry import box
gpd.GeoDataFrame([{'name': 'Astha plot (representative, 140 x 140 m)', 'geometry': box(s1.x - 70, s1.y - 70, s1.x + 70, s1.y + 70)}], crs=32646).to_crs(4326).to_file(os.path.join(L, 'entry_plot.geojson'), driver='GeoJSON')
print(sorted(os.listdir(L)))
