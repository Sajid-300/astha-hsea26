"""Static figures for the StoryMap and the PDF report (300 dpi PNG in out/figures/)."""
import json, os
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
L = os.path.join(HERE, 'out', 'layers'); F = os.path.join(HERE, 'out', 'figures'); os.makedirs(F, exist_ok=True)
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Times New Roman', 'Liberation Serif', 'DejaVu Serif'], 'font.size': 10,
                     'axes.edgecolor': '#999999', 'axes.labelcolor': '#333333', 'xtick.color': '#555555', 'ytick.color': '#555555'})
BLUES = ['#eff3ff', '#c6dbef', '#9ecae1', '#6baed6', '#3182bd', '#08519c']
INK, MUTED, RED = '#222222', '#666666', '#d7301f'

d = gpd.read_file(os.path.join(L, 'districts_scored.geojson')).to_crs(32646)
s = gpd.read_file(os.path.join(L, 'candidate_sites.geojson')).to_crs(32646)
tr = gpd.read_file(os.path.join(L, 'cyclone_tracks_64kt.geojson')).to_crs(32646)
bay = gpd.read_file(os.path.join(L, 'bay_shoreline.geojson')).to_crs(32646)
cat = gpd.read_file(os.path.join(L, 'site_catchments.geojson')).to_crs(32646)
inf = gpd.read_file(os.path.join(L, 'strategic_infrastructure.geojson')).to_crs(32646)
S1 = json.load(open(os.path.join(HERE, 'out', 'stage1_summary.json')))
S2 = json.load(open(os.path.join(HERE, 'out', 'stage2_summary.json')))
astha = s[s['id'] == 'S1']


def choropleth(ax, col, title, k=6):
    q = np.quantile(d[col], np.linspace(0, 1, k + 1)); q[-1] += 1e-6
    cmap = ListedColormap(BLUES[:k]); norm = BoundaryNorm(q, k)
    d.plot(column=col, ax=ax, cmap=cmap, norm=norm, edgecolor='white', linewidth=0.4)
    ax.set_title(title, fontsize=11, color=INK); ax.set_axis_off()
    return q


def wind_col(w):
    return '#f16913' if w < 90 else '#d94801' if w < 110 else '#8c2d04'


# Figure 1: district score with cyclone tracks
fig, ax = plt.subplots(figsize=(6.6, 7.6))
q = choropleth(ax, 'score', '')
xmin, ymin, xmax, ymax = d.total_bounds
for _, r in tr.iterrows():
    x, y = r.geometry.xy; ax.plot(x, y, color=wind_col(r.wind_kt), lw=1.3, alpha=0.9, solid_capstyle='round')
ax.set_xlim(xmin - 60e3, xmax + 40e3); ax.set_ylim(ymin - 80e3, ymax + 20e3)
top = d.sort_values('score', ascending=False).head(5)
for _, r in top.iterrows():
    p = r.geometry.representative_point(); ax.annotate(f"{int(r['rank'])}. {r['name']}", (p.x, p.y), fontsize=8.5, color=INK, ha='center',
                                                        bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.8))
astha.plot(ax=ax, color=RED, markersize=40, edgecolor='white', linewidth=1.2, zorder=5)
h = [plt.Rectangle((0, 0), 1, 1, fc=c, ec='none') for c in BLUES]
lab = [f'{q[i]:.0f}-{q[i+1]:.0f}' for i in range(6)]
l1 = ax.legend(h, lab, title='District score', loc='lower left', fontsize=8, title_fontsize=9, frameon=False)
ax.add_artist(l1)
ax.legend([Line2D([], [], color='#f16913', lw=2), Line2D([], [], color='#d94801', lw=2), Line2D([], [], color='#8c2d04', lw=2),
           Line2D([], [], marker='o', ls='', mfc=RED, mec='white', ms=8)],
          ['64-89 kt', '90-109 kt', '110 kt and over', 'Astha, South Halishahar'], title='Cyclone tracks 1970-2024',
          loc='lower right', fontsize=8, title_fontsize=9, frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(F, 'fig1_district_score.png'), dpi=300); plt.close(fig)

