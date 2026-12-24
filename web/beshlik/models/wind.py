#!/usr/bin/env python3
"""Wind (Shamol / Ветер), number 9: milky glass skin, hair in curls, a long scarf and one eye winking -> wind_hero.bin"""
from flow import *
import athlete as A; A.EX,A.EA,A.EB,A.BY,A.BS=.4,.27,.29,4.63,.12
PX=pixels(527,302,.30); W0,W1,W2=V(.16,.62,.64),V(.52,.93,.90),V(.86,1.,.98)
def mint(f,v,n):
    ao,e=shade(f,v,n); t=np.clip(.5+.35*n[:,1]+.3*noise(v*V(1,.5,1),2.,6)+.45*np.clip(e,-1,1),0,1)[:,None]; c=np.where(t<.5,W0+(W1-W0)*2*t,W1+(W2-W1)*(2*t-1)); return c*np.clip(.62+.45*ao,0,1)[:,None]
def pt(x,y,z): a,b=PX(x,y); return (a,b,z)
def T_(P_,w,z0,z1,**k): n=len(P_)-1; return Tongue([pt(x,y,z0+(z1-z0)*i/n) for i,(x,y) in enumerate(P_)],w,n=26,**k)
H=[T_([(590,200),(470,115),(350,90),(250,130),(195,150),(178,108),(205,74),(262,68)],.36,.1,.0),T_([(560,210),(430,175),(320,205),(250,252),(200,240),(190,206),(236,204)],.31,.3,.15),T_([(470,240),(380,262),(325,305),(280,312),(262,290),(285,276)],.22,.45,.2),
 T_([(560,170),(500,85),(420,40),(365,32),(345,56),(368,78),(398,84)],.2,.0,-.1),T_([(590,190),(642,120),(622,62),(560,38),(500,60),(512,96),(556,100)],.31,.1,.05),T_([(600,250),(676,215),(704,170),(712,132),(692,104)],.2,.0,-.05),T_([(610,260),(680,280),(704,250),(690,215)],.24,.15,.05),T_([(620,300),(640,345),(668,362),(684,340)],.15,.3,.2),
 T_([(600,195),(520,190),(440,215),(395,262),(375,300)],.24,.52,.42),T_([(560,190),(620,215),(655,255),(660,300)],.22,.5,.35),T_([(400,290),(350,330),(338,350),(362,352)],.13,.2,.1)]
def back():
    """long soft waves streaming behind, thick at the root and thin at the tip"""
    L=[]
    for x,y,w,l,b in [(-.62,4.95,.42,1.,.35),(-.2,5.1,.46,1.15,.5),(.25,5.05,.46,1.1,.4),(.66,4.9,.4,.95,.3),(-.55,4.5,.4,.95,.1),(0,4.6,.46,1.1,.15),(.55,4.45,.4,.9,.05),(-.35,4.15,.32,.75,-.1),(.35,4.12,.32,.7,-.12)]: L.append(Tongue([(x*.7,y,-.3),(x*1.05-.05,y+b*.5,-.95*l),(x*1.15+.08,y+b*.35,-1.35*l),(x*1.2-.08,y+b+.2,-1.8*l)],w,n=20))
    return L
TW=H+back(); HS=hairs(H,np.random.default_rng(3),3,.27)
def head(p):
    x=np.abs(p[:,0]); d=smax(ell(p,(0,4.74,-.18),(.98,.76,.8)),-np.maximum(np.maximum(x-.74,p[:,1]-4.88),.02-p[:,2]),.15)
    for q in TW: d=smin(d,far(q,p),.12)
    for q in HS: d=smin(d,far(q,p),.03)
    keep=np.maximum(np.maximum(x-.68,p[:,1]-4.78),.05-p[:,2]); return smin(face(p),smax(d+.006*np.sin(p[:,0]*13+9*p[:,1]+4*np.sin(p[:,1]*3)),-keep,.1),.05)
LN=(.004,.03,.07); F_=features((.02,.55,.30),LN,dict(pup=(.0,.1,.07),line=LN,sh=((.35,.62,.7),(.6,.85,.9))),dict(line=(.01,.12,.2),gap=(.25,.5,.6)))
P=kit('9')+[F_[0],F_[3]]
def lash(p):
    """open eye: thick upper lash with a flick; other eye: a happy closed arc"""
    x,y=p[:,0],p[:,1]; d=face(p); r=np.sqrt(((np.abs(x)-A.EX)/A.EA)**2+((y-A.EY)/A.EB)**2); a=np.maximum((np.abs(r-1.03)-.10)*.24,A.EY+.03-y); a=np.minimum(a,cap(np.stack([x,y,0*x],1),(-.62,4.56,0),(-.76,4.72,0),.04,.008)); a=np.where(x<0,a,9.)
    u=(x-A.EX)/.27; b=np.maximum(np.abs(y-(A.EY-.03-.16*u*u))-.042*np.clip(1.25-u*u,.2,1),np.abs(x-A.EX)-.27)*.9; b=np.minimum(b,cap(np.stack([x,y,0*x],1),(.6,4.27,0),(.72,4.3,0),.03,.01)); return smax(np.minimum(a,b),np.maximum(d-.022,-d-.05),.01)
