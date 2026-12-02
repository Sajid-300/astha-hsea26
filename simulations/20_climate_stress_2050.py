"""Climate stress test: the submitted design under the climate expected around 2050, four checks.
1 Heat. Warming of 1.23 K: mean temperature at Chattogram, 2041-2050 against 2015-2024, in the CMIP6 HighResMIP model MRI-AGCM3-2-S
  (gis/raw/cmip6_annual_points.json), added to every hour of the design year; flats cooling rerun with the hourly model of 11_heat.py.
2 Shelter. The same warming on the hottest hour of the cyclone months (May, design year); a full hall floor runs 3 K above outdoors with
  the louvre assist fans (Appendix A4). Battery: assist fans at full duty instead of 70% raise the essential load from 197 to 210 kW.
3 Sea level. IPCC AR6 global mean sea-level rise relative to 1995-2014: 2050 SSP5-8.5 0.23 m (likely 0.20-0.29); 2100 SSP2-4.5 0.56 m
  (0.44-0.76) and SSP5-8.5 0.77 m (0.63-1.01). Added to the design wave crest +10.75 m (Appendix A5); L02 beam soffit +11.1 m; first floor +12.0 m.
4 Cyclone wind. Knutson et al. (2020): maximum tropical-cyclone winds about 5% stronger (1-10%) at 2 C of warming. Wind pressure
  scales with the square of speed; sway is linear in load: H/668 (service stiffness) and H/506 (Cf 0.8 sensitivity), limit H/500."""
import os, numpy as np, pandas as pd
from common import *

DT = 1.23
src = open(os.path.join(HERE, '11_heat.py')).read().split('fig=frame')[0]
res = {}
for dt in (0.0, DT):
    ns = {'__name__': 'heat'}
    exec(src.replace("To=y['T'].values", "To=y['T'].values+%r" % dt).replace("print(", "(lambda *a,**k:None)("), ns)
    res[dt] = (ns['e0'].sum(), ns['e1'].sum(), (ns['To'] <= 27).mean())
des_now, des_50 = 928, 928 * res[DT][1] / res[0.0][1]
fs_now, fs_50 = 1611, 1611 * res[DT][0] / res[0.0][0]
fan_now, fan_50 = res[0.0][2] * 100, res[DT][2] * 100
y = pd.read_csv(os.path.join(DATA, 'design_year_hourly.csv'), index_col=0, parse_dates=True)
may_pk = y['T'][y.index.month == 5].max()
hall_now, hall_50 = may_pk + 3, may_pk + DT + 3
bat_now, bat_50 = 16900 / 197, 16900 / (197 - 31 + 44)
sway = [('Service stiffness', 668), ('Cf 0.8 sensitivity', 506)]
print(round(des_50), round(fs_50), round(fan_now), round(fan_50), round(may_pk, 1), round(bat_50, 1),
      [round(h / 1.05 ** 2) for _, h in sway])

fig = frame('Climate stress test: the design in the climate of 2050',
            'Four checks of the submitted design against warmer air, higher seas and stronger cyclones',
            'Warming: CMIP6 MRI-AGCM3-2-S at Chattogram, 2041-2050 against 2015-2024 (+1.2 K), applied to the design year; one climate model only.\nSea level: IPCC AR6 WGI, global mean, relative to 1995-2014; land subsidence and any rise in surge height from stronger cyclones are left to the site surge study.\nCyclone wind: Knutson et al. (2020), +5% (1-10%) at 2 C. Script: 20_climate_stress_2050.py.')
A = fig.add_axes([0.07, 0.58, 0.38, 0.27]); B = fig.add_axes([0.57, 0.575, 0.40, 0.27])
C = fig.add_axes([0.07, 0.15, 0.38, 0.27]); Dx = fig.add_axes([0.57, 0.15, 0.40, 0.27])
SEG = FPS * 9; N = SEG * 4 + FPS * 6

def heat(g):
    A.clear(); A.set_title('1  Heat: cooling the 480 flats (MWh a year)', loc='left', fontsize=12)
    v = [fs_now, fs_50, des_now, des_now + (des_50 - des_now) * g]
    A.bar([0, 1, 2.6, 3.6], [fs_now, fs_now + (fs_50 - fs_now) * g, des_now, v[3]], color=[GREY, GREY, TEAL, TEAL],
          alpha=1, edgecolor='none', width=0.8)
    for x, val in zip([0, 1, 2.6, 3.6], [fs_now, fs_now + (fs_50 - fs_now) * g, des_now, v[3]]):
        A.text(x, val + 40, f'{val:,.0f}', ha='center', fontsize=10)
    A.set_xticks([0, 1, 2.6, 3.6]); A.set_xticklabels(['first scheme\ntoday', '2050', 'design\ntoday', '2050'], fontsize=9)
    A.set_ylim(0, 2200); A.set_yticks([])
    A.text(4.3, 1900, f'Hours cool enough for\nfans alone: {fan_now:.0f}% to {fan_now + (fan_50 - fan_now) * g:.0f}%\n\n'
                      f'Design in 2050: {(des_50 / des_now - 1) * 100 * g:+.0f}%,\nstill {(1 - des_50 / fs_now) * 100:.0f}% below the\nfirst scheme today',
           fontsize=10, va='top')
    A.set_xlim(-0.6, 6.4)

