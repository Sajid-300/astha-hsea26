"""Wind turbines: 16 Bergey Excel 15 on the tower cores, what they make and why they stop in a cyclone.
Turbine: rated 15.6 kW at 11 m/s, cut-in 2.5 m/s, rotor 9.6 m (NREL turbine-models library, BergeyExcel15_15.6kW_9.6).
The curve between cut-in and rated is drawn as a cubic (approximate shape). Design yield 246 MWh a year for 16 turbines
(Sustainability Metrics section 8, a model figure with no measured hub-height wind). The script finds the mean wind (Rayleigh
distribution) that this yield implies. Cyclones: ERA5 gusts for the four storms; heads lowered at Signal III, output zero."""
import json, os, numpy as np
from common import *
def P(v): v=np.asarray(v,float); return np.where(v<2.5,0,np.where(v<11,15.6*(v**3-2.5**3)/(11**3-2.5**3),15.6))
vv=np.linspace(0,30,3001)
def aep(vm): pdf=np.pi*vv/(2*vm**2)*np.exp(-np.pi*vv**2/(4*vm**2)); return np.trapezoid(P(vv)*pdf,vv)*8760/1000*16
vm=min(np.linspace(3,9,601),key=lambda m:abs(aep(m)-246)); print('mean wind implied',round(vm,2),'AEP',round(aep(vm),1))
D=json.load(open(os.path.join(DATA,'cyclones.json')))
fig=frame('Wind turbines: a small share, parked before every cyclone','16 turbines of 15.6 kW on the four tower cores; heads lowered at Signal III and the bare masts designed for 80 m/s',
 'Power curve: published cut-in 2.5 m/s and rated 15.6 kW at 11 m/s (NREL turbine-models), cubic in between (approximate). Yield 246 MWh a year is the design model figure; the mean hub-height\nwind it implies is worked out here and must be confirmed by measurement. Cyclone gusts: ERA5. Turbine sound 49.3 dB(A) at 60 m (ICC-SWCC certified). Script: 16_wind_turbines.py.')
ax=fig.add_axes([0.06,0.14,0.38,0.66]); bx=fig.add_axes([0.53,0.48,0.44,0.32]); cx=fig.add_axes([0.50,0.12,0.48,0.26]); cx.axis('off')
N=FPS*32
def update(i):
    f=ease(i/(FPS*9))
    ax.clear(); ax.set_xlim(0,25); ax.set_ylim(0,18); ax.set_xlabel('wind at the hub (m/s)'); ax.set_ylabel('power per turbine (kW)')
    m=vv<=25*f; ax.plot(vv[m],P(vv[m]),color=TEAL,lw=3)
    pdf=np.pi*vv/(2*vm**2)*np.exp(-np.pi*vv**2/(4*vm**2)); ax.fill_between(vv,0,pdf*60,color=BLUE,alpha=0.15*f); ax.text(9,4.2,f'wind distribution for a mean\nof {vm:.1f} m/s (Rayleigh)',fontsize=9,color=BLUE)
    ax.axvspan(24.6/1,25,color='#eee'); ax.set_title('power curve and the wind that gives 246 MWh a year',fontsize=11)
    g=ease((i-FPS*9)/(FPS*12)); n=max(1,int(120*g))
    bx.clear(); bx.set_xlim(0,120); bx.set_ylim(0,100); bx.set_xlabel('hours (5 days around landfall)'); bx.set_ylabel('gust (km/h)')
    for k,(c,col) in enumerate(zip(['Sitrang','Mocha','Hamoon','Remal'],[NAVY,ORANGE,GREY,RED])):
        bx.plot(range(n),D[c]['w'][:n],color=col,lw=1.8,label=c)
    bx.axhspan(0,100,xmin=0,xmax=1,color='#F4F6F8',zorder=0); bx.legend(frameon=False,fontsize=9,ncol=4,loc='upper left')
    bx.set_title('cyclone gusts at the site: heads already lowered (Signal III), turbine output zero',fontsize=10)
    h=ease((i-FPS*21)/(FPS*6))
    cx.clear(); cx.axis('off')
    if h>0: cx.text(0,1,f'16 turbines, 250 kW: 246 MWh a year = {246/1676*100:.0f}% of the on-site supply\ncapacity factor {246/(250*8.76):.0%}; about {246/16:.1f} MWh per turbine\nzero output during a cyclone: the shelter runs on sun and battery\nthe implied mean hub wind, {vm:.1f} m/s, is close to the 4.6 m/s that the 1/7 power law\ngives at roof height from 2.8 m/s at 10 m (section 5); a mast anemometer will confirm it',fontsize=9.5,va='top',alpha=h,linespacing=1.5)
render(fig,update,N,'16_Wind_Turbines.mp4')
