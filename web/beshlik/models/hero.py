#!/usr/bin/env python3
"""Step 2: Stone's full detail, sculpted on the approved skeleton and sizes of body.py -> stone_hero.glb (+ stone_bones.json)
hero.py [draft scale >1 = faster]. Node names: bone__part__material; bone 'shirt'/'shorts' = cloth that bends (weights set in hero_viewer.js)."""
import sys,json,numpy as np,trimesh
from multiprocessing import Pool
import tosh; from tosh import mir,bx,cloth,flat,W,B
from sdf import *
from body import J
tosh.S=float(sys.argv[1]) if len(sys.argv)>1 else 1.
cone=lambda p,a,b,r1,r2: cap(p,a,b,r1,r2)
m1=lambda p: np.stack([-np.abs(p[:,0]),p[:,1],p[:,2]],-1).astype(F)       # fold both sides onto the right (-x)
# ---------- shirt: one cloth, body and sleeves
OP=V(-1.6,3.2,0); ON=V(-.52,-.854,0)
def core(p):
    d=smin(ell(p,(0,3.42,.04),(1.27,.9,.86)),ell(p,(0,2.66,.1),(1.17,.86,.92)),.35); return smin(d,cap(m1(p),(-.7,3.8,0),(-.95,3.8,0),.45),.3)
def slv(p): return cone(m1(p),(-1.05,3.82,0),(-1.68,3.06,0),.54,.68)
def torso(p,cut=None):
    b=slv(p); d=smin(core(p),b if cut is None else smax(b,cut,.03),.14)
    x=np.abs(p[:,0]); w=np.exp(-((x-1.12)**2+(p[:,1]-3.05)**2)/.1)+.7*np.exp(-(p[:,1]-2.42)**2/.03)+.35*np.exp(-((x-1.0)**2+(p[:,1]-3.75)**2)/.12)
    return d+.015*w*np.sin(10*p[:,1]+8*x+3*p[:,2])
def vneck(p): return np.minimum(cap(p,(0,4.08,.14),(0,4.8,.24),.52,.66),cap(p,(0,4.1,.55),(0,3.86,1.02),.36,.06))
def cutsl(p): return (m1(p)-OP)@ON
def shirt(p):
    s=cutsl(p); d=torso(p,s); d=smax(d,2.27-p[:,1],.03); q=m1(p)
    d=smax(d,-np.maximum(np.maximum(cone(q,(-1.05,3.82,0),(-1.78,2.94,0),.48,.63),-(s+.4)),.05-core(p)),.03); d=smax(d,-vneck(p),.03)
    return d+.014*np.exp(-((p[:,1]-2.4)/.012)**2)-.018*(p[:,1]<2.39)
def cuff(p): t=slv(p); return smax(smax(smax(t-.025,-(t+.05),.02),np.abs(cutsl(p)+.075)-.095,.03),.01-core(p),.03)
def collar(p): t=torso(p); return smax(smax(t-.028,-(t+.07),.02),np.abs(vneck(p)-.04)-.068,.028)
def one(p):
    k=1.12; x=np.where(p[:,2]>0,p[:,0],-p[:,0])/k; y=(p[:,1]-3.2)/k; r=lambda cx,cy,hx,hy:np.maximum(np.abs(x-cx)-hx,np.abs(y-cy)-hy)
    fl=np.maximum(np.maximum(np.abs((x+.08)*.75+(y-.22)*.66)-.13,np.abs((y-.22)*.75-(x+.08)*.66)-.06),y-.33); g=np.minimum(np.minimum(r(.02,0,.075,.33),r(.02,-.29,.19,.06)),fl)*k; t=torso(p)
    return smax(np.maximum(t-.016,-(t+.03)),g,.012)
# ---------- shorts: one cloth
HN=V(-.12,-.99,.03); HO=V(-.7,1.71,.05)
def pants(p):
    q=m1(p); d=smin(ell(p,(0,2.4,.06),(1.0,.62,.79)),cone(q,(-.54,2.2,.04),(-.7,1.5,.06),.53,.63),.14)
    return d+.012*np.sin(8*np.abs(p[:,0])+9*p[:,1])*np.exp(-(np.abs(p[:,0])-.2)**2/.07)
def hem(p): return (m1(p)-HO)@HN
def shorts(p):
    s=hem(p); d=pants(p); q=m1(p); d=smax(d,s,.03); d=smax(d,-np.maximum(cone(q,(-.56,2.,.04),(-.72,1.4,.06),.5,.58),-(s+.3)),.03); d=smax(d,p[:,1]-2.6,.03)
    return d+.011*np.exp(-((s+.12)/.012)**2)+.012*np.exp(-(p[:,0]/.013)**2)*(p[:,2]>0)
