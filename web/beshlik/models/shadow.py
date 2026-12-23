#!/usr/bin/env python3
"""Shadow (Soya / Тень), number 13: black body under a smoking violet hood, two burning eyes -> shadow_hero.bin. Colours: r = crevice, g = how much of a smoke tip, b = how smoky."""
from flow import *
import athlete as A
PX=pixels(524,332,.30)
def pt(x,y,z): a,b=PX(x,y); return (a,b,z)
def T_(P_,w,z0,z1,**k): n=len(P_)-1; return Tongue([pt(x,y,z0+(z1-z0)*i/n) for i,(x,y) in enumerate(P_)],w,n=24,**k)
SM=[T_([(570,230),(500,130),(400,92),(310,118),(250,98),(232,55),(276,34)],.42,.0,-.1),T_([(600,240),(565,130),(480,75),(430,30),(368,18)],.36,-.1,-.2),T_([(500,230),(370,175),(270,205),(205,225),(182,190),(205,160),(160,130),(140,95)],.36,.05,-.05),T_([(430,270),(330,265),(285,300),(290,340),(330,372),(300,385)],.26,.1,.0),T_([(610,270),(655,235),(628,185),(640,150)],.2,.1,.0),T_([(620,320),(672,275),(678,235),(655,205)],.2,.1,.0),T_([(480,180),(400,130),(330,75),(262,70)],.26,-.4,-.55),T_([(420,240),(330,220),(250,260),(230,240)],.3,-.4,-.6)]
SM+=[Tongue([(x,y,-.5),(x*1.15,y+.15,-.95),(x*1.2+.08,y+.1,-1.3),(x*1.05,y+.45,-1.6)],w,n=18) for x,y,w in((-.4,4.9,.36),(.4,4.95,.36),(-.55,4.4,.32),(.55,4.4,.32),(0,4.6,.38),(0,4.05,.3))]
def hood(p):
    d=smin(ell(p,(0,4.72,-.16),(1.0,.86,.92)),ell(p,(0,4.05,-.12),(.78,.56,.66)),.25); q=np.stack([np.abs(p[:,0]),p[:,1]],1); o=np.maximum(np.maximum(q[:,0]-.73-.0*q[:,1],(q[:,0]*.62+(p[:,1]-5.05)*.78)-.27),np.maximum((q[:,0]*.75-(p[:,1]-4.05)*.66)-.62,-.12-p[:,2])); return smax(d,-o,.05)
HD=flames(hood,SM+hairs(SM[:8],np.random.default_rng(2),2,.3),.09,lambda p:np.maximum(np.maximum(np.abs(p[:,0])-.72,np.abs(p[:,1]-4.4)-.7),.1-p[:,2]))
def smoke(s0,s1):
    def c(f,v,n):
        ao,_=shade(f,v,n)
        try: g=f(v,True)
        except TypeError: g=0
        g=g[1] if isinstance(g,tuple) else 0*ao; return np.stack([np.clip(.4+.7*ao,0,1),np.clip(s0+g*.95,0,1),np.full(len(v),s1,F)],1)
    return c
P=kit('13'); P.append(('hood','head',HD,(-2.7,3.3,-1.8),(1.5,6.7,1.),.0155,100000,smoke(.60,1.),'shade')); P.append(('skull','head',face,(-1.,3.4,-.9),(1.,5.3,.95),.017,12000,lambda f,v,n:np.tile(V(.55,0,0),(len(v),1)),'shade'))
def eyes(s):
    def m(p): ax=np.abs(p[:,0]); return np.maximum((np.sqrt(((ax-.37)/.30)**2+((p[:,1]-4.45)/.27)**2)-1)*.24,(p[:,1]-(4.41+.78*(ax-.37)))*.79)
    def f(p): return smax(np.maximum(np.abs(face(p)+.01)-.045,.1-p[:,2]),np.maximum(m(p),-s*p[:,0]),.012)
    def c(f_,v,n): k=np.clip(-m(v)/.10,0,1)[:,None]; t=np.clip((v[:,1]-4.2)/.4,0,1)[:,None]; return (V(.80,.10,1.)*(1-k)+(V(1.,.52,1.)*t+V(1.,.72,1.)*(1-t))*k)
    return ('eye'+SG[s],'head',f,(min(0,s*.75),4.1,.2),(max(0,s*.75),4.85,.95),.007,16000,c,'glow')
