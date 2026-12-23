#!/usr/bin/env python3
"""Sand (Qum / Песок), number 6: packed desert sand, a wrapped turban with loose tails, grains streaming round him -> sand_hero.bin"""
from flow import *
import athlete as A; A.EX,A.EA,A.EB,A.BY=.37,.27,.265,4.51
PX=pixels(514,314,.31); S0,S1,S2=V(.46,.19,.03),V(.92,.52,.12),V(1.,.80,.34)
def dune(f,v,n):
    ao,e=shade(f,v,n); t=np.clip(.5+.3*n[:,1]+.22*noise(v,3.,6)+.55*np.clip(e,-1,1),0,1)[:,None]; c=np.where(t<.5,S0+(S1-S0)*2*t,S1+(S2-S1)*(2*t-1)); return c*np.clip(.3+.8*ao,0,1)[:,None]
def pt(x,y,z): a,b=PX(x,y); return (a,b,z)
TL=[Tongue([pt(*q) for q in P_],w,n=20) for P_,w in [([(500,120,-.1),(420,95,-.12),(370,70,-.15),(325,62,-.18),(345,95,-.18)],.46),([(520,100,-.1),(440,55,-.1),(400,30,-.12),(375,45,-.12)],.34),([(360,190,-.1),(290,150,-.12),(240,115,-.15),(232,140,-.15)],.36),([(330,250,-.3),(230,240,-.35),(160,270,-.35),(150,315,-.3),(215,340,-.3),(330,352,-.35)],.21)]]
BANDS=[((.42,.9,-.05),.52,.2,.0),((.12,.98,.1),.80,.17,.03),((-.25,.95,.15),.42,.18,.025),((-.5,.85,.1),.12,.19,.045),((.62,.78,-.05),.2,.17,.05),((.3,.93,-.2),.98,.2,-.01),((-.75,.62,.0),-.22,.2,.03),((.85,.5,-.1),-.2,.19,.015),((.1,.9,-.42),.3,.2,.03),((-.2,.8,-.55),.05,.22,.03),((.3,.6,-.74),-.1,.24,.02)]
def head(p):
    c=V(0,4.72,-.1); base=ell(p,(0,4.95,-.12),(1.14,.84,1.0)); d=base+.05
    for n,o,w,up in BANDS: n=V(*n)/np.linalg.norm(n); s=(p-c)@n-o; r=np.clip(np.abs(s)/w,0,1.4); d=np.minimum(d,smax(base-.05-up*1.5+.11*r**2.2,(np.abs(s)-w)*.9,.02))
    d=smin(d,smax(ell(p,(0,4.5,-.22),(.98,.8,.8)),4.0-p[:,1],.1),.06)
    for q in TL: d=smin(d,q(p)[0]+.012*np.sin(9*p[:,0]+16*p[:,1]),.18)
    x,y=p[:,0],p[:,1]; keep=np.maximum(np.maximum(np.abs(x)-.76,np.maximum(y-(4.80-.14*x),3.3-y)),.0-p[:,2]); return smin(face(p),smax(d,-keep,.05),.02)
DK=(.035,.012,.004); P=kit('6')+features((1.,.38,.01),DK,dict(pup=(.12,.02,.0),line=DK,white=(.98,.96,.92),sh=((.7,.5,.3),(.88,.78,.62)),hi=(1.,.95,.7)),dict(line=(.10,.035,.01),white=(.98,.97,.94),gap=(.55,.38,.22)))
P.append(('skull','head',head,(-2.5,3.3,-1.6),(1.5,6.4,1.),.0145,110000,dune,'sand'))
def wraps(n,f,s):
    if n not in('shin','thigh','fore','upper'): return f
    L=dict(shin=[(.62,.2),(.86,-.25),(1.12,.15)],thigh=[(1.32,-.2)],fore=[(2.36,.3),(2.58,-.2)],upper=[(2.78,.25)])[n]; cx=.41 if n in('shin','thigh') else 1.2
    def h(p):
        d=f(p); 
        for y,k in L: d=smin(d,np.maximum(d-.05,np.abs(p[:,1]-y-k*(p[:,0]*s-cx)-.1*p[:,2])-.065),.03)
        return d
    return h
body(P,{-1:openhand(-1,.3,.3,r=.115,L=.33),1:sfist(1,38)},dune,'sand',wraps,cut=0)
g=np.random.default_rng(6); W=V(.85,.48,.11)
def swirl(r,y0,y1,a0,a1,w,n=16): return ribbon([(r*(1-.12*k)*np.cos(q),y0+(y1-y0)*k,.8*r*np.sin(q)) for k,q in zip(np.linspace(0,1,n),np.linspace(a0,a1,n))],[.01,w,w*1.2,w*.8,.01],W,(0,1,0),.05,80)
def grains(L,n,sp):
    o=[]
    for _ in range(n): c=np.array(L[int(g.integers(len(L)))])+g.normal(size=3)*sp; r=.012+.03*g.uniform()**2; v=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]])*r+c; o.append((v,[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],W*g.uniform(.7,1.25)))
    return o
sw=[swirl(1.55,1.35,.65,2.3,6.6,.085),swirl(1.35,.95,.35,4.9,8.6,.07)]; v,t,c=join(sw+grains(np.vstack([q[0] for q in sw]),220,.09)); P.append(('swirl','hips',Raw(v,t,c),(0,0,0),(1,1,1),.01,0,lambda t_,w_:None,'sand'))
v,t,c=join([swirl(1.0,2.35,2.9,-1.0,1.3,.07)]+grains([(.9,2.5,.1),(1.3,2.6,0),(1.2,2.9,-.2)],60,.12)); P.append(('trail','chest',Raw(v,t,c),(0,0,0),(1,1,1),.01,0,lambda t_,w_:None,'sand'))
v,t,c=join(grains([(-1.05,1.8,.0),(-.95,1.65,.1),(-.85,1.5,-.05),(-.7,1.4,.1)],110,.07)); P.append(('spill','fistR',Raw(v,t,c),(0,0,0),(1,1,1),.01,0,lambda t_,w_:None,'sand'))
if __name__=='__main__': build('sand',P)
