#!/usr/bin/env python3
"""Tree (Daraxt / Дерево), number 4: carved wood, a crown of leaves with apples, vines round arms and legs -> tree_hero.bin"""
from flow import *
import athlete as A; A.EX,A.EA,A.EB,A.BY,A.BS=.38,.285,.3,4.62,.42
PX=pixels(505,312,.33); B0,B1,B2=V(.13,.045,.014),V(.42,.175,.058),V(.72,.36,.15); g=np.random.default_rng(12)
def wood(f,v,n):
    ao,e=shade(f,v,n); t=np.clip(.5+.25*n[:,1]+.3*noise(v*V(2,.5,2),2.6,6)+.5*np.clip(e,-1,1),0,1)[:,None]; c=np.where(t<.5,B0+(B1-B0)*2*t,B1+(B2-B1)*(2*t-1)); return c*np.clip(.3+.8*ao,0,1)[:,None]
def smooth_wood(f,v,n):
    """face: paler planed wood with grain lines running up the brow"""
    ao,e=shade(f,v,n); gr=np.sin(v[:,0]*34+5*noise(v,2.2,3)+2.5*np.sin(v[:,1]*3)); t=np.clip(.72+.14*gr*np.clip((v[:,1]-4.35)*2+.25,.15,1)+.15*noise(v,2.,8),0,1)[:,None]; return (B0+(B2*1.12-B0)*t)*np.clip(.62+.45*ao,0,1)[:,None]
DK=(.022,.009,.005); P=kit('4')+features((.05,.5,.03),DK,dict(pup=(.0,.07,.01),line=DK,sh=((.45,.4,.4),(.72,.74,.72)),hi=(.85,1.,.8)))[:3]
def smirk(x,y,m):
    st=lambda d,e=.006:np.clip(.5-d/(2*e),0,1)[:,None]; c=np.tile(V(.95,.93,.88),(len(x),1)); q=1-st(m+.018); return c*(1-q)+V(.05,.016,.007)*q
P.append(painted(lambda x:3.985+.05*x+.38*x*x,lambda x:3.925+.05*x+.72*(x-.12)**2,smirk,.36))
P.append(('skull','head',lambda p:smin(face(p),ell(p,(0,4.6,-.12),(.97,.70,.72)),.1),(-1.1,3.3,-1.1),(1.1,5.5,1.),.014,34000,smooth_wood,'bark2'))
# ---------- crown: a dark bush with rows of broad leaves laid over it like tiles
CC,CR=np.array([-.03,4.95,-.22]),np.array([1.78,1.24,1.36])
def open_(q): return q[2]>.12 and abs(q[0])<.80 and q[1]<5.0-.10*abs(q[0])
L=[]; N=170
for i in range(N):
    y=1-2*(i+.5)/N; a=i*2.39996; h=np.sqrt(1-y*y); d=np.array([h*np.sin(a),y,h*np.cos(a)]); q=CC+CR*d*(.93+.1*g.uniform())
    if y<-.72: continue
    if open_(q): continue
    o=d/CR; o/=np.linalg.norm(o); down=np.array([d[0]*.9,-.55 if y<.6 else -.25,d[2]*.9])+g.normal(size=3)*.25; down-=o*(down@o); down/=np.linalg.norm(down); l=.92*g.uniform(.85,1.2); s=q-down*l*.35; k=np.clip(.55+.5*y+.2*g.normal(),0,1); col=V(.022,.13,.012)*(1-k)+V(.14,.42,.03)*k
    tip=s+down*l+o*.16
    if open_(tip): continue
    L.append(leafmesh(s,tip,.40*g.uniform(.9,1.15),o,col,g,.3,.35))
# fringe over the forehead and fan at the edges, traced from the art
for i,x in enumerate(np.linspace(-.92,.92,10)):
    k=np.sqrt(max(.05,1-(x/CR[0])**2-((5.12-CC[1])/CR[1])**2)); z=CC[2]+CR[2]*k+.03; dy=.44+.10*(i%2)+.22*abs(x)**2; L.append(leafmesh((x,5.32,z-.1),(x*1.08,5.32-dy-.12,z+.03),.27,(x*.3,.25,1),(V(.10,.34,.018) if i%2 else V(.15,.45,.025)),g,.3,.25))