def shelter(g):
    B.clear(); B.set_title('2  Shelter: a full hall floor on the hottest May afternoon', loc='left', fontsize=12)
    B.set_xlim(26, 40); B.set_ylim(-0.6, 2.2); B.set_yticks([1, 0]); B.set_yticklabels(['today', '2050'])
    out50 = may_pk + DT * g
    for yy, o in [(1, may_pk), (0, out50)]:
        B.barh(yy, o - 26, left=26, color='#F4A261', height=0.5)
        B.barh(yy, 3, left=o, color=RED, height=0.5, alpha=0.85)
        B.text(o + 3.2, yy, f'{o + 3:.1f} C in the hall', va='center', fontsize=10)
    B.text(26.2, 1.65, 'orange: outdoor air   red: +3 K inside with the louvre fans', fontsize=9, color='#555')
    B.set_xlabel('C', fontsize=9)
    B.text(26.2, -0.5, f'Battery with the fans at full duty: {bat_now:.0f} h to {bat_now + (bat_50 - bat_now) * g:.0f} h (target 72 h)', fontsize=10,
           color=NAVY, weight='bold')

def sea(g):
    C.clear(); C.set_title('3  Sea level: wave crest against the building (m)', loc='left', fontsize=12)
    C.set_xlim(-0.5, 4.5); C.set_ylim(10.4, 12.4); C.set_xticks(range(4))
    C.set_xticklabels(['today', '2050\nSSP5-8.5', '2100\nSSP2-4.5', '2100\nSSP5-8.5'], fontsize=9)
    C.axhline(12.0, color=NAVY, lw=2); C.text(3.55, 12.03, 'first occupied\nfloor +12.0', fontsize=9, color=NAVY, va='bottom')
    C.axhline(11.1, color=GREY, lw=1.5, ls='--'); C.text(3.55, 11.12, 'L02 beam soffit\n+11.1', fontsize=9, color='#555', va='bottom')
    C.axhline(11.25, color=GOLD, lw=1.2, ls=':'); C.text(-0.45, 11.27, 'designed allowance +0.5 m', fontsize=8.5, color='#9a7b0a')
    cases = [(0, 0, 0), (0.23, 0.20, 0.29), (0.56, 0.44, 0.76), (0.77, 0.63, 1.01)]
    for k, (m, lo, hi) in enumerate(cases):
        h = ease(g * 4 - k)
        if h <= 0: continue
        top = 10.75 + m * h
        C.bar(k, top - 10.4, bottom=10.4, color=BLUE, alpha=0.55, width=0.55)
        if k: C.errorbar(k, top, yerr=[[(m - lo) * h], [(hi - m) * h]], color=NAVY, capsize=4, lw=1)
        C.text(k, 10.5, f'+{top:.2f}', ha='center', fontsize=9, color='white', weight='bold')
    C.set_yticks([])
    if g > 0.95: C.text(1.5, 11.95, 'above +11.25 the L02 beams take deeper wave contact', fontsize=8.5, color='#555', ha='center', va='top')

def wind(g):
    Dx.clear(); Dx.set_title('4  Cyclone wind 5% stronger: sway at the roof', loc='left', fontsize=12)
    Dx.set_xlim(0, 2.6); Dx.set_ylim(-1.15, 1.6); Dx.set_yticks([1, 0]); Dx.set_yticklabels([s for s, _ in sway], fontsize=9)
    Dx.axvline(1.0, color=RED, lw=2); Dx.text(1.02, 1.55, 'limit H/500', color=RED, fontsize=9)
    Dx.set_xlabel('share of the H/500 limit', fontsize=9)
    for yy, (_, h) in zip([1, 0], sway):
        now = 500 / h; f50 = now * 1.05 ** 2
        Dx.barh(yy + 0.17, now, color=GREY, height=0.3); Dx.text(now + 0.03, yy + 0.17, f'H/{h} today', va='center', fontsize=9)
        v = now + (f50 - now) * g
        Dx.barh(yy - 0.17, v, color=TEAL if f50 <= 1 else ORANGE, height=0.3)
        Dx.text(v + 0.03, yy - 0.17, f'H/{500 / v:.0f} in 2050', va='center', fontsize=9)
    if g > 0.9:
        Dx.text(0.02, -1.1, f'The Cf 0.8 case would exceed H/500 by {(500 / 506 * 1.05 ** 2 - 1) * 100:.0f}%: the wind-tunnel test\nlisted in the submission decides it. Strength is not affected.',
                fontsize=9, color='#7a3b12')

summary = fig.text(0.5, 0.468, '', ha='center', va='center', fontsize=11.5, weight='bold', color=NAVY)
def update(i):
    gs = [ease((i - k * SEG) / (SEG * 0.8)) for k in range(4)]
    heat(gs[0]); shelter(gs[1]); sea(gs[2]); wind(gs[3])
    if i > SEG * 4:
        summary.set_text('Holds in 2050: flats cooling, shelter battery, first floor dry to 2100.   To confirm: hall heat on still, sunny days; sway in the wind tunnel.')
render(fig, update, N, '20_Climate_Stress_2050.mp4')