def stripes(p):
    d=pants(p); a=np.arctan2(p[:,2]-.05,np.abs(p[:,0])); return smax(np.maximum(np.maximum(d-.02,-(d+.03)),np.maximum(hem(p)+.02,p[:,1]-2.5)),np.minimum(np.abs(a-.6)-.05,np.abs(a-.78)-.05)*.95,.01)
# ---------- rock
def mossy(rk,blobs,seed):
    """clean flat facets, moss only where asked"""
    def f(p,parts=False):
        d,w=rk(p,True); m=np.full(len(p),9,F)
        for c,q in blobs: m=np.minimum(m,ln(p-V(*c))-q)
        m=m+.07*noise(p,9,seed+1); g=smax(d-.026-.012*noise(p,34,seed+2),m,.02)
        return (np.minimum(d,g),w,g<d+.012) if parts else np.minimum(d,g)
    return f
def rock(f,v,n):
    ao,e=shade(f,v,n); d,w,m=f(v,True)
    k=.3*(1+.17*w+.07*noise(v,6,2))*(.12+.88*ao)*(1+.2*n[:,1])*(1+2.2*np.clip(e*1.5-.22,0,.8)-.5*np.clip(-e,0,1)); c=np.outer(k,(.94,1.,1.24))
    g=np.outer((.5+.5*ao)*(1+.25*noise(v,14,6)),(.13,.21,.025)); return np.where(m[:,None],g,c)
class Cut(Rocks):
    def __call__(s,p,ids=False):
        out=np.full(len(p),9,F); who=np.zeros(len(p),F)
        for f in s.core: out=np.minimum(out,f(p))
        for c,r_,n,d,t in s.b:
            q=(p-c)/r_; m=r_.min(); far=(ln(q)-1.02)*m; near=far<.12; v=np.maximum(far,.02)
            if near.any():
                a=(q[near]@n.T-d)*95; mx=a.max(1); v[near]=(mx+np.log(np.exp(a-mx[:,None]).sum(1)))/95*m; ft=np.sin(a.argmax(1)*7.3+t*20)
            w=v<out; out=smin(out,v,.022).astype(F)
            if ids and near.any(): z=np.zeros(len(p),F); z[near]=.5*t+.75*ft; who[w]=z[w]
        if s.clip: out=np.maximum(out,s.clip(p))
        return (out,who) if ids else out
def boulder(R,c,r,g,out=None,tone=None):
    """one round cut-stone boulder: many flat facets, one bigger flat face looking outwards"""
    n=24; i=np.arange(n)+.5; y=1-2*i/n; a=i*2.39996+g.uniform(0,6.28); h=np.sqrt(1-y*y); N=np.stack([h*np.cos(a),y,h*np.sin(a)],-1)@rot(g)+g.normal(size=(n,3))*.13
    N/=np.linalg.norm(N,axis=1)[:,None]; D=g.uniform(.86,.98,n)
    if out is not None:
        o=np.array(out)+g.normal(size=3)*.16; o/=np.linalg.norm(o); N=np.vstack([N,o]); D=np.r_[D,g.uniform(.76,.83)]
    R.b.append((V(*c),np.ones(3,F)*V(*(r if np.ndim(r) else [r]*3)),N.astype(F),D.astype(F),g.uniform(-1,1) if tone is None else tone))
def bould(body,lo,hi,n,seed,extra=(),core=(),sink=.42,fat=.64):
    """cover a body shape with round boulders of mixed size; where they meet you get deep natural cracks"""
    g=np.random.default_rng(seed); p=g.uniform(lo,hi,(9000,3)).astype(F); E=np.eye(3,dtype=F)*.01
    gr=lambda q:(lambda v:v/(ln(v)[:,None]+1e-9))(np.stack([body(q+e)-body(q-e) for e in E],-1))
    for _ in range(6): p=(p-gr(p)*body(p)[:,None]).astype(F)
    p=p[np.abs(body(p))<.01]; ix=[int(g.integers(len(p)))]; d=ln(p-p[ix[0]])
    for _ in range(n-1): i=int((d*g.uniform(.85,1.1,len(p))).argmax()); ix.append(i); d=np.minimum(d,ln(p-p[i])*g.uniform(.75,1.2))
    c=p[ix]; N=gr(c); R=Cut([],seed,core)
    for i in range(n):
        L=np.sort(ln(c-c[i]))[1:5].mean()*fat*g.uniform(.92,1.12); boulder(R,c[i]-N[i]*L*sink,L,g,N[i])
    for c_,q in extra: boulder(R,c_,q,g,(0,.4,1))
    return R
