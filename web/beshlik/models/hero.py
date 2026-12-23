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
    d=smin(ell(p,(0,3.42,.04),(1.27,.88,.82)),ell(p,(0,2.74,.3),(1.13,.78,1.02)),.35); d=smin(d,ell(p,(0,3.62,-.4),(1.0,.66,.68)),.3); d=smin(d,ell(p,(0,2.6,-.2),(1.0,.62,.72)),.3); d=smin(d,ell(m1(p),(-.48,3.5,.42),(.56,.42,.52)),.22); return smin(d,cap(m1(p),(-.7,3.8,0),(-.95,3.8,0),.45),.3)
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
    q=m1(p); d=smin(smin(ell(p,(0,2.4,.06),(1.0,.62,.79)),ell(q,(-.42,2.16,-.2),(.54,.46,.5)),.2),cone(q,(-.54,2.2,.04),(-.7,1.5,.06),.53,.63),.14)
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
        m=m+.07*noise(p,9,seed+1); g=smax(d-.013-.007*noise(p,34,seed+2),m+.02,.03)
        return (np.minimum(d,g),w,m) if parts else np.minimum(d,g)
    return f
def rock(f,v,n):
    ao,e=shade(f,v,n); d,w,m=f(v,True)
    k=.3*(1+.17*w+.07*noise(v,6,2))*(.12+.88*ao)*(1+.2*n[:,1])*(1+2.2*np.clip(e*1.5-.22,0,.8)-.5*np.clip(-e,0,1)); c=np.outer(k,(.94,1.,1.24))
    return np.c_[c,np.clip(.5-m*2.2,0,1)]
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
    return mossy(bould(b,*bx(s,(.4,3.4,-.9),(2.1,4.8,.9)),11,133+s,ex,[lambda p:b(p)+.06]),[((s*1.25,4.62,.26),.4),((s*.84,4.42,.4),.2),((s*1.62,4.36,.38),.2),((s*1.2,4.6,-.34),.36),((s*1.66,4.3,-.42),.2)],5)
def upper(s):
    b=lambda p:cone(p,(s*1.3,3.62,0),(s*1.68,3.02,0),.38,.44); return mossy(bould(b,*bx(s,(.8,2.4,-.6),(2.3,4.1,.6)),14,151+s,(),[lambda p:b(p)+.05]),[],7)
def fore(s):
    b=lambda p:cone(p,(s*1.72,3.0,0),(s*1.95,2.45,.07),.42,.56); ex=mir(s,[((2.28,3.0,-.02),.2),((2.44,2.74,.02),.21)])
    return mossy(bould(b,*bx(s,(.9,1.6,-.9),(2.8,3.6,.9)),15,121+s,ex,[lambda p:b(p)+.06]),[((s*1.95,3.0,.44),.3),((s*2.24,2.78,.36),.24),((s*1.74,2.84,.52),.14),((s*2.05,2.92,-.46),.3)],9)
def fist(s):
    """closed hand: back of the hand, three thick fingers curled in two rows, thumb across the inner side"""
    b=lambda p:ell(p,(s*2.0,1.95,-.08),(.6,.62,.5))
    fg=[]
    for k in range(3):
        x=1.62+.39*k; dy=(.0,.05,-.02)[k]; fg+=[((x,2.1+dy,.5),(.205,.36,.3)),((x+.01,1.56+dy,.47),(.2,.25,.32))]
    ex=mir(s,fg+[((1.38,2.1,.28),(.25,.4,.3)),((1.45,1.72,.5),(.21,.24,.24))])
    return mossy(bould(b,*bx(s,(1.1,1.1,-.9),(2.9,2.8,1.)),9,144+s,ex,[lambda p:b(p)+.05]),[],11)
