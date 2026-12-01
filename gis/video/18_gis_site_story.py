"""GIS site story: how the hazards, the climate and the people of Bangladesh have changed, and where they are heading,
and why they point to South Halishahar, Chattogram. About 75 s at 1280 x 720.

Scenes and data (all files in gis/raw, each names its source):
 1 Cyclones 1970-2024, storm by storm, with the count of storms passing within 100 km of six districts (tracks_34kt.json, IBTrACS)
 2 Observed climate 1981-2024 at four cities: mean temperature, days at or above 35 C, wettest day (era5_points.json, ERA5)
 3 People 2015-2030 by district, census year 2022 marked, later years projected (worldpop_district_2015_2030.json, WorldPop)
 4 Projected climate 2015-2050 at the same four cities (cmip6_annual_points.json, CMIP6 MRI-AGCM3-2-S, 20 km)
 5 Where it all points: the district score and the nine sites (out/layers)
Run: python 18_gis_site_story.py   (needs geopandas, matplotlib, ffmpeg)
"""
import json, os, math
import numpy as np, geopandas as gpd
from matplotlib.colors import ListedColormap, BoundaryNorm, LinearSegmentedColormap
from matplotlib.collections import LineCollection
from common import *

LAY = os.path.join(HERE, '..', 'out', 'layers')
D = gpd.read_file(os.path.join(LAY, 'districts_scored.geojson'))
D['geometry'] = D.geometry.simplify(0.005)
SITES = gpd.read_file(os.path.join(LAY, 'candidate_sites.geojson'))
TR = json.load(open(os.path.join(DATA, 'tracks_34kt.json')))['tracks']
WP = json.load(open(os.path.join(DATA, 'worldpop_district_2015_2030.json')))
ER = json.load(open(os.path.join(DATA, 'era5_points.json')))
CM = json.load(open(os.path.join(DATA, 'cmip6_annual_points.json')))
BASE = json.load(open(os.path.join(DATA, 'cmip6_points.json')))['out']
SHOW = {'Chittagong': 'Chattogram', 'Barisal': 'Barishal', 'Cox\'s Bazar': 'Cox\'s Bazar'}
CITY_COL = {'Chittagong': RED, 'Dhaka': NAVY, 'Khulna': TEAL, 'Rajshahi': GOLD}
CITY_XY = {'Chittagong': (91.80, 22.33), 'Dhaka': (90.36, 23.79), 'Khulna': (89.42, 22.50), 'Rajshahi': (88.60, 24.41)}
XL, YL = (87.9, 92.8), (20.5, 26.7)
ASTHA = SITES[SITES['id'] == 'S1'].geometry.iloc[0]


def wind_col(w):
    return '#9ecae1' if w < 34 else '#fdae6b' if w < 64 else '#f16913' if w < 90 else '#d94801' if w < 110 else '#8c2d04'


def base_map(ax, face='#eeeeee'):
    D.plot(ax=ax, color=face, edgecolor='white', linewidth=0.5)
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect(1 / math.cos(math.radians(23.5))); ax.set_axis_off()


def hav(a, b, c, d):
    R = math.pi / 180
    return 6371 * 2 * math.asin(math.sqrt(math.sin((c - a) * R / 2) ** 2 + math.cos(a * R) * math.cos(c * R) * math.sin((d - b) * R / 2) ** 2))


# ---------------------------------------------------------------- scene 1 data: storms near six districts, by year
PICK = ['Chittagong', "Cox's Bazar", 'Bhola', 'Barisal', 'Khulna', 'Dhaka']
cen = {r.district: (r.lat, r.lon) for r in D.itertuples()}
storms = []
for name, yr, mon, vmax, flat in TR:
    pts = np.array(flat).reshape(-1, 3)
    dense = []
    for a, b in zip(pts[:-1], pts[1:]):
        for t in np.linspace(0, 1, 12, endpoint=False):
            dense.append(a[:2] + t * (b[:2] - a[:2]))
    dense.append(pts[-1, :2]); dense = np.array(dense)
    near = {k: any(hav(cen[k][0], cen[k][1], y, x) <= 100 for x, y in dense) for k in PICK}
    storms.append(dict(name=name.title() if name else '', yr=yr, mon=mon, vmax=vmax, pts=pts, near=near))
storms.sort(key=lambda s: (s['yr'], s['mon']))

# ---------------------------------------------------------------- figure and scenes
fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
T = {}  # scene start frame
SC = [('cyc', 24), ('obs', 15), ('pop', 12), ('proj', 15), ('end', 9)]
f0 = 0
for k, s in SC:
    T[k] = (f0, f0 + s * FPS); f0 += s * FPS
