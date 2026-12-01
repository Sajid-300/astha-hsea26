"""Stage 1 of the Astha site study: score all 64 districts of Bangladesh.

The criteria and weights below were fixed before any score was computed
(see WEIGHTS). Every input file in raw/ carries its source in its header.
Run: python score_districts.py   (needs geopandas, numpy, pandas)
Output: out/districts_scored.geojson, out/districts_scored.csv, out/stage1_summary.json
"""
import json, math, os
import numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import Point

HERE = os.path.dirname(os.path.abspath(__file__))
RAW, OUT = os.path.join(HERE, 'raw'), os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)

# geoBoundaries ADM2 names -> census/BNBC spellings
ALIAS = {'Barisal': 'Barishal', 'Bogra': 'Bogura', 'Brahamanbaria': 'Brahmanbaria', 'Comilla': 'Cumilla',
         'Jessore': 'Jashore', 'Maulvibazar': 'Moulvibazar', 'Nawabganj': 'Chapai Nawabganj', 'Netrakona': 'Netrokona'}

# ---------------------------------------------------------------- weights (fixed first)
WEIGHTS = {
    # NEED: the hazards Astha is built to answer (40%)
    'h_cyclone': 0.15,   # past: IBTrACS cyclones within 100 km, 1970-2024
    'h_surge': 0.10,     # coastal zone class, distance to the sea, low ground
    'h_rain': 0.05,      # present: wettest-month rain 2005-2024
    'h_wind': 0.05,      # present: annual maximum 10 m wind 2005-2024
    'h_proj': 0.05,      # projected: CMIP6 change in hot days and wettest day, 2031-2050
    # PEOPLE (25%)
    'p_pop': 0.15,       # 2022 census population
    'p_density': 0.10,   # people per km2
    # COMMERCE: can a school, mall and flats pay for the shelter (20%)
    'c_urban': 0.10,     # population of cities over 100,000 (2022)
    'c_infra': 0.10,     # seaports, international airports, EPZs, economic zones
    # BUILDABILITY (15%)
    'b_seismic': 0.10,   # BNBC 2020 seismic zone coefficient (lower is better)
    'b_ground': 0.05,    # ground class from the physiographic map (stiffer is better)
}
GROUPS = {'need': ['h_cyclone', 'h_surge', 'h_rain', 'h_wind', 'h_proj'], 'people': ['p_pop', 'p_density'],
          'commerce': ['c_urban', 'c_infra'], 'build': ['b_seismic', 'b_ground']}
assert abs(sum(WEIGHTS.values()) - 1) < 1e-9

# Coastal Zone Policy 2005 (Government of Bangladesh): 12 exposed and 7 interior coastal districts
CZ_EXPOSED = ['Satkhira', 'Khulna', 'Bagerhat', 'Pirojpur', 'Barguna', 'Patuakhali', 'Bhola', 'Lakshmipur',
              'Noakhali', 'Feni', 'Chittagong', "Cox's Bazar"]
CZ_INTERIOR = ['Jessore', 'Narail', 'Gopalganj', 'Shariatpur', 'Chandpur', 'Barisal', 'Jhalokati']

# BNBC 2020 Table 6.2.15 seismic zone coefficient Z (Kushtia 0.20 etc. as listed)
Z = {'Bagerhat': .12, 'Bandarban': .28, 'Barguna': .12, 'Barisal': .12, 'Bhola': .12, 'Bogra': .28, 'Brahamanbaria': .28,
     'Chandpur': .20, 'Nawabganj': .12, 'Chittagong': .28, 'Chuadanga': .12, 'Comilla': .20, "Cox's Bazar": .28,
     'Dhaka': .20, 'Dinajpur': .20, 'Faridpur': .20, 'Feni': .20, 'Gaibandha': .28, 'Gazipur': .20, 'Gopalganj': .12,
     'Habiganj': .36, 'Joypurhat': .20, 'Jamalpur': .36, 'Jessore': .12, 'Jhalokati': .12, 'Jhenaidah': .12,
     'Khagrachhari': .28, 'Khulna': .12, 'Kishoreganj': .36, 'Kurigram': .36, 'Kushtia': .20, 'Lakshmipur': .20,
     'Lalmonirhat': .28, 'Madaripur': .20, 'Magura': .12, 'Manikganj': .20, 'Maulvibazar': .36, 'Meherpur': .12,
     'Munshiganj': .20, 'Mymensingh': .36, 'Narail': .12, 'Narayanganj': .20, 'Narsingdi': .28, 'Natore': .20,
     'Naogaon': .20, 'Netrakona': .36, 'Nilphamari': .12, 'Noakhali': .20, 'Pabna': .20, 'Panchagarh': .20,
     'Patuakhali': .12, 'Pirojpur': .12, 'Rajbari': .20, 'Rajshahi': .12, 'Rangamati': .28, 'Rangpur': .28,
     'Satkhira': .12, 'Shariatpur': .20, 'Sherpur': .36, 'Sirajganj': .28, 'Sunamganj': .36, 'Sylhet': .36,
     'Tangail': .28, 'Thakurgaon': .20}

