#!/usr/bin/env python3
"""Step 2: Stone's full detail, sculpted on the approved skeleton and sizes of body.py -> stone_hero.glb (+ stone_bones.json)
hero.py [draft scale >1 = faster]. Node names: bone__part__material; bone 'shirt'/'shorts' = cloth that bends (weights set in hero_viewer.js)."""
import sys,json,numpy as np,trimesh
from multiprocessing import Pool
import tosh; from tosh import mossy,mir,bx,cloth,rock,flat,glow,W,B
from sdf import *
from body import J
tosh.S=float(sys.argv[1]) if len(sys.argv)>1 else 1.
cone=lambda p,a,b,r1,r2: cap(p,a,b,r1,r2)
m1=lambda p: np.stack([-np.abs(p[:,0]),p[:,1],p[:,2]],-1).astype(F)       # fold both sides onto the right (-x)
# ---------- shirt: one cloth, body and sleeves
OP=V(-1.6,3.2,0); ON=V(-.52,-.854,0)
def core(p):
    d=smin(ell(p,(0,3.42,.04),(1.27,.9,.86)),ell(p,(0,2.74,.1),(1.09,.8,.84)),.35); return smin(d,cap(m1(p),(-.7,3.8,0),(-.95,3.8,0),.45),.3)
def slv(p): return cone(m1(p),(-1.05,3.82,0),(-1.68,3.06,0),.54,.68)
def torso(p,cut=None):
    b=slv(p); d=smin(core(p),b if cut is None else smax(b,cut,.03),.14)
    x=np.abs(p[:,0]); w=np.exp(-((x-1.12)**2+(p[:,1]-3.05)**2)/.1)+.7*np.exp(-(p[:,1]-2.42)**2/.03)+.35*np.exp(-((x-1.0)**2+(p[:,1]-3.75)**2)/.12)
    return d+.015*w*np.sin(10*p[:,1]+8*x+3*p[:,2])
def vneck(p): return np.minimum(cap(p,(0,4.08,.14),(0,4.8,.24),.52,.66),cap(p,(0,4.1,.55),(0,3.78,1.02),.36,.05))
def cutsl(p): return (m1(p)-OP)@ON
def shirt(p):
    s=cutsl(p); d=torso(p,s); d=smax(d,2.27-p[:,1],.03); q=m1(p)
    d=smax(d,-np.maximum(np.maximum(cone(q,(-1.05,3.82,0),(-1.78,2.94,0),.48,.63),-(s+.4)),.05-core(p)),.03); d=smax(d,-vneck(p),.03)
    return d+.012*np.exp(-((p[:,1]-2.37)/.012)**2)
def cuff(p): t=slv(p); return smax(smax(smax(t-.025,-(t+.05),.02),np.abs(cutsl(p)+.075)-.095,.03),.01-core(p),.03)
def collar(p): t=torso(p); return smax(smax(t-.028,-(t+.07),.02),np.abs(vneck(p)-.04)-.068,.028)
def one(p):
    k=1.3; x=np.where(p[:,2]>0,p[:,0],-p[:,0])/k; y=(p[:,1]-3.22)/k; r=lambda cx,cy,hx,hy:np.maximum(np.abs(x-cx)-hx,np.abs(y-cy)-hy)
    fl=np.maximum(np.maximum(np.abs((x+.08)*.75+(y-.22)*.66)-.13,np.abs((y-.22)*.75-(x+.08)*.66)-.06),y-.33); g=np.minimum(np.minimum(r(.02,0,.075,.33),r(.02,-.29,.19,.06)),fl)*k; t=torso(p)
    return smax(np.maximum(t-.016,-(t+.03)),g,.012)