for s in(-1,1):
    for y,z,r in((4.4,.15,1.55),(4.12,.05,1.4),(4.68,.1,1.68),(4.3,-.35,1.5),(4.0,-.3,1.25)): L.append(leafmesh((s*(r-.35),y+.12,z),(s*(r+.28),y-.24,z),.32,(0,.6,1),V(.10,.36,.015)*g.uniform(.8,1.3),g,.3,.2))
v,t,c=join(L); P.append(('leaves','head',Raw(v,t,c,True),(0,0,0),(1,1,1),.01,0,lambda t_,w:None,'leafy'))
def bush(p): q=((p-CC.astype(F))/CR.astype(F)); d=(ln(q)-.93)*1.05+.05*noise(p,3.,4); o=np.maximum(np.maximum(np.abs(p[:,0])-.84,p[:,1]-5.02),-.02-p[:,2]); return smax(smax(d,-o,.06),4.0-p[:,1],.1)
P.append(('bush','head',bush,(-2.1,3.7,-1.9),(2.1,6.5,1.5),.03,9000,lambda f,v,n:np.tile(V(.018,.10,.005),(len(v),1)),'leafy'))
def onto(x,y,zs=1): k=max(.02,1-((x-CC[0])/CR[0])**2-((y-CC[1])/CR[1])**2); return (x,y,CC[2]+zs*CR[2]*np.sqrt(k)+zs*.12)
AP=[onto(*q) for q in((-1.0,5.42),(1.02,5.3),(-1.5,4.72),(1.5,4.55),(-1.1,4.25))]+[onto(-.7,5.3,-1),onto(.8,4.9,-1)]
def apples(p):
    d=np.full(len(p),9,F)
    for c in AP: q=p-V(*c); r=np.sqrt(q[:,0]**2+q[:,2]**2); d=np.minimum(d,smax(np.sqrt(r**2+(q[:,1]*1.06)**2)-.25,-(np.sqrt(r**2+(q[:,1]-.29)**2)-.09),.05))
    return d
def applec(f,v,n): ao,_=shade(f,v,n); k=np.clip(.5+.9*noise(v,3.,2)+.3*n[:,1],0,1)[:,None]; return (V(.42,.010,.008)*(1-k)+V(.78,.055,.02)*k)*(.55+.45*ao)[:,None]
P.append(('apples','head',apples,(-2.2,3.6,-2.),(2.2,6.2,1.7),.0165,16000,applec,'boot'))
v,t,c=join([tube([(x,y+.17,z),(x+.02,y+.3,z),(x+.06,y+.4,z)],[.018,.016,.022],B0*1.5,5) for x,y,z in AP]); P.append(('stems','head',Raw(v,t,c),(0,0,0),(1,1,1),.01,0,lambda t_,w:None,'bark'))
knot=lambda n,f,s:(lambda p:f(p)+.022*np.sin(4*np.arctan2(p[:,2],np.abs(p[:,0])-(.41 if n in('shin','thigh') else 1.18))+3*p[:,1])+.01*np.sin(p[:,1]*17+p[:,0]*8)) if n in('upper','fore','shin','thigh') else f
body(P,{s:sfist(s,60) for s in(-1,1)},wood,'bark',knot)
def vine(name,bone,s,C,r0,y0,y1,turns,ph):
    n=44; q=np.linspace(0,1,n); a=ph+turns*2*np.pi*q; c0,c1=[np.array(z,float) for z in C]; P_=(c0+(c1-c0)*q[:,None])+np.stack([r0*np.cos(a),0*a,r0*1.08*np.sin(a)],1); P_=P_*V(s,1,1); L=[tube(P_,.045*(1.1-.75*np.abs(2*q-1)**4),V(.16,.27,.015),7)]
    for i in(9,24,37): o=(P_[i]-(c0+(c1-c0)*q[i])*V(s,1,1)); o/=np.linalg.norm(o); L.append(leafmesh(P_[i],P_[i]+o*.26+V(0,.2,0),.09,np.cross(o,[0,1,0])+V(0,.2,.4),V(.22,.55,.03),g,.25,.2))
    v,t,c=join(L); P.append((name,bone,Raw(v,t,c),(0,0,0),(1,1,1),.01,0,lambda t_,w:None,'leafy'))
for s in(-1,1): k=SG[s]; vine('vineA'+k,'fore'+k,s,((1.16,2.66,0),(1.32,2.24,.03)),.335,0,0,1.3,.4); vine('vineS'+k,'shin'+k,s,((.4,1.12,.05),(.42,.62,-.06)),.34,0,0,1.4,2.)
if __name__=='__main__': build('tree',P)
