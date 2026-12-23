#!/usr/bin/env python3
"""Tosh (Stone, #1 GK) sculpted after ../art/element_03_tosh.jpg -> tosh.glb"""
import sys,numpy as np,trimesh
from multiprocessing import Pool
from sdf import *
S=float(sys.argv[1]) if len(sys.argv)>1 else 1.   # >1 = faster draft
# ---------- cloth
def torso(p):
    d=smin(ell(p,(0,2.82,.02),(.98,.74,.76)),ell(p,(0,2.28,.1),(.86,.62,.72)),.25)
    d=smin(d,cap(p,(-.72,3.12,-.05),(.72,3.12,-.05),.42),.25)
    q=np.abs(p*V(1,0,0))+p*V(0,1,1)
    return smin(d,cap(q,(.8,3.1,-.02),(1.52,2.62,.08),.44,.56),.16)
SL=((.83,-.55,.08),(1.42,2.69,.07))
def folds(p):
    x=np.abs(p[:,0]); w=np.exp(-((x-.95)**2+(p[:,1]-2.6)**2)/.12)+.8*np.exp(-(p[:,1]-2.05)**2/.05)
    return .013*w*np.sin(11*p[:,1]+7*x+3*p[:,2])
def neck(p): return cap(p,(0,3.32,.12),(0,3.9,.2),.4,.5)
def vneck(p): return np.minimum(neck(p),cap(p,(0,3.36,.42),(0,3.13,.8),.33,.07))
def ax(p): return np.abs(p*V(1,0,0))+p*V(0,1,1)
def shirt(p):
    d=torso(p)+folds(p); d=np.maximum(d,-(d+.1)); q=ax(p)
    d=smax(d,plane(p,(0,-1,0),(0,1.98,0)),.03); d=smax(d,plane(q,*SL),.03); d=smax(d,-vneck(p),.03)
    y=p[:,1]-2.09; return d+.011*np.exp(-(y/.011)**2)
def band(p,off): d=torso(p)+folds(p)-off; return np.maximum(d,-(d+.1))
def cuff(p):
    s=plane(ax(p),*SL); return smax(band(p,.02),np.abs(s+.045)-.075,.025)
def collar(p):
    k=vneck(p); return smax(band(p,.024),np.abs(k-.035)-.06,.025)
def one(p):
    x=p[:,0]-.0; y=p[:,1]-2.6
    r=lambda cx,cy,hx,hy:np.maximum(np.abs(x-cx)-hx,np.abs(y-cy)-hy)
    g=np.minimum(r(.02,0,.075,.33),r(.02,-.29,.19,.06)); fl=np.maximum(np.maximum(np.abs((x+.08)*.75+(y-.22)*.66)-.13,np.abs((y-.22)*.75-(x+.08)*.66)-.06),y-.33)
    d=torso(p)+folds(p)
    return np.maximum(np.maximum(d-.014,-(d+.03)),np.maximum(np.minimum(g,fl),-p[:,2]))
def pants(p):
    q=ax(p); d=smin(ell(p,(0,1.95,.04),(.84,.42,.68)),cap(q,(.4,1.85,.04),(.62,1.3,.08),.42,.5),.12)
    return d+.01*np.sin(9*q[:,0]+8*p[:,1])*np.exp(-(q[:,0]-.15)**2/.06)
HEM=((.16,-1,.03),(.62,1.33,.08))
def shorts(p):
    d=pants(p); d=np.maximum(d,-(d+.07)); s=plane(ax(p),*HEM); d=smax(d,s,.03); d=smax(d,p[:,1]-2.2,.03)
    return d+.01*np.exp(-((s+.1)/.011)**2)+.012*np.exp(-(p[:,0]/.012)**2)*(p[:,2]>0)
def stripes(p):
    d=pants(p); s=np.maximum(np.maximum(d-.012,-(d+.03)),plane(ax(p),*HEM)+.015); s=np.maximum(s,p[:,1]-2.2)
    z=p[:,2]-.14-.05*(p[:,1]-1.3); return np.maximum(np.maximum(s,np.minimum(np.abs(z-.1)-.045,np.abs(z+.06)-.045)),.6-np.abs(p[:,0]))
# ---------- rock
def mossy(rk,blobs,seed):
    def f(p,parts=False):
        d,w=rk(p,True); d=d+.004*noise(p,16,seed); m=np.full(len(p),9,F)
        for c,r in blobs: m=np.minimum(m,ln(p-V(*c))-r)
        m=m+.07*noise(p,9,seed+1); g=smax(d-.022-.016*noise(p,42,seed+2),m,.02)
        return (np.minimum(d,g),w,g<d+.012) if parts else np.minimum(d,g)
    return f