# ---------- shorts: one cloth
HN=V(-.12,-.99,.03); HO=V(-.7,1.6,.05)
def pants(p):
    q=m1(p); d=smin(ell(p,(0,2.4,.06),(1.0,.62,.79)),cone(q,(-.54,2.2,.04),(-.7,1.5,.06),.53,.63),.14)
    return d+.012*np.sin(8*np.abs(p[:,0])+9*p[:,1])*np.exp(-(np.abs(p[:,0])-.2)**2/.07)
def hem(p): return (m1(p)-HO)@HN
def shorts(p):
    s=hem(p); d=pants(p); q=m1(p); d=smax(d,s,.03); d=smax(d,-np.maximum(cone(q,(-.56,2.,.04),(-.72,1.4,.06),.5,.58),-(s+.3)),.03); d=smax(d,p[:,1]-2.6,.03)
    return d+.011*np.exp(-((s+.12)/.012)**2)+.012*np.exp(-(p[:,0]/.013)**2)*(p[:,2]>0)
def stripes(p):
    d=pants(p); z=p[:,2]-.05; return smax(np.maximum(np.maximum(d-.024,-(d+.03)),np.maximum(hem(p)+.02,p[:,1]-2.5)),np.maximum(np.minimum(np.abs(z-.12)-.06,np.abs(z+.1)-.06),.5-np.abs(p[:,0])),.01)
# ---------- rock
def pad(s):
    b=lambda p:ell(p,(s*1.27,4.12,0),(.68,.5,.66))
    ex=mir(s,[((1.5,4.56,.0),(.3,.27,.3)),((1.05,4.58,-.1),(.25,.22,.25)),((1.82,4.3,-.12),(.24,.26,.27)),((1.28,4.5,-.36),(.24,.2,.22))])
    return mossy(pack(b,*bx(s,(.4,3.4,-.9),(2.1,4.8,.9)),11,133+s,ex,[lambda p:b(p)+.12]),[((s*1.25,4.62,.3),.36),((s*.86,4.42,.42),.2),((s*1.62,4.42,.36),.2)],5)
def upper(s):
    b=lambda p:cone(p,(s*1.3,3.62,0),(s*1.68,3.02,0),.38,.44); return mossy(pack(b,*bx(s,(.8,2.4,-.6),(2.3,4.1,.6)),13,151+s,(),[lambda p:b(p)+.1]),[],7)
def fore(s):
    b=lambda p:cone(p,(s*1.7,3.04,0),(s*1.95,2.4,.07),.47,.62); ex=mir(s,[((2.26,3.02,-.08),(.22,.2,.22)),((2.44,2.72,-.05),(.2,.22,.24))])
    return mossy(pack(b,*bx(s,(.9,1.6,-.9),(2.8,3.6,.9)),13,121+s,ex,[lambda p:b(p)+.12]),[((s*1.95,3.0,.44),.3),((s*2.2,2.78,.36),.22),((s*1.74,2.84,.52),.14)],9)
def fist(s):
    b=lambda p:ell(p,(s*2.02,1.95,.06),(.68,.72,.68)); it=[]
    for i,y in enumerate((2.26,1.93,1.62)): it+=[((2.24-.03*i,y,.62-.05*i),(.27,.21,.27)),((1.84-.02*i,y-.03,.66-.06*i),(.25,.2,.25))]   # fingers: two blocks each
    it+=[((1.5,2.0,.42),(.24,.33,.27)),((1.56,1.68,.52),(.22,.2,.22))]                                                                      # thumb
    return mossy(pack(b,*bx(s,(1.1,1.1,-.9),(2.9,2.8,1.)),15,144+s,mir(s,it[6:]),[lambda p:b(p)+.1]),[],11)
def thigh(s):
    b=lambda p:cone(p,(s*.56,2.3,.02),(s*.68,1.62,.05),.31,.38); return mossy(pack(b,*bx(s,(.05,1.1,-.6),(1.3,2.8,.7)),12,161+s,(),[lambda p:b(p)+.1]),[],13)