# Ground class from the physiographic regions of Bangladesh (Brammer 1996; SRDI), read at district level.
# 1.0 Pleistocene terrace (Barind, Madhupur), 0.7 piedmont and Tista fan, 0.5 hills or terrace edge,
# 0.4 river floodplain, 0.3 coastal plain beside hills, 0.25 tidal and estuarine floodplain, 0.2 haor or peat basin.
GROUND = {}
for d in ['Rajshahi', 'Naogaon', 'Nawabganj', 'Joypurhat', 'Dhaka', 'Gazipur']: GROUND[d] = 1.0
for d in ['Bogra', 'Dinajpur']: GROUND[d] = 0.8
for d in ['Tangail', 'Mymensingh', 'Panchagarh', 'Thakurgaon', 'Nilphamari', 'Rangpur', 'Lalmonirhat']: GROUND[d] = 0.7
for d in ['Narsingdi', 'Natore', 'Sherpur', 'Jamalpur']: GROUND[d] = 0.6
for d in ['Bandarban', 'Rangamati', 'Khagrachhari', 'Sylhet', 'Maulvibazar', 'Habiganj', 'Kurigram', 'Gaibandha']: GROUND[d] = 0.5
for d in ['Chittagong', "Cox's Bazar", 'Comilla', 'Brahamanbaria']: GROUND[d] = 0.3 if d in ['Chittagong', "Cox's Bazar"] else 0.4
for d in ['Satkhira', 'Khulna', 'Bagerhat', 'Pirojpur', 'Jhalokati', 'Barisal', 'Barguna', 'Patuakhali', 'Bhola',
          'Lakshmipur', 'Noakhali', 'Feni', 'Chandpur', 'Shariatpur', 'Madaripur']: GROUND[d] = 0.25
for d in ['Gopalganj', 'Sunamganj', 'Netrakona', 'Kishoreganj']: GROUND[d] = 0.2
# every other district: 0.4 (young river floodplain)


def mm(s, invert=False):
    s = pd.Series(s, dtype=float)
    r = (s - s.min()) / (s.max() - s.min()) if s.max() > s.min() else s * 0
    return 1 - r if invert else r