def openh(s):
    """open goalkeeper hand: wide palm, three spread fingers of three stones each, thumb out to the inner side"""
    g=np.random.default_rng(77+s); chain=[]
    for x,a in((1.6,-.24),(2.06,.04),(2.5,.3)):
        d=V(np.sin(a),-np.cos(a),0); b0=V(x,1.72+.06*(a==.04),.04)
        for k,(t,w,l) in enumerate(((.0,.265,.27),(.36,.25,.25),(.69,.22,.23))): c=b0+d*t; chain.append(((c[0],c[1],c[2]+.05*k),(w,l,w*1.05),(0,0,1)))
    chain+=[((1.44,2.12,.12),(.28,.28,.28),(-1,0,.6)),((1.17,1.92,.2),(.25,.26,.25),(-1,0,.6)),((.95,1.69,.27),(.21,.23,.21),(-1,0,.6))]
    palm=[((1.78,2.08,.02),(.33,.34,.33)),((2.14,2.12,.04),(.34,.35,.34)),((2.44,2.05,.0),(.27,.33,.29)),((1.95,2.36,.0),(.4,.3,.38)),((1.98,1.9,-.08),(.42,.3,.27))]
    R=Cut([],201+s,[lambda p:ell(p,(s*2.02,2.1,-.02),(.52,.4,.24))])
    for c,q,o in chain+[(c,q,(0,0,1)) for c,q in palm]: boulder(R,(s*c[0],c[1],c[2]),q,g,(s*o[0],o[1],o[2]))
    return mossy(R,[],11)
def thigh(s):
    b=lambda p:cone(p,(s*.56,2.3,.02),(s*.68,1.62,.05),.33,.4); return mossy(bould(b,*bx(s,(.05,1.1,-.6),(1.3,2.8,.7)),14,161+s,(),[lambda p:b(p)+.05]),[],13)
def shin(s):
    core=lambda p:cone(p,(s*.68,1.4,.02),(s*.7,.55,-.02),.36,.25); g=np.random.default_rng(173+s); R=Cut([],1,[core])
    for (x,y,z),q in [((.62,1.5,.26),.36),((.98,1.42,.06),.28),((.7,1.5,-.2),.34),((.38,1.34,.0),.25),((.62,1.0,.24),.33),((.98,1.02,.1),.29),((.84,.98,-.24),.3),((.5,1.0,-.18),.3),((.78,.72,.12),.27),((.62,.7,-.1),.27)]:
        boulder(R,(s*x,y,z),q,g,(s*(x-.68),0,z))
    R.clip=lambda p:np.sqrt((p[:,0]-s*.7)**2+p[:,2]**2)-np.interp(p[:,1],[.4,.62,.74,2.],[.27,.32,.8,.9])
    return mossy(R,[((s*.62,1.76,.46),.2),((s*.66,1.2,.52),.2),((s*.88,1.0,.42),.14),((s*.7,1.2,-.5),.24)],15)
HO_,HK=V(0,.45,.08),1.1; hq=lambda p:((p-HO_)/HK).astype(F)
def wedge(R,c,r,seed,up):
    """pointed cut stone, tip along `up`"""
    g=np.random.default_rng(seed); u=np.array(up,float)/np.linalg.norm(up); e=np.cross(u,[.3,.2,1]); e/=np.linalg.norm(e); w=np.cross(u,e); n=6; a=np.arange(n)*2*np.pi/n+g.uniform(0,6)+g.uniform(-.25,.25,n); k=g.uniform(.75,1.25,n)
    N=np.cos(a)[:,None]*e+np.sin(a)[:,None]*w+k[:,None]*u; N2=np.cos(a+.5)[:,None]*e+np.sin(a+.5)[:,None]*w-.25*u; N=np.vstack([N,N2,-u]); N/=np.linalg.norm(N,axis=1)[:,None]
    R.b.append((V(*c),V(*r),N.astype(F),np.r_[g.uniform(.6,.72,n),g.uniform(.74,.86,n),.8].astype(F),g.uniform(-1,1)))
