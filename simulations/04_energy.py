"""Energy: a design year hour by hour, demand against sun, wind and biogas.
Annual totals are the Sustainability Metrics figures: demand 6,001 MWh; tower-roof PV 230, BIPV piers 604, mall BIPV 554,
pergola 42, wind 246 MWh (sun and wind 1,676 MWh = 27.9%); biogas 47 MWh (28.7% with it).
Hourly shapes (ASSUMED): solar from the design weather year (data/design_year_hourly.csv: GHI); wind flat at its annual average
(no hub-height wind data); biogas engine on in the evening; demand shaped by end use (cooling with outdoor temperature,
lighting and appliances by time of day, mall during opening hours). Each series is scaled to its annual total."""
import os, numpy as np, pandas as pd
from common import *
y=pd.read_csv(os.path.join(DATA,'design_year_hourly.csv'),index_col=0,parse_dates=True)
hr=y.index.hour.values; T=y['T'].values; ghi=y['ghi'].values; n=len(y)
def sc(x,tot): x=np.clip(x,0,None); return x/x.sum()*tot*1000   # kW each hour; annual sum = tot MWh
res=np.where((hr>=18)&(hr<=23),1.6,np.where((hr>=6)&(hr<9),1.1,np.where(hr<6,0.5,0.8)))
mall_open=((hr>=10)&(hr<22)).astype(float)
dem={'Flats cooling':sc(np.clip(T-24,0,None)*(0.6+0.4*((hr>=18)|(hr<7))),928),
     'Flats lighting, water, lifts, appliances':sc(res,274+56+242+806),
     'Mall HVAC':sc(mall_open*np.clip(T-18,0.5,None),1497),
     'Mall lighting, escalators':sc(mall_open+0.1,771+892),
     'Shelter and school':sc(((hr>=8)&(hr<16)).astype(float)+0.15,535)}
gen={'Solar (roof, piers, mall walls, pergola)':sc(ghi,230+604+554+42),'Wind (16 turbines)':sc(np.ones(n),246),
     'Biogas engine':sc(((hr>=17)&(hr<=23)).astype(float)+0.25*((hr>=12)&(hr<14)),47)}
D=sum(dem.values()); G=sum(gen.values())
print('check', D.sum()/1000, G.sum()/1000, (gen['Solar (roof, piers, mall walls, pergola)']+gen['Wind (16 turbines)']).sum()/D.sum())
fig=frame('Energy: a year of demand and on-site supply','Hour by hour through the design year: what the building uses and what its structure makes',
 'Annual totals from Sustainability Metrics sections 8 and 9 (demand 6,001 MWh; sun and wind 1,676 MWh; biogas 47 MWh). Hourly shapes ASSUMED: solar from the design weather year;\nwind at its annual average (no hub-height wind data); demand shaped by end use and scaled to each annual total. The grid and the battery cover the rest. Script: 04_energy.py.')
ax=fig.add_axes([0.06,0.14,0.60,0.68]); bx=fig.add_axes([0.73,0.14,0.24,0.68])
cols_d=[BLUE,'#90BE6D',ORANGE,'#F4A261',GREY]; cols_g=[GOLD,TEAL,'#6A4C93']
ax.set_ylim(0,1500); ax.set_ylabel('kW'); ax.set_xlabel('hour of the week shown')
bx.set_xlim(-0.6,1.6); bx.set_ylim(0,6500); bx.set_xticks([0,1]); bx.set_xticklabels(['demand','made on site']); bx.set_title('so far this year (MWh)',fontsize=11)
lab=fig.text(0.06,0.865,'',fontsize=12,weight='bold',color=NAVY)
N=FPS*36; W=168
def update(i):
    k=int((n-W)*ease(i/(N*0.92))); sl=slice(k,k+W); x=np.arange(W)
    ax.clear(); ax.set_ylim(0,1500); ax.set_xlim(0,W-1); ax.set_ylabel('kW'); ax.set_xlabel('hours of the week shown')
    ax.stackplot(x,*[v[sl] for v in dem.values()],colors=cols_d,alpha=0.35,labels=list(dem.keys()))
    ax.stackplot(x,*[v[sl] for v in gen.values()],colors=cols_g,alpha=0.95,labels=list(gen.keys()))
    ax.plot(x,D[sl],color=NAVY,lw=1.5); ax.legend(loc='upper left',fontsize=8.5,ncol=2,frameon=False)
    bx.clear(); bx.set_xlim(-0.6,1.6); bx.set_ylim(0,6500); bx.set_xticks([0,1]); bx.set_xticklabels(['demand','made on site']); bx.set_title('so far this year (MWh)',fontsize=11)
    b=0
    for v,c in zip(dem.values(),cols_d): h=v[:k+W].sum()/1000; bx.bar(0,h,bottom=b,color=c,alpha=0.6); b+=h
    b2=0
    for v,c in zip(gen.values(),cols_g): h=v[:k+W].sum()/1000; bx.bar(1,h,bottom=b2,color=c); b2+=h
    sw=(gen['Solar (roof, piers, mall walls, pergola)'][:k+W].sum()+gen['Wind (16 turbines)'][:k+W].sum())/1000
    bx.text(1,b2+120,f'{b2:,.0f}',ha='center',fontsize=10); bx.text(0,b+120,f'{b:,.0f}',ha='center',fontsize=10)
    lab.set_text(f'week of {y.index[k]:%d %B}     sun and wind so far: {sw/b*100:.1f}% of demand (year: 27.9%; 28.7% with biogas)')
render(fig,update,N,'04_Energy_Year.mp4')
