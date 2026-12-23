#!/usr/bin/env python3
"""Lightning (Chaqmoq / Молния), number 11: a storm cloud with two bolts for horns and sparks crawling over him -> lightning_hero.bin"""
from flow import *
import athlete as A; A.EX,A.EY,A.EA,A.EB,A.BY,A.BS=.375,4.47,.285,.30,4.61,.66
G=np.random.default_rng(4); PX=pixels(505,372,.38); VI,VD=V(.10,.052,.40),V(.020,.010,.12); YE=V(1.,.74,.03)
def cloudcol(f,v,n):
    ao,e=shade(f,v,n); t=np.clip(.45+.5*n[:,1]+.25*noise(v,2.2,3)+.5*np.clip(e,-1,1),0,1)[:,None]; return (VD+(VI-VD)*t)*np.clip(.3+.8*ao,0,1)[:,None]
def puffs():
    L=[]
    for x,y,z,r in [(.0,5.2,.12,.42),(.45,5.2,.05,.38),(.86,5.0,.0,.42),(1.22,4.7,-.02,.42),(1.28,4.26,-.02,.37),(.98,3.98,-.02,.32),(.72,3.78,-.12,.28),(.25,5.22,-.4,.46),(.7,5.05,-.5,.46),(1.05,4.72,-.55,.44),(.98,4.25,-.55,.42),(.6,3.95,-.55,.38),(.0,5.1,-.8,.5),(.5,4.8,-.9,.48),(.35,4.3,-.95,.46),(.75,4.45,-.8,.4),(.0,4.6,-1.05,.42),(.62,4.98,.3,.27),(.95,4.5,.28,.24),(.9,4.15,.22,.22),(.2,5.08,.38,.26)]:
        for s in((-1,1) if x else (1,)): L.append((np.array([s*x,y,z])+G.normal(size=3)*.045,r*G.uniform(.9,1.1)))
    return L
PF=puffs()
def head(p):
    d=np.full(len(p),9,F)
    for c,r in PF: d=smin(d,ln(p-c.astype(F))-r*1.0,.05)
    x=np.abs(p[:,0]); keep=np.maximum(np.maximum(x-.66,np.maximum(p[:,1]-4.86,3.6-p[:,1])),.12-p[:,2])          # face stays clear
    d=smax(d,-keep,.12); lid=ell(p,(0,4.78,.3),(.74,.27,.42)); return smin(smin(d,face(p),.05),lid,.1)
def bolt(pts,z,th): v,t,c=prism([PX(*q) for q in pts],z,th,.055,-.14,V(1.,.80,.04),V(1.,.60,.015)); return Raw(v,t,c,True)
H1=bolt([(225,22),(402,122),(350,160),(425,262),(350,318),(338,268),(372,212),(258,150),(314,118)],.46,.13); H2=bolt([(513,58),(600,112),(692,186),(648,212),(706,286),(630,330),(622,282),(640,250),(578,196),(620,176),(545,122)],.44,.12)
hot=lambda f,v,n:np.clip(YE*(1.0+.35*np.clip(n[:,2],0,1)[:,None]*V(.1,.35,3.)),0,1)
P=kit('11')+features((1.,.62,.01),(.03,.008,.09),dict(pup=(.05,.02,.0),line=(.02,.006,.07),white=(.97,.96,1.),sh=((.45,.4,.75),(.75,.7,.95)),hi=(1.,.95,.6)))[:3]
P[-1]=('brows','head',lambda p:brow(p),(-.85,4.25,.2),(.85,5.1,.95),.0095,6000,flat((.03,.010,.095)),'brow')
top=lambda x:4.03+.3*x*x+.12*x; bot=lambda x:3.66+2.5*np.abs(x-.02)**2.1+.12*x
def laugh(x,y,m):
    st=lambda d,e=.007:np.clip(.5-d/(2*e),0,1)[:,None]; mix=lambda c,q,k:c*(1-q)+np.asarray(k,F)*q; c=np.tile(V(.10,.008,.07),(len(x),1)); c=mix(c,st(np.sqrt(((x-.03)/.21)**2+((y-3.74-.1*x)/.17)**2)*.18-.18),(.82,.12,.24)); c=mix(c,st(top(x)-.095-y),(.96,.95,1.)); return mix(c,1-st(m+.014),(.02,.005,.06))