NF = f0


def header(title, sub, src):
    fig.text(0.02, 0.955, title, fontsize=20, weight='bold', color=NAVY, va='center')
    fig.text(0.02, 0.912, sub, fontsize=12, color='#444', va='center')
    fig.text(0.98, 0.955, 'Astha  |  HSEA26-3N2AH3', fontsize=11, color=GREY, ha='right', va='center')
    fig.text(0.02, 0.018, src, fontsize=9, color='#555', va='bottom')


def scene_cyc(i):
    t = i / (T['cyc'][1] - T['cyc'][0])
    year = 1970 + min(54, int(t * 1.08 * 55))
    header('Past: 55 years of cyclones', 'Every storm of 34 kt or more that reached Bangladesh and its coast, 1970 to 2024, coloured by wind',
           'Tracks: IBTrACS v04r01 (NOAA NCEI), North Indian basin, 12-hourly. Counts: storms whose track passed within 100 km of the district centre.\nThe 1970 Bhola cyclone has no wind values in IBTrACS and is drawn in grey. Script: gis/video/18_gis_site_story.py')
    ax = fig.add_axes([0.02, 0.07, 0.50, 0.80]); base_map(ax)
    for s in storms:
        if s['yr'] > year: break
        age = year - s['yr']; alpha = 1.0 if age == 0 else max(0.3, 0.8 - 0.04 * age)
        p = s['pts']; segs = [[(p[j, 0], p[j, 1]), (p[j + 1, 0], p[j + 1, 1])] for j in range(len(p) - 1)]
        cols = ['#999999' if s['vmax'] < 0 else wind_col(max(p[j, 2], p[j + 1, 2])) for j in range(len(p) - 1)]
        ax.add_collection(LineCollection(segs, colors=cols, linewidths=2.6 if age == 0 else 1.4, alpha=alpha))
        if age == 0 and s['name']:
            ax.text(p[-1, 0], p[-1, 1], f" {s['name']}", fontsize=10, color=NAVY, weight='bold', clip_on=True)
    ax.plot(ASTHA.x, ASTHA.y, 'o', ms=9, mfc=RED, mec='white', mew=1.5, zorder=5)
    ax.text(ASTHA.x + 0.12, ASTHA.y - 0.18, 'Astha', fontsize=10, color=RED, weight='bold')
    ax.text(88.0, 26.35, str(year), fontsize=34, weight='bold', color=NAVY, alpha=0.85)
    ax.legend([plt.Line2D([], [], color=c, lw=3) for c in ['#fdae6b', '#f16913', '#d94801', '#8c2d04']],
              ['34-63 kt', '64-89 kt', '90-109 kt', '110 kt and over'], loc='lower left', fontsize=9, frameon=False)
    bx = fig.add_axes([0.62, 0.16, 0.34, 0.62])
    cnt = {k: sum(1 for s in storms if s['yr'] <= year and s['near'][k]) for k in PICK}
    order = PICK[::-1]
    bx.barh(range(len(order)), [cnt[k] for k in order], color=[RED if k == 'Chittagong' else '#9ecae1' for k in order], height=0.62)
    for j, k in enumerate(order):
        bx.text(cnt[k] + 0.2, j, str(cnt[k]), va='center', fontsize=12, color='#222')
    bx.set_yticks(range(len(order))); bx.set_yticklabels([SHOW.get(k, k) for k in order], fontsize=12)
    bx.set_xlim(0, 21); bx.set_title('Storms of 34 kt or more within 100 km, since 1970', fontsize=12, color=NAVY, loc='left')
    bx.spines['left'].set_visible(False)


