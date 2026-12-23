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
    g=np.minimum(r(.02,0,.075,.33),r(.02,-.29,.19,.06)); fl=np.maximum(np.abs((x+.09)*.8-(y-.25)*.6)-.1,np.abs((x+.09)*.6+(y-.25)*.8)-.055)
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
        return (np.minimum(d,g),w,g<d) if parts else np.minimum(d,g)
    return f
def mir(s,L): return [((s*c[0],c[1],c[2]),r) for c,r in L]
def shoulder(s):
    L=mir(s,[((1.12,3.36,.16),(.5,.4,.46)),((1.3,3.34,-.22),(.44,.42,.42)),((.9,3.42,-.12),(.36,.33,.4)),((1.5,3.12,.12),(.36,.38,.42)),((.96,3.68,-.1),(.25,.22,.25)),((1.38,3.72,-.06),(.29,.27,.27)),((.92,3.18,.44),(.27,.32,.22))])
    return mossy(Rocks(L,31+s),[((s*1.14,3.72,.2),.3),((s*.92,3.56,.42),.17)],5)
def arm(s):
    c=(1.72,2.02,.16); L=around(c,(.36,.52,.36),16,.33,8+s)
    L+=[((1.36,2.84,.04),(.4,.36,.4)),((1.55,2.62,.08),(.36,.32,.36)),((1.75,2.52,.3),.24),((1.72,2.5,-.18),.26)]
    L+=[((1.5,1.6,.62),(.29,.27,.24)),((1.93,1.66,.6),(.28,.27,.24)),((1.53,2.07,.62),(.29,.28,.23)),((1.97,2.13,.54),(.29,.29,.24)),((1.7,1.36,.38),(.27,.2,.25)),((2.04,1.42,.24),(.24,.21,.25)),((1.38,1.72,.32),(.2,.27,.24)),((2.08,2.44,.12),(.19,.17,.19))]
    core=[lambda p:ell(p,(s*1.72,2.0,.16),(.42,.66,.42))]
    return mossy(Rocks(mir(s,L),17+s,core),[((s*1.98,2.62,.2),.24),((s*1.78,2.5,.5),.17),((s*2.12,2.4,.36),.15)],9)
def leg(s):
    L=[((.62,1.34,.1),(.36,.3,.36)),((.6,1.15,.36),(.29,.29,.24)),((.86,1.12,.1),(.26,.3,.3)),((.42,1.1,.06),(.24,.28,.3)),((.66,1.1,-.18),(.32,.3,.26)),((.56,.82,.3),(.24,.24,.24)),((.84,.8,.22),(.25,.25,.26)),((.5,.78,-.02),(.24,.26,.28)),((.76,.76,-.14),(.28,.26,.24))]
    return mossy(Rocks(mir(s,L),23+s,[lambda p:cap(p,(s*.62,1.4,.05),(s*.68,.6,.05),.27)]),[((s*.62,1.42,.52),.16),((s*.6,.96,.46),.19),((s*.84,.95,.36),.12)],13)
HC=V(0,3.62,.3)
def headf():
    L=[((0,3.86,.24),(.34,.22,.32)),((-.2,3.99,.16),(.2,.19,.2)),((.15,4.05,.2),(.22,.22,.21)),((-.38,3.82,.12),(.19,.21,.22)),((.37,3.84,.12),(.19,.21,.22)),((0,3.9,-.05),(.34,.3,.26)),((-.42,3.56,.1),(.15,.18,.2)),((.42,3.56,.1),(.15,.18,.2))]
    top=Rocks(L,41); brow=lambda p:box(np.stack([np.abs(p[:,0]),p[:,1]-.1*np.abs(p[:,0])+.03*noise(p,7,6),p[:,2]+.25*np.abs(p[:,0])],-1),(.225,3.755,.69),(.215,.095,.16),.045); jaw=Rocks([((0,3.4,.42),(.36,.2,.27))],47)
    def rk(p,ids=True):
        face=ell(p,(0,3.6,.24),(.44,.42,.42)); face=smax(face,plane(p,(0,.05,1),(0,3.6,.6)),.06)
        for sx in(-1,1): face=smax(face,-ell(p,(sx*.19,3.66,.64),(.165,.12,.12)),.02)
        a,w=top(p,True); j=smin(face,jaw(p),.04); x=p[:,0]; my=3.455-.35*x*x
        j=smax(j,-(np.maximum(np.sqrt((p[:,1]-my)**2+np.maximum(.5-p[:,2],0)**2)-.017,np.abs(x)-.25)),.015)
        b=brow(p); d=np.minimum(np.minimum(a,j),b); w=np.where(d==a,w,0); return d,w
    return mossy(rk,[((-.1,4.1,.32),.15),((-.36,3.98,.26),.12),((.06,4.02,.42),.12)],19)
# ---------- boots
def bl(p,s):
    a=s*.2; c,n=np.cos(a),np.sin(a); q=p-V(s*.74,0,.1); return np.stack([(c*q[:,0]-n*q[:,2])*s,q[:,1],n*q[:,0]+c*q[:,2]],-1)
def foot2(q,g):
    z=q[:,2]; w=.36+.07*np.clip(z,-.4,.6)+g; return (ln(np.stack([q[:,0]/w,np.where(z>.12,(z-.12)/(.75+g),(z-.12)/(.62+g))],-1))-1)*.36
