"""Noise: road traffic at the tower facades by height, day and night, and what reaches the bedrooms.
Outdoor level: road as a line source, 70 dB(A) by day and 62 dB(A) at night at 10 m (roadside measurements in Halishahar
average 69.7 dB(A)), falling 3 dB per doubling of distance; the podium roof edge screens floors L11-L13 by about 17 dB
(Maekawa at 500 Hz). Indoor results are those of Sustainability Metrics section 6 (composite sound reduction 38 dB on bright and
40 dB on dark sectors; EN 12354-3 with a 2 dB installation allowance). Section is schematic."""
import numpy as np, json, os
from common import *
from matplotlib.patches import Rectangle
st=json.load(open(os.path.join(DATA,'stories.json'))); order=st['order']; H=st['H']
z={}; e=0
for s in order: e+=H[s]; z[s]=e
ROAD_X=-20.0; FACADE_X=0.0
def Lout(level_day, zz, screened):
    d=np.hypot(FACADE_X-ROAD_X, zz)   # slant distance from road to the facade point
    L=level_day-10*np.log10(d/10)
    return L-17 if screened else L
floors=[s for s in order if order.index(s)>=order.index('L11')]
zs=np.array([z[s]-1.6 for s in floors])
fig=frame('Noise: a quiet bedroom 20 m from a busy road','Road noise at every tower floor by day and night, the podium screen, and the levels inside the flats',
 'Outdoor: line source 70 dB(A) by day, 62 at night at 10 m, -3 dB per doubling of distance; the podium edge screens L11-L13 by about 17 dB (Maekawa).\nIndoor levels from Sustainability Metrics section 6 (GRC wall and laminated double glazing, composite 38-40 dB; EN 12354-3). WHO night limit 30 dB(A). Script: 12_noise.py.')
ax=fig.add_axes([0.05,0.15,0.30,0.70]); bx=fig.add_axes([0.66,0.17,0.31,0.60])
clock=fig.text(0.40,0.84,'',fontsize=14,weight='bold',color=NAVY)
N=FPS*30
indoor_day=[('Living room, windows shut',31),('Top-floor bedroom, turbines, vents open',35),('Cooling towers at nearest window (outside)',56)]
indoor_night=[('Bedroom, windows shut',25),('Plain vent open (not used)',50),('Top-floor bedroom, turbine noise, vents shut',10)]
def update(i):
    hour=(8+24*i/N)%24; night= hour>=22 or hour<6; lvl=62 if night else 70
    ax.clear(); ax.set_xlim(-30,30); ax.set_ylim(0,190); ax.set_xlabel('m from the tower facade'); ax.set_ylabel('height (m)')
    ax.add_patch(Rectangle((-22,0),4,1.5,fc='#555')); ax.text(-20,4,'road',ha='center',fontsize=9)
    ax.add_patch(Rectangle((0,0),30,53,fc='#E8EDF2',ec='#999')); ax.add_patch(Rectangle((5,53),25,128,fc='#F4F6F8',ec='#999'))
    for zz,s in zip(zs,floors):
        L=Lout(lvl,zz+0.0,s in('L11','L12','L13'))
        c=plt.cm.RdYlGn_r((L-40)/35); ax.add_patch(Rectangle((5,zz-1.2),1.6,2.4,fc=c,ec='none'))
    for r in (15,30,60,120,180): ax.add_patch(plt.Circle((-20,0),r,fill=False,ls=':',ec=GREY,lw=0.7))
    ax.text(8,170,f'L50 facade {Lout(lvl,zs[-2],False):.0f} dB(A)',fontsize=9); ax.text(8,60,f'L14 facade {Lout(lvl,z["L14"]-1.6,False):.0f} dB(A)',fontsize=9)
    ax.text(8,48,f'L12 behind podium edge {Lout(lvl,z["L12"]-1.6,True):.0f}',fontsize=9)
    clock.set_text(f'{int(hour):02d}:00  {"night" if night else "day"}: road {lvl} dB(A) at 10 m'+('; cooling towers off' if night else ''))
    items=indoor_night if night else indoor_day
    bx.clear(); bx.set_xlim(0,80); bx.set_xlabel('dB(A)')
    names=[a for a,_ in items]; vals=[v for _,v in items]
    cols=[TEAL if v<=30 else (GOLD if v<=45 else ORANGE) for v in vals]
    bx.barh(range(len(items)),vals,color=cols); bx.set_yticks(range(len(items))); bx.set_yticklabels(names,fontsize=10); bx.invert_yaxis()
    for k,v in enumerate(vals): bx.text(v+1,k,f'{v}',va='center',fontsize=11)
    bx.axvline(30,color=RED,ls='--',lw=1); bx.text(30.5,len(items)-0.5,'WHO bedroom\nnight 30',color=RED,fontsize=9)
    bx.axvline(lvl,color=GREY,ls=':'); bx.text(lvl+0.5,-0.6,'outside',color=GREY,fontsize=9)
render(fig,update,N,'12_Noise.mp4')