P+=[eyes(-1),eyes(1)]
P.append(painted(lambda x:3.98+.55*x*x+.1*x,lambda x:3.86+1.25*(x-.02)**2+.1*x,lambda x,y,m:np.tile(V(.80,.80,1.),(len(x),1))*(.75+.25*np.clip(-m/.03,0,1))[:,None],.4))
TLS={'upper':[([(1.0,2.8,-.15),(1.25,2.95,-.3),(1.3,3.2,-.35),(1.18,3.45,-.38),(1.3,3.7,-.4)],0.203)],'fore':[([(1.2,2.55,-.1),(1.5,2.6,-.15),(1.66,2.85,-.2),(1.55,3.1,-.22),(1.72,3.42,-.25)],0.257),([(1.28,2.3,-.1),(1.6,2.26,-.12),(1.8,2.45,-.16),(1.76,2.7,-.18),(1.95,2.95,-.2)],0.203),([(1.15,2.5,.15),(1.0,2.65,.3),(.92,2.85,.32),(1.0,3.05,.3)],0.135)],
 'shin':[([(.5,.5,.05),(.75,.62,.05),(.82,.85,.02),(.72,1.05,0.),(.85,1.3,-.02)],0.189),([(.3,.55,.05),(.06,.66,.05),(.0,.88,.02),(.1,1.05,0.),(.0,1.28,-.02)],0.162),([(.4,.4,-.25),(.42,.55,-.45),(.36,.8,-.5),(.42,1.05,-.56)],0.162)],'thigh':[([(.55,1.3,.1),(.74,1.4,.1),(.76,1.58,.08),(.7,1.7,.05)],0.108)]}
def wrap(n,f,s): return flames(f,[Tongue([(s*x,y,z) for x,y,z in P_],w) for P_,w in TLS.get(n,[])],.05)
body(P,{-1:openhand(-1,.5,.55,r=.1,L=.42,claw=True),1:sfist(1,42)},smoke(.24,1.),'shade',wrap,cut=0,kl=16000)
# ---------- wisps: thin veils of smoke rising off him
g=np.random.default_rng(8)
def wisps(name,bone,A):
    L=[]
    for x,y,z,h,w,sx in A:
        n=7; t=np.linspace(0,1,n); ph=g.uniform(0,6); P_=np.stack([x+sx*(.55*t*h+.16*h*np.sin(4.6*t+ph)*t),y+h*t,z-.25*h*t+.10*np.sin(5*t+ph)],1); L.append(ribbon(P_,[.01,w,w*.8,w*.9,.01],V(.20,.055,.85)*g.uniform(.8,1.3),(.9,.1,.5*sx),.02,40))
    v,t,c=join(L); P.append((name,bone,Raw(v,t,c),(0,0,0),(1,1,1),.01,0,lambda t_,w_:None,'veil'))
wisps('wispH','head',[(-.7,5.2,-.2,1.5,.17,-1),(-.2,5.5,-.3,1.4,.16,-1),(-.95,4.6,-.1,1.2,.15,-1),(.6,5.3,-.2,1.0,.13,1),(.95,4.5,-.1,1.1,.12,1),(-.9,4.0,0,.8,.13,-1)])
for s in(-1,1): k=SG[s]; wisps('wispA'+k,'fore'+k,[(s*1.4,2.4,0,1.2,.13,s),(s*1.55,2.2,.1,1.0,.11,s),(s*1.2,2.6,-.2,1.1,.12,s)]); wisps('wispS'+k,'shin'+k,[(s*.62,.5,.05,.95,.11,s),(s*.2,.55,.1,.8,.09,-s),(s*.5,.6,-.25,.9,.11,s)])
if __name__=='__main__': build('shadow',P)
