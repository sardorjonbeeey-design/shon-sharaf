#!/usr/bin/env python3
"""Iron (Temir / Железо), number 5: broad steel body, box head with a magnet on top -> iron_hero.bin. Same skeleton as the slim ones, widened."""
from flow import *
import athlete as A,hero; A.EX,A.EY,A.EA,A.EB,A.BY,A.BS=.31,4.47,.2,.19,4.56,.32
D0,D1=V(.055,.065,.095),V(.13,.15,.21); S0,S1=V(.25,.28,.36),V(.62,.67,.78); g=np.random.default_rng(3)
def steelc(a,b,sc=1.):
    def c(f,v,n): ao,e=shade(f,v,n); t=np.clip(.5+.2*n[:,1]+.2*noise(v,2.4,5)+.8*np.clip(e,-1,1),0,1)[:,None]; return (a+(b-a)*t)*np.clip(.3+.8*ao,0,1)[:,None]
    return c
LIGHT,DARK=steelc(S0,S1),steelc(D0,D1)
# head: a bevelled box, a little wider at the top
HB=lambda p:box(p,(0,4.34,.04),(.78,.60,.58),.09); A.face=lambda p:smax(HB(p),(np.abs(p[:,0])+np.abs(p[:,1]-4.34)-1.2)*.707,.03)
FQ=A.face
def seam(p): return FQ(p)+.02*np.exp(-((np.abs(p[:,0])-.70)/.012)**2)*(p[:,2]<.3)
def riv(L,r=.062):
    def f(p):
        d=np.full(len(p),9,F)
        for x,y,z in L: d=np.minimum(d,ell(p,(x,y,z),(r,r,r*.7)))
        return d
    return f
P=kit('5'); F_=features((.02,.2,.62),(.004,.012,.06),dict(line=(.03,.04,.08),sh=((.4,.46,.62),(.66,.72,.85))))[:2]; P+=F_
P.append(('skull','head',seam,(-1.,3.6,-.7),(1.,5.1,.8),.0145,26000,LIGHT,'steel')); P.append(('rivH','head',riv([(s*x,y,.6) for s in(-1,1) for x,y in((.64,4.80),(.64,3.90))]),(-.8,3.75,.45),(.8,4.95,.75),.012,3000,LIGHT,'steel'))
def ears(p): q=np.stack([np.abs(p[:,0]),p[:,1]-4.42,p[:,2]+.02],1); r=np.sqrt(q[:,1]**2+q[:,2]**2); d=smax(r-.27,np.abs(q[:,0]-.88)-.14,.03); d=np.minimum(d,smax(r-.2,np.abs(q[:,0]-.99)-.09,.03)); return smax(d,-smax(np.abs(r-.115)-.025,1.05-q[:,0],.01),.01)
P.append(('ears','head',ears,(-1.2,4.05,-.4),(1.2,4.8,.36),.0135,12000,LIGHT,'steel'))
def brows(p):
    """two steel bars, angry"""
    q=np.stack([np.abs(p[:,0])-.33,p[:,1]-4.67,p[:,2]-.66],1); c,s=np.cos(.36),np.sin(.36); q=np.stack([q[:,0]*c+q[:,1]*s,-q[:,0]*s+q[:,1]*c,q[:,2]],1).astype(F); return box(q,(0,0,0),(.235,.068,.1),.03)
P.append(('brows','head',brows,(-.8,4.4,.45),(.8,5.,.85),.0115,6000,steelc(S0*.6,S1*.72),'steel'))
P.append(painted(lambda x:4.045-.55*x*x-.02*x,lambda x:4.015-.62*x*x-.02*x,lambda x,y,m:np.tile(V(.03,.04,.07),(len(x),1)),.36))
def mag(p):
    """horseshoe standing on the head"""
    x,y,z=p[:,0]-.04,p[:,1]-5.62,p[:,2]+.02; r=np.sqrt(x*x+y*y); arc=np.where(y<0,np.abs(r-.60),np.abs(np.abs(x)-.60)); q=np.stack([arc-.235,np.abs(z)-.235],1); d=ln(np.maximum(q+.05,0))+np.minimum(q.max(1)+.05,0)-.05; return smax(d,y-.78,.03)
def magc(f,v,n):
    ao,e=shade(f,v,n); y=v[:,1]-5.62; s=((y>.36)|((np.abs(v[:,0]-.04)<.12)&(y<0))); c=np.where(s[:,None],V(.55,.6,.72),V(.72,.025,.02)); c=np.where((np.abs(y-.36)<.014)[:,None],V(.12,.02,.03),c); return c*np.clip(.45+.65*ao,0,1)[:,None]*(1+.25*np.clip(e,-1,1))[:,None]