P.append(painted(top,bot,laugh,.46))
put_(P,'skull','head',head,.0155,70000,cloudcol,'cloud',0,((-1.8,3.2,-1.6),(1.8,6.1,.95)))
for n,h in(('hornR',H1),('hornL',H2)): P.append((n,'head',h,(0,0,0),(1,1,1),.01,0,hot,'glow'))
def lumps(n,f,s):
    if n=='fist' or n=='neck': return f
    g=np.random.default_rng(len(n)*7+s); C={'upper':[(1.0,2.86,.1,.2),(1.1,2.78,-.12,.2)],'fore':[(1.17,2.6,.12,.24),(1.27,2.42,-.1,.24),(1.3,2.3,.12,.21)],'thigh':[(.38,1.5,.15,.24),(.45,1.35,-.1,.24)],'shin':[(.4,1.18,.16,.22),(.5,.98,-.08,.27),(.34,.88,.08,.24),(.42,.7,-.12,.24),(.44,.6,.1,.2)]}[n]
    def h(p):
        d=f(p)+.03
        for x,y,z,r in C: d=smin(d,ln(p-V(s*x,y,z))-r,.05)
        return d
    return h
body(P,{s:sfist(s,45) for s in(-1,1)},cloudcol,'cloud',lumps)
# ---------- sparks: jagged threads hugging head, arms and legs, some leaping off
def arcs(name,bone,A,r=.017):
    L=[]
    for a,b,n,amp in A:
        q=zig(a,b,n,amp,G); w=r*(1.15-.9*np.abs(np.linspace(-1,1,n))**2.5); L.append(tube(q,w,YE,5)); i=int(G.integers(2,n-2)); e=q[i]+G.normal(size=3)*V(.2,.2,.1); L.append(tube(zig(q[i],e,4,.03,G),[r*.8,r*.7,r*.5,.003],YE,4))
    v,t,c=join(L); f=Raw(v,t,c,True); P.append((name,bone,f,(0,0,0),(1,1,1),.01,0,lambda t_,w:None,'arc'))
def loop(c,r,a0,a1,n=9,ax='xy',am=.05): t=np.linspace(a0,a1,n); return [np.array(c)+(np.array([np.cos(x),np.sin(x),0]) if ax=='xy' else np.array([np.cos(x),0,np.sin(x)]))*np.array(r) for x in t]
def chain(L): return [(a,b,5,.045) for a,b in zip(L[:-1],L[1:])]
arcs('sparksH','head',chain([(-1.45,4.6,.2),(-1.85,4.25,.25),(-1.6,3.85,.3),(-1.15,3.75,.3)])+chain([(-1.3,5.2,.1),(-1.75,5.35,.1),(-2.15,5.65,.05)])+chain([(1.3,5.0,.1),(1.8,5.3,.12),(2.0,4.9,.12),(1.65,4.5,.2),(1.4,4.35,.2)])+chain([(1.2,3.95,.2),(1.55,3.85,.2),(1.8,3.45,.15)]))
for s in(-1,1):
    k=SG[s]; m=lambda L:[(s*x,y,z) for x,y,z in L]
    arcs('sparksA'+k,'fore'+k,chain(m([(1.0,2.72,.3),(1.3,2.55,.34),(1.55,2.35,.2),(1.5,2.1,-.25)]))+chain(m([(1.45,2.6,-.2),(1.75,2.75,-.1),(1.85,3.1,-.1)])))
    arcs('sparksF'+k,'fist'+k,chain(m([(1.0,2.1,.35),(1.1,1.75,.5),(1.45,1.52,.46),(1.8,1.7,.35),(1.86,2.05,.2)]))+chain(m([(1.7,1.6,-.2),(1.95,1.75,-.1),(1.98,2.1,0.)])))
    arcs('sparksS'+k,'shin'+k,chain(m([(.12,1.2,.3),(.45,1.02,.42),(.72,.85,.25),(.45,.62,.3)]))+chain(m([(.66,.75,-.1),(.95,.8,0.),(1.2,1.05,.05)])))
if __name__=='__main__': build('lightning',P)