def mir(s,L): return [((s*c[0],c[1],c[2]),r) for c,r in L]
def bx(s,lo,hi): return (min(s*lo[0],s*hi[0]),lo[1],lo[2]),(max(s*lo[0],s*hi[0]),hi[1],hi[2])
def shoulder(s):
    body=lambda p:ell(p,(s*1.2,3.3,-.02),(.62,.5,.6))
    ex=mir(s,[((1.38,3.74,-.02),(.24,.21,.23)),((.98,3.74,-.16),(.21,.19,.2)),((1.62,3.5,-.12),(.2,.2,.22))])
    return mossy(pack(body,*bx(s,(.5,2.7,-.7),(1.9,3.9,.7)),15,33+s,ex,[lambda p:body(p)+.1]),[((s*1.16,3.8,.2),.34),((s*.88,3.62,.42),.17),((s*1.5,3.66,.22),.16)],5)
def arm(s):
    body=lambda p:smin(ell(p,(s*1.68,2.3,.12),(.49,.54,.5)),ell(p,(s*1.8,1.7,.28),(.6,.52,.58)),.12)
    ex=mir(s,[((1.36,2.86,.04),(.38,.34,.38)),((1.98,2.62,.0),(.17,.16,.17))])
    return mossy(pack(body,*bx(s,(1.,1.,-.7),(2.7,3.,1.1)),27,21+s,ex,[lambda p:body(p)+.1]),[((s*1.86,2.66,.34),.24),((s*2.06,2.44,.36),.17)],9)
def leg(s):
    body=lambda p:smin(smin(cap(p,(s*.6,1.6,.03),(s*.68,.6,.0),.3),ell(p,(s*.61,1.2,.12),(.4,.32,.4)),.06),ell(p,(s*.7,.84,.04),(.37,.28,.4)),.05)
    return mossy(pack(body,*bx(s,(.1,.45,-.6),(1.25,1.9,.7)),21,29+s,(),[lambda p:body(p)+.09],clip=lambda p:np.sqrt((p[:,0]-s*np.interp(p[:,1],[.8,1.4],[.71,.6]))**2+(p[:,2]-.02)**2)-np.interp(p[:,1],[.5,.74,.86,1.38,1.5],[.25,.28,.7,.7,.36])),[((s*.62,1.42,.5),.15),((s*.6,1.0,.48),.2),((s*.8,.93,.42),.13)],13)
HC=V(0,3.62,.3)
def headf():
    hb=lambda p:ell(p,(0,3.78,.1),(.49,.44,.46)); top=pack(hb,(-.6,3.2,-.5),(.6,4.3,.7),19,41,[((.12,4.2,.12),(.2,.17,.2)),((-.24,4.12,.1),(.16,.15,.16))],[lambda p:hb(p)+.08]); brow=lambda p:box(np.stack([np.abs(p[:,0]),p[:,1]-.1*np.abs(p[:,0])+.05*noise(p,5,6),p[:,2]+.25*np.abs(p[:,0])],-1),(.232,3.765,.69),(.205,.1,.15),.06); jaw=Rocks([((0,3.4,.42),(.36,.2,.27))],47)
    def rk(p,ids=True):
        face=ell(p,(0,3.6,.24),(.44,.42,.42)); face=smax(face,plane(p,(0,.05,1),(0,3.6,.6)),.06)
        for sx in(-1,1): face=smax(face,-ell(p,(sx*.19,3.66,.64),(.165,.12,.12)),.02)
        a,w=top(p,True); a=smax(a,np.minimum(p[:,2]-.42,3.87-p[:,1]),.03); j=smin(face,jaw(p),.04); x=p[:,0]; my=3.455-.35*x*x
        j=smax(j,-(np.maximum(np.sqrt((p[:,1]-my)**2+np.maximum(.5-p[:,2],0)**2)-.017,np.abs(x)-.25)),.015)
        b=brow(p); d=np.minimum(np.minimum(a,j),b); w=np.where(d==a,w,0); return d,w
    return mossy(rk,[((-.1,4.1,.32),.15),((-.36,3.98,.26),.12),((.06,4.02,.42),.12)],19)
# ---------- boots
def bl(p,s):
    a=s*.2; c,n=np.cos(a),np.sin(a); q=p-V(s*.74,0,.1); return np.stack([(c*q[:,0]-n*q[:,2])*s,q[:,1],n*q[:,0]+c*q[:,2]],-1)