def shin(s):
    b=lambda p:smin(cone(p,(s*.68,1.2,.03),(s*.7,.6,-.02),.43,.3),ell(p,(s*.7,.92,.0),(.46,.34,.47)),.08); ex=mir(s,[((.68,1.3,.26),(.4,.38,.34))])
    return mossy(pack(b,*bx(s,(.1,.2,-.7),(1.3,1.8,.8)),11,171+s,ex,[lambda p:b(p)+.1],clip=lambda p:np.sqrt((p[:,0]-s*.7)**2+(p[:,2]-.0)**2)-np.interp(p[:,1],[.4,.72,.84,2.],[.27,.31,.8,.9])),[((s*.62,1.56,.5),.17),((s*.62,.96,.5),.2),((s*.84,.9,.46),.15)],15)
HO_,HK=V(0,.544,.068),1.06; hq=lambda p:((p-HO_)/HK).astype(F)
def head0():
    hb=lambda p:ell(p,(0,3.76,.1),(.5,.45,.47)); ex=[((.1,4.2,.14),(.23,.19,.22)),((-.2,4.14,.06),(.18,.17,.18)),((-.42,3.94,-.02),(.17,.18,.2)),((.42,3.92,-.04),(.16,.17,.2))]
    top=pack(hb,(-.6,3.2,-.5),(.6,4.3,.7),15,43,ex,[lambda p:hb(p)+.08]); jaw=Rocks([((-.16,3.38,.42),(.27,.17,.24)),((.2,3.38,.42),(.25,.17,.24))],49)
    def brow(p): x=np.abs(p[:,0]); return box(np.stack([x,p[:,1]+.1*x*x+.012*np.sign(p[:,0])+.035*noise(p,5,6),p[:,2]+.3*x],-1),(.238,3.79,.7),(.205,.088,.17),.05)
    def rk(p,ids=True):
        fc=ell(p,(0,3.6,.24),(.46,.43,.42)); fc=smax(fc,plane(p,(0,.05,1),(0,3.6,.6)),.06)
        for sx in(-1,1): fc=smax(fc,-ell(p,(sx*.2,3.655,.64),(.175,.125,.12)),.02)
        a,w=top(p,True); a=smax(a,np.minimum(p[:,2]-.42,3.87-p[:,1]),.03); j=smin(fc,jaw(p),.05); x=p[:,0]; my=3.475-.42*x*x
        j=smax(j,-(np.maximum(np.sqrt((p[:,1]-my)**2+np.maximum(.5-p[:,2],0)**2)-.016,np.abs(x)-.24)),.015); b=brow(p); d=np.minimum(np.minimum(a,j),b); return d,np.where(d==a,w,0)
    return mossy(rk,[((-.08,4.1,.32),.18),((-.36,4.0,.24),.15),((.14,4.05,.38),.15)],19)
H0=head0()
def head(p,parts=False):
    if parts: d,w,m=H0(hq(p),True); return d*HK,w,m
    return H0(hq(p))*HK
def eye(s): return lambda p: ell(hq(p),(s*.2,3.655,.575),(.165,.12,.1))*HK
def pupil(s): return lambda p: np.maximum(np.abs(eye(s)(p))-.007,(ln((hq(p)-V(s*.2+.045,3.68,.6))[:,:2])-.056)*HK)
def glow2(f,v,n): t=np.clip((hq(v)[:,1]-3.57)/.14,0,1)[:,None]; return V(1,.66,.2)*(1-t)+V(1,.36,.03)*t
# ---------- boots (tosh.py's boot, on the new foot)
BK=1.1; tosh.bl=lambda p,s: (np.stack([(p[:,0]-s*.72)*s,p[:,1],p[:,2]-.02],-1)/BK).astype(F)
sc=lambda f:(lambda p:f(p)*BK)
ROCKC=lambda f,v,n: rock(f,v,n)
P=[('shirt','shirt',shirt,(-2.35,2.2,-1.),(2.35,4.5,1.1),.022,22000,cloth(B),'cloth'),('cuffs','shirt',cuff,(-2.5,2.6,-.85),(2.5,3.8,.85),.017,9000,cloth(W),'cloth'),('collar','shirt',collar,(-.9,3.6,-.75),(.9,4.5,1.15),.014,7000,cloth(W),'cloth'),
 ('one','shirt',one,(-.4,2.7,-1.),(.4,3.75,1.1),.011,5000,cloth(W),'cloth'),('shorts','shorts',shorts,(-1.45,1.35,-.85),(1.45,2.7,.95),.02,16000,cloth(W),'cloth'),('stripes','shorts',stripes,(-1.45,1.35,-.3),(1.45,2.7,.4),.013,5000,cloth(B),'cloth'),
 ('skull','head',head,(-.75,3.8,-.5),(.75,5.2,1.),.0135,24000,rock,'rock')]
