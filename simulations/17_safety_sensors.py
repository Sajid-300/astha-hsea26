"""Safety sensors: one network, honest warning times, automatic actions.
Sensors, warning times and actions from Sustainability Metrics section 15 (table 'One safety network'). The cyclone backdrop is
Remal 2024 gusts from ERA5; the times at which signals and alarms arrive in this replay are ILLUSTRATIVE, not the actual
Bangladesh Meteorological Department bulletins. The fire and earthquake sequences are drills, not recorded events."""
import json, os, numpy as np
from common import *
from matplotlib.patches import Rectangle, Circle
D=json.load(open(os.path.join(DATA,'cyclones.json'))); g=np.array(D['Remal']['w'])
EV=[  # (scene, time label, sensor, action, marker position (x,y) on the section)
 ('cyclone','day -3','BMD signal feed, roof anemometer and barometer','Signal III: turbine heads lowered, battery charged to 100%',(30,186)),
 ('cyclone','day -1','BMD Signal 7','tanks filled, shelter opened, fans and lighting on, vents locked',(30,30)),
 ('cyclone','day -1','people counters at the four corner-core entrances','free space shown per floor; a full floor is closed',(3,20)),
 ('cyclone','landfall -6 h','radar water-level sensors, tide data','flood gates on the corner cores shut, cars moved out, undercroft alarm',(30,4)),
 ('cyclone','landfall','CO2 and temperature in each hall','assist fans speeded up on the hall that runs warm',(45,34)),
 ('cyclone','day +1','tank levels, battery charge, chlorine and turbidity','loads switched and water rationed to last; reserve generator only if needed',(15,15)),
 ('fire','0 s','aspirating smoke detector, sprinkler flow switch','alarm in Bangla and English, sprinklers, stair pressurisation',(48,120)),
 ('fire','+30 s','fire alarm panel','lifts recalled, fire service called automatically, fire floor and the floors above and below evacuated first',(52,90)),
 ('quake','0 s','raft and roof accelerometers (on-site detection)','lifts stop at the nearest floor and open, gas valves shut, stair doors unlocked',(30,-3)),
 ('quake','+5 min','accelerometers, damper water level, raft settlement','drift report to the shelter manager: safe to stay, inspect, or leave',(20,186))]
fig=frame('Safety sensors: one network, honest warning times','A cyclone gives days, an earthquake gives seconds: every sensor reports to one control room at L02, on its own 72-hour backup',
 'Sensors, warning times and automatic actions from Sustainability Metrics section 15. Cyclone backdrop: Remal 2024 gusts (ERA5). The timing of signals and alarms in this replay is illustrative,\nnot the actual BMD bulletins; the fire and earthquake sequences are drills. Script: 17_safety_sensors.py.')
ax=fig.add_axes([0.04,0.10,0.34,0.76]); ax.set_xlim(-5,65); ax.set_ylim(-8,195); ax.axis('off')
ax.add_patch(Rectangle((0,0),61,53,fc='#E8EDF2',ec='#888')); ax.add_patch(Rectangle((8,53),16,128,fc='#F4F6F8',ec='#888')); ax.add_patch(Rectangle((37,53),16,128,fc='#F4F6F8',ec='#888'))
ax.add_patch(Rectangle((-5,-8),70,8,fc='#C9B79C',ec='none')); ax.text(30.5,48,'shelter, mall, school',ha='center',fontsize=9); ax.text(16,120,'T3',ha='center'); ax.text(45,120,'T4',ha='center')
ctrl=ax.add_patch(Rectangle((26,12),9,5,fc=NAVY)); ax.text(30.5,8,'control room L02',ha='center',fontsize=8)
dots=[ax.add_patch(Circle(e[4],2.6,fc='#ddd',ec='#999',zorder=5)) for e in EV]
gx=fig.add_axes([0.43,0.70,0.54,0.14]); gx.set_xlim(0,120); gx.set_ylim(0,90); gx.set_ylabel('gust km/h',fontsize=9); gx.tick_params(labelsize=8)
gl,=gx.plot([],[],color=RED); gx.set_title('Remal, May 2024 (ERA5 gusts)',fontsize=10)
log=fig.add_axes([0.43,0.10,0.54,0.55]); log.axis('off')
SC={'cyclone':(0,FPS*24),'fire':(FPS*24,FPS*32),'quake':(FPS*32,FPS*42)}; N=FPS*44
idx={k:[j for j,e in enumerate(EV) if e[0]==k] for k in SC}
def update(i):
    log.clear(); log.axis('off'); y=0.97
    for k,(a,b) in SC.items():
        if i<a: break
        f=min(1,(i-a)/(b-a)); js=idx[k]; shown=js[:max(0,int(np.ceil(len(js)*f*1.05)))]
        log.text(0,y,{'cyclone':'CYCLONE','fire':'FIRE DRILL (floor L40)','quake':'EARTHQUAKE DRILL'}[k],fontsize=11,weight='bold',color=NAVY,transform=log.transAxes); y-=0.055
        for j in shown:
            e=EV[j]; log.text(0,y,e[1],fontsize=9,weight='bold',color=RED if k!='cyclone' else ORANGE,transform=log.transAxes)
            log.text(0.14,y,e[2],fontsize=9,color='#333',transform=log.transAxes); log.text(0.14,y-0.032,'-> '+e[3],fontsize=9,color=TEAL,transform=log.transAxes); y-=0.075
        for j in js: dots[j].set_facecolor(ORANGE if j in shown and i<b else ('#9fd3c7' if j in shown else '#ddd'))
    n=int(min(120,120*i/SC['cyclone'][1])); gl.set_data(range(n),g[:n])
render(fig,update,N,'17_Safety_Sensors.mp4')
