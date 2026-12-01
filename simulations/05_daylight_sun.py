"""Daylight and sun: which facade sectors of the four towers see the sun through a day, and the window rule they follow.
Facade zones and VSC: data/facade_zones.csv (ray-traced design model; P pier, D dark VSC < 15%, M 15-30%, B/H bright).
Sun position: NOAA solar position equations for 22.33N 91.80E. A sector is sunlit when it faces the sun and the
plan ray toward the sun clears the other three towers (radius 12.5 m, centres as in the design model)."""
import os, numpy as np, pandas as pd
from common import *
from matplotlib.patches import Wedge, Circle, Rectangle
Z=pd.read_csv(os.path.join(DATA,'facade_zones.csv'))
TOW={'T1':(15.93,45.03),'T2':(45.03,45.03),'T3':(15.93,15.93),'T4':(45.03,15.93)}; Rt=12.5
ZC={'P':'#555555','D':'#9DB4C0','M':'#E9C46A','B':'#F4A261','H':'#E76F51'}
def sunpos(doy,hour,lat=22.33,lon=91.80,tz=6):
    g=2*np.pi/365*(doy-1+(hour-12)/24)
    eot=229.18*(0.000075+0.001868*np.cos(g)-0.032077*np.sin(g)-0.014615*np.cos(2*g)-0.040849*np.sin(2*g))
    dec=0.006918-0.399912*np.cos(g)+0.070257*np.sin(g)-0.006758*np.cos(2*g)+0.000907*np.sin(2*g)-0.002697*np.cos(3*g)+0.00148*np.sin(3*g)
    tst=hour*60+eot+4*lon-60*tz; ha=np.radians(tst/4-180); la=np.radians(lat)
    cz=np.sin(la)*np.sin(dec)+np.cos(la)*np.cos(dec)*np.cos(ha); zen=np.arccos(np.clip(cz,-1,1))
    az=np.degrees(np.arctan2(np.sin(ha),np.cos(ha)*np.sin(la)-np.tan(dec)*np.cos(la)))+180
    return 90-np.degrees(zen), az%360
def lit(t,az_sec,saz):
    if np.cos(np.radians(az_sec-saz))<=0.05: return False
    cx,cy=TOW[t]; px=cx+Rt*np.sin(np.radians(az_sec)); py=cy+Rt*np.cos(np.radians(az_sec))
    dx,dy=np.sin(np.radians(saz)),np.cos(np.radians(saz))
    for k,(ox,oy) in TOW.items():
        if k==t: continue
        fx,fy=px-ox,py-oy; b=fx*dx+fy*dy; c=fx*fx+fy*fy-Rt*Rt
        if b*b-c>0 and -b+np.sqrt(b*b-c)>0: return False
    return True
fig=frame('Daylight and sun: a window rule for every sector','Each tower facade is split into 24 sectors; daylight decides the window, the room and the shading',
 'Zones from the ray-traced design model (Sustainability Metrics section 3). Sun: NOAA solar equations for the site. Plan check at mid height: a sector is lit when it faces the sun and no other\ntower stands in the way. Daylight factor of living rooms 2.4-2.5% on bright sectors (target 2%); a living room on a dark sector would get 0.5-0.8%. Script: 05_daylight_sun.py.')
ax=fig.add_axes([0.03,0.09,0.50,0.78]); ax.set_aspect('equal'); ax.set_xlim(-12,73); ax.set_ylim(-8,72); ax.axis('off')
ax.add_patch(Rectangle((0,0),60.96,60.96,fc='#EEF1F4',ec='#bbb'))
wed={}
for _,r in Z.iterrows():
    cx,cy=TOW[r.tower]; a0=90-r.az-7.5
    w=Wedge((cx,cy),Rt+2.2,a0,a0+15,width=2.2,fc=ZC[r.zone],ec='white',lw=0.6); ax.add_patch(w); wed[(r.tower,int(r.az))]=w
for k,(cx,cy) in TOW.items():
    ax.add_patch(Circle((cx,cy),Rt,fc='white',ec='#888')); ax.text(cx,cy,k,ha='center',va='center',fontsize=14,weight='bold',color=NAVY)
ax.annotate('N',xy=(68,68),xytext=(68,60),ha='center',arrowprops=dict(arrowstyle='->',lw=1.5),fontsize=12)
sun=ax.plot([],[],'o',ms=22,color='#FFB703',mec='#FB8500')[0]; ray=ax.plot([],[],color='#FB8500',lw=1,ls='--')[0]
clock=fig.text(0.05,0.86,'',fontsize=13,weight='bold',color=NAVY)
lg=fig.add_axes([0.56,0.50,0.42,0.36]); lg.axis('off')
rows=[('P','pier, no window','-','-'),('D','VSC below 15%, faces a tower','0.9 x 1.2 m','kitchen, bath, store'),('M','VSC 15-30%','1.2 x 2.0 m + ledge','bedrooms'),
      ('B','VSC 30% or more','1.2 x 2.0 m + ledge + fins','living rooms, bedrooms'),('H','bright and over 1,000 kWh/m2 of sun','as B, 600 mm fins','living rooms, bedrooms')]
for j,(z_,a,b,c) in enumerate(rows):
    yy=0.9-j*0.19; lg.add_patch(Rectangle((0,yy-0.06),0.06,0.12,fc=ZC[z_],transform=lg.transAxes))
    lg.text(0.09,yy,f'{z_}: {a}',fontsize=11,va='center',transform=lg.transAxes,weight='bold')
    lg.text(0.09,yy-0.075,f'window {b};  {c}',fontsize=10,va='center',transform=lg.transAxes,color='#444')
st=fig.add_axes([0.56,0.10,0.42,0.33]); st.axis('off')
txt=st.text(0,0.95,'',fontsize=11.5,va='top',transform=st.transAxes)
days=[(172,'21 June'),(355,'21 December')]
N=FPS*32
def update(i):
    half=N//2; d,dn=days[0] if i<half else days[1]; f=(i%half)/half; hour=5.5+13*f
    el,saz=sunpos(d,hour)
    n_lit=0
    for (t,a),w in wed.items():
        z_=Z[(Z.tower==t)&(Z.az==a)].zone.iloc[0]
        on=el>0 and z_!='P' and lit(t,a,saz)
        w.set_alpha(1.0 if on else 0.35); w.set_edgecolor('#FB8500' if on else 'white'); w.set_linewidth(1.6 if on else 0.6); n_lit+=on
    if el>0:
        sx=30.5+40*np.sin(np.radians(saz)); sy=30.5+40*np.cos(np.radians(saz)); sun.set_data([sx],[sy]); ray.set_data([30.5,sx],[30.5,sy])
    else: sun.set_data([],[]); ray.set_data([],[])
    clock.set_text(f'{dn}, {int(hour):02d}:{int((hour%1)*60):02d}   sun {max(el,0):.0f} deg high, from {saz:.0f} deg')
    txt.set_text(f'Sunlit window sectors now: {n_lit} of 72\n\nPer tower: 6 piers, 7 dark sectors facing\nanother tower 4.1 m away, 11 bright or mid.\nGlass per tower floor 138 to 74 m2;\nledges and fins cut sun on the glass 41-46%;\nsolar heat through the tower glass -71%.')
render(fig,update,N,'05_Daylight_and_Sun.mp4')