def foot2(q,g):
    z=q[:,2]; w=.36+.07*np.clip(z,-.4,.6)+g; return (ln(np.stack([q[:,0]/w,np.where(z>.12,(z-.12)/(.75+g),(z-.12)/(.62+g))],-1))-1)*.36
def upper(q):
    d=smin(ell(q,(0,.27,.5),(.42,.3,.47)),ell(q,(0,.34,-.12),(.37,.38,.42)),.14); d=smin(d,cap(q,(0,.45,-.12),(0,.7,-.14),.34,.36),.1); d=smin(d,cap(q,(0,.52,.0),(0,.34,.46),.3,.27),.1)
    return smax(d,.14-q[:,1],.02)
def boot(s):
    def f(p):
        q=bl(p,s); u=upper(q); u=smax(u,q[:,1]-.72+.12*np.clip(q[:,2]+.1,-.3,.3),.05); u=smax(u,-cap(q,(0,.62,-.12),(0,1.1,-.12),.29,.32),.04)
        sole=smax(foot2(q,.075),np.abs(q[:,1]-.17)-.07,.035); d=smin(u,sole,.012)
        d=np.minimum(d,smax(np.abs(upper(q)-.02)-.022,np.abs(q[:,1]-.69+.12*np.clip(q[:,2]+.1,-.3,.3))-.045,.03))
        tg=smax(np.abs(upper(q)-.015)-.03,np.maximum(np.abs(q[:,0])-.17,np.maximum(np.abs(q[:,1]-.72)-.16,-(q[:,2]-.06))),.05); d=np.minimum(d,tg)
        for i,(y,z) in enumerate(((.8,.2),(.73,.33),(.66,.46))):
            lace=np.maximum(np.sqrt((upper(q)-.045)**2+((q[:,1]-y)*-.44+(q[:,2]-z)*.9)**2)-.036,np.maximum(np.abs(q[:,0])-.3,.42-q[:,1])); d=np.minimum(d,lace)
        seam=np.abs(q[:,2]-.46-.5*(q[:,1]-.3)); d=d+.007*np.exp(-(np.abs(ln((q-V(0,.62,.62))*V(1,1,.9))-.4)/.012)**2)*(q[:,1]>.27)
        for x,z in((-.24,.62),(.24,.62),(0,.76),(-.3,.3),(.3,.3),(-.22,-.28),(.22,-.28)):
            st=smax(ln((q-V(x,0,z))[:,[0,2]])-.055-.25*np.clip(q[:,1],0,.12),np.abs(q[:,1]-.07)-.07,.015); d=np.minimum(d,st)
        return d
    return f
def flash(s):
    def f(p):
        q=bl(p,s); u=upper(q); k=q[:,2]-.45*(q[:,1]-.3); b=np.minimum(np.abs(k-.02)-.035,np.abs(k-.14)-.035)
        return np.maximum(np.maximum(np.abs(u-.0)-.012,b),np.maximum(np.abs(q[:,1]-.38)-.12,.1-q[:,0]))
    return f
def eye(sx): return lambda p: ell(p,(sx*.19,3.665,.575),(.155,.115,.1))
def pupil(sx): return lambda p: np.maximum(np.abs(ell(p,(sx*.19,3.665,.575),(.155,.115,.1)))-.006,ln((p-V(sx*.19+.04,3.665,.6))[:,:2])-.055)
W=(.86,.88,.95); B=(.012,.075,.55)
def flat(c): return lambda f,v,n:np.outer(shade(f,v,n)[0],c)
def cloth(c):
    def g(f,v,n): ao,e=shade(f,v,n); return np.outer(.35+.65*ao,c)*(1+.12*noise(v,30,3))[:,None].clip(.8,1.15)
    return g
def rock(f,v,n):
    ao,e=shade(f,v,n); d,w,m=f(v,True)
    k=.34*(1+.13*w+.16*noise(v,7,2)+.1*noise(v,26,4))*(.22+.78*ao)*(1+3.4*np.clip(e*1.7-.05,0,.7)-.5*np.clip(-e,0,1)); c=np.outer(k,(.93,1.,1.2))
    g=np.outer((.5+.5*ao)*(1+.35*noise(v,40,6)),(.15,.27,.03)); return np.where(m[:,None],g,c)