def load():
    g = gpd.read_file(os.path.join(RAW, 'bgd_adm2.geojson'))[['shapeName', 'geometry']].rename(columns={'shapeName': 'district'})
    g['name_census'] = g.district.map(lambda d: ALIAS.get(d, d))
    pop = {}
    for l in open(os.path.join(RAW, 'population_2022.txt'), encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        n, a, p = l.strip().split('|'); pop[n] = (float(a), float(p))
    g['area_km2'] = g.name_census.map(lambda n: pop[n][0])
    g['pop2022'] = g.name_census.map(lambda n: pop[n][1])
    g['density'] = g.pop2022 / g.area_km2
    urb = {}
    for l in open(os.path.join(RAW, 'cities_2022.txt'), encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        c, p, d = l.strip().split('|'); urb[d] = urb.get(d, 0) + float(p)
    g['urban_pop'] = g.district.map(lambda d: urb.get(d, 0.0))
    cy = json.load(open(os.path.join(RAW, 'ibtracs_district.json')))['out']
    g['cyc_n34'] = g.district.map(lambda d: cy[d][0]); g['cyc_n64'] = g.district.map(lambda d: cy[d][1])
    g['cyc_vmax_kt'] = g.district.map(lambda d: cy[d][2]); g['cyc_index'] = g.district.map(lambda d: cy[d][3])
    pw = json.load(open(os.path.join(RAW, 'power_district.json')))['out']
    g['rain_mm_yr'] = g.district.map(lambda d: pw[d][1]); g['tmax_C'] = g.district.map(lambda d: pw[d][3])
    g['wind_max_ms'] = g.district.map(lambda d: pw[d][4]); g['wet_month_mm_d'] = g.district.map(lambda d: pw[d][5])
    # projected change, CMIP6 MRI-AGCM3-2-S at six reference points, inverse-distance-squared to each district
    pj = json.load(open(os.path.join(RAW, 'cmip6_points.json')))
    ref = pj['points']; vals = pj['out']
    cen = json.load(open(os.path.join(RAW, 'centroids.json')))
    g['lat'] = g.district.map(lambda d: cen[d][0]); g['lon'] = g.district.map(lambda d: cen[d][1])
    dh, drx = [], []
    for _, r in g.iterrows():
        w = {k: 1 / max(hav(r.lat, r.lon, *ref[k]), 5) ** 2 for k in ref}
        s = sum(w.values())
        dh.append(sum(w[k] * (vals[k][3] - vals[k][0]) for k in ref) / s)
        drx.append(sum(w[k] * 100 * (vals[k][5] / vals[k][2] - 1) for k in ref) / s)
    g['proj_d_hotdays'] = np.round(dh, 1); g['proj_d_rx1day_pct'] = np.round(drx, 1)
    el = json.load(open(os.path.join(RAW, 'elev_district.json')))['out']
    g['elev_mean_m'] = g.district.map(lambda d: el[d][0]); g['elev_low_share'] = g.district.map(lambda d: el[d][1])
    coast = gpd.read_file(os.path.join(RAW, 'ne_coast.geojson')).cx[86:95, 19:28].to_crs(32646)
    gm = g.to_crs(32646); cu = coast.geometry.union_all()
    g['coast_km'] = [round(geom.representative_point().distance(cu) / 1000, 1) for geom in gm.geometry]
    g['cz_class'] = g.district.map(lambda d: 'exposed' if d in CZ_EXPOSED else 'interior' if d in CZ_INTERIOR else 'none')
    g['Z'] = g.district.map(Z); g['ground'] = g.district.map(lambda d: GROUND.get(d, 0.4))
    inf = pd.read_csv(os.path.join(HERE, 'data', 'infrastructure.csv'))
    g['infra_pts'] = g.district.map(lambda d: float(inf[inf.district == d].points.sum()))
    return g


def hav(a, b, c, d):
    R = math.pi / 180
    return 6371 * 2 * math.asin(math.sqrt(math.sin((c - a) * R / 2) ** 2 + math.cos(a * R) * math.cos(c * R) * math.sin((d - b) * R / 2) ** 2))


def criteria(g):
    c = pd.DataFrame(index=g.index)
    c['h_cyclone'] = mm(g.cyc_index)
    czv = g.cz_class.map({'exposed': 1.0, 'interior': 0.5, 'none': 0.0})
    c['h_surge'] = (czv + (1 - g.coast_km.clip(upper=150) / 150) + g.elev_low_share) / 3
    c['h_rain'] = mm(g.wet_month_mm_d)
    c['h_wind'] = mm(g.wind_max_ms)
    c['h_proj'] = 0.5 * mm(g.proj_d_hotdays) + 0.5 * mm(g.proj_d_rx1day_pct)
    c['p_pop'] = mm(np.log10(g.pop2022))
    c['p_density'] = mm(np.log10(g.density))
    c['c_urban'] = mm(np.log10(g.urban_pop + 1e4))
    c['c_infra'] = mm(g.infra_pts)
    c['b_seismic'] = 1 - (g.Z - 0.12) / 0.24
    c['b_ground'] = g.ground
    return c


def score(c, w):
    return sum(c[k] * w[k] for k in w)


def ranks(s):
    return s.rank(ascending=False, method='min').astype(int)


if __name__ == '__main__':
    g = load(); c = criteria(g)
    g = g.join(c.add_prefix('s_'))
    g['score'] = (100 * score(c, WEIGHTS)).round(1)
    for grp, ks in GROUPS.items():
        g['grp_' + grp] = (100 * sum(c[k] * WEIGHTS[k] for k in ks) / sum(WEIGHTS[k] for k in ks)).round(1)
    g['rank'] = ranks(g.score)

    # alternative weight sets, fixed with the base set: group totals scaled, sub-weights kept in proportion
    def regroup(tot):
        w = {}
        for grp, ks in GROUPS.items():
            base = sum(WEIGHTS[k] for k in ks)
            for k in ks: w[k] = tot[grp] * WEIGHTS[k] / base
        return w
    ALT = {'base 40/25/20/15': regroup({'need': .40, 'people': .25, 'commerce': .20, 'build': .15}),
           'equal 25/25/25/25': regroup({'need': .25, 'people': .25, 'commerce': .25, 'build': .25}),
           'need-led 55/20/15/10': regroup({'need': .55, 'people': .20, 'commerce': .15, 'build': .10}),
           'people-led 25/40/20/15': regroup({'need': .25, 'people': .40, 'commerce': .20, 'build': .15}),
           'commerce-led 25/25/35/15': regroup({'need': .25, 'people': .25, 'commerce': .35, 'build': .15}),
           'safety-led 30/20/15/35': regroup({'need': .30, 'people': .20, 'commerce': .15, 'build': .35}),
           'equal sub-criteria': {k: 1 / len(WEIGHTS) for k in WEIGHTS},
           'hazard ignored 0/40/35/25': regroup({'need': 0, 'people': .40, 'commerce': .35, 'build': .25})}
    alt = {}
    for nm, w in ALT.items():
        s = score(c, w); r = ranks(s)
        top = g.district[s.sort_values(ascending=False).index[:5]].tolist()
        alt[nm] = {'top5': top, 'chittagong_rank': int(r[g.district == 'Chittagong'].iloc[0])}
        g['rank_' + nm.split()[0].replace('-', '_')] = r

    # Monte Carlo: (a) weights perturbed around the base set, (b) any weights at all (flat Dirichlet)
    rngs = np.random.default_rng(2026); keys = list(WEIGHTS); C = c[keys].values
    mc = {}
    for nm, alpha in [('perturbed (Dirichlet, alpha = 20 x base weight)', np.array([WEIGHTS[k] for k in keys]) * 20),
                      ('random (flat Dirichlet)', np.ones(len(keys)))]:
        W = rngs.dirichlet(alpha, 10000); S = C @ W.T
        first = np.bincount(S.argmax(axis=0), minlength=len(g))
        rk = (-S).argsort(axis=0).argsort(axis=0) + 1
        top3 = (rk <= 3).mean(axis=1)
        order = np.argsort(-first)[:6]
        mc[nm] = {'runs': 10000, 'first_place_share': {g.district.iloc[i]: round(first[i] / 10000, 3) for i in order},
                  'chittagong_median_rank': float(np.median(rk[g.district.values == 'Chittagong'])),
                  'chittagong_top3_share': round(float(top3[g.district.values == 'Chittagong'][0]), 3)}
    # Screen: Astha is a cyclone and surge shelter, so the brief limits it to the 19 districts of the
    # Coastal Zone Policy 2005. The same weights and the same Monte Carlo runs are repeated inside the screen.
    m = (g.cz_class != 'none').values; Cs = C[m]; ns = g.district.values[m]
    base = Cs @ np.array([WEIGHTS[k] for k in keys]); g['rank_coastal'] = 0
    g.loc[m, 'rank_coastal'] = pd.Series(base, index=g.index[m]).rank(ascending=False, method='min').astype(int)
    scr = {'districts': int(m.sum()), 'top5': [ns[i] for i in np.argsort(-base)[:5]]}
    rngs = np.random.default_rng(2026)
    for nm, alpha in [('perturbed', np.array([WEIGHTS[k] for k in keys]) * 20), ('random', np.ones(len(keys)))]:
        W = rngs.dirichlet(alpha, 10000); S = Cs @ W.T
        first = np.bincount(S.argmax(axis=0), minlength=len(ns)); rk = (-S).argsort(axis=0).argsort(axis=0) + 1
        ci = list(ns).index('Chittagong')
        scr[nm] = {'first_place_share': {ns[i]: round(first[i] / 10000, 3) for i in np.argsort(-first)[:5]},
                   'chittagong_median_rank': float(np.median(rk[ci])), 'chittagong_top3_share': round(float((rk[ci] <= 3).mean()), 3)}
    mc['within coastal zone (19 districts)'] = scr

    keep = ['district', 'rank', 'score', 'grp_need', 'grp_people', 'grp_commerce', 'grp_build', 'pop2022', 'area_km2', 'density',
            'urban_pop', 'cyc_n34', 'cyc_n64', 'cyc_vmax_kt', 'cyc_index', 'cz_class', 'coast_km', 'elev_mean_m', 'elev_low_share',
            'rain_mm_yr', 'wet_month_mm_d', 'wind_max_ms', 'tmax_C', 'proj_d_hotdays', 'proj_d_rx1day_pct', 'infra_pts', 'Z', 'ground'] \
           + ['s_' + k for k in WEIGHTS] + [k for k in g.columns if k.startswith('rank_')] + ['lat', 'lon']
    out = g[keep + ['geometry']].sort_values('rank')
    out.to_file(os.path.join(OUT, 'districts_scored.geojson'), driver='GeoJSON')
    out.drop(columns='geometry').to_csv(os.path.join(OUT, 'districts_scored.csv'), index=False)
    summ = {'weights': WEIGHTS, 'groups': GROUPS, 'top10': out[['district', 'score', 'grp_need', 'grp_people', 'grp_commerce', 'grp_build']].head(10).to_dict('records'),
            'alternative_weights': alt, 'monte_carlo': mc}
    json.dump(summ, open(os.path.join(OUT, 'stage1_summary.json'), 'w'), indent=1)
    print(out[['district', 'rank', 'score', 'grp_need', 'grp_people', 'grp_commerce', 'grp_build']].head(12).to_string(index=False))
    print(json.dumps(alt, indent=1)); print(json.dumps(mc, indent=1))