def pad(s):
    b=lambda p:ell(p,(s*1.27,4.08,0),(.6,.44,.58))
    ex=mir(s,[((1.56,4.5,-.04),.25),((1.02,4.52,-.12),.23),((1.84,4.22,.0),.2)])
    return mossy(bould(b,*bx(s,(.4,3.4,-.9),(2.1,4.8,.9)),11,133+s,ex,[lambda p:b(p)+.06]),[((s*1.25,4.62,.26),.4),((s*.84,4.42,.4),.2),((s*1.62,4.36,.38),.2)],5)
def upper(s):
    b=lambda p:cone(p,(s*1.3,3.62,0),(s*1.68,3.02,0),.38,.44); return mossy(bould(b,*bx(s,(.8,2.4,-.6),(2.3,4.1,.6)),14,151+s,(),[lambda p:b(p)+.05]),[],7)
def fore(s):
    b=lambda p:cone(p,(s*1.72,3.0,0),(s*1.95,2.45,.07),.42,.56); ex=mir(s,[((2.28,3.0,-.02),.2),((2.44,2.74,.02),.21)])
    return mossy(bould(b,*bx(s,(.9,1.6,-.9),(2.8,3.6,.9)),15,121+s,ex,[lambda p:b(p)+.06]),[((s*1.95,3.0,.44),.3),((s*2.24,2.78,.36),.24),((s*1.74,2.84,.52),.14)],9)
def fist(s):
    b=lambda p:ell(p,(s*2.0,1.93,.02),(.62,.64,.6))
    ex=mir(s,[((2.2,2.24,.5),(.31,.28,.27)),((1.74,2.2,.52),(.27,.26,.25)),((2.3,1.8,.52),(.28,.27,.27)),((1.86,1.76,.62),(.29,.27,.26)),((2.12,1.45,.42),(.32,.24,.27)),((1.68,1.46,.4),(.24,.23,.25)),((1.45,1.92,.36),(.24,.33,.27))])
    return mossy(bould(b,*bx(s,(1.1,1.1,-.9),(2.9,2.8,1.)),15,144+s,ex,[lambda p:b(p)+.05]),[],11)
def thigh(s):
    b=lambda p:cone(p,(s*.56,2.3,.02),(s*.68,1.62,.05),.33,.4); return mossy(bould(b,*bx(s,(.05,1.1,-.6),(1.3,2.8,.7)),14,161+s,(),[lambda p:b(p)+.05]),[],13)
def shin(s):
    core=lambda p:cone(p,(s*.68,1.4,.02),(s*.7,.55,-.02),.36,.25); g=np.random.default_rng(173+s); R=Cut([],1,[core])
    for (x,y,z),q in [((.62,1.5,.26),.36),((.98,1.42,.06),.28),((.7,1.5,-.2),.34),((.38,1.34,.0),.25),((.62,1.0,.24),.33),((.98,1.02,.1),.29),((.84,.98,-.24),.3),((.5,1.0,-.18),.3),((.78,.72,.12),.27),((.62,.7,-.1),.27)]:
        boulder(R,(s*x,y,z),q,g,(s*(x-.68),0,z))
    R.clip=lambda p:np.sqrt((p[:,0]-s*.7)**2+p[:,2]**2)-np.interp(p[:,1],[.4,.84,.93,2.],[.27,.33,.8,.9])
    return mossy(R,[((s*.62,1.76,.46),.2),((s*.66,1.2,.52),.2),((s*.88,1.0,.42),.14)],15)
