"""Decarbonisation potential: carbon of Astha against the first scheme over 50 years, and the further reductions still open.
Figures from Sustainability Metrics sections 1, 9 and 10, updated with the measured reinforcement of the Material Estimation
(+2,056 t CO2e in both schemes):
  structure (A1-A3): first scheme 86,827 + 2,056 = 88,883 t; design 66,403 + 2,056 = 68,459 t
  operational: (demand - on-site sun and wind) x 0.62 t/MWh: first scheme 4,000 t/yr; design 2,681 t/yr
  energy systems: panels 0.6 t/kWp replaced once (year 25); battery 19.6 MWh x 80 kg/kWh, replaced at years 20 and 40; turbines and masts 250 t
  whole life 50 years: 293,775 t against 209,510 t (-29%)
Reductions not claimed in the submitted figures:
  biogas engine 47 MWh/yr x 0.62 x 50 (section 8 counts sun and wind only)
  shorter piles after load tests, 2,456 t (section 10)
  50% slag also in frames, walls and slabs: 25,471 x (0.55/0.72 - 1), subject to trial mixes for C50/C60
  cleaner grid: factor falling linearly from 0.62 to 0.31 t/MWh over 50 years (illustrative scenario)"""
import numpy as np
from common import *

Y = np.arange(0, 51)
GRID = 0.62
def path(struct, systems, ops, events):
    c = np.zeros(len(Y)); c[0] = struct + systems
    for k in range(1, len(Y)):
        c[k] = c[k - 1] + ops + events.get(k, 0)
    return c
pan_b, pan_d, bat, turb = 4077 * 0.6, 1701 * 0.6, 19600 * 0.08, 250
base = path(88883, pan_b, 4000, {25: pan_b})
ops_d = (209510 - 68459 - (2 * pan_d + 3 * bat + turb)) / 50          # 2,681 t/yr, closes on the documented total
des = path(68459, pan_d + bat + turb, ops_d, {20: bat, 25: pan_d, 40: bat})
fac = GRID - (GRID / 2) * Y / 50                                     # illustrative grid scenario
ops_grid = ops_d / GRID * fac
grid = np.zeros(len(Y)); grid[0] = des[0]
for k in range(1, len(Y)):
    grid[k] = grid[k - 1] + ops_grid[k] + {20: bat, 25: pan_d, 40: bat}.get(k, 0)

levers = [('Biogas engine, 47 MWh a year', 47 * GRID * 50),
          ('Shorter piles after load tests', 2456),
          ('50% slag also in frames and walls', 25471 * (1 - 0.55 / 0.72)),
          ('Cleaner grid (illustrative scenario)', des[-1] - grid[-1])]

fig = frame('Decarbonisation potential: 50 years of carbon',
            'Embodied carbon of the structure and energy systems, plus grid electricity, against the first scheme',
            'Sustainability Metrics sections 1, 9 and 10, with reinforcement as measured in the Material Estimation (+2,056 t CO2e in both schemes). Grid 0.62 t CO2/MWh;\n'
            'panels replaced once, battery every 20 years. The cleaner-grid line is an illustrative scenario (0.62 falling to 0.31 t/MWh by year 50), not a claimed figure.\n'
            'Facade, finishes and transport lie outside the boundary. Script: 19_decarbonisation.py.')
ax = fig.add_axes([0.07, 0.15, 0.52, 0.70])
ax.set_xlim(0, 50); ax.set_ylim(0, 310000)
ax.set_xlabel('Years of operation'); ax.set_ylabel('Cumulative t CO2e')
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v/1000:.0f}k'))
ax.grid(axis='y', color='#ddd')
lb, = ax.plot([], [], color=GREY, lw=3, label='First scheme')
ld, = ax.plot([], [], color=TEAL, lw=3, label='Astha as designed')
lg, = ax.plot([], [], color=TEAL, lw=2, ls='--', label='Astha with a cleaner grid (scenario)')
fill = [None]
ax.legend(loc='upper left', frameon=False, fontsize=11)
marks = []
info = fig.text(0.63, 0.86, '', fontsize=11.5, va='top', linespacing=1.6, family='DejaVu Sans Mono')
lab = fig.text(0.63, 0.575, '', fontsize=12, weight='bold', color=NAVY, va='top')
N1, N2 = FPS * 24, FPS * 16
N = N1 + N2
bars = []

def update(i):
    t = ease(i / N1) * 50
    k = int(np.floor(t)); fr = t - k
    xs = np.append(Y[:k + 1], t)
    def at(c): return np.append(c[:k + 1], c[k] + (c[min(k + 1, 50)] - c[k]) * fr)
    lb.set_data(xs, at(base)); ld.set_data(xs, at(des))
    g = ease((i - N1) / (N2 * 0.5))
    if g > 0: lg.set_data(xs, at(des) - (at(des) - at(grid)) * g)
    if fill[0]: fill[0].remove()
    fill[0] = ax.fill_between(xs, at(des), at(base), color=TEAL, alpha=0.12)
    for m in marks: m.remove()
    marks.clear()
    for yr, txt in [(20, 'battery\nreplaced'), (25, 'panels\nreplaced'), (40, 'battery\nreplaced')]:
        if t >= yr: marks.append(ax.annotate(txt, (yr, des[yr]), xytext=(yr, des[yr] - 52000), ha='center', fontsize=9, color='#555',
                                             arrowprops=dict(arrowstyle='-', color='#999', lw=0.8)))
    b, d = at(base)[-1], at(des)[-1]
    info.set_text(f'Year {t:4.1f}\n'
                  f'First scheme      {b:>9,.0f} t\n'
                  f'Astha             {d:>9,.0f} t\n'
                  f'Avoided           {b - d:>9,.0f} t  ({(b - d) / b * 100:.0f}%)\n'
                  f'\nStructure  88,883 to 68,459 t (-23%)\n'
                  f'Grid power  4,000 to 2,681 t a year (-33%)')
    for p in bars: p.remove()
    bars.clear()
    if i >= N1:
        lab.set_text('Further reductions over 50 years,\nnot counted in the 29%')
        tot = 0
        for j, (name, v) in enumerate(levers):
            h = ease((i - N1 - j * FPS * 2) / (FPS * 2))
            y0 = 0.475 - j * 0.075
            bars.append(fig.text(0.63, y0, name, fontsize=11, va='center'))
            r = plt.Rectangle((0.63, y0 - 0.045), 0.22 * h * v / 35000, 0.022, transform=fig.transFigure,
                              color=GOLD if 'scenario' in name else TEAL, alpha=0.85)
            fig.add_artist(r); bars.append(r)
            bars.append(fig.text(0.635 + 0.22 * h * v / 35000, y0 - 0.034, f'{v * h:,.0f} t', fontsize=10, va='center'))
            tot += v * h
        bars.append(fig.text(0.63, 0.10, f'About {tot:,.0f} t more in all: the 50-year\nsaving would rise from 29% to {(b - d + tot) / b * 100:.0f}%',
                             fontsize=11.5, weight='bold', color=NAVY, va='bottom'))

render(fig, update, N, '19_Decarbonisation_Potential.mp4')
