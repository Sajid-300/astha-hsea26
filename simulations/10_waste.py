"""Waste: where Astha's 1.78 t a day goes, built up over a year.
Figures from Sustainability Metrics section 12 and Appendix A6: generated 1.78 t a day (flats 0.86, mall 0.76, school 0.10, garden 0.05);
digested 0.60, composted 0.35, recycled 0.50, to landfill 0.32 (residual 0.21, uncaptured recyclables 0.09, compost rejects 0.02);
kept out of landfill 1.46 t = 82%. Compost about 59 t a year; biogas 158 MWh a year."""
import numpy as np
from common import *
from matplotlib.patches import PathPatch
from matplotlib.path import Path
src=[('Flats',0.86,BLUE),('Mall',0.76,ORANGE),('School',0.10,GOLD),('Garden',0.05,GREEN)]
dst=[('Digester (biogas)',0.60,'#6A4C93'),('Compost drums',0.35,'#8AB17D'),('Recycling room',0.50,TEAL),('City landfill',0.32,GREY)]
fig=frame('Waste: four loops close inside the building','1.78 t of waste a day, sorted at source; 82% stays out of landfill',
 'Sustainability Metrics section 12 and Appendix A6. Shares of food, recyclables and residual are typical of Bangladeshi cities (ASSUMED until a waste audit). Band widths are to scale.\nThe flows from each source are pooled at the sorting stage; the split by source after sorting is not modelled. Script: 10_waste.py.')
ax=fig.add_axes([0.03,0.09,0.66,0.78]); ax.set_xlim(0,10); ax.set_ylim(-0.1,2.3); ax.axis('off')
cx=fig.add_axes([0.72,0.09,0.26,0.78]); cx.axis('off')
SC=1.0
def band(x0,y0,x1,y1,h,c,a):
    verts=[(x0,y0),(x0+1.5,y0),(x1-1.5,y1),(x1,y1),(x1,y1+h),(x1-1.5,y1+h),(x0+1.5,y0+h),(x0,y0+h),(x0,y0)]
    codes=[Path.MOVETO,Path.CURVE4,Path.CURVE4,Path.CURVE4,Path.LINETO,Path.CURVE4,Path.CURVE4,Path.CURVE4,Path.CLOSEPOLY]
    return ax.add_patch(PathPatch(Path(verts,codes),fc=c,ec='none',alpha=a))
y=2.2; sp=0.08; ys=[]
for n_,v,c in src: y-=v*SC; ys.append(y); y-=sp
ymid=1.0; hT=1.78*SC; yt=ymid-hT/2+0.15
y=2.2; yd=[]
for n_,v,c in dst: y-=v*SC; yd.append(y); y-=sp*1.3
patches=[]
for (n_,v,c),y0 in zip(src,ys):
    ax.text(0.05,y0+v/2,f'{n_}\n{v:.2f} t',va='center',fontsize=11,weight='bold')
ax.add_patch(plt.Rectangle((4.6,yt),0.5,hT,fc=NAVY)); ax.text(4.85,yt+hT+0.05,'sorted at source\n1.78 t a day',ha='center',fontsize=11,color=NAVY,weight='bold')
for (n_,v,c),y0 in zip(dst,yd): ax.text(9.95,y0+v/2,f'{n_}\n{v:.2f} t',va='center',ha='right',fontsize=11,weight='bold')
info=cx.text(0,1,'',fontsize=12,va='top',linespacing=1.7)
N=FPS*28
def update(i):
    f=ease(i/(N*0.6)); g=ease((i-N*0.3)/(N*0.4))
    for p in patches: p.remove()
    patches.clear()
    yy=yt+hT
    for (n_,v,c),y0 in zip(src,ys):
        yy-=v*SC; patches.append(band(1.3,y0,4.6,yy,v*SC,c,0.55*f))
    yy=yt+hT
    for (n_,v,c),y0 in zip(dst,yd):
        yy-=v*SC; patches.append(band(5.1,yy,8.4,y0,v*SC,c,0.75*g))
    day=int(365*ease(i/N))
    info.set_text(f'Day {day} of the year\n\nWaste handled  {1.78*day:,.0f} t\nKept out of landfill  {1.46*day:,.0f} t\n= 82%\n\nInto the digester  {0.6*day:,.0f} t\nBiogas  {158*day/365:,.0f} MWh\nCompost  {59*day/365:,.0f} t\nRecycled  {0.50*day:,.0f} t\nTo landfill  {0.32*day:,.0f} t')
render(fig,update,N,'10_Waste.mp4')