def head0():
    hb=lambda p:ell(p,(0,3.76,.06),(.5,.45,.45))
    top=bould(lambda p:hb(p)+.06,(-.6,3.2,-.5),(.6,4.3,.7),13,43,(),[lambda p:hb(p)+.07])
    for i,(c,q,u) in enumerate([((.1,4.13,.12),(.42,.42,.38),(.12,1,.1)),((-.2,4.1,.0),(.28,.32,.3),(-.25,1,0)),((-.44,3.98,.08),(.27,.3,.28),(-.7,1,.15)),((-.5,3.72,.08),(.22,.24,.25),(-1,.35,.2)),((.42,3.95,.04),(.27,.3,.3),(.7,1,.1)),((.5,3.72,.06),(.2,.24,.25),(1,.35,.2))]): wedge(top,c,q,60+i,u)
    face=Cut([],52,[lambda p:smin(ell(p,(0,3.6,.2),(.49,.44,.5)),ell(p,(0,3.4,.2),(.5,.34,.5)),.1)])
    fp=[(V(*n)/ln(V(*n)),o) for n,o in [((0,.05,1),.6),((-.75,-.1,.7),.545),((.75,-.1,.7),.545),((-.5,-.75,.6),.62),((.5,-.75,.6),.62),((-1,.1,.1),.44),((1,.1,.1),.44)]]
    chin=Cut([],53); boulder(chin,(.0,3.315,.33),(.36,.19,.33),np.random.default_rng(9),(0,.1,1))
    def brow(p):
        """two overhanging cut slabs: flat straight underside, sloped top face, meeting in a deep frown"""
        x=np.abs(p[:,0]); q=np.stack([x-.225,p[:,1]-3.765-.13*(x-.2)-.03*np.sign(p[:,0])*x,p[:,2]-.56+.36*np.maximum(x-.12,0)],-1); d=np.full(len(p),-9.,F)
        for n,o in [((0,-1,.0),.085),((0,.5,.86),.155),((0,-.35,.94),.165),((-1,0,.12),.2),((-.6,.55,.6),.2),((1,.1,.25),.235),((.6,.65,.45),.2),((.55,-.2,.8),.205),((0,1,0),.15),((0,0,-1),.3)]:
            n=V(*n); n=n/ln(n); d=smax(d,q@n-o,.012)
        return d
    def rk(p,ids=True):
        c0=V(0,3.6,.1); fc=face(p)
        for n,o in fp: fc=smax(fc,(p-c0*V(1,1,0))@n-o,.02)
        x=p[:,0]; ax=np.abs(x)
        for sx in(-1,1): fc=smax(fc,-np.maximum((np.sqrt(((x-sx*.2)/.152)**2+((p[:,1]-3.65)/.136)**2)-1)*.15,.4-p[:,2]),.02)
        my=3.468-.5*x*x-.02*x; lip=np.sqrt((p[:,1]-my)**2+np.maximum(.45-p[:,2],0)**2)
        ch=smax(fc-.022,p[:,1]-my+.006,.02); 
        j=np.minimum(fc,ch); j=smax(j,-np.maximum(lip-.006,ax-.27),.012)
        a,w=top(p,True); a=smax(a,np.minimum(p[:,2]-.4,3.9-p[:,1]),.03); b=brow(p)
        d=np.minimum(np.minimum(a,j),b); return d,np.where(d==a,w,.25*np.sign(x)*(d==b))
    return mossy(rk,[((-.2,4.04,.32),.17),((.02,4.06,.4),.15),((.24,4.0,.4),.12),((-.52,3.78,.24),.1),((.05,4.08,-.3),.24),((-.3,3.8,-.42),.15)],19)
H0=head0()
def head(p,parts=False):
    if parts: d,w,m=H0(hq(p),True); return d*HK,w,m
    return H0(hq(p))*HK
