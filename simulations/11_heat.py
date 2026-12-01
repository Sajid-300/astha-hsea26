"""Heat: cooling a typical tower floor of flats through the hottest week, first scheme against the design.
Model (the hourly model used for the Sustainability Metrics, section 4): typical tower floor of three flats (438 m2, 70% air-conditioned),
glass and opaque wall conduction, infiltration with latent load, internal gains, solar gain through the glass from the ray-traced facade.
First scheme: 55% glass, SHGC 0.40, setpoint 25 C, COP 3.5. Design: 74 m2 of glass behind ledges and fins, SHGC 0.27, opaque U 0.45,
setpoint 27 C with ceiling fans, COP 4.5. Model ratio design/first scheme = 0.576, which gives 928 against 1,611 MWh a year for all flats (-42%).
Weather: design year from Chattogram monthly normals (data/design_year_hourly.csv)."""
import os, numpy as np, pandas as pd
from common import *
y=pd.read_csv(os.path.join(DATA,'design_year_hourly.csv'),index_col=0,parse_dates=True)
To=y['T'].values; RH=y['RH'].values; hr=y.index.hour.values; mo=y.index.month.values
def w(T,rh): ps=0.61094*np.exp(17.625*T/(T+243.04)); return 0.622*rh/100*ps/(101.325-rh/100*ps)
on=((hr>=17)|(hr<7))|((hr>=7)&(hr<17)&(np.arange(len(hr))%2==0)); on&=(mo>=3)&(mo<=11)|(To>27)
def cool(Ts,sg_floor,Uwin,Awin,cop,fan_W,Uop):
    Ac=438*0.7; Vol=Ac*2.95; UA=Uwin*Awin+Uop*(251-Awin)*0.7
    cond=UA*(To-Ts)/1000; inf=0.5*Vol/3600*1.2*(1.006*(To-Ts)+2500*np.maximum(w(To,RH)-w(Ts,55),0))
    internal=(12*0.12+Ac*6/1000); solar=sg_floor/(8760*0.5)*np.where((hr>=7)&(hr<19),1.6,0.4)
    q=np.clip(cond+inf+internal+solar*0.6,0,None)*on
    return q/cop+fan_W/1000*on, q
SG_CUR=5658952/160; SG_DES=1617802/160          # kWh a year of solar gain through the glass per tower floor (ray-traced)
e0,q0=cool(25,SG_CUR,2.8,251*0.55*0.7,3.5,0,0.9); e1,q1=cool(27,SG_DES,1.8,74.09*0.7,4.5,3*4*30,0.45)
r=e1.sum()/e0.sum(); print('ratio',round(r,3),'-> design',round(1611*r))
print('hours <=27C all',round((To<=27).mean()*100),'night',round((To[(hr>=19)|(hr<7)]<=27).mean()*100))
wk=int(np.nanargmax(pd.Series(To).rolling(168).mean().values))-167
fig=frame('Heat: cooling the flats through the hottest week','First scheme (glass facade, 25 C) against the design (concrete facade, shaded windows, 27 C with ceiling fans)',
 'Hourly model of a typical tower floor (Sustainability Metrics section 4): conduction, infiltration with moisture, people and equipment, ray-traced solar gain through the glass. Weather: design year from\nChattogram monthly normals (temperature only). Annual result for all 480 flats: 1,611 to 928 MWh of cooling electricity (-42%); the facade alone gives -30%. Script: 11_heat.py.')
ax=fig.add_axes([0.06,0.53,0.62,0.29]); bx=fig.add_axes([0.06,0.13,0.62,0.30]); cx=fig.add_axes([0.76,0.13,0.21,0.69])
x=np.arange(168)
N=FPS*30
def update(i):
    n=max(2,int(168*ease(i/(N*0.7)))); sl=slice(wk,wk+n)
    ax.clear(); ax.set_xlim(0,167); ax.set_ylim(24,36); ax.set_ylabel('outdoor (C)'); ax.set_xticks(range(0,169,24)); ax.set_xticklabels([])
    ax.plot(x[:n],To[sl],color=RED,lw=2); ax.axhline(27,color=TEAL,ls='--'); ax.text(1,27.3,'27 C: design setpoint',color=TEAL,fontsize=9)
    ax.axhline(25,color=GREY,ls=':'); ax.text(1,25.3,'25 C: first scheme',color=GREY,fontsize=9)
    bx.clear(); bx.set_xlim(0,167); bx.set_ylim(0,max(e0[wk:wk+168].max()*1.15,1)); bx.set_ylabel('cooling electricity (kW)'); bx.set_xlabel('hours of the hottest week'); bx.set_xticks(range(0,169,24))
    bx.fill_between(x[:n],0,e0[sl],color=GREY,alpha=0.5,label='first scheme'); bx.fill_between(x[:n],0,e1[sl],color=TEAL,alpha=0.8,label='design')
    bx.legend(loc='upper right',fontsize=9,frameon=False)
    g=ease((i-N*0.65)/(N*0.3))
    cx.clear(); cx.set_ylim(0,1800); cx.set_xlim(-0.6,1.6); cx.set_xticks([0,1]); cx.set_xticklabels(['first\nscheme','design']); cx.set_title('flats cooling, MWh a year',fontsize=11)
    cx.bar([0,1],[1611*g,928*g],color=[GREY,TEAL]);
    if g>0.95: cx.text(0,1650,'1,611',ha='center'); cx.text(1,970,'928\n(-42%)',ha='center')
render(fig,update,N,'11_Heat.mp4')