def upper(q):
    d=smin(ell(q,(0,.3,.42),(.41,.31,.46)),ell(q,(0,.36,-.12),(.37,.4,.42)),.16); d=smin(d,cap(q,(0,.42,-.1),(0,.7,-.12),.35,.37),.1)
    return smax(d,.14-q[:,1],.02)
def boot(s):
    def f(p):
        q=bl(p,s); u=upper(q); u=smax(u,q[:,1]-.72+.12*np.clip(q[:,2]+.1,-.3,.3),.05); u=smax(u,-cap(q,(0,.62,-.12),(0,1.1,-.12),.29,.32),.04)
        sole=smax(foot2(q,.055),np.abs(q[:,1]-.16)-.055,.035); d=smin(u,sole,.012)
        d=np.minimum(d,smax(np.abs(upper(q)-.02)-.022,np.abs(q[:,1]-.69+.12*np.clip(q[:,2]+.1,-.3,.3))-.045,.03))
        tg=smax(np.abs(upper(q)-.03)-.035,np.maximum(np.abs(q[:,0])-.17,np.maximum(q[:,1]-.86,-(q[:,2]-.06))),.05); d=np.minimum(d,tg)
        for i,(y,z) in enumerate(((.7,.2),(.62,.3),(.55,.42))):
            lace=np.maximum(np.sqrt((upper(q)-.08)**2+((q[:,1]-y)*.75+(z-q[:,2])*.66+.0)**2)-.036,np.maximum(np.abs(q[:,0])-.29+.0*i,.2-q[:,1])); d=np.minimum(d,lace)
        seam=np.abs(q[:,2]-.46-.5*(q[:,1]-.3)); d=d+.009*np.exp(-(seam/.012)**2)*(q[:,1]>.24)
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
    k=.25*(1+.16*w+.16*noise(v,7,2)+.1*noise(v,26,4))*(.22+.78*ao)*(1+2.*np.clip(e*1.3-.06,0,.7)-.5*np.clip(-e,0,1)); c=np.outer(k,(.93,1.,1.2))
    g=np.outer((.5+.5*ao)*(1+.35*noise(v,40,6)),(.12,.25,.03)); return np.where(m[:,None],g,c)
def glow(f,v,n): t=np.clip((v[:,1]-3.56)/.2,0,1)[:,None]; return V(1,.62,.12)*(1-t)+V(1,.3,.015)*t
P=[('shirt','body',shirt,(-1.75,1.9,-.95),(1.75,3.65,.95),.018,34000,cloth(B),'cloth'),('cuffs','body',cuff,(-1.95,1.9,-.7),(1.95,3.2,.8),.014,14000,cloth(W),'cloth'),
('collar','body',collar,(-.75,2.8,-.6),(.75,3.7,.95),.011,9000,cloth(W),'cloth'),('one','body',one,(-.3,2.2,.4),(.3,3.0,.95),.008,4000,cloth(W),'cloth'),
('shorts','hips',shorts,(-1.25,1.1,-.75),(1.25,2.3,.8),.016,24000,cloth(W),'cloth'),('stripes','hips',stripes,(-1.25,1.1,-.2),(1.25,2.3,.5),.011,8000,cloth(B),'cloth'),
('headrock','head',headf(),(-.65,3.15,-.4),(.65,4.35,.9),.0125,30000,rock,'rock')]
for s,k in((-1,'R'),(1,'L')):
    a=lambda lo,hi:((min(s*lo[0],s*hi[0]),lo[1],lo[2]),(max(s*lo[0],s*hi[0]),hi[1],hi[2]))
    P+=[('shoulder'+k,'arm'+k,shoulder(s),*a((.55,2.8,-.65),(2.0,4.05,.85)),.016,20000,rock,'rock'),('fist'+k,'arm'+k,arm(s),*a((1.05,1.05,-.65),(2.55,3.,1.)),.016,42000,rock,'rock'),
    ('shin'+k,'leg'+k,leg(s),*a((.1,.45,-.55),(1.25,1.75,.8)),.016,24000,rock,'rock'),('boot'+k,'leg'+k,boot(s),*a((.15,-.02,-.75),(1.45,1.05,1.15)),.014,24000,cloth((.8,.83,.93)),'boot'),
    ('flash'+k,'leg'+k,flash(s),*a((.15,.1,-.75),(1.45,.8,1.15)),.011,3000,cloth((.42,.5,.72)),'boot'),
    ('eye'+k,'head',eye(s),(s*.19-.2,3.5,.4),(s*.19+.2,3.8,.75),.012,2500,glow,'eye'),('pupil'+k,'head',pupil(s),(s*.19-.1,3.58,.55),(s*.19+.2,3.8,.75),.006,1200,flat((.09,.025,.004)),'pupil')]
def run(i):
    n,g,f,lo,hi,h,k,col,m=P[i]; v,t,nn=mesh(f,lo,hi,h*S,int(k)); return i,v,t,nn,np.clip(col(f,v,nn),0,1)
if __name__=='__main__':
    sc=trimesh.Scene(); nf=0
    with Pool(4) as pool:
        for i,v,t,n,c in pool.imap_unordered(run,range(len(P)),chunksize=1):
            name,grp,*_,mat=P[i]; nf+=len(t)
            m=trimesh.Trimesh(v,t,vertex_normals=n,process=False); m.visual=trimesh.visual.ColorVisuals(m,vertex_colors=np.c_[(c*255).astype(np.uint8),np.full(len(c),255,np.uint8)])
            sc.add_geometry(m,node_name=f'{grp}__{name}__{mat}',geom_name=name)
    sc.export('tosh.glb'); print('faces',nf)
