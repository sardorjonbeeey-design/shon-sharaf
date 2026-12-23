#!/usr/bin/env python3
"""Water (Suv / Вода), number 8: a jelly-clear body and a breaking wave for hair, foam along its crest -> water_hero.bin"""
from flow import *
import athlete as A; A.EX,A.EA,A.EB,A.BY=.37,.28,.275,4.52
PX=pixels(507,305,.31)       # his picture's own frame (art x minus 900)
W0,W1,W2=V(.004,.22,.55),V(.02,.55,.9),V(.42,.95,1.)
def aqua(f,v,n):
    ao,e=shade(f,v,n); t=np.clip(.42+.32*n[:,1]+.3*noise(v*V(1,.6,1),1.7,6)+.4*np.clip(e,-1,1),0,1)[:,None]; c=np.where(t<.5,W0+(W1-W0)*2*t,W1+(W2-W1)*(2*t-1)); return c*np.clip(.45+.65*ao,0,1)[:,None]
def foamc(f,v,n): ao,e=shade(f,v,n); k=np.clip(.35+.75*ao,0,1)[:,None]; return V(.55,.8,1.)*(1-k)+V(.96,.99,1.)*k
def pt(x,y,z): a,b=PX(x,y); return (a,b,z)
# the wave: rises from the back of the head, rolls over the top and curls down on his right
WAVE=[([pt(640,300,-.1),pt(610,150,-.05),pt(500,95,.02),pt(360,120,.05),pt(250,175,.08),pt(200,235,.1),pt(212,285,.12),pt(255,292,.14),pt(270,262,.14)],.56),([pt(630,330,-.45),pt(600,150,-.5),pt(490,90,-.42),pt(370,125,-.35),pt(280,190,-.3),pt(240,250,-.2)],.56),([pt(560,250,.25),pt(520,170,.36),pt(430,160,.38),pt(330,190,.32),pt(255,235,.26)],.42),([pt(600,360,-.6),pt(570,220,-.85),pt(470,180,-.85),pt(380,230,-.7),pt(330,300,-.6)],.46),([pt(640,360,-.25),pt(660,280,-.35),pt(640,180,-.35),pt(560,110,-.25)],.36)]
def sheet(p):
    d=np.full(len(p),9,F)
    for q in TW: d=smin(d,far(q,p),.12)
    d=smin(d,smax(ell(p,(0,4.72,-.2),(.96,.8,.78)),-np.maximum(np.maximum(np.abs(p[:,0])-.7,p[:,1]-4.85),.05-p[:,2]),.15),.12); a=p[:,0]*.9+p[:,1]*.6+p[:,2]*.7; return d+.018*np.sin(a*13+2.5*np.sin(p[:,1]*3.1))
TW=[Tongue(P_,w,thin=1.15,n=26) for P_,w in WAVE]
def head(p): x=np.abs(p[:,0]); keep=np.maximum(np.maximum(x-.72,p[:,1]-4.9),.05-p[:,2]); return smin(face(p),smax(sheet(p),-keep,.14),.07)
g=np.random.default_rng(9)
def crest():
    """foam: beads rolling along the top and down the left side, with fingers dripping over the edge"""
    L=[]; q_=np.random.default_rng(5); path=spline([pt(300,80,.2),pt(380,60,.2),pt(470,38,.15),pt(545,45,.1),pt(605,85,.12),pt(645,150,.16),pt(668,215,.18),pt(662,275,.18),pt(630,315,.15)],26)
    for i,c in enumerate(path):
        r=.27+.13*np.sin(np.pi*min(i,20)/25)+.04*np.sin(i*2.1); L.append((c,r)); L.append((c+np.array([g.normal()*.06,-.08,-.3]),r*1.05)); L.append((c+np.array([-.06 if i<14 else -.16,-.16,.24+.05*g.normal()]),r*.8)); L.append((c+np.array([.02,.02,-.62]),r*.95))
        for _ in range(3): a=q_.normal(size=3)*V(1,1,.8); a/=np.linalg.norm(a); L.append((c+a*r*1.02,r*q_.uniform(.28,.5)))
        if i%2: L.append((c+(c-np.array([.1,4.6,0]))*V(.12,.12,0)+g.normal(size=3)*.05,.09+.03*g.uniform()))
    return L
FO=crest(); DR=[Tongue([pt(*q) for q in P_],w,n=14,root=1.) for P_,w in [([(480,60,.15),(455,90,.25),(425,110,.32),(400,150,.36),(415,175,.36)],0.189),([(560,80,.2),(540,125,.32),(520,150,.38),(530,195,.4)],0.189),([(620,150,.2),(600,190,.32),(575,205,.36),(590,240,.38)],0.174),([(380,70,.05),(340,50,.05),(300,62,0.),(290,85,0.)],0.145),([(520,45,-.05),(490,22,-.05),(455,15,-.05),(450,32,-.05)],0.131),([(640,120,0.),(690,150,0.),(700,180,0.)],0.131),([(660,230,.05),(695,265,.05),(690,300,.05)],0.116),([(630,300,.1),(645,335,.12),(620,340,.14)],0.116)]]
def foam(p):
    d=np.full(len(p),9,F)
    for c,r in FO: d=smin(d,ln(p-np.asarray(c,F))-r,.035)
    for q in DR: d=smin(d,far(q,p),.05)
    x=np.abs(p[:,0]); return smax(d,-np.maximum(np.maximum(x-.66,p[:,1]-4.82),.05-p[:,2]),.08)
P=kit('8')+features((.01,.4,.85),(.004,.03,.12),dict(pup=(.003,.03,.16),line=(.003,.05,.2)),dict(line=(.004,.08,.28)))
P.append(('skull','head',head,(-2.4,3.3,-1.75),(1.6,6.5,1.),.0155,80000,aqua,'aqua')); P.append(('foam','head',foam,(-1.8,3.9,-1.2),(1.75,6.7,.85),.0155,46000,foamc,'foam'))
rip=lambda n,f,s:(lambda p:f(p)+.010*np.sin(p[:,1]*13+3*np.sin(p[:,0]*4+p[:,2]*5))) if n in('upper','fore','thigh','shin') else f
body(P,{-1:openhand(-1,.12,.42),1:openhand(1,.35,.12)},aqua,'aqua',rip,cut=0)
if __name__=='__main__': build('water',P)
