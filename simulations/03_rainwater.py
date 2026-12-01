"""Rainwater harvesting: ten years (2015-2024) of daily rain through the 300 m3 rain tank.
Rain: ERA5 daily precipitation via Open-Meteo (data/rain_daily_2015_2024.txt, 0.1 mm units).
Catchment 2,282 m2 of PV canopy and pergola, runoff 0.9; draw up to 68.6 m3 a day (mall, school, gardens);
demand 25,056 m3 a year. Result: about 4,853 m3 a year, 19.4% of that demand."""
import os, numpy as np, pandas as pd
from common import *
r=np.array([int(x) for x in open(os.path.join(DATA,'rain_daily_2015_2024.txt')).read().split(',')])/10
t=pd.date_range('2015-01-01',periods=len(r))
tank=300.; lev=[]; sup=[]; ovf=[]
for p in r:
    inflow=p/1000*2282*0.9; tank+=inflow; o=max(0,tank-300); tank=min(tank,300)
    u=min(68.6,tank); tank-=u; lev.append(tank); sup.append(u); ovf.append(o)
lev=np.array(lev); sup=np.array(sup); cs=np.cumsum(sup)
yr=pd.Series(sup,t).groupby(t.year).sum(); ry=pd.Series(r,t).groupby(t.year).sum()
fig=frame('Rainwater: ten real years through the rain tank','Daily rain on the 2,282 m2 of solar canopy fills a 300 m3 tank that serves the mall, school and gardens',
 'Rain: ERA5 daily precipitation (Open-Meteo) for the site, 2015-2024. Runoff 0.9; draw up to 68.6 m3 a day; non-drinking demand 25,056 m3 a year. Script: 03_rainwater.py; same result as replay.py on GitHub.')
ax=fig.add_axes([0.06,0.52,0.62,0.32]); bx=fig.add_axes([0.06,0.12,0.62,0.32]); cx=fig.add_axes([0.75,0.12,0.22,0.72])
ax.set_xlim(t[0],t[-1]); ax.set_ylim(0,220); ax.set_ylabel('rain (mm a day)')
bx.set_xlim(t[0],t[-1]); bx.set_ylim(0,320); bx.set_ylabel('tank (m3)'); bx.axhline(300,color=GREY,ls=':')
cx.set_xlim(2014.4,2024.6); cx.set_xticks([2015,2018,2021,2024]); cx.set_ylim(0,7000); cx.set_title('water supplied a year (m3)',fontsize=11)
cx.axhline(4853,color=NAVY,ls='--',lw=1); cx.text(2014.5,5050,'average 4,853',fontsize=10,color=NAVY)
la,=ax.plot([],[],color=TEAL,lw=0.8); lb,=bx.plot([],[],color=BLUE,lw=0.9)
cnt=fig.text(0.06,0.865,'',fontsize=12,color=NAVY,weight='bold')
bars=cx.bar(yr.index,np.zeros(10),color=BLUE,width=0.7)
N=FPS*34
def update(i):
    n=max(2,int(len(r)*ease(i/(N*0.9))))
    la.set_data(t[:n],r[:n]); lb.set_data(t[:n],lev[:n])
    cur=t[n-1].year
    for b,(y,v) in zip(bars,yr.items()):
        b.set_height(v if y<cur else (sup[(t.year==y)&(np.arange(len(r))<n)].sum() if y==cur else 0))
    cnt.set_text(f'{t[n-1]:%d %b %Y}    supplied so far {cs[n-1]:,.0f} m3    average {cs[n-1]/(n/365.25):,.0f} m3 a year = {cs[n-1]/(n/365.25)/25056*100:.1f}% of the demand')
render(fig,update,N,'03_Rainwater_Harvesting.mp4')