for s,k in((-1,'R'),(1,'L')):
    a=lambda lo,hi:((min(s*lo[0],s*hi[0]),lo[1],lo[2]),(max(s*lo[0],s*hi[0]),hi[1],hi[2]))
    P+=[('pad'+k,'arm'+k,pad(s),*a((.45,3.45,-.85),(2.2,5.,.85)),.019,11000,rock,'rock'),('upper'+k,'arm'+k,upper(s),*a((.8,2.4,-.6),(2.3,4.1,.6)),.022,5000,rock,'rock'),('fore'+k,'fore'+k,fore(s),*a((1.0,1.7,-.8),(2.8,3.55,.9)),.019,11000,rock,'rock'),
     ('fist'+k,'fist'+k,fist(s),*a((1.15,1.1,-.75),(2.85,2.8,1.05)),.019,15000,rock,'rock'),('thigh'+k,'leg'+k,thigh(s),*a((.05,1.1,-.6),(1.3,2.8,.7)),.022,6000,rock,'rock'),('shin'+k,'shin'+k,shin(s),*a((.1,.35,-.7),(1.35,1.85,.85)),.019,11000,rock,'rock'),
     ('boot'+k,'boot'+k,sc(tosh.boot(s)),*a((.1,-.02,-.8),(1.4,1.1,1.3)),.0165,14000,cloth((.93,.95,1.)),'boot'),('flash'+k,'boot'+k,sc(tosh.flash(s)),*a((.1,.1,-.8),(1.4,.9,1.3)),.013,2000,cloth((.42,.5,.72)),'boot'),
     ('eye'+k,'head',eye(s),(s*.21-.24,4.2,.45),(s*.21+.24,4.6,.85),.014,2000,glow2,'eye'),('pupil'+k,'head',pupil(s),(s*.21-.1,4.3,.6),(s*.21+.2,4.55,.85),.007,900,flat((.1,.028,.005)),'pupil')]
tosh.P=P; tosh.LO=V(-3,-.1,-1.4); tosh.SHP=(121,109,62)
if __name__=='__main__':
    sc_=trimesh.Scene(); nf=0
    with Pool(4) as pool: G0=np.min(pool.map(tosh.field,range(len(P)),chunksize=1),0)
    with Pool(4,tosh.init,(G0,)) as pool:
        for i,v,t,n,c in pool.imap_unordered(tosh.run,range(len(P)),chunksize=1):
            nm,b,*_,mat=P[i]; nf+=len(t); m=trimesh.Trimesh(v,t,vertex_normals=n,process=False); m.visual=trimesh.visual.ColorVisuals(m,vertex_colors=np.c_[(c*255).astype(np.uint8),np.full(len(c),255,np.uint8)]); sc_.add_geometry(m,node_name=f'{b}__{nm}__{mat}',geom_name=nm)
    sc_.export('stone_hero.glb'); json.dump({k:dict(parent=p,pos=list(w)) for k,(p,w) in J.items()},open('stone_bones.json','w')); print('faces',nf)
