"""Solar: panels only where the ray-traced sun is strong.
Facade sun: data/facade_zones.csv, column inc0 = annual sun on each 15-degree sector of each tower, ray-traced against the
other three towers (kWh/m2 a year). BIPV goes on the shear-wall pier fronts where the sun is 900 kWh/m2 or more (six piers).
Yields from Sustainability Metrics section 8: roof canopies 176 kWp, 230 MWh; pier BIPV 763 kWp, 604 MWh; mall-wall BIPV 723 kWp,
554 MWh; pergola 39 kWp, 42 MWh (1,430 MWh from 1,701 kWp, 841 kWh per kWp). First scheme: 4,077 kWp for 1,424 MWh (349 kWh per kWp).
Facades facing another tower would yield 160-260 kWh per kWp, bright pier fronts 790, roofs 1,307."""
import os, numpy as np, pandas as pd
from common import *
Z=pd.read_csv(os.path.join(DATA,'facade_zones.csv'))
M=np.array([[Z[(Z.tower==t)&(Z.az==a)].inc0.iloc[0] for a in range(0,360,15)] for t in ['T1','T2','T3','T4']])
fig=frame('Solar: panels only where the sun is strong','Every facade sector was ray-traced against the other towers; panels go where they earn their place',
 'Annual sun on each 15-degree facade sector from the ray-traced design model (Sustainability Metrics section 3). Yields and sizes from section 8; an independent PVGIS-ERA5 check with\nray-traced shading gives totals within 4%. Script: 15_solar.py.')
ax=fig.add_axes([0.06,0.50,0.88,0.32]); bx=fig.add_axes([0.14,0.12,0.36,0.28]); cx=fig.add_axes([0.58,0.12,0.38,0.28])
N=FPS*34
def update(i):
    f=ease(i/(FPS*10))
    ax.clear(); show=np.where(np.arange(24)[None,:]<=24*f,M,np.nan)
    im=ax.imshow(show,aspect='auto',cmap='YlOrRd',vmin=150,vmax=1200)
    ax.set_yticks(range(4)); ax.set_yticklabels(['T1','T2','T3','T4']); ax.set_xticks(range(0,24,2)); ax.set_xticklabels([f'{a} deg' for a in range(0,360,30)],fontsize=9)
    ax.set_title('annual sun on each facade sector (kWh/m2): towers shade each other across the 4.1 m gaps',fontsize=11)
    if i>FPS*10:
        for k,t in enumerate(['T1','T2','T3','T4']):
            for j,a in enumerate(range(0,360,15)):
                z_=Z[(Z.tower==t)&(Z.az==a)].zone.iloc[0]
                if z_=='P' and M[k,j]>=900: ax.text(j,k,'BIPV',ha='center',va='center',fontsize=8,weight='bold',color='white')
                elif M[k,j]<300 and z_!='P': ax.text(j,k,'x',ha='center',va='center',fontsize=9,color='#555')
    g=ease((i-FPS*12)/(FPS*10))
    bx.clear(); names=['roof canopies','pergola','pier fronts','mall walls','facades facing\nanother tower']; vals=[1307,1077,790,766,210]
    cols=[GOLD,GOLD,ORANGE,ORANGE,GREY]; bx.barh(range(5),[v*g for v in vals],color=cols); bx.set_yticks(range(5)); bx.set_yticklabels(names,fontsize=9); bx.invert_yaxis(); bx.set_xlim(0,1450)
    bx.set_title('yield, kWh per kWp a year',fontsize=10)
    if g>0.95:
        for k,v in enumerate(vals): bx.text(v+15,k,('160-260' if k==4 else f'{v:,}'),va='center',fontsize=9)
    h=ease((i-FPS*22)/(FPS*8))
    cx.clear(); cx.bar([0,1],[4077*h,1701*h],color=[GREY,GOLD],width=0.5); cx.set_xticks([0,1]); cx.set_xticklabels(['first scheme','design']); cx.set_ylim(0,4600); cx.set_title('kWp installed for the same energy',fontsize=10)
    if h>0.95: cx.text(0,4170,'4,077 kWp\n1,424 MWh',ha='center',fontsize=9); cx.text(1,1800,'1,701 kWp\n1,430 MWh\n(42% of the panels)',ha='center',fontsize=9)
render(fig,update,N,'15_Solar.mp4')
