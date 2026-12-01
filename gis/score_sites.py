"""Stage 2 of the Astha site study: compare candidate sites inside the top districts of stage 1.

Nine points were fixed in data/candidate_sites.csv before scoring: seven along the Chattogram coast and the
best-placed town of the second and third coastal districts (Cox's Bazar, Barishal). Weights below were fixed
before any score was computed. Inputs in raw/site_inputs.json carry their sources.
Run: python score_sites.py   Output: out/sites_scored.geojson, out/sites_scored.csv, out/stage2_summary.json
"""
import json, math, os
import numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import Point

HERE = os.path.dirname(os.path.abspath(__file__))
RAW, OUT = os.path.join(HERE, 'raw'), os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)

WEIGHTS = {
    # NEED (40%)
    'n_exposed': 0.25,   # people within 2 km of the site who live within 3 km of the Bay (WorldPop 2025)
    'n_coast': 0.10,     # distance to the Bay: 1-5 km ideal; closer means wave attack, farther means less need
    'n_cyclone': 0.05,   # IBTrACS cyclone index within 100 km, 1970-2024
    # COMMERCE (35%)
    'c_market': 0.10,    # people within 5 km (buyers for the flats, mall and school)
    'c_cbd': 0.10,       # distance to the city centre
    'c_jobs': 0.10,      # distance to the nearest seaport, EPZ or economic zone
    'c_airport': 0.05,   # distance to an international airport (relief flights, supply)
    # BUILDABILITY (25%)
    'b_seismic': 0.10,   # BNBC 2020 zone coefficient
    'b_ground': 0.10,    # ground level at the site
    'b_land': 0.05,      # fewer people within 500 m: easier to assemble a 2 ha plot
}
GROUPS = {'need': ['n_exposed', 'n_coast', 'n_cyclone'], 'commerce': ['c_market', 'c_cbd', 'c_jobs', 'c_airport'],
          'build': ['b_seismic', 'b_ground', 'b_land']}
assert abs(sum(WEIGHTS.values()) - 1) < 1e-9
Z = {'Chittagong': 0.28, "Cox's Bazar": 0.28, 'Barisal': 0.12}
AIRPORTS = [(23.843, 90.398), (22.249, 91.813), (24.963, 91.867)]


def hav(a, b, c, d):
    R = math.pi / 180
    return 6371 * 2 * math.asin(math.sqrt(math.sin((c - a) * R / 2) ** 2 + math.cos(a * R) * math.cos(c * R) * math.sin((d - b) * R / 2) ** 2))


def mm(s, invert=False):
    s = pd.Series(s, dtype=float); r = (s - s.min()) / (s.max() - s.min())
    return 1 - r if invert else r


def coast_band(d):
    if d < 0.5: return 0.3
    if d < 1.0: return 0.3 + 0.7 * (d - 0.5) / 0.5
    if d <= 5.0: return 1.0
    return max(0.0, 1 - (d - 5) / 15)


def load(strip_km=3):
    s = pd.read_csv(os.path.join(HERE, 'data', 'candidate_sites.csv'))
    inp = json.load(open(os.path.join(RAW, 'site_inputs.json')))
    infra = pd.read_csv(os.path.join(HERE, 'data', 'infrastructure.csv'))
    infra = infra[infra.type.isin(['seaport', 'EPZ', 'economic zone'])]
    bay = gpd.read_file(os.path.join(RAW, 'bay_coast.geojson')).to_crs(32646).geometry.iloc[0]
    rows = []
    for _, r in s.iterrows():
        k = r.id; c = inp['catchment'][k]; ex = inp['coastal_strip'].get(f'{k}_{strip_km}', [0, 0])[0]
        p = gpd.GeoSeries([Point(r.lon, r.lat)], crs=4326).to_crs(32646).iloc[0]
        rows.append({'id': k, 'name': r['name'], 'district': r.district, 'lat': r.lat, 'lon': r.lon,
                     'pop_0_5km': c[0], 'pop_1km': c[1], 'pop_2km': c[2], 'pop_5km': c[3], 'pop_10km': c[4],
                     'exposed_pop': ex, 'bay_km': round(p.distance(bay) / 1000, 2),
                     'cyc_index_100km': inp['cyclone'][k][7], 'cyc_n64_100km': inp['cyclone'][k][5],
                     'cbd_km': round(hav(r.lat, r.lon, r.cbd_lat, r.cbd_lon), 2),
                     'jobs_km': round(min(hav(r.lat, r.lon, a, b) for a, b in zip(infra.lat, infra.lon)), 2),
                     'airport_km': round(min(hav(r.lat, r.lon, a, b) for a, b in AIRPORTS), 1),
                     'Z': Z[r.district], 'ground_m': inp['elevation'][k]})
    return pd.DataFrame(rows)


