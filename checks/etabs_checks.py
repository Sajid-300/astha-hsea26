"""Astha: checks read from the ETABS 23.3.2 report of the final model (HSEA26-3N2AH3) plus wind-comfort estimate."""
import json, math, collections
L=open('etr/rep2.txt').read().split('\n')
g=9.80665; I=1.5; R=7.0; Cd=5.5; Hroof=181.0
H={}; Z={}
for l in L[70:124]:
    f=l.split('|')
    if len(f)>3 and f[0]=='T1': H[f[1]]=float(f[2])
order=list(H.keys())[::-1]; z=0
for s in order: z+=H[s]; Z[s]=z
mass={}
for l in L[3071:3128]:
    f=l.split('|')
    if len(f)>2 and f[0] in H:
        mass[f[0]]=float(f[1])/1000.0  # t
W=sum(float(l.split('|')[1]) for l in L[3071:3128] if len(l.split('|'))>2 and l.split('|')[0] in list(H)+['Base'])/1000*g/1000  # MN
# modal
modal=[]
for l in L[74054:74120]:
    f=l.split('|')
    if len(f)>3 and f[0]=='Modal':
        try: modal.append((int(f[1]),float(f[2])))
        except: pass
part=[]
for l in L[74120:74245]:
    f=l.split('|')
    if len(f)>8 and f[0]=='Modal':
        try: part.append([int(f[1]),float(f[3]),float(f[4]),float(f[6]),float(f[7])])
        except: pass
# base reactions
base={}
for l in L[3967:4164]:
    f=l.split('|')
    if len(f)>8 and f[0] and f[0][0].isalpha() and f[0]!='Output Case':
        try: base[f[0]+('|'+f[2] if f[2] else '')]=[float(x) for x in f[3:9]]
        except: pass
# displacements (max/avg) at roof
disp={}
for l in L[35640:42294]:
    f=l.split('|')
    if len(f)>7 and f[0]=='ROOF':
        try: disp[(f[1],f[4])]=(float(f[5]),float(f[6]))
        except: pass
avgdisp=collections.defaultdict(dict)
for l in L[35640:42294]:
    f=l.split('|')
    if len(f)>7 and f[1]=='WX' and f[4]=='X':
        avgdisp[f[0]]=float(f[6])
# drifts
mx=collections.defaultdict(lambda:(0,None)); av={}
for l in L[42300:48785]:
    f=l.split('|')
    if len(f)<10: continue
    try: d=float(f[5])
    except: continue
    k=(f[1],f[4])
    if d>mx[k][0]: mx[k]=(d,f[0])
for l in L[48785:55275]:
    f=l.split('|')
    if len(f)>7:
        try: av[(f[0],f[1],f[4])]=(float(f[5]),float(f[6]),float(f[7]))
        except: pass
P={};V={}
for l in L[55275:74053]:
    f=l.split('|')
    if len(f)>8 and f[1]=='Bottom':
        try:
            if f[2]=='SERV1': P[f[0]]=float(f[5])
            if f[2]=='EQX': V[(f[0],'X')]=abs(float(f[6]))
            if f[2]=='EQY': V[(f[0],'Y')]=abs(float(f[7]))
            if f[2]=='WX': V[(f[0],'WX')]=abs(float(f[6]))
        except: pass
o={}
o['T']=modal[:3]; o['mode13']=modal[12]
o['cum60']=part[-1][3:5] if part else None
o['W_MN']=W; o['mass_t']=W*1000/g
o['V_EQX']=-base['EQX'][0] if base['EQX'][0]<0 else base['EQX'][0]
o['V_RSX']=base['RSX|Max'][0]; o['V_RSY']=base['RSY|Max'][1]
o['RS_ratio']=(o['V_RSX']/o['V_EQX'], o['V_RSY']/o['V_EQX'])
o['V_WX']=abs(base['WX'][0]); o['V_WX_L12']=V[('L12','WX')]
o['V_EQX_L12']=V[('L12','X')]
o['Cs_used']=o['V_EQX']/1000/W; o['Cs_min']=0.67*0.11*0.28*I*1.35
o['FZ']={k:base[k][2] for k in ['DEAD','SDL','LIVE','LIVEH','PART','DAMPER','GRCINNER','BESS5','COMPOST','WAVEUP','SERV1','SERV-UP','FL-UP'] if k in base}
for c,d in (('DRIFT-WX','X'),('DRIFT-WY','Y'),('DRIFT-WXR','X'),('DRIFT-WYR','Y'),('WX','X'),('WY','Y')):
    m,a=disp[(c,d)]; o['roof_'+c]=dict(max_mm=m,avg_mm=a,H_over=Hroof*1000/m)
    best=max(((av[(s,c,d)][1]/1000/H[s],av[(s,c,d)][0]/1000/H[s],s) for s in H if (s,c,d) in av))
    o['idr_'+c]=dict(avg=best[0],max=best[1],story=best[2],avg_1_in=1/best[0],max_1_in=1/best[1])