def eq(p): q=hq(p).copy(); q[:,2]+=.32*(np.abs(q[:,0])-.2); return q
def eye(s): return lambda p: ell(eq(p),(s*.2,3.65,.465),(.158,.142,.1))*HK
def pupil(s): return lambda p: np.maximum(np.abs(eye(s)(p))-.007,(ln((hq(p)-V(s*.2-s*.04,3.665,.6))[:,:2])-.052)*HK)
def glow2(f,v,n):
    q=hq(v); t=np.clip((q[:,1]-3.535)/.145,0,1)[:,None]**1.4; c=V(1,.56,.09)*(1-t)+V(.95,.25,.005)*t; e=np.sqrt(((np.abs(q[:,0])-.2)/.152)**2+((q[:,1]-3.65)/.136)**2); return c*(1-.7*np.clip((e-.82)/.16,0,1))[:,None]
# ---------- boots (tosh.py's boot, on the new foot)
BK=1.1; tosh.bl=lambda p,s: (np.stack([(p[:,0]-s*.72)*s,p[:,1],p[:,2]-.02],-1)/BK).astype(F)
def last(q):
    """low football boot: round heel, instep sloping to a long wide toe"""
    d=smin(cap(q,(0,.35,-.14),(0,.64,-.12),.375,.345),ell(q,(0,.29,-.2),(.395,.34,.38)),.1); d=smin(d,cap(q,(0,.5,.08),(0,.27,.66),.33,.27),.12)
    d=smin(d,ell(q,(0,.23,.18),(.41,.27,.62)),.08); return smin(d,ell(q,(0,.22,.64),(.43,.255,.39)),.12)
def boot(s):
    def f(p):
        q=tosh.bl(p,s); u0=smax(last(q),.14-q[:,1],.03); x,y,z=q.T; ax=np.abs(x); top=.58+.42*np.clip(z+.08,0,.4)+.1*np.clip(-z-.3,0,.3); al=lambda y0,z0:(z-z0)*.93-(y-y0)*.37
        d=smax(u0,y-top,.04); d=smax(d,-cap(q,(0,.5,-.12),(0,1.2,-.12),.28,.33),.04); d=smin(d,smax(np.abs(u0-.005)-.05,np.abs(y-top+.04)-.06,.06),.05)      # padded collar
        d=d+.008*np.exp(-(al(.6,.62+0)+.9*ax**2-.12)**2/.00012)*(y>.27)+.007*np.exp(-((y-.33-.35*np.clip(.35-z,0,.3))/.011)**2)*(z<.35)*(z>-.35)                  # two soft seams
        t=np.stack([x,(y-.8)*.99+(z-.43)*-.12,(z-.43)*.99+(y-.8)*.12+.35*x*x],-1).astype(F); d=smin(d,box(t,(0,-.13+.12*0,0),(.25,.19,.07),.068),.13); d0=d                         # big tongue
        for y0,z0 in((.775,.33),(.70,.445),(.635,.56),(.57,.675)):
            d=smin(d,smax(np.sqrt((np.maximum(np.abs(d0-.008)-.012,0)*1.1)**2+np.maximum(np.abs(al(y0,z0)+.55*x*x)-.02,0)**2)-.024,ax-.3,.03),.008)              # flat straps
        q2=q.copy(); q2[:,1]=.25; sole=smax(last(q2)-.03,np.abs(y-.175)-.065,.035); d=smin(d,sole,.018)
        for a,b in((-.27,.72),(.27,.72),(0,.9),(-.35,.32),(.35,.32),(-.26,-.32),(.26,-.32)):
            d=np.minimum(d,smax(ln((q-V(a,0,b))[:,[0,2]])-.07-.3*np.clip(y,0,.12),np.abs(y-.07)-.07,.015))
        return d
    return f
def flash(s):
    def f(p):
        q=tosh.bl(p,s); k=q[:,2]+.75*(q[:,1]-.4); b=np.minimum(np.abs(k-.0)-.034,np.minimum(np.abs(k-.12)-.034,np.abs(k-.24)-.034))
        return np.maximum(np.maximum(np.abs(last(q))-.012,b),np.maximum(np.abs(q[:,1]-.42)-.1,.1-np.abs(q[:,0])))
    return f