def glow(f,v,n): t=np.clip((v[:,1]-3.56)/.2,0,1)[:,None]; return V(1,.62,.12)*(1-t)+V(1,.3,.015)*t
P=[('shirt','body',shirt,(-1.75,1.9,-.95),(1.75,3.65,.95),.018,34000,cloth(B),'cloth'),('cuffs','body',cuff,(-1.95,1.9,-.7),(1.95,3.2,.8),.014,14000,cloth(W),'cloth'),
('collar','body',collar,(-.75,2.8,-.6),(.75,3.7,.95),.011,9000,cloth(W),'cloth'),('one','body',one,(-.3,2.2,.4),(.3,3.0,.95),.008,4000,cloth(W),'cloth'),
('shorts','hips',shorts,(-1.25,1.1,-.75),(1.25,2.3,.8),.016,24000,cloth(W),'cloth'),('stripes','hips',stripes,(-1.25,1.1,-.2),(1.25,2.3,.5),.011,8000,cloth(B),'cloth'),
('headrock','head',headf(),(-.65,3.15,-.4),(.65,4.35,.9),.0125,30000,rock,'rock')]
for s,k in((-1,'R'),(1,'L')):
    a=lambda lo,hi:((min(s*lo[0],s*hi[0]),lo[1],lo[2]),(max(s*lo[0],s*hi[0]),hi[1],hi[2]))
    P+=[('shoulder'+k,'arm'+k,shoulder(s),*a((.55,2.8,-.65),(2.0,4.05,.85)),.016,20000,rock,'rock'),('fist'+k,'arm'+k,arm(s),*a((1.05,.95,-.75),(2.7,3.2,1.2)),.016,42000,rock,'rock'),
    ('shin'+k,'leg'+k,leg(s),*a((.1,.45,-.55),(1.25,1.75,.8)),.016,24000,rock,'rock'),('boot'+k,'leg'+k,boot(s),*a((.15,-.02,-.75),(1.45,1.05,1.15)),.014,24000,cloth((.93,.95,1.)),'boot'),
    ('flash'+k,'leg'+k,flash(s),*a((.15,.1,-.75),(1.45,.8,1.15)),.011,3000,cloth((.42,.5,.72)),'boot'),
    ('eye'+k,'head',eye(s),(s*.19-.2,3.5,.4),(s*.19+.2,3.8,.75),.012,2500,glow,'eye'),('pupil'+k,'head',pupil(s),(s*.19-.1,3.58,.55),(s*.19+.2,3.8,.75),.006,1200,flat((.09,.025,.004)),'pupil')]
LO,HS=V(-2.7,-.1,-1.1),.05; SHP=(109,91,48); GF=None
def field(i):
    f,lo,hi=P[i][2:5]; g=np.stack(np.meshgrid(*[np.arange(n) for n in SHP],indexing='ij'),-1).reshape(-1,3); p=(LO+g*HS).astype(F)
    m=((p>V(*lo)-.45)&(p<V(*hi)+.45)).all(1); o=np.full(len(p),.6,F); o[m]=f(p[m]); return o.reshape(SHP)
def contact(v,n):
    """soft shadow where different parts meet"""
    from scipy.ndimage import map_coordinates as mc
    o=np.zeros(len(v),F)
    for h in(.1,.2,.34,.5): o+=np.clip(h-mc(GF,((v+n*h-LO)/HS).T,order=1,mode='nearest'),0,h)/h/4
    fl=np.clip(1-v[:,1]/.5,0,1)*np.clip(.6-n[:,1],0,1)*.35
    return np.clip(1-1.15*o-fl,.12,1)
def init(g): global GF; GF=g
def run(i):
    n,g,f,lo,hi,h,k,col,m=P[i]; v,t,nn=mesh(f,lo,hi,h*S,int(k)); c=np.clip(col(f,v,nn),0,1)
    if GF is not None and m not in('eye','pupil'): c=c*(contact(v,nn)[:,None]**V(.85,.8,.7))
    return i,v,t,nn,c
if __name__=='__main__':
    sc=trimesh.Scene(); nf=0
    with Pool(4) as pool: G0=np.min(pool.map(field,range(len(P))),0)
    with Pool(4,init,(G0,)) as pool:
        for i,v,t,n,c in pool.imap_unordered(run,range(len(P)),chunksize=1):
            name,grp,*_,mat=P[i]; nf+=len(t)
            m=trimesh.Trimesh(v,t,vertex_normals=n,process=False); m.visual=trimesh.visual.ColorVisuals(m,vertex_colors=np.c_[(c*255).astype(np.uint8),np.full(len(c),255,np.uint8)])
            sc.add_geometry(m,node_name=f'{grp}__{name}__{mat}',geom_name=name)
    sc.export('tosh.glb'); print('faces',nf)