def part_(k): return lambda p:smax(mag(p),dict(tip=.365-(p[:,1]-5.62),mid=np.maximum(np.abs(p[:,0]-.04)-.13,p[:,1]-5.3),red=np.maximum(p[:,1]-5.62-.36,np.minimum(.135-np.abs(p[:,0]-.04),5.3-p[:,1])))[k],.012)
def paintc(c): return lambda f,v,n:(lambda ao,e:np.outer(np.clip(.45+.65*ao,0,1)*(1+.25*np.clip(e,-1,1)),c))(*shade(f,v,n))
for k,c,m in(('tip',(.55,.6,.72),'steel'),('mid',(.45,.5,.62),'steel'),('red',(.72,.025,.02),'boot')): P.append(('mag'+k,'head',part_(k),(-.95,4.7,-.36),(1.05,6.5,.34),.0125,12000,paintc(V(*c)),m))
put_(P,'neck','chest',lambda p:np.minimum(cap(p,(0,3.35,-.02),(0,3.95,0),.3,.3),smax(np.sqrt(p[:,0]**2+p[:,2]**2)-.36,np.abs(p[:,1]-3.68)-.05,.02)),.014,4000,DARK,'steel',0,((-.5,2.9,-.5),(.5,4.4,.5)))
# ---------- limbs: dark joints inside bright riveted bands
def cylb(p,a,b,r0,r1,w=0.):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); u=((b-a)/L).astype(F); q=p-a.astype(F); h=q@u; r=ln(q-h[:,None]*u); R_=r0+(r1-r0)*np.clip(h/L,0,1); return smax(r-R_,np.abs(h-L/2)-L/2,.035)
def studs(a,b,r,n,z=.045):
    a,b=np.array(a,float),np.array(b,float); m=(a+b)/2; u=(b-a)/np.linalg.norm(b-a); e=np.cross(u,[0,0,1.]); e/=np.linalg.norm(e); f=np.cross(u,e); C=[m+r*(np.cos(t)*e+np.sin(t)*f) for t in np.arange(n)*2*np.pi/n+.3]
    def d(p):
        o=np.full(len(p),9,F)
        for c in C: o=np.minimum(o,ln(p-c.astype(F))-z)
        return o
    return d
def plates(L): 
    def f(p):
        d=np.full(len(p),9,F)
        for q in L: d=np.minimum(d,q(p))
        return d
    return f
for s in(-1,1):
    k=SG[s]; M=lambda f,s=s:(lambda p:f(p*V(s,1,1)))
    put_(P,'upper'+k,'arm'+k,M(lambda p:cylb(p,(.9,3.0,0),(1.12,2.64,0),.21,.23)),.0125,5000,DARK,'steel',s)
    w=((1.10,2.72,0),(1.215,2.46,.02)); w2=((1.205,2.50,.02),(1.30,2.24,.04)); put_(P,'fore'+k,'fore'+k,M(plates([lambda p:cylb(p,*w,.30,.335),lambda p:cylb(p,*w2,.37,.325),studs(*w,.325,8),studs(*w2,.355,8),lambda p:cylb(p,(1.12,2.6,0),(1.34,2.12,.05),.2,.2)])),.0115,20000,LIGHT,'steel',s)
    put_(P,'fist'+k,'fist'+k,soft(fist(s),130,.01),.0095,17000,LIGHT,'steel',s)
    put_(P,'thigh'+k,'leg'+k,M(plates([lambda p:cylb(p,(.385,1.6,.02),(.39,1.2,.03),.235,.235)])),.0125,5000,DARK,'steel',s)
    kb=((.395,1.10,.02),(.405,.80,.0)); kp=soft([poly(lambda p,c=c,r=r:ell(p,c,r),(0,.8,-.4),(.9,1.6,.6),14,5+i,sink=0,jit=.15) for i,(c,r) in enumerate([((.39,1.27,.16),(.17,.15,.17)),((.53,1.16,.08),(.13,.14,.17)),((.27,1.15,.12),(.13,.12,.16))])],90)
    put_(P,'shinD'+k,'shin'+k,M(plates([lambda p:cylb(p,(.39,1.26,.03),(.415,.2,-.05),.225,.21),kp])),.0125,9000,DARK,'steel',s)
    put_(P,'shin'+k,'shin'+k,M(plates([lambda p:cylb(p,*kb,.345,.33),lambda p:np.minimum(cylb(p,(.394,1.13,.02),(.396,1.06,.02),.365,.365),cylb(p,(.404,.84,.0),(.406,.77,.0),.35,.35)),studs(*kb,.335,9)])),.0115,12000,LIGHT,'steel',s)
    put_(P,'ankle'+k,'boot'+k,M(lambda p:cap(p,(.42,.3,-.055),(.415,.47,-.05),.25,.24)),.0125,2000,DARK,'steel',s)
# ---------- the wide build: shoulders +45%, hips +22%, deeper chest; the head keeps its shape
HEAD={i for i,q in enumerate(P) if q[1]=='head'}; LX=[0,.55,1.2,1.9,2.4,3.1,3.6,3.8]; WX=[1.15,1.18,1.26,1.27,1.42,1.62,1.5,1.2]; WZ=[1.12,1.15,1.24,1.3,1.38,1.46,1.3,1.1]
def wide(v): v=np.array(v,F); y=v[...,1].copy(); v[...,0]*=np.interp(y,LX,WX).astype(F); v[...,2]*=np.interp(y,LX,WZ).astype(F); return v
def run3(i): r=hero.run(i); q=np.array(r[1],F); q=A.longer(q) if i in HEAD else A.longer(wide(q)); return (r[0],q,*r[2:])
if __name__=='__main__':
    hero.run2=run3; hero.P=tosh.P=P; hero.core=trunk; hero.SLV=(.02,.2,.4); tosh.LO=V(-3,-.1,-1.4); tosh.SHP=(121,130,62)
    hero.build('iron',{k:(p,A.longer(wide(np.array(w))) if k!='head' else A.longer(np.array(w))) for k,(p,w) in J.items()})