HO_,HK=V(0,.42,.06),1.08; hq=lambda p:((p-HO_)/HK).astype(F)
def head0():
    hb=lambda p:ell(p,(0,3.76,.1),(.5,.45,.47)); ex=[((.1,4.2,.14),(.23,.19,.22)),((-.2,4.14,.06),(.18,.17,.18)),((-.42,3.94,-.02),(.17,.18,.2)),((.42,3.92,-.04),(.16,.17,.2))]
    top=bould(lambda p:hb(p)+.06,(-.6,3.2,-.5),(.6,4.3,.7),15,43,[(c,max(q)) for c,q in ex],[lambda p:hb(p)+.08]); jaw=Cut([],49); g=np.random.default_rng(4); boulder(jaw,(-.17,3.4,.36),(.32,.2,.28),g,(-.3,-.2,1)); boulder(jaw,(.2,3.4,.36),(.3,.2,.28),g,(.3,-.2,1))
    def brow(p): x=np.abs(p[:,0]); return box(np.stack([x,p[:,1]+.3*x*x-.12*np.clip(.14-x,0,1)+.012*np.sign(p[:,0])+.035*noise(p,5,6),p[:,2]+.3*x],-1),(.215,3.785,.66),(.195,.072,.13),.035)
    def rk(p,ids=True):
        fc=ell(p,(0,3.6,.24),(.46,.43,.42)); fc=smax(fc,plane(p,(0,.05,1),(0,3.6,.6)),.06)
        for sx in(-1,1): fc=smax(fc,-ell(p,(sx*.2,3.645,.64),(.165,.105,.12)),.02)
        a,w=top(p,True); a=smax(a,np.minimum(p[:,2]-.42,3.87-p[:,1]),.03); j=smin(fc,jaw(p),.05); x=p[:,0]; my=3.475-.42*x*x
        j=smax(j,-(np.maximum(np.sqrt((p[:,1]-my)**2+np.maximum(.5-p[:,2],0)**2)-.01,np.abs(x)-.21)),.015); b=brow(p)
        for sx in(-1,1): b=np.minimum(b,smax(ell(p,(sx*.2,3.645,.57),(.185,.13,.135)),3.662-.1*(x*sx-.2)-p[:,1],.012))
        d=np.minimum(np.minimum(a,j),b); return d,np.where(d==a,w,0)
    return mossy(rk,[((-.08,4.1,.32),.18),((-.36,4.0,.24),.15),((.14,4.05,.38),.15)],19)
H0=head0()
def head(p,parts=False):
    if parts: d,w,m=H0(hq(p),True); return d*HK,w,m
    return H0(hq(p))*HK
def eye(s): return lambda p: ell(hq(p),(s*.2,3.645,.57),(.155,.105,.1))*HK
def pupil(s): return lambda p: np.maximum(np.abs(eye(s)(p))-.007,(ln((hq(p)-V(s*.2+.04,3.645,.6))[:,:2])-.05)*HK)
def glow2(f,v,n): t=np.clip((hq(v)[:,1]-3.56)/.11,0,1)[:,None]; return V(1,.66,.2)*(1-t)+V(1,.36,.03)*t
# ---------- boots (tosh.py's boot, on the new foot)
BK=1.1; tosh.bl=lambda p,s: (np.stack([(p[:,0]-s*.72)*s,p[:,1],p[:,2]-.02],-1)/BK).astype(F)
def last(q):
    """boot body: tall padded ankle, instep sloping down to a round toe"""
    d=smin(cap(q,(0,.34,-.16),(0,.9,-.12),.37,.335),ell(q,(0,.3,-.2),(.385,.34,.37)),.1); d=smin(d,cap(q,(0,.6,.05),(0,.3,.64),.31,.27),.14)
    return smin(d,ell(q,(0,.27,.6),(.37,.28,.38)),.1)
def boot(s):
    def f(p):
        q=tosh.bl(p,s); u0=smax(last(q),.14-q[:,1],.03); top=.8+.12*np.clip(q[:,2]+.1,-.3,.4)
        d=smax(u0,q[:,1]-top,.05); d=smax(d,-cap(q,(0,.62,-.12),(0,1.2,-.12),.27,.33),.04); d=smin(d,smax(np.abs(u0-.01)-.05,np.abs(q[:,1]-top+.05)-.07,.06),.04)
        t=np.stack([q[:,0],(q[:,1]-.9)*.93+(q[:,2]-.24)*-.36,(q[:,2]-.24)*.93+(q[:,1]-.9)*.36],-1).astype(F); d=smin(d,box(t,(0,0,0),(.21,.17,.065),.06),.03)
        for y,z in((.83,.3),(.74,.47),(.65,.64)):
            d=np.minimum(d,smax(np.sqrt((u0-.028)**2+((q[:,2]-z)*.9-(q[:,1]-y)*.43+.5*q[:,0]**2)**2)-.05,np.maximum(np.abs(q[:,0])-.29,-q[:,2]),.05))
        sole=smax(tosh.foot2(q,.12),np.abs(q[:,1]-.17)-.07,.04); d=np.minimum(d,sole)
        for x,z in((-.26,.7),(.26,.7),(0,.88),(-.35,.32),(.35,.32),(-.26,-.32),(.26,-.32)):
            d=np.minimum(d,smax(ln((q-V(x,0,z))[:,[0,2]])-.065-.3*np.clip(q[:,1],0,.12),np.abs(q[:,1]-.07)-.07,.015))
        return d
    return f