def leather(f,v,n): ao,e=shade(f,v,n); return np.outer((.42+.58*ao)*(1-.15*np.clip(-e*1.5,0,1)),(.68,.72,.9))
sc=lambda f:(lambda p:f(p)*BK)
ROCKC=lambda f,v,n: rock(f,v,n)
P=[('shirt','shirt',shirt,(-2.35,2.2,-1.25),(2.35,4.5,1.5),.022,22000,cloth((.007,.05,.5)),'cloth'),('cuffs','shirt',cuff,(-2.5,2.6,-.85),(2.5,3.8,.85),.017,9000,cloth((.72,.75,.9)),'cloth'),('collar','shirt',collar,(-.9,3.6,-1.25),(.9,4.5,1.4),.014,7000,cloth((.72,.75,.9)),'cloth'),
 ('one','shirt',one,(-.4,2.7,-1.25),(.4,3.75,1.5),.011,5000,cloth((.72,.75,.9)),'cloth'),('shorts','shorts',shorts,(-1.45,1.35,-1.),(1.45,2.7,1.),.02,16000,cloth((.72,.75,.9)),'cloth'),('stripes','shorts',stripes,(-1.45,1.35,-.1),(1.45,2.7,.95),.013,5000,cloth((.007,.05,.5)),'cloth'),
 ('skull','head',head,(-.75,3.8,-.5),(.75,5.35,1.),.013,26000,rock,'rock')]
for s,k in((-1,'R'),(1,'L')):
    a=lambda lo,hi:((min(s*lo[0],s*hi[0]),lo[1],lo[2]),(max(s*lo[0],s*hi[0]),hi[1],hi[2]))
    P+=[('pad'+k,'sho'+k,pad(s),*a((.45,3.45,-.85),(2.2,5.,.85)),.016,20000,rock,'rock'),('upper'+k,'arm'+k,upper(s),*a((.8,2.4,-.6),(2.3,4.1,.6)),.022,5000,rock,'rock'),('fore'+k,'fore'+k,fore(s),*a((1.0,1.7,-.8),(2.8,3.55,.9)),.016,20000,rock,'rock'),
     ('open'+k,'open'+k,openh(s),*a((.65,.5,-.55),(3.15,2.8,.8)),.014,26000,rock,'rock'),('fist'+k,'fist'+k,fist(s),*a((1.15,1.1,-.75),(2.9,2.8,1.2)),.015,28000,rock,'rock'),('thigh'+k,'leg'+k,thigh(s),*a((.05,1.1,-.6),(1.3,2.8,.7)),.022,6000,rock,'rock'),('shin'+k,'shin'+k,shin(s),*a((.1,.35,-.7),(1.35,1.85,.85)),.016,20000,rock,'rock'),
     ('boot'+k,'boot'+k,sc(boot(s)),*a((.1,-.02,-.8),(1.4,1.3,1.35)),.0115,60000,leather,'boot'),('flash'+k,'boot'+k,sc(flash(s)),*a((.1,.1,-.8),(1.4,.9,1.3)),.011,9000,flat((.36,.47,.8)),'boot'),
     ('eye'+k,'head',eye(s),(s*.21-.24,4.1,.45),(s*.21+.24,4.65,.9),.012,3000,glow2,'eye'),('pupil'+k,'head',pupil(s),(s*.21-.2,4.25,.55),(s*.21+.2,4.6,.85),.007,900,flat((.3,.085,.0)),'pupil')]