def roll(v, w=5):
    v = np.array(v, float); o = np.full_like(v, np.nan)
    for j in range(len(v)):
        a = max(0, j - w // 2); b = min(len(v), j + w // 2 + 1); o[j] = v[a:b].mean()
    return o


YO = list(range(1981, 2025))


def scene_obs(i):
    t = ease(i / (T['obs'][1] - T['obs'][0]) * 1.15)
    n = max(2, int(t * len(YO)))
    header('Past: what the weather records show', 'ERA5 reanalysis at four cities, 1981 to 2024: yearly values (dots) and five-year mean (line)',
           'ERA5 reanalysis (ECMWF) through the Open-Meteo archive API, daily values at each city point. Hot day: daily maximum 35 C or more.\nChattogram point 22.33 N, 91.80 E. Script: gis/video/18_gis_site_story.py')
    specs = [('mean temperature (C)', 2, [0.06, 0.52, 0.40, 0.33]), ('hot days a year (35 C or more)', 0, [0.55, 0.52, 0.40, 0.33]),
             ('rain on the wettest day of the year (mm)', 3, [0.06, 0.10, 0.40, 0.33]), ('rain a year (mm)', 1, [0.55, 0.10, 0.40, 0.33])]
    for title, k, pos in specs:
        ax = fig.add_axes(pos)
        allv = [ER['out'][c][str(y)][k] for c in CITY_COL for y in YO]
        lo, hi = min(allv), max(allv); pad = (hi - lo) * 0.08
        ax.set_xlim(1980, 2025); ax.set_ylim(lo - pad, hi + pad); ax.set_title(title, fontsize=12, color=NAVY, loc='left')
        for c, col in CITY_COL.items():
            v = [ER['out'][c][str(y)][k] for y in YO]
            ax.plot(YO[:n], v[:n], 'o', ms=2.5, color=col, alpha=0.45)
            ax.plot(YO[:n], roll(v)[:n], color=col, lw=2.6 if c == 'Chittagong' else 1.6, label=SHOW.get(c, c))
        if k == 2: ax.legend(loc='upper left', fontsize=9, frameon=False, ncol=4)


YP = list(range(2015, 2031))


def scene_pop(i):
    t = i / (T['pop'][1] - T['pop'][0])
    j = min(len(YP) - 1, int(t * 1.15 * len(YP))); yr = YP[j]
    header('Present and next: people', 'People per km2 by district, 2015 to 2030; after 2022 (the census) the numbers are WorldPop projections',
           'WorldPop Global2 R2025A (100 m) through the WorldPop API, summed inside each district; BBS Census 2022 for the census year.\nScript: gis/video/18_gis_site_story.py')
    ax = fig.add_axes([0.02, 0.07, 0.48, 0.80]); D.plot(ax=ax, color='#eeeeee', edgecolor='white', linewidth=0.5)
    dens = np.array([WP['out'][d][j] * 100 / a for d, a in zip(D.district, D.area_km2)])
    br = [0, 600, 900, 1200, 1600, 2500, 1e9]; cm = ListedColormap(['#eff3ff', '#c6dbef', '#9ecae1', '#6baed6', '#3182bd', '#08519c'])
    D.assign(v=dens).plot(column='v', ax=ax, cmap=cm, norm=BoundaryNorm(br, 6), edgecolor='white', linewidth=0.5)
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect(1 / math.cos(math.radians(23.5))); ax.set_axis_off()
    ax.plot(ASTHA.x, ASTHA.y, 'o', ms=9, mfc=RED, mec='white', mew=1.5, zorder=5)
    ax.text(88.0, 26.35, str(yr) + ('  projected' if yr > 2024 else ''), fontsize=30 if yr <= 2024 else 26, weight='bold', color=NAVY, alpha=0.85)
    ax.legend([plt.Rectangle((0, 0), 1, 1, fc=c) for c in cm.colors], ['under 600', '600-900', '900-1,200', '1,200-1,600', '1,600-2,500', 'over 2,500'],
              title='people per km2', loc='lower left', fontsize=8.5, title_fontsize=9, frameon=False)
    bx = fig.add_axes([0.58, 0.16, 0.38, 0.62])
    for d, col in [('Dhaka', NAVY), ('Chittagong', RED), ("Cox's Bazar", TEAL), ('Gazipur', GOLD)]:
        v = np.array(WP['out'][d]) / 1e4
        bx.plot(YP[:j + 1], v[:j + 1], color=col, lw=2.6 if d == 'Chittagong' else 1.8)
        bx.text(YP[j] + 0.2, v[j], f"{SHOW.get(d, d)} {v[j]:.1f} M", color=col, fontsize=10, va='center')
    bx.axvspan(2024.5, 2030.5, color='#f2f2f2', zorder=0); bx.text(2027.5, 0.6, 'projected', ha='center', color=GREY, fontsize=10)
    bx.axvline(2022, color=GREY, ls=':', lw=1); bx.text(2022.1, 17.3, 'census', color=GREY, fontsize=9)
    bx.set_xlim(2015, 2033.5); bx.set_xticks([2015, 2020, 2025, 2030]); bx.set_ylim(0, 18); bx.set_ylabel('people (million)'); bx.set_title('District population', fontsize=12, color=NAVY, loc='left')


YC = list(range(2015, 2051))


def scene_proj(i):
    t = ease(i / (T['proj'][1] - T['proj'][0]) * 1.15)
    n = max(2, int(t * len(YC)))
    header('Next: the projected climate to 2050', 'CMIP6 high-resolution model MRI-AGCM3-2-S (20 km) at the same four cities; eleven-year mean, with the 1995-2014 mean as a dashed line',
           'Open-Meteo Climate API, CMIP6 HighResMIP, one model (MRI-AGCM3-2-S, 20 km); a single model shows one possible future, not a range.\nHot day: daily maximum 35 C or more. Script: gis/video/18_gis_site_story.py')
    for title, k, kb, pos in [('hot days a year (35 C or more)', 0, 0, [0.06, 0.14, 0.40, 0.68]), ('rain a year (mm)', 1, 1, [0.55, 0.14, 0.40, 0.68])]:
        ax = fig.add_axes(pos); ax.set_title(title, fontsize=12, color=NAVY, loc='left')
        allv = []
        for c, col in CITY_COL.items():
            v = roll([CM['out'][c][str(y)][k] for y in YC], 11); allv += list(v)
            ax.plot(YC[:n], v[:n], color=col, lw=2.8 if c == 'Chittagong' else 1.8, label=SHOW.get(c, c))
            ax.axhline(BASE[c][kb], color=col, ls='--', lw=0.9, alpha=0.7)
            if n > 3: ax.text(YC[n - 1] + 0.4, v[n - 1], SHOW.get(c, c), color=col, fontsize=10, va='center')
        lo, hi = min(min(allv), min(BASE[c][kb] for c in CITY_COL)), max(max(allv), max(BASE[c][kb] for c in CITY_COL))
        ax.set_xlim(2015, 2056); ax.set_ylim(lo * 0.9, hi * 1.08)


def scene_end(i):
    header('Where it points', 'Need, people, commerce and buildability together: Chattogram first of 64 districts, South Halishahar first of nine sites',
           'Weights fixed before scoring (need 40, people 25, commerce 20, buildability 15); 10,000 random weight sets tested. Full method: gis/report.\nScript: gis/video/18_gis_site_story.py')
    ax = fig.add_axes([0.02, 0.07, 0.48, 0.80])
    br = np.quantile(D.score, np.linspace(0, 1, 7)); br[-1] += 1e-6
    D.plot(column='score', ax=ax, cmap=ListedColormap(['#eff3ff', '#c6dbef', '#9ecae1', '#6baed6', '#3182bd', '#08519c']), norm=BoundaryNorm(br, 6), edgecolor='white', linewidth=0.5)
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect(1 / math.cos(math.radians(23.5))); ax.set_axis_off()
    ax.plot(ASTHA.x, ASTHA.y, 'o', ms=11, mfc=RED, mec='white', mew=1.8, zorder=5)
    k = min(1, i / (2 * FPS))
    top = D.sort_values('score', ascending=False).head(3)
    lines = [f"{int(r['rank'])}. {SHOW.get(r.district, r.district)}  {r.score:.1f}" for _, r in top.iterrows()]
    fig.text(0.56, 0.74, 'Districts', fontsize=14, weight='bold', color=NAVY, alpha=k)
    for j, l in enumerate(lines): fig.text(0.56, 0.68 - j * 0.05, l, fontsize=14, color=RED if j == 0 else '#222', alpha=k)
    k2 = min(1, max(0, (i - 2 * FPS) / (2 * FPS)))
    s3 = SITES.sort_values('rank').head(3)
    fig.text(0.56, 0.46, 'Sites', fontsize=14, weight='bold', color=NAVY, alpha=k2)
    for j, (_, r) in enumerate(s3.iterrows()):
        fig.text(0.56, 0.40 - j * 0.05, f"{int(r['rank'])}. {r['name'].replace(' (Astha)', '')}  {r.score:.1f}", fontsize=14, color=RED if j == 0 else '#222', alpha=k2)
    k3 = min(1, max(0, (i - 4 * FPS) / (2 * FPS)))
    fig.text(0.56, 0.18, 'Where cyclones strike, people live and the economy\ncan pay for the shelter.', fontsize=13, color='#333', alpha=k3)


SCENES = {'cyc': scene_cyc, 'obs': scene_obs, 'pop': scene_pop, 'proj': scene_proj, 'end': scene_end}


def update(f):
    fig.clf()
    for k, (a, b) in T.items():
        if a <= f < b:
            SCENES[k](f - a)
            fade = min(1, (f - a) / 8, (b - 1 - f) / 8)
            if fade < 1: fig.patches.append(plt.Rectangle((0, 0), 1, 1, transform=fig.transFigure, color='white', alpha=1 - max(0, fade), zorder=100))
            break


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for k, (a, b) in T.items():
            update(a + int((b - a) * 0.85)); fig.savefig(os.path.join(OUT, f'still_{k}.png'), dpi=60)
        print('stills written')
    else:
        render(fig, update, NF, '18_GIS_Site_Story.mp4')
