"""Earthquake and wind: mode shapes and storey drifts of the final ETABS 23.3.2 model R10.
Data: ETABS exports HSEA26-3N2AH3_ETABS_Modal.xlsx and _Drifts.xlsx (tables 'Modal Participating Mass Ratios',
'Story Max Over Avg Disp', 'Story Drifts'). Design drift = RS drift x (g I / R) / scale factor x Cd / I (BNBC 2.5.9.4)."""
import json, collections, numpy as np, openpyxl, os
from common import *
st=json.load(open(os.path.join(DATA,'stories.json'))); order=st['order']; H=st['H']
z={}; e=0
for s in order: e+=H[s]; z[s]=e
wb=openpyxl.load_workbook(os.path.join(DATA,'HSEA26-3N2AH3_ETABS_Drifts.xlsx'),read_only=True)
D=list(wb['Story Max Over Avg Disp'].iter_rows(values_only=True))[3:]
SD=list(wb['Story Drifts'].iter_rows(values_only=True))[3:]
M=list(openpyxl.load_workbook(os.path.join(DATA,'HSEA26-3N2AH3_ETABS_Modal.xlsx'),read_only=True)['Modal Participating Mass Ratios'].iter_rows(values_only=True))[3:]
per={int(r[1]):r[2] for r in M}; ux={int(r[1]):r[3] for r in M}; uy={int(r[1]):r[4] for r in M}; rz={int(r[1]):r[11] for r in M}
shape=collections.defaultdict(dict)
for r in D:
    if r[1]=='Modal' and r[4] in (1,2,3): shape[(r[4],r[5])][r[0]]=r[6]
def prof(mode,d):
    ss=[s for s in order if s in shape[(mode,d)]]; zz=[0]+[z[s] for s in ss]; u=[0]+[shape[(mode,d)][s] for s in ss]; return np.array(zz),np.array(u)
drift=collections.defaultdict(dict)
for r in SD:
    if r[1] in('RSX','RSY','DRIFT-WX','DRIFT-WY') and isinstance(r[6],(int,float)):
        k=(r[1],r[5]); drift[k][r[0]]=max(drift[k].get(r[0],0),r[6])
g=9.80665; I=1.5; R=7.0; Cd=5.5; SF={'RSX':4.49409,'RSY':3.93826}
def dprof(case,d,fac=1.0):
    ss=[s for s in order if s in drift[(case,d)]]; return np.array([z[s] for s in ss]),np.array([drift[(case,d)][s]*fac for s in ss])
fx=lambda c: g*I/R/SF[c]*Cd/I
zx,dx=dprof('RSX','X',fx('RSX')); zy,dy=dprof('RSY','Y',fx('RSY'))
zw,dw=dprof('DRIFT-WX','X'); zv,dv=dprof('DRIFT-WY','Y')
fig=frame('Earthquake and wind: how the towers move','Final ETABS 23.3.2 model R10 (30 Nov 2026): first three modes and storey drifts against the limits',
 'Mode shapes: ETABS modal displacements per storey, exaggerated, two of the four towers shown. Earthquake drift: response spectrum drift x (g I / R) / scale factor x Cd / I (BNBC 2020 2.5.9.4).\nWind drift: ETABS combinations DRIFT-WX and DRIFT-WY (0.7 W) at cracked stiffness; service sway H/668 from the separate service-stiffness run (ACI 318-19 6.6.3.2.2).')
ax=fig.add_axes([0.05,0.12,0.36,0.70]); ax2=fig.add_axes([0.50,0.12,0.46,0.74])
ax.set_xlim(-30,90); ax.set_ylim(0,195); ax.set_ylabel('height above ground (m)'); ax.set_xticks([])
ax.axhspan(0,53,color='#E8EDF2',zorder=0); ax.text(-28,26,'podium\nL01-L11',fontsize=9,color='#555')
lines=[ax.plot([],[],color=c,lw=3)[0] for c in (NAVY,TEAL)]
ttl=fig.text(0.23,0.875,'',ha='center',fontsize=13,weight='bold',color=NAVY)
info=fig.text(0.23,0.848,'',ha='center',fontsize=11,color='#333')
ax2.set_xlim(0,0.0105); ax2.set_ylim(0,195); ax2.set_xlabel('storey drift ratio'); ax2.set_yticklabels([])
ax2.axvline(0.010,color=RED,ls='--'); ax2.text(0.0099,186,'earthquake limit 0.010',ha='right',color=RED,fontsize=10)
ax2.axvline(0.004,color=ORANGE,ls='--'); ax2.text(0.0041,186,'wind limit 0.004',color=ORANGE,fontsize=10)
L1,=ax2.plot([],[],color=NAVY,lw=2.5,label='earthquake X (design)'); L2,=ax2.plot([],[],color=BLUE,lw=2,label='earthquake Y (design)')
L3,=ax2.plot([],[],color=TEAL,lw=2.5,label='wind X, 0.7 W, cracked'); L4,=ax2.plot([],[],color=GREEN,lw=2,label='wind Y, 0.7 W, cracked')
ax2.legend(loc='lower right',fontsize=10,frameon=False)
box=ax2.text(0.0046,105,'',fontsize=10,va='top',family='DejaVu Sans',bbox=dict(boxstyle='round',fc=LIGHT,ec='#ccc'))
N=FPS*36
modes=[(1,'X','Mode 1: sway in X'),(2,'Y','Mode 2: sway in Y'),(3,'X','Mode 3: twist (torsion)')]
def update(i):
    t=i/FPS; m=min(int(t//9),2); mode,d,lab=modes[m]
    zz,u=prof(mode,d); u=u/np.max(np.abs(u)); T=per[mode]
    a=np.sin(2*np.pi*(t%9)/ (T/2.2))*24   # time scaled: one cycle = T/2.2 seconds of video
    for k,x0 in enumerate((0,62)):
        if mode==3: sgn=1 if k==0 else -1; lines[k].set_data(x0+sgn*a*u*0.8,zz)
        else: lines[k].set_data(x0+a*u,zz)
    ttl.set_text(lab); info.set_text(f'period {T:.3f} s   mass in X {ux[mode]*100:.0f}%  Y {uy[mode]*100:.0f}%  twist {rz[mode]*100:.0f}%')
    f=ease(t/30)
    for L,(zz2,dd) in zip((L1,L2,L3,L4),((zx,dx),(zy,dy),(zw,dw),(zv,dv))):
        n=max(1,int(len(zz2)*f)); L.set_data(dd[:n],zz2[:n])
    if t>12: box.set_text(f'Earthquake drift {max(dx.max(),dy.max()):.4f}  (limit 0.010)\nWind drift {max(dw.max(),dv.max()):.4f} cracked, 0.0019 service\nTop sway H/497 cracked, H/668 service (limit H/500)\nBase shear 122.2 MN; spectrum 105.1 MN = 0.86 V')
render(fig,update,N,'01_Earthquake_and_Wind.mp4')
