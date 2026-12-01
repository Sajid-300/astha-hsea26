"""Shelter air: one full shelter floor (2,543 people) through a day of falling wind, louvres alone and then assist fans.
Method of Sustainability Metrics section 5 and Appendix A4: Q = 0.6 x Cd x A x U x sqrt(dCp) / sqrt(2), Cd 0.6, A 82 m2 free louvre area,
dCp 0.9, 0.6 for internal partitions (about 20 m3/s per m/s of wind); sensible heat 179 kW (people 153, lights and fans 26);
temperature rise = 179 / (1.2 x 1.005 x Q); CO2 = 420 + 2,543 x 0.0052 L/s / Q; assist fans 44 kW in total supply 49 m3/s when the wind gives less."""
import numpy as np
from common import *
from matplotlib.patches import Rectangle, FancyArrow
k=0.6*0.6*82*np.sqrt(0.9)/np.sqrt(2)
def state(U,fans):
    Qw=k*U; Q=max(Qw,49.0) if fans else Qw
    return Qw,Q,179/(1.2*1.005*Q),420+2543*0.0052/Q*1000,Q*1000/2543
for U in (3.1,1.55,0.5): print(U, [round(x,1) for x in state(U,False)])
print('fans', [round(x,1) for x in state(0.5,True)])
hours=np.linspace(0,24,24*4); U=3.1+1.2*np.cos(2*np.pi*(hours-15)/24); U=np.where(hours>14,np.maximum(U-2.6*np.clip((hours-14)/6,0,1),0.4),U)
fig=frame('Air: keeping a full shelter floor breathable','2,543 people on one hall floor: louvres on four sides let the wind through; when the wind drops, the fans take over',
 'Method: Sustainability Metrics section 5 and Appendix A4 (wind-driven flow through 82 m2 of free louvre area, 179 kW of heat, 60 W and 0.0052 L/s of CO2 per person, outdoor CO2 420 ppm).\nWind profile over the day is illustrative; the four marked points are the values in the submitted table. Script: 07_shelter_air.py.')
ax=fig.add_axes([0.03,0.10,0.42,0.75]); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-12,73); ax.set_ylim(-8,69)
bx=fig.add_axes([0.53,0.56,0.44,0.27]); cx=fig.add_axes([0.53,0.14,0.44,0.30])
X,Y=np.meshgrid(np.linspace(0,60.96,60),np.linspace(0,60.96,60))
im=ax.imshow(np.zeros_like(X),extent=(0,60.96,0,60.96),origin='lower',cmap='YlOrRd',vmin=0,vmax=16,zorder=1)
ax.add_patch(Rectangle((0,0),60.96,60.96,fill=False,ec=NAVY,lw=3,ls=(0,(4,2)),zorder=3))
for cx_,cy_ in [(15.93,45.03),(45.03,45.03),(15.93,15.93),(45.03,15.93)]: ax.add_patch(plt.Circle((cx_,cy_),5.5,fc='#ccc',ec='#888',zorder=4))
cb=fig.colorbar(im,ax=ax,fraction=0.04,pad=0.01); cb.set_label('K above outdoors')
arrows=[]; title=fig.text(0.05,0.86,'',fontsize=13,weight='bold',color=NAVY)
fanmark=ax.text(30.5,-5.5,'',ha='center',fontsize=12,weight='bold',color=TEAL)
N=FPS*34
def update(i):
    h=24*i/N; Ui=np.interp(h,hours,U); fans=k*Ui<49
    Qw,Q,dT,co2,lps=state(Ui,fans)
    field=dT*(0.35+0.9*X/60.96)*(1+0.25*np.exp(-((X-30)**2+(Y-30)**2)/300))/1.1
    im.set_data(field)
    for a in arrows: a.remove()
    arrows.clear()
    for yy in (10,25,36,51):
        arrows.append(ax.add_patch(FancyArrow(-10,yy,7*min(Ui,4)/3.1,0,width=1.2,head_width=3,color=BLUE,zorder=5)))
    fanmark.set_text('assist fans ON, 49 m3/s' if fans else 'louvres alone')
    title.set_text(f'{int(h):02d}:00   wind {Ui:.1f} m/s   air {Q:.0f} m3/s   {lps:.1f} L/s per person   +{dT:.1f} K   CO2 {co2:.0f} ppm')
    bx.clear(); bx.set_xlim(0,24); bx.set_ylim(0,16); bx.set_ylabel('K above outdoors'); bx.set_xticks(range(0,25,6))
    hh=hours[hours<=h]; vals=[state(u,k*u<49)[2] for u in U[hours<=h]]; raw=[state(u,False)[2] for u in U[hours<=h]]
    bx.plot(hh,raw,color=GREY,ls=':',label='louvres alone'); bx.plot(hh,vals,color=ORANGE,lw=2.5,label='louvres + assist fans'); bx.axhline(3,color=RED,ls='--',lw=1)
    bx.text(0.3,3.4,'+3 K design limit',color=RED,fontsize=9); bx.legend(loc='upper left',fontsize=9,frameon=False)
    cx.clear(); cx.set_xlim(0,4); cx.set_ylim(0,18); cx.set_xlabel('wind at shelter height (m/s)'); cx.set_ylabel('K above outdoors')
    uu=np.linspace(0.3,4,100); cx.plot(uu,[state(u,False)[2] for u in uu],color=GREY,ls=':'); cx.plot(uu,[state(u,True)[2] for u in uu],color=ORANGE)
    for u0,lab in ((3.1,'mean 3.1: +2.4 K'),(1.55,'half: +4.8 K'),(0.5,'calm: +15 K')): cx.plot(u0,state(u0,False)[2],'o',color=NAVY); cx.text(u0+0.05,state(u0,False)[2]+0.6,lab,fontsize=9)
    cx.plot(0.5,state(0.5,True)[2],'s',color=TEAL); cx.text(0.6,2.0,'with fans: +3 K',fontsize=9,color=TEAL)
    cx.plot(Ui,dT,'o',ms=10,mfc='none',mec=RED,mew=2)
render(fig,update,N,'07_Shelter_Air.mp4')
