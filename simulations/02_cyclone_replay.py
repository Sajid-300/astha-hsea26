"""Cyclone replay: shelter battery and rain tank through four real cyclones, hour by hour.
Weather: Open-Meteo Historical Weather API (ERA5), 22.30N 91.78E (data/cyclones.json).
Model as in replay.py: shelter full for 72 h from 24 h before the peak gust; 197 kW essential load;
19.6 MWh battery (16.9 MWh delivered); 1,701 kWp PV at 0.475 kWh per kWp per kWh/m2 of sun; turbines parked;
300 m3 rain tank fed by 2,282 m2 of canopy (runoff 0.9), 229 m3 a day for hygiene."""
import json, os, numpy as np
from common import *
D=json.load(open(os.path.join(DATA,'cyclones.json')))
KWP,F,LOAD,CAP,ROOF,RC,HYG=1701,0.475,197,16900,2282,0.9,229
EV=[('Sitrang','Oct 2022'),('Mocha','May 2023'),('Hamoon','Oct 2023'),('Remal','May 2024')]
R={}
for k,_ in EV:
    h=D[k]; ig=int(np.argmax(h['w'])); a=max(0,ig-24); b=a+72
    E=CAP; tank=300; soc=[]; tk=[]; pv=[]
    for i in range(a,b):
        p=KWP*h['g'][i]/1000*F; E=min(CAP,E-LOAD+p); tank+=h['p'][i]/1000*ROOF*RC; u=HYG/24
        tank=max(0,tank-u); tank=min(tank,300)
        soc.append(E/CAP*100); tk.append(tank); pv.append(p)
    R[k]=dict(soc=np.array(soc),tank=np.array(tk),pv=np.array(pv),gust=np.array(h['w'][a:b])/3.6,rain=np.array(h['p'][a:b]))
fig=frame('Cyclone replay: the shelter islands on sun and battery','Four real cyclones replayed hour by hour, shelter full (22,883 people) for 72 hours, grid off, no diesel',
 'Weather: ERA5 reanalysis via Open-Meteo for the site. Load 197 kW (lights, fans, pumps, lifts, medical post); battery 19.6 MWh (16.9 MWh delivered); 1,701 kWp of solar; wind turbines parked.\nRain tank 300 m3 refilled from 2,282 m2 of canopy; hygiene water drawn at 229 m3 a day. Script: 02_cyclone_replay.py (same model as replay.py on GitHub).')
axs=[fig.add_axes([0.06+0.235*j,0.47,0.20,0.36]) for j in range(4)]
bxs=[fig.add_axes([0.06+0.235*j,0.15,0.20,0.24]) for j in range(4)]
hrs=np.arange(72); objs=[]
for j,(k,when) in enumerate(EV):
    ax=axs[j]; bx=bxs[j]; r=R[k]
    ax.set_xlim(0,72); ax.set_ylim(0,105); ax.set_title(f'{k}, {when}',fontsize=12,color=NAVY)
    ax.axhline(45,color=RED,ls=':',lw=1); ax.text(71,47,'45%',ha='right',fontsize=9,color=RED); ax.set_xticks([0,24,48,72]); ax.set_xticklabels([]) 
    if j==0: ax.set_ylabel('battery charge (%)')
    else: ax.set_yticklabels([])
    bx.set_xlim(0,72); bx.set_ylim(0,310); bx.set_xticks([0,24,48,72]); bx.set_xlabel('hours in the shelter')
    if j==0: bx.set_ylabel('rain tank (m3)')
    else: bx.set_yticklabels([])
    l1,=ax.plot([],[],color=NAVY,lw=2.5); f1=ax.fill_between([],[],color=GOLD)
    l2,=bx.plot([],[],color=BLUE,lw=2.5)
    gl=ax.text(36,8,'',ha='center',fontsize=10,color='#333')
    objs.append((l1,l2,gl))
fig.text(0.06,0.865,'line: battery charge   gold: solar output (scaled)   red: 45%, the lowest charge reached in any storm',fontsize=10,color='#444')
N=FPS*30
pvax=[a.twinx() for a in axs]
for j,a in enumerate(pvax):
    a.set_ylim(0,2500); a.set_yticks([]); a.spines['right'].set_visible(False)
def update(i):
    n=max(1,int(72*ease(i/(N*0.85))))
    for j,(k,_) in enumerate(EV):
        r=R[k]; l1,l2,gl=objs[j]
        l1.set_data(hrs[:n],r['soc'][:n]); l2.set_data(hrs[:n],r['tank'][:n])
        for c in list(pvax[j].collections): c.remove()
        pvax[j].fill_between(hrs[:n],0,r['pv'][:n],color=GOLD,alpha=0.5,lw=0)
        gl.set_text(f'gust now {r["gust"][min(n,71)]*3.6:.0f} km/h,  lowest {r["soc"][:n].min():.0f}%')
render(fig,update,N,'02_Cyclone_Replay.mp4')