# Figure 2: the four groups
fig, axs = plt.subplots(1, 4, figsize=(10, 3.6))
for ax, (col, t) in zip(axs, [('grp_need', 'Need (40%)'), ('grp_people', 'People (25%)'), ('grp_commerce', 'Commerce (20%)'), ('grp_build', 'Buildability (15%)')]):
    choropleth(ax, col, t)
    ch = d[d.district == 'Chittagong']; ch.boundary.plot(ax=ax, color=RED, lw=1.2)
fig.text(0.5, 0.02, 'Darker is better for the site. Chattogram outlined in red. Six classes by quantile.', ha='center', fontsize=9, color=MUTED)
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(os.path.join(F, 'fig2_groups.png'), dpi=300); plt.close(fig)

# Figure 3: sensitivity, share of runs ranked first
mc = S1['monte_carlo']
sets = [('Weights near ours,\nall 64 districts', mc['perturbed (Dirichlet, alpha = 20 x base weight)']['first_place_share']),
        ('Any weights,\nall 64 districts', mc['random (flat Dirichlet)']['first_place_share']),
        ('Weights near ours,\n19 coastal districts', mc['within coastal zone (19 districts)']['perturbed']['first_place_share']),
        ('Any weights,\n19 coastal districts', mc['within coastal zone (19 districts)']['random']['first_place_share'])]
fig, ax = plt.subplots(figsize=(7.2, 3.4))
names = ['Chittagong', 'Dhaka', "Cox's Bazar", 'Khulna', 'Bhola', 'Bagerhat']
SHOWN = {'Chittagong': 'Chattogram'}
cols = {'Chittagong': '#08519c', 'Dhaka': '#9ecae1', "Cox's Bazar": '#6baed6', 'Khulna': '#c6dbef', 'Bhola': '#deebf7', 'Bagerhat': '#eff3ff', 'Other': '#e0e0e0'}
for i, (lab, sh) in enumerate(sets):
    left = 0
    for n in names + ['Other']:
        v = sh.get(n, 0) if n != 'Other' else max(0, 1 - sum(sh.get(k, 0) for k in names))
        if v <= 0: continue
        ax.barh(i, v, left=left, color=cols[n], edgecolor='white', linewidth=2, height=0.62)
        if v >= 0.08: ax.text(left + v / 2, i, f"{SHOWN.get(n, n)}\n{v*100:.0f}%", ha='center', va='center', fontsize=7.5, color='white' if n == 'Chittagong' else INK)
        left += v
ax.set_yticks(range(len(sets))); ax.set_yticklabels([s_[0] for s_ in sets], fontsize=8.5); ax.invert_yaxis()
ax.set_xlim(0, 1); ax.set_xticks([0, .25, .5, .75, 1]); ax.set_xticklabels(['0', '25%', '50%', '75%', '100%'])
ax.set_xlabel('Share of 10,000 weight sets in which the district ranks first', fontsize=9)
for sp_ in ['top', 'right', 'left']: ax.spines[sp_].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(F, 'fig3_sensitivity.png'), dpi=300); plt.close(fig)

