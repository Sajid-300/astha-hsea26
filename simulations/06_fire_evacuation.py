"""Fire evacuation of a full shelter floor: 2,543 people to the protected stairs.
Floor 60.96 m square. Hall floors: 4 corner-core stairs (2.1 m effective) and 8 tower stairs (0.9 m effective, two per tower core);
mall floors: the 4 corner stairs only. Stair entry flow 1.01 persons per second per metre of effective width (SFPE hydraulic method,
as in Sustainability Metrics Appendix A8). People walk at 1.0 m/s (crowded floor) and each joins the stair that gets them out soonest,
as directed by marshals. Result compared with the hand method: 15.8 persons/s, 2,543 people in about 2.7 minutes (hall floor);
8.5 persons/s, about 5 minutes (mall floor)."""
import numpy as np
from common import *
from matplotlib.patches import Rectangle, Circle
rng=np.random.default_rng(1)
L=60.96; NP=2543; V=1.0; FL=1.01
TOW={'T1':(15.93,45.03),'T2':(45.03,45.03),'T3':(15.93,15.93),'T4':(45.03,15.93)}
corner=[(3.5,3.5),(L-3.5,3.5),(3.5,L-3.5),(L-3.5,L-3.5)]
tower=[(cx+dx,cy) for cx,cy in TOW.values() for dx in (-2.2,2.2)]
def simulate(stairs):
    pts=[]
    while len(pts)<NP:
        p=rng.uniform(0,L,2)
        if any((p[0]-cx)**2+(p[1]-cy)**2<5.5**2 for cx,cy in TOW.values()): continue
        pts.append(p)
    P=np.array(pts); S=np.array([s[:2] for s in stairs]); cap=np.array([s[2]*FL for s in stairs])
    dist=np.abs(P[:,None,:]-S[None,:,:]).sum(2)*1.15   # walking path ~ Manhattan x 1.15
    order=np.argsort(dist.min(1)); free=np.zeros(len(S)); choice=np.zeros(NP,int); tout=np.zeros(NP); tarr=np.zeros(NP)
    for i in order:
        arr=dist[i]/V; t=np.maximum(arr,free)+1/cap; j=int(np.argmin(t)); choice[i]=j; tarr[i]=arr[j]; tout[i]=t[j]; free[j]=t[j]
    return P,S,choice,tarr,tout
cases=[('Hall floor (one of four): 12 stairs',[(x,y,2.1) for x,y in corner]+[(x,y,0.9) for x,y in tower],2.7),
       ('Mall floor (one of five): 4 corner stairs',[(x,y,2.1) for x,y in corner],5.0)]
R=[simulate(s) for _,s,_ in cases]
for (n,_,h),(P,S,c,ta,to) in zip(cases,R): print(n,'clear in',round(to.max()/60,2),'min (hand method',h,')')
fig=frame('Fire: emptying a full shelter floor','2,543 people walk to the nearest protected stair that gets them out soonest; the stairs set the pace',
 'Model: entry flow 1.01 persons/s per metre of effective stair width (SFPE hydraulic method), walking 1.0 m/s, people directed by marshals to the quickest stair. Corner stairs 2.1 m effective,\ntower scissor stairs 0.9 m. Hand method (Sustainability Metrics A8): hall floor about 2.7 minutes, mall floor about 5. A crowd simulation is part of detailed design. Script: 06_fire_evacuation.py.')
ax=fig.add_axes([0.04,0.08,0.47,0.80]); ax.set_aspect('equal'); ax.axis('off')
bx=fig.add_axes([0.58,0.16,0.39,0.60])
clock=fig.text(0.58,0.84,'',fontsize=13,weight='bold',color=NAVY); sub=fig.text(0.58,0.80,'',fontsize=11,color='#333')
SEG=FPS*18; N=2*SEG+FPS*2
def draw_case(k):
    ax.clear(); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-2,L+2); ax.set_ylim(-2,L+2)
    ax.add_patch(Rectangle((0,0),L,L,fc='#F4F6F8',ec='#777'))
    for cx,cy in TOW.values(): ax.add_patch(Circle((cx,cy),5.5,fc='#ccc',ec='#888'))
    P,S,c,ta,to=R[k]
    for s in cases[k][1]: ax.add_patch(Rectangle((s[0]-1.5,s[1]-1.5),3,3,fc=GREEN,ec='k',zorder=5))
    sc=ax.scatter(P[:,0],P[:,1],s=3,c=ORANGE,zorder=3); return sc
state={'k':-1,'sc':None}
def update(i):
    k=0 if i<SEG else 1
    if k!=state['k']:
        state['k']=k; state['sc']=draw_case(k); bx.clear()
    P,S,c,ta,to=R[k]; T=to.max()*1.02; f=min(1,((i-k*SEG)/(SEG*0.9))); t=T*f
    frac=np.clip((t-0)/np.maximum(ta,1e-6),0,1)
    pos=P+(S[c]-P)*frac[:,None]; gone=to<=t
    pos[gone]=np.nan; state['sc'].set_offsets(pos)
    tt=np.linspace(0,T,200); out=[(to<=x).sum() for x in tt]
    bx.clear(); bx.set_xlim(0,330); bx.set_ylim(0,2700); bx.set_xlabel('seconds'); bx.set_ylabel('people in the stairs')
    bx.plot(tt,out,color=GREY,lw=1,ls=':'); bx.plot(tt[tt<=t],np.array(out)[tt<=t],color=NAVY,lw=2.5)
    bx.axvline(cases[k][2]*60,color=RED,ls='--',lw=1); bx.text(cases[k][2]*60+3,200,f'hand method\n{cases[k][2]} min',color=RED,fontsize=10)
    clock.set_text(f'{cases[k][0]}    {int(t//60)}:{int(t%60):02d}')
    sub.set_text(f'{gone.sum():,} of 2,543 people in a protected stair;  floor clear at {to.max()/60:.1f} minutes')
render(fig,update,N,'06_Fire_Evacuation.mp4')