def criteria(t):
    c = pd.DataFrame(index=t.index)
    c['n_exposed'] = mm(np.log10(t.exposed_pop + 1000))
    c['n_coast'] = t.bay_km.map(coast_band)
    c['n_cyclone'] = mm(t.cyc_index_100km)
    c['c_market'] = mm(np.log10(t.pop_5km))
    c['c_cbd'] = (1 - t.cbd_km / 15).clip(lower=0)
    c['c_jobs'] = (1 - t.jobs_km / 15).clip(lower=0)
    c['c_airport'] = (1 - t.airport_km / 60).clip(lower=0)
    c['b_seismic'] = 1 - (t.Z - 0.12) / 0.24
    c['b_ground'] = ((t.ground_m - 2) / 8).clip(0, 1)
    c['b_land'] = mm(t.pop_0_5km, invert=True)
    return c


def score(c, w):
    return sum(c[k] * w[k] for k in w)


if __name__ == '__main__':
    t = load(3); c = criteria(t)
    t['score'] = (100 * score(c, WEIGHTS)).round(1)
    for grp, ks in GROUPS.items():
        t['grp_' + grp] = (100 * sum(c[k] * WEIGHTS[k] for k in ks) / sum(WEIGHTS[k] for k in ks)).round(1)
    t['rank'] = t.score.rank(ascending=False, method='min').astype(int)
    t = t.join(c.add_prefix('s_'))

    def regroup(tot):
        return {k: tot[g] * WEIGHTS[k] / sum(WEIGHTS[j] for j in ks) for g, ks in GROUPS.items() for k in ks}
    ALT = {'base 40/35/25': WEIGHTS, 'equal thirds': regroup({'need': 1 / 3, 'commerce': 1 / 3, 'build': 1 / 3}),
           'need-led 60/25/15': regroup({'need': .6, 'commerce': .25, 'build': .15}),
           'commerce-led 25/55/20': regroup({'need': .25, 'commerce': .55, 'build': .20}),
           'build-led 25/30/45': regroup({'need': .25, 'commerce': .30, 'build': .45}),
           'equal sub-criteria': {k: 1 / len(WEIGHTS) for k in WEIGHTS}}
    alt = {}
    for nm, w in ALT.items():
        s = score(c, w); o = s.sort_values(ascending=False).index
        alt[nm] = {'order': t.loc[o, 'name'].tolist()[:4], 'S1_rank': int(s.rank(ascending=False, method='min')[t.id == 'S1'].iloc[0])}
    strips = {}
    for km in (2, 3, 5):
        tt = load(km); s = score(criteria(tt), WEIGHTS); o = s.sort_values(ascending=False).index
        strips[f'{km} km coastal strip'] = {'order': tt.loc[o, 'name'].tolist()[:4], 'S1_score': round(100 * float(s[tt.id == 'S1'].iloc[0]), 1)}
    keys = list(WEIGHTS); C = c[keys].values; rng = np.random.default_rng(2026); mc = {}
    for nm, alpha in [('perturbed (alpha = 20 x base)', np.array([WEIGHTS[k] for k in keys]) * 20), ('random (flat Dirichlet)', np.ones(len(keys)))]:
        W = rng.dirichlet(alpha, 10000); S = C @ W.T; first = np.bincount(S.argmax(axis=0), minlength=len(t))
        rk = (-S).argsort(axis=0).argsort(axis=0) + 1; i1 = int(np.where(t.id.values == 'S1')[0][0])
        mc[nm] = {'first_place_share': {t.name.iloc[i]: round(first[i] / 10000, 3) for i in np.argsort(-first)[:5]},
                  'S1_median_rank': float(np.median(rk[i1])), 'S1_top2_share': round(float((rk[i1] <= 2).mean()), 3)}
    g = gpd.GeoDataFrame(t, geometry=gpd.points_from_xy(t.lon, t.lat), crs=4326).sort_values('rank')
    g.to_file(os.path.join(OUT, 'sites_scored.geojson'), driver='GeoJSON')
    g.drop(columns='geometry').to_csv(os.path.join(OUT, 'sites_scored.csv'), index=False)
    json.dump({'weights': WEIGHTS, 'groups': GROUPS, 'ranking': g[['id', 'name', 'score', 'grp_need', 'grp_commerce', 'grp_build']].to_dict('records'),
               'alternative_weights': alt, 'coastal_strip_width': strips, 'monte_carlo': mc},
              open(os.path.join(OUT, 'stage2_summary.json'), 'w'), indent=1)
    print(g[['id', 'name', 'rank', 'score', 'grp_need', 'grp_commerce', 'grp_build', 'exposed_pop', 'bay_km', 'cbd_km', 'jobs_km', 'ground_m']].to_string(index=False))
    print(json.dumps(alt, indent=1)); print(json.dumps(strips, indent=1)); print(json.dumps(mc, indent=1))