# Figure 4: Chattogram coast, sites and catchments
ch = s[s.district == 'Chittagong']
fig, ax = plt.subplots(figsize=(6.4, 7.4))
xmin, ymin, xmax, ymax = ch.total_bounds; pad = 9e3
d.plot(ax=ax, color='#f4f4f2', edgecolor='#cccccc', lw=0.6)
cw = cat[cat.part.str.startswith('walk')]; cs = cat[~cat.part.str.startswith('walk')]
cw = cw[cw.id.isin(ch.id)]; cs = cs[cs.id.isin(ch.id)]
cw.plot(ax=ax, facecolor='#9ecae1', alpha=0.25, edgecolor='#3182bd', lw=0.6)
cs.plot(ax=ax, facecolor='#3182bd', alpha=0.45, edgecolor='none')
bay.plot(ax=ax, color='#1f78b4', lw=1.4)
ii = inf.cx[xmin - pad:xmax + pad, ymin - pad:ymax + pad]
ii.plot(ax=ax, marker='s', color='#33a02c', markersize=22, edgecolor='white', lw=0.8, zorder=4)
for _, r in ch.iterrows():
    a = r['id'] == 'S1'
    ax.scatter(r.geometry.x, r.geometry.y, s=70 if a else 34, color=RED if a else INK, edgecolor='white', lw=1.2, zorder=6)
    ax.annotate(f"{int(r['rank'])}. {r['name'].replace(' (Astha)', '')}  {r.score:.0f}", (r.geometry.x, r.geometry.y), xytext=(7, 3), textcoords='offset points',
                fontsize=8.5, color=RED if a else INK, fontweight='bold' if a else 'normal', zorder=7,
                bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.8))
ax.set_xlim(xmin - pad, xmax + pad); ax.set_ylim(ymin - pad, ymax + pad); ax.set_axis_off()
ax.legend([plt.Rectangle((0, 0), 1, 1, fc='#9ecae1', alpha=0.4), plt.Rectangle((0, 0), 1, 1, fc='#3182bd', alpha=0.6),
           Line2D([], [], color='#1f78b4'), Line2D([], [], marker='s', ls='', mfc='#33a02c', mec='white', ms=7)],
          ['2 km walk-in catchment', 'part within 3 km of the Bay', 'Bay shoreline', 'port, EPZ, economic zone'],
          loc='lower left', fontsize=8, frameon=True, framealpha=0.9, edgecolor='none')
x0 = xmax + pad - 12e3; y0 = ymin - pad + 3e3
ax.plot([x0, x0 + 10e3], [y0, y0], color=INK, lw=2); ax.text(x0 + 5e3, y0 + 900, '10 km', ha='center', fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(F, 'fig4_sites_chattogram.png'), dpi=300); plt.close(fig)

# Figure 5: site scores by group
r2 = pd.DataFrame(S2['ranking'])
w = S2['weights']; g = S2['groups']
share = {k: sum(w[x] for x in v) for k, v in g.items()}
fig, ax = plt.subplots(figsize=(7.2, 3.6))
cl = {'need': '#08519c', 'commerce': '#6baed6', 'build': '#c6dbef'}
nm = {'need': 'Need', 'commerce': 'Commerce', 'build': 'Buildability'}
for i, r in r2.iterrows():
    left = 0
    for k in ['need', 'commerce', 'build']:
        v = r['grp_' + k] * share[k]
        ax.barh(i, v, left=left, color=cl[k], edgecolor='white', linewidth=2, height=0.62, label=nm[k] if i == 0 else None)
        left += v
    ax.text(left + 0.8, i, f"{r.score:.1f}", va='center', fontsize=8.5, color=RED if r['id'] == 'S1' else INK, fontweight='bold' if r['id'] == 'S1' else 'normal')
ax.set_yticks(range(len(r2))); ax.set_yticklabels(r2.name, fontsize=8.5); ax.invert_yaxis()
for t in ax.get_yticklabels():
    if 'Astha' in t.get_text(): t.set_color(RED); t.set_fontweight('bold')
ax.set_xlim(0, 100); ax.set_xlabel('Site score (out of 100), split by group', fontsize=9)
for sp_ in ['top', 'right', 'left']: ax.spines[sp_].set_visible(False)
ax.legend(loc='lower right', fontsize=8, frameon=False, ncol=3)
fig.tight_layout(); fig.savefig(os.path.join(F, 'fig5_site_scores.png'), dpi=300); plt.close(fig)
print(sorted(os.listdir(F)))