# seismic design drift from RS (unscaled to R=7 spectrum), x Cd/I
sf0=g*I/R
for c,d,sf in (('RSX','X',4.49409),('RSY','Y',3.93826)):
    dr=mx[(c,d)][0]*sf0/sf*Cd/I
    o['drift_'+c]=dict(scaled_elastic=mx[(c,d)][0],design=dr,story=mx[(c,d)][1],limit=0.010)
# torsion ratio
tr={}
for c,d in (('EQX','X'),('EQY','Y'),('RSX','X'),('RSY','Y')):
    tr[c]=max(v[2] for (s,cc,dd),v in av.items() if cc==c and dd==d)
o['torsion_ratio']=tr
# stability coefficient
th=[]
for s in H:
    for d,c in (('X','EQX'),('Y','EQY')):
        if (s,c,d) in av and (s,d) in V and s in P:
            th.append((P[s]*av[(s,c,d)][1]/1000/H[s]/V[(s,d)],s,d))
o['theta_max']=max(th); o['theta_lim']=0.5/(1.0*Cd)
# ---- wind comfort (EN 1991-1-4 Annex E, vortex resonance) with ETABS frequencies
b=25.0; St=0.18; rho=1.25; K=0.13; Kw=0.6; clat=0.2
tower=[s for s in H if Z[s]>53.0]
phi={s:avgdisp[s]/avgdisp['ROOF'] for s in tower}
mt={s:mass[s]/4 for s in tower}                      # t per storey per tower
me=sum(mt[s]/H[s]*phi[s]**2*H[s] for s in tower)/sum(phi[s]**2*H[s] for s in tower)*1000  # kg/m
mstar=sum(mt[s]*phi[s]**2 for s in tower)            # t, generalized, roof-normalised
wc={'b':b,'me_kg_m':me,'mstar_t':mstar,'tower_mass_t':sum(mt.values())}
for lab,T in (('X',modal[0][1]),('Y',modal[1][1])):
    n=1/T; vcrit=b*n/St; res={}
    for zeta in (0.015,0.02):
        Sc=2*(2*math.pi*zeta)*me/(rho*b*b)
        y=b*(1/St**2)*(1/Sc)*K*Kw*clat
        res[zeta]=dict(Sc=Sc,y_m=y,a_mg=(2*math.pi*n)**2*y/g*1000)
    wc[lab]=dict(n=n,vcrit=vcrit,res=res)
# roof sloshing damper: 140 t per tower, two tanks per direction (70 t), 80% sloshing mass
mu=0.8*70/mstar
zeta_add=0.5*math.sqrt(mu/2)/(1+mu)*0.7        # optimally tuned, random-load equivalent, 0.7 for TLD non-linearity
wc['damper']=dict(mu=mu,zeta_add=zeta_add)
for lab in ('X','Y'):
    a15=wc[lab]['res'][0.015]['a_mg']; a20=wc[lab]['res'][0.02]['a_mg']
    wc[lab]['with_damper']=(a15*0.015/(0.015+zeta_add), a20*0.02/(0.02+zeta_add))
# tank lengths for tuning, shallow-water sloshing f = sqrt(g h)/(2L), h = 1.0 m
wc['tank_L_m']={lab:math.sqrt(g*1.0)/(2*wc[lab]['n']) for lab in ('X','Y')}
o['wind_comfort']=wc
json.dump(o,open('sim/etabs_checks.json','w'),indent=1,default=str)
print(json.dumps(o,indent=1,default=str)[:6000])
