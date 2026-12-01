"""Fire water and pressure zones: the roof damper tanks are the fire reserve.
Figures from Sustainability Metrics section 14 and Appendix A11: sprinklers 1,900 L/min plus hoses 1,900 L/min = 3,800 L/min;
two hours = 456 m3; four roof damper tanks of 140 m3 = 560 m3 (23% margin); static head from +181 m; a hose outlet needs about
70 m of head (7 bar), so floors below about +111 m (L29) are fed by gravity through pressure-reducing valves and L30 to the roof
by duty and standby booster pumps on the battery-backed essential board."""
import json, os, numpy as np
from common import *
from matplotlib.patches import Rectangle
st=json.load(open(os.path.join(DATA,'stories.json'))); order=st['order']; H=st['H']
z={}; e=0
for s in order: e+=H[s]; z[s]=e
fig=frame('Fire water: the roof tanks that calm the sway also fight the fire','560 m3 of water in the four roof damper tanks feeds sprinklers and hoses for two hours, by gravity where it can',
 'Sustainability Metrics section 14 and Appendix A11 (NFPA 13, 14 and 20; BNBC 2020 Part 4). Pressure = static head from the roof tanks at +181 m (9.81 kPa per m), friction losses ignored here.\nThe damper is detuned while the tanks drain, which is acceptable during a fire; tanks are refilled from the L02 tanks and the city main. Script: 14_fire_water.py.')
ax=fig.add_axes([0.06,0.12,0.36,0.72]); bx=fig.add_axes([0.52,0.50,0.45,0.32]); cx=fig.add_axes([0.52,0.12,0.45,0.27])
zz=np.array([z[s] for s in order]); head=181-zz
N=FPS*36
def update(i):
    f=ease(i/(FPS*10))
    ax.clear(); ax.set_xlim(0,20); ax.set_ylim(0,190); ax.set_xlabel('static pressure at the floor (bar)'); ax.set_ylabel('floor level (m)')
    ax.axhspan(111,181,color='#FDE8E1'); ax.axhspan(0,111,color='#E3F2EF')
    ax.text(10.5,150,'L30 to roof:\nbooster pumps\n(battery-backed)',fontsize=11,color=ORANGE,weight='bold'); ax.text(10.5,60,'L02 to L29:\ngravity through\npressure-reducing valves',fontsize=11,color=TEAL,weight='bold')
    n=max(1,int(len(zz)*f)); ax.plot(head[::-1][:n]*0.0981,zz[::-1][:n],color=NAVY,lw=2.5)
    ax.axvline(7,color=RED,ls='--'); ax.text(7.3,186,'7 bar needed at a hose outlet',color=RED,fontsize=9)
    ax.add_patch(Rectangle((0,181),3,6,fc=BLUE)); ax.text(0.2,172,'4 x 140 m3 roof tanks',fontsize=9,color=BLUE)
    g=ease((i-FPS*10)/(FPS*22)); tmin=120*g; used=3.8*tmin
    bx.clear(); bx.set_xlim(0,125); bx.set_ylim(0,600); bx.set_ylabel('fire water left (m3)'); bx.set_xticks(range(0,121,30)); bx.set_xlabel('minutes of fire')
    tt=np.linspace(0,tmin,100); bx.plot(tt,560-3.8*tt,color=BLUE,lw=3); bx.axhline(560-456,color=RED,ls=':')
    bx.text(2,560-456+12,'left after the 456 m3 two-hour demand: 104 m3 (23% margin on the need)',fontsize=9,color=RED)
    bx.set_title(f'{int(tmin)} min: sprinklers 1,900 + hoses 1,900 = 3,800 L/min, used {used:,.0f} m3',fontsize=11)
    cx.clear(); cx.set_ylim(0,150); cx.set_xticks(range(4)); cx.set_xticklabels(['T1','T2','T3','T4']); cx.set_ylabel('tank (m3)')
    cx.bar(range(4),[140-used/4]*4,color=BLUE); cx.set_title('each roof tank: 140 m3 of damper and fire water',fontsize=10)
render(fig,update,N,'14_Fire_Water.mp4')
