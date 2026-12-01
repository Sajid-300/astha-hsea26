"""Water: demand, supply, treatment and the shelter's drinking water.
Figures from Sustainability Metrics section 11 and Appendix A3 and A13: flats 1,920 residents at 100 L a day after low-flow fixtures
(135 before): 94,600 m3 a year of mains water in the first scheme, 52,600 in the design, with 17,500 m3 of greywater treated at L11
returned to the flats' WCs; rainwater 4,853 m3 a year (10-year daily run, 2015-2024 ERA5) against 25,056 m3 of mall and school
non-drinking use; treatment train first-flush diverter, filters, RO/UV on solar and battery power; shelter: 350 m3 drinking reserve
and 300 m3 rain tank, 114 m3 a day for drinking and cooking and 229 m3 for hygiene; 200 mm storm over three days (120, 60, 20 mm)."""
import os, numpy as np, pandas as pd
from common import *
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
r=np.array([int(x) for x in open(os.path.join(DATA,'rain_daily_2015_2024.txt')).read().split(',')])/10
t=pd.date_range('2015-01-01',periods=len(r)); tank=300.; sup=[]
for p in r:
    tank=min(300,tank+p/1000*2282*0.9); u=min(68.6,tank); tank-=u; sup.append(u)
mon=pd.Series(sup,t).groupby(t.month).sum()/10    # average m3 a month
fig=frame('Water: where it comes from, how it is cleaned, how long it lasts','Three loops cut mains water: low-flow fittings, shower water reused for flushing, rain from the solar canopies',
 'Sustainability Metrics section 11, Appendix A3 and A13. Rain: ERA5 daily 2015-2024. Monthly rain supply is the 10-year average; flats demand and greywater are spread evenly over the year.\nShelter balance: Appendix A3 design storm (200 mm over three days). Script: 13_water.py.')
ax=fig.add_axes([0.05,0.12,0.40,0.70]); bx=fig.add_axes([0.50,0.12,0.47,0.72]); bx.axis('off'); bx.set_xlim(0,10); bx.set_ylim(0,10)
N=FPS*42; S1=FPS*14; S2=FPS*28
def box(x,y,w,h,txt,c,a=1):
    bx.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08',fc=c,ec='#555',alpha=a)); bx.text(x+w/2,y+h/2,txt,ha='center',va='center',fontsize=10)
def arrow(x0,y0,x1,y1,c,a=1): bx.add_patch(FancyArrowPatch((x0,y0),(x1,y1),arrowstyle='-|>',mutation_scale=14,color=c,lw=2,alpha=a))
def update(i):
    ax.clear(); bx.clear(); bx.axis('off'); bx.set_xlim(0,10); bx.set_ylim(0,10)
    if i<S1:
        f=ease(i/(S1*0.8))
        ax.set_title('A year of water for the flats (m3)',fontsize=12)
        ax.bar(0,94600*f,color=GREY,width=0.6); ax.text(0,94600*f+1500,f'{94600*f:,.0f}',ha='center')
        ax.bar(1,52600*f,color=BLUE,width=0.6,label='mains'); ax.bar(1,17500*f,bottom=52600*f,color=TEAL,width=0.6,label='greywater reused')
        ax.text(1,70100*f+1500,f'mains {52600*f:,.0f}',ha='center')
        ax.set_xticks([0,1]); ax.set_xticklabels(['first scheme\n135 L a day','design\n100 L a day']); ax.set_ylim(0,105000); ax.legend(frameon=False,loc='upper right')
        box(0.3,7.6,2.8,1.4,'Showers and basins\n(flats)',LIGHT); arrow(3.2,8.3,4.3,8.3,TEAL,f); box(4.4,7.6,2.6,1.4,'Greywater plant\nat L11',LIGHT,f); arrow(7.1,8.3,8.1,8.3,TEAL,f); box(8.2,7.6,1.7,1.4,'Flats\nWCs',LIGHT,f)
        bx.text(5,6.6,'17,500 m3 a year reused; mains water for the flats -44%',ha='center',fontsize=11,color=NAVY,weight='bold')
        bx.text(5,5.2,'Low-flow fittings: WC 6/3 L, taps 6 L/min, showers 8 L/min',ha='center',fontsize=10)
    elif i<S2:
        f=ease((i-S1)/((S2-S1)*0.8)); m=max(1,int(12*f))
        ax.bar(range(1,m+1),mon.values[:m],color=BLUE); ax.set_xlim(0.4,12.6); ax.set_ylim(0,mon.max()*1.18); ax.set_xticks(range(1,13)); ax.set_xticklabels(list('JFMAMJJASOND'))
        ax.set_title(f'Rain tank supply, average month: {mon.values[:m].sum():,.0f} m3 so far\n(year 4,853 m3 = 19.4% of the 25,056 m3 non-drinking use)',fontsize=11)
        steps=[('2,282 m2 of solar\ncanopy and pergola',GOLD),('first-flush\ndiverter',LIGHT),('filters',LIGHT),('roof damper tanks,\nthen 300 m3 tank L02',LIGHT),('RO/UV plant on\nsolar and battery',LIGHT),('350 m3 drinking\nreserve',LIGHT)]
        for k,(s,c) in enumerate(steps):
            y=8.7-k*1.55; box(2.6,y,4.8,1.1,s,c,1 if f*6>k else 0.25)
            if k<5: arrow(5.0,y,5.0,y-0.42,BLUE,1 if f*6>k+1 else 0.2)
        bx.text(8.0,6.2,'non-drinking:\nmall and school WCs,\ngarden drip,\ngreen wall',fontsize=9.5,color='#333')
        bx.text(8.0,2.0,'drinking:\nshelter, and the\nneighbourhood after\na storm',fontsize=9.5,color='#333')
    else:
        f=ease((i-S2)/((N-S2)*0.8)); d=3*f
        days=np.array([0,1,2,3]); rain=[300,300,194,7]; drink=[350,236,121,7]
        ax.set_title('Full shelter through a 200 mm storm (m3)',fontsize=12); ax.set_xlim(-0.1,3.1); ax.set_ylim(0,380); ax.set_xticks([0,1,2,3]); ax.set_xticklabels(['start','day 1','day 2','day 3'])
        xx=np.linspace(0,d,50); ax.plot(xx,np.interp(xx,days,rain),color=BLUE,lw=3,label='rain tank (hygiene, 229 m3 a day)'); ax.plot(xx,np.interp(xx,days,drink),color=TEAL,lw=3,label='drinking reserve (114 m3 a day)')
        ax.bar([1,2,3],[247*(d>=1),123*(d>=2),41*(d>=3)],color=GOLD,alpha=0.5,width=0.3,label='storm rain caught'); ax.legend(frameon=False,fontsize=9,loc='upper right')
        bx.text(0.2,9.2,'22,883 people, grid down',fontsize=13,weight='bold',color=NAVY)
        bx.text(0.2,8.1,f'Day {d:.1f}',fontsize=12)
        bx.text(0.2,7.2,'15 L per person a day:\n5 L drinking and cooking, 10 L hygiene',fontsize=11)
        bx.text(0.2,5.3,'Storage alone lasts 1.9 days at 15 L.\nThe balance closes with 190 mm of storm rain.\nIn four real cyclones (25-138 mm):\n10.1 to 13.5 L a day, above the 7.5 L survival level.',fontsize=11)
        bx.text(0.2,2.6,'Water sensors: tank levels, chlorine and\nturbidity of the drinking water, on the\nsafety network; rationing starts automatically.',fontsize=10,color='#444')
render(fig,update,N,'13_Water.mp4')