P.append(('brows','head',lash,(-.85,4.,.1),(.85,4.95,.95),.0085,12000,flat(LN),'brow')); P.append(('skull','head',head,(-2.6,3.3,-2.3),(1.7,6.9,1.),.0165,100000,mint,'wind'))
def twist(n,f,s):
    if n not in('shin','thigh','fore','upper'): return f
    return lambda p:f(p)+.028*np.sin(p[:,1]*9*s+2*np.arctan2(p[:,2],np.abs(p[:,0])-(.4 if n in('shin','thigh') else 1.18)))
body(P,{-1:openhand(-1,.1,.62),1:sfist(1,40)},mint,'wind',twist,cut=0)
# ---------- scarf (rides on the chest), wind rings round the hips
bp=lambda x,y,z:((x-480)/165,3.7+(405-y)/165,z); a=np.linspace(0,2*np.pi,40); col=V(.22,.80,.62)
v,t,c=join([ribbon([(.47*np.sin(q),3.68+.05*np.cos(q),.05+.47*np.cos(q)) for q in np.linspace(0,2*np.pi,14)],[.15,.17,.15],col,(0,1,.35),.07,50),ribbon([bp(440,415,.35),bp(330,412,.2),bp(240,360,-.05),bp(170,290,-.2),bp(105,270,-.15),bp(80,235,0.),bp(100,206,.05),bp(155,200,.05)],[.16,.2,.19,.15,.1,.01],col*1.05,(0,1,0),.03,60),
 ribbon([bp(520,425,.42),bp(640,440,.4),bp(750,470,.2),bp(822,540,.0),bp(800,610,-.3),bp(700,680,-.8),bp(520,715,-1.05),bp(350,725,-.8),bp(290,680,-.4),bp(330,610,-.15),bp(420,590,.0)],[.13,.2,.25,.24,.2,.16,.12,.01],col,(0,.55,.85),.03,90)])
v=v*[1,1,1]-[0,.22,-.06]; P.append(('scarf','chest',Raw(v,t,c),(0,0,0),(1,1,1),.01,0,lambda t_,w:None,'wind'))
def ring(r,y,tl,a0,a1,w): return ribbon([(r*np.cos(q),y+tl*np.sin(q+.6),r*.75*np.sin(q)) for q in np.linspace(a0,a1,12)],[.01,w,w*1.1,.01],V(.25,.85,.7),(0,1,0),.01,50)
v,t,c=join([ring(1.75,1.15,.22,2.2,5.6,.13),ring(1.95,1.45,-.25,-1.2,1.1,.12),ring(1.7,.5,.12,3.4,6.0,.1)]); P.append(('gusts','hips',Raw(v,t,c),(0,0,0),(1,1,1),.01,0,lambda t_,w:None,'veil'))
# ---------- streams of air wound round arms and legs
def coil(name,bone,s,A,B_,r0,r1,turns,ph,w):
    n=40; q=np.linspace(0,1,n); a=ph+turns*2*np.pi*q; r=r0+(r1-r0)*q; A,B_=np.array(A,float),np.array(B_,float); P_=(A+(B_-A)*q[:,None]+np.stack([r*np.cos(a),0*a,r*1.1*np.sin(a)],1))*V(s,1,1); v,t,c=tube(P_,w*np.sin(np.pi*np.clip(q,.02,.98))**.6,V(.74,1.,.97),9); P.append((name,bone,Raw(v,t,c),(0,0,0),(1,1,1),.01,0,lambda t_,w_:None,'wind'))
for s in(-1,1): k=SG[s]; coil('coilS'+k,'shin'+k,s,(.40,1.2,.04),(.42,.48,-.07),.25,.27,1.5,.6,.085); coil('coilT'+k,'shin'+k,s,(.40,1.12,.04),(.42,.55,-.07),.24,.26,1.2,3.6,.06); coil('coilA'+k,'fore'+k,s,(1.14,2.68,0),(1.32,2.2,.04),.24,.21,1.2,1.,.07)
if __name__=='__main__': build('wind',P)