def flash(s):
    def f(p):
        q=tosh.bl(p,s); k=q[:,2]-.55*(q[:,1]-.3); b=np.minimum(np.abs(k-.02)-.035,np.minimum(np.abs(k-.13)-.035,np.abs(k-.24)-.03))
        return np.maximum(np.maximum(np.abs(last(q))-.014,b),np.maximum(np.abs(q[:,1]-.42)-.12,.1-q[:,0]))
    return f
def leather(f,v,n): ao,e=shade(f,v,n); return np.outer(.3+.7*ao,(.68,.72,.9))
sc=lambda f:(lambda p:f(p)*BK)
ROCKC=lambda f,v,n: rock(f,v,n)
P=[('shirt','shirt',shirt,(-2.35,2.2,-1.),(2.35,4.5,1.1),.022,22000,cloth((.007,.05,.5)),'cloth'),('cuffs','shirt',cuff,(-2.5,2.6,-.85),(2.5,3.8,.85),.017,9000,cloth((.72,.75,.9)),'cloth'),('collar','shirt',collar,(-.9,3.6,-.75),(.9,4.5,1.15),.014,7000,cloth((.72,.75,.9)),'cloth'),
 ('one','shirt',one,(-.4,2.7,-1.),(.4,3.75,1.1),.011,5000,cloth((.72,.75,.9)),'cloth'),('shorts','shorts',shorts,(-1.45,1.35,-.85),(1.45,2.7,.95),.02,16000,cloth((.72,.75,.9)),'cloth'),('stripes','shorts',stripes,(-1.45,1.35,-.1),(1.45,2.7,.95),.013,5000,cloth((.007,.05,.5)),'cloth'),
 ('skull','head',head,(-.75,3.8,-.5),(.75,5.2,1.),.013,26000,rock,'rock')]
for s,k in((-1,'R'),(1,'L')):
    a=lambda lo,hi:((min(s*lo[0],s*hi[0]),lo[1],lo[2]),(max(s*lo[0],s*hi[0]),hi[1],hi[2]))
    P+=[('pad'+k,'arm'+k,pad(s),*a((.45,3.45,-.85),(2.2,5.,.85)),.016,20000,rock,'rock'),('upper'+k,'arm'+k,upper(s),*a((.8,2.4,-.6),(2.3,4.1,.6)),.022,5000,rock,'rock'),('fore'+k,'fore'+k,fore(s),*a((1.0,1.7,-.8),(2.8,3.55,.9)),.016,20000,rock,'rock'),
     ('fist'+k,'fist'+k,fist(s),*a((1.15,1.1,-.75),(2.9,2.8,1.2)),.015,28000,rock,'rock'),('thigh'+k,'leg'+k,thigh(s),*a((.05,1.1,-.6),(1.3,2.8,.7)),.022,6000,rock,'rock'),('shin'+k,'shin'+k,shin(s),*a((.1,.35,-.7),(1.35,1.85,.85)),.016,20000,rock,'rock'),
     ('boot'+k,'boot'+k,sc(boot(s)),*a((.1,-.02,-.8),(1.4,1.3,1.35)),.0155,20000,leather,'boot'),('flash'+k,'boot'+k,sc(flash(s)),*a((.1,.1,-.8),(1.4,.9,1.3)),.013,3000,cloth((.3,.4,.68)),'boot'),
     ('eye'+k,'head',eye(s),(s*.21-.24,4.2,.45),(s*.21+.24,4.6,.85),.014,2000,glow2,'eye'),('pupil'+k,'head',pupil(s),(s*.21-.1,4.3,.6),(s*.21+.2,4.55,.85),.007,900,flat((.1,.028,.005)),'pupil')]
tosh.P=P; tosh.LO=V(-3,-.1,-1.4); tosh.SHP=(121,109,62)
if __name__=='__main__':
    sc_=trimesh.Scene(); nf=0
    with Pool(4) as pool: G0=np.min(pool.map(tosh.field,range(len(P)),chunksize=1),0)
    with Pool(4,tosh.init,(G0,)) as pool:
        for i,v,t,n,c in pool.imap_unordered(tosh.run,range(len(P)),chunksize=1):
            nm,b,*_,mat=P[i]; nf+=len(t); m=trimesh.Trimesh(v,t,vertex_normals=n,process=False); m.visual=trimesh.visual.ColorVisuals(m,vertex_colors=np.c_[(c*255).astype(np.uint8),np.full(len(c),255,np.uint8)]); sc_.add_geometry(m,node_name=f'{b}__{nm}__{mat}',geom_name=nm)
    sc_.export('stone_hero.glb'); json.dump({k:dict(parent=p,pos=list(w)) for k,(p,w) in J.items()},open('stone_bones.json','w')); print('faces',nf)