SLV=(.03,.34,.6)                # shirt: where the sleeve starts, blend width, inner limit
tosh.P=P; tosh.LO=V(-3,-.1,-1.4); tosh.SHP=(121,109,62)
import os
LITE=float(os.environ.get('LITE',1))                 # LITE=.055 hero.py 2.2 -> light match version, stone_lite.bin
def run(i):
    if hasattr(P[i][2],'exact'): v,t,nn,c=P[i][2].exact(P[i][7]); return i,v,t,nn,np.c_[c if P[i][8] in('glow','arc','veil','sand','wind') else c*(tosh.contact(v,nn)[:,None]**V(.6,.5,.4)),np.ones(len(v))]   # cut gems: exact flat facets
    n,g,f,lo,hi,h,k,col,m=P[i]; v,t,nn=mesh(f,lo,hi,h*tosh.S,max(200,int(k*LITE))); c=np.clip(col(f,v,nn),0,1); a=c[:,3] if c.shape[1]==4 else np.ones(len(c)); c=c[:,:3]
    if g=='shirt': u=np.clip((core(v.astype(F))-SLV[0])/SLV[1],0,1)*(np.abs(v[:,0])>SLV[2]); a=(u*u*(3-2*u))**2
    if n.startswith('boot'):                                        # smooth mesh normals: clean creases
        w_=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); nn=np.zeros_like(v)
        for q in range(3): np.add.at(nn,t[:,q],w_)
        nn/=np.maximum(ln(nn),1e-12)[:,None]
    if m not in('eye','pupil') and not n.startswith(('open','thigh','shin')): c=c*(tosh.contact(v,nn)[:,None]**V(.85,.8,.7))
    return i,v,t,nn,np.c_[c,a]
def pack_file(L,path):
    import gzip
    head=[]; data=[]; d8=lambda a:np.diff(a.astype(np.int64),axis=0,prepend=0)
    for (nm,b,mat),v,t,n,c in L:
        t=t.reshape(-1); u,first=np.unique(t,return_index=True); o=u[np.argsort(first)]; inv=np.zeros(len(v),int); inv[o]=np.arange(len(o)); t=inv[t]; v,n,c=v[o],n[o],c[o]      # order of first use
        lo=v.min(0); sz=(v.max(0)-lo).max(); q=np.round((v-lo)/sz*65535).astype(int); head.append(dict(n=nm,b=b,m=mat,v=len(v),i=len(t),lo=[round(float(x),6) for x in lo],s=float(sz)))
        two=lambda a:(lambda z:[(z&255).astype(np.uint8).tobytes(),(z>>8&255).astype(np.uint8).tobytes()])(a.astype(np.int64)&65535)
        for k in range(3): data+=two(d8(q[:,k]))
        for k in range(3): data.append((d8(np.round(n[:,k]*127))&255).astype(np.uint8).tobytes())
        c8=np.round(np.sqrt(c)*255)                                   # sqrt keeps dark colours smooth
        for k in range(4): data.append((d8(c8[:,k])&255).astype(np.uint8).tobytes())
        hi=np.maximum.accumulate(np.r_[-1,t[:-1]])+1; z=hi-t                 # distance back from the newest vertex
        assert z.min()>=0 and z.max()<2**24; data+=[(z>>s_&255).astype(np.uint8).tobytes() for s_ in(0,8,16)]
    j=json.dumps(head).encode(); raw=len(j).to_bytes(4,'little')+j+b''.join(data); open(path,'wb').write(gzip.compress(raw,9)); return len(raw)
WARP=None
def run2(i): r=run(i); return r if WARP is None else (r[0],WARP(r[1]),*r[2:])
def build(out,J):
    with Pool(4) as pool: G0=np.min(pool.map(tosh.field,[i for i in range(len(P)) if not P[i][0].startswith('open')],chunksize=1),0)   # the spare open hands cast no contact shade
    with Pool(4,tosh.init,(G0,)) as pool: R_=sorted(pool.imap_unordered(run2,range(len(P)),chunksize=1),key=lambda x:x[0])
    pack_file([((P[i][0],P[i][1],P[i][-1]),v,t,n,c) for i,v,t,n,c in R_],f'{out}_hero.bin' if LITE==1 else f'{out}_lite.bin'); json.dump({k:dict(parent=p,pos=[float(x) for x in w]) for k,(p,w) in J.items()},open(f'{out}_bones.json','w')); print(out,'faces',sum(len(x[2]) for x in R_))
if __name__=='__main__': build('stone',J)
