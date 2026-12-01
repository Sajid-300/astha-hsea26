"""Biogas: two weeks of the food-waste digester, gas holder and engine, with a cyclone in the second week.
Figures from Sustainability Metrics sections 8 and 12 and Appendix A6/A7: 0.6 t of food waste a day into a 30 m3 heated digester
(mesophilic, 30-day retention); 72 m3 of biogas a day (158 MWh a year, about 6 kWh per m3); gas holder for one day (72 m3);
15 kWe CHP engine giving 47 MWh of power and 71 MWh of heat a year (about 8.6 full-load hours a day, run in the evening peak).
In a cyclone (Signal 7) the engine goes to standby and the stored gas runs the shelter kitchen."""
import numpy as np
from common import *
H=14*24; t=np.arange(H)/24; hr=np.arange(H)%24
gas_in=72/24*np.ones(H)
cyc=(t>=8.5)&(t<11.5)
eng=np.where((hr>=15),1.0,0.0)*(~cyc)   # evening window 15:00-24:00; gas runs out after about 8.6 h at full load
kitchen=np.where(cyc&((hr>=6)&(hr<9)|(hr>=12)&(hr<14)|(hr>=18)&(hr<21)),72/8,0.0)
store=[36.0]; elec=[]; heat=[]
for i in range(H):
    s=store[-1]+gas_in[i]
    use=eng[i]*72/9 if s>2 else 0
    use=min(use,s); s-=use; k=min(kitchen[i],s); s-=k; s=min(s,72); store.append(s)
    elec.append(use*6*0.297); heat.append(use*6*0.45)
store=np.array(store[1:]); elec=np.array(elec); heat=np.array(heat)
print('kWh e/day normal',elec[:24*7].sum()/7,'-> MWh/yr',elec[:24*7].sum()/7*365/1000,'heat',heat[:24*7].sum()/7*365/1000)
fig=frame('Biogas: food waste to power, heat and a cyclone kitchen','0.6 t of food waste a day; the gas holder fills all day and the engine runs in the evening peak',
 'Sustainability Metrics sections 8 and 12, Appendix A6 and A7: 30 m3 digester, 72 m3 of biogas a day (158 MWh a year), 15 kWe engine, 47 MWh of power and 71 MWh of heat a year.\nEngine efficiencies 29.7% electric and 45% heat follow from those totals; the daily running pattern is illustrative. Script: 09_biogas.py.')
ax=fig.add_axes([0.06,0.52,0.62,0.30]); bx=fig.add_axes([0.06,0.13,0.62,0.30]); cx=fig.add_axes([0.75,0.13,0.22,0.69]); cx.axis('off')
ax.set_xlim(0,14); ax.set_ylim(0,80); ax.set_ylabel('gas in holder (m3)'); ax.axhline(72,color=GREY,ls=':')
bx.set_xlim(0,14); bx.set_ylim(0,20); bx.set_ylabel('engine power (kW)'); bx.set_xlabel('day')
for a in (ax,bx): a.axvspan(8.5,11.5,color='#D6E4F0'); 
ax.text(10,74.5,'cyclone: engine on standby,\ngas to the shelter kitchen',ha='center',fontsize=9,color=NAVY)
l1,=ax.plot([],[],color=TEAL,lw=2); l2,=bx.plot([],[],color=ORANGE,lw=1.5)
info=cx.text(0,1,'',fontsize=12,va='top',linespacing=1.7)
N=FPS*30
def update(i):
    n=max(1,int(H*ease(i/(N*0.9))))
    l1.set_data(t[:n],store[:n]); l2.set_data(t[:n],elec[:n])
    info.set_text(f'Day {t[n-1]:.1f}\n\nFood waste in\n  {0.6*t[n-1]:.1f} t\nBiogas made\n  {gas_in[:n].sum():,.0f} m3\nPower made\n  {elec[:n].sum():,.0f} kWh\nHeat for digester\nand hot water\n  {heat[:n].sum():,.0f} kWh\n\nA normal year:\n47 MWh power\n71 MWh heat\n59 t compost')
render(fig,update,N,'09_Biogas.mp4')
