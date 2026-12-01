"""Storm surge: the 100-year surge passes under the shelter through the 12 m open undercroft.
Figures from Sustainability Metrics section 7 and Appendix A5: surge 8.6 m, wave crest +10.75 m (+11.25 m with 0.5 m sea-level rise),
L02 beam soffit +11.1 m, first floor +12.0 m, tie beams at +6.0 m; flow speed (9.81 x 8.6)^0.5 = 9.2 m/s; drag 86.5 kPa on the
undercroft columns; wave uplift 4.5 kPa with slamming, less than the 7.0 kPa dead load; debris 220 kN peak. Section is schematic."""
import numpy as np
from common import *
from matplotlib.patches import Rectangle, Polygon
fig=frame('Storm surge: the water passes under the shelter','100-year surge of 8.6 m flows through the open undercroft; people, plant and power sit at +12.0 m and above',
 'Levels and loads from Sustainability Metrics section 7 and Appendix A5. Wave crest drawn as a moving sine wave of the stated crest height; section schematic, not to exact scale.\nThe columns and cores are designed for the 86.5 kPa surge drag and a 220 kN debris impact; scour is limited by a 10 m concrete mattress. Script: 08_storm_surge.py.')
ax=fig.add_axes([0.05,0.11,0.62,0.76]); ax.set_xlim(-20,90); ax.set_ylim(-6,26); ax.set_ylabel('level (m above ground)')
ax.add_patch(Rectangle((-20,-6),110,6,fc='#C9B79C',ec='none'))
ax.add_patch(Rectangle((0,-5.3),61,5.0,fc='#bbb',ec='#666')); ax.text(30.5,-3,'5.0 m piled raft',ha='center',fontsize=9)
for x in np.arange(0,61.1,7.62): ax.add_patch(Rectangle((x-0.6,0),1.2,12,fc='#888',ec='#555',zorder=4))
ax.add_patch(Rectangle((0,5.4),61,0.6,fc='#999',ec='#555',zorder=4)); ax.text(62,5.6,'tie beams +6.0',fontsize=9,va='center')
ax.add_patch(Rectangle((0,11.1),61,0.9,fc='#777',ec='#444',zorder=4)); ax.text(62,11.4,'beam soffit +11.1',fontsize=9,va='center')
ax.add_patch(Rectangle((0,12.0),61,12,fc='#F4F6F8',ec=NAVY,zorder=4)); ax.text(30.5,18,'SHELTER, PLANT, BATTERY, SWITCHGEAR\nfirst floor +12.0 m',ha='center',fontsize=11,color=NAVY,weight='bold',zorder=5)
for yy,ty,lab,c in ((8.6,7.6,'surge 8.6',BLUE),(10.75,9.7,'wave crest +10.75',RED),(11.25,13.0,'+11.25 with 0.5 m sea-level rise',ORANGE)):
    ax.axhline(yy,color=c,ls='--',lw=1,xmin=0.0,xmax=0.18); ax.text(-19,ty,lab,fontsize=9,color=c)
water=ax.add_patch(Polygon([[0,0]],closed=True,fc=BLUE,alpha=0.35,ec=BLUE,zorder=3))
txt=fig.text(0.69,0.80,'',fontsize=10.5,va='top',color='#222',linespacing=1.6)
arr=ax.quiver([],[],[],[],color='white',scale=60,width=0.004,zorder=6)
N=FPS*30
def update(i):
    t=i/FPS; rise=ease(t/10); swl=8.6*rise; slr=0.5 if t>22 else 0
    amp=(10.75-8.6)*ease((t-8)/4); x=np.linspace(-20,90,300); yv=swl+slr+amp*np.sin(2*np.pi*(x-9.2*t*1.5)/40)
    water.set_xy(np.vstack([np.c_[x,yv],[[90,0],[-20,0]]]))
    global arr
    arr.remove(); xs=np.arange(-15,88,9); ys=np.full_like(xs,max(swl/2,0.5),dtype=float)
    arr=ax.quiver(xs,ys,np.full_like(xs,1.0*rise),np.zeros_like(xs),color='white',scale=25,width=0.004,zorder=6)
    s=('Still-water surge  {:.1f} m\nFlow speed  (9.81 x 8.6)^0.5 = 9.2 m/s\nDrag on undercroft columns  86.5 kPa\nWave crest  +{:.2f} m  against soffit +11.1\n'
       'Wave uplift on L02  4.5 kPa < 7.0 kPa dead load\nDebris impact  454 kg log, 220 kN peak\nFirst floor  +12.0 m: dry').format(swl,8.6+slr+(10.75-8.6) if t>12 else swl)
    if t>22: s+='\n\nWith 0.5 m sea-level rise the crest\nreaches +11.25: beams wetted 0.15 m,\nslab and people stay dry.'
    txt.set_text(s)
render(fig,update,N,'08_Storm_Surge.mp4')
