#!/usr/bin/env python3
"""Raw body of the slim footballers (Ice, Fire share it): the sizes used in athlete.py with no skin, hair, face or kit -> athlete_body.glb"""
import sys
WHO=sys.argv.pop(1) if len(sys.argv)>1 else 'athlete'
import json,numpy as np,trimesh,fast_simplification
from skimage.measure import marching_cubes
from athlete import *
def hand(s):
    def f(p):
        q=p*V(s,1,1); d=smax(ell(q,(1.41,2.0,.02),(.27,.32,.34)),np.abs(q[:,0]-1.41)-.21,.09)
        for i in range(3): d=smin(d,cap(q,(1.57,2.0,.19-.19*i),(1.4,1.77,.19-.19*i),.095),.04)
        return smin(d,cap(q,(1.3,2.12,.26),(1.42,1.88,.33),.09),.04)
    return f
def foot(s):
    def f(p):
        q=p*V(s,1,1); d=smin(cap(q,(.42,.27,-.2),(.45,.23,.5),.25,.25),cap(q,(.41,.3,-.06),(.41,.55,-.06),.25,.24),.15); return smax(d,.03-q[:,1],.04)
    return f
PARTS=[('head','skull',face,'skin'),('chest','neck',lambda p:cap(p,(0,3.3,-.02),(0,3.95,0),.27,.25),'skin'),('chest','trunk',lambda p:smax(trunk(p),2.2-p[:,1],.05),'skin'),
 ('hips','pelvis',lambda p:smin(ell(p,(0,2.1,.02),(.62,.44,.5)),cap(m1(p),(-.3,1.98,.01),(-.35,1.8,.02),.33,.31),.1),'skin')]
for s in(-1,1):
    k=SG[s]
    for n,b,B in limbs(s): PARTS.append((b,n,(lambda p,B=B,lo=.34 if n[:4]=='shin' else -9.:smax(B[0](p) if len(B)==1 else smin(B[0](p),B[1](p),.12),lo-p[:,1],.04)),'skin'))
    PARTS+=[('arm'+k,'shoulder'+k,(lambda p,s=s:cap(p,(s*.7,3.24,0),(s*.92,2.95,0),.27,.2)),'skin'),('fist'+k,'hand'+k,hand(s),'skin'),('boot'+k,'foot'+k,foot(s),'skin')]
if __name__=='__main__':
    who=WHO; bend=lambda b,v:longer(v)
    if who=='iron':
        import iron; PARTS[0]=('head','skull',iron.A.face,'skin'); bend=lambda b,v:longer(v) if b=='head' else longer(iron.wide(v))
    sc=trimesh.Scene(); h=.03; g=np.stack(np.meshgrid(np.arange(-1.9,1.9,.06),np.arange(-.1,5.6,.06),np.arange(-1.1,1.2,.06),indexing='ij'),-1).reshape(-1,3).astype(F); W={k:bend(k,np.array(w,F)) for k,(p,w) in J.items()}
    for b,n,f,c in PARTS:
        q=g[f(g)<.1]; lo,hi=q.min(0)-.1,q.max(0)+.1; A=np.stack(np.meshgrid(*[np.arange(a,z,h) for a,z in zip(lo,hi)],indexing='ij'),-1); v,t,_,_=marching_cubes(f(A.reshape(-1,3).astype(F)).reshape(A.shape[:3]),0,spacing=(h,)*3)
        v=bend(b,v+lo); v,t=fast_simplification.simplify(v.astype('f4'),t.astype('u4'),target_count=min(len(t),4000),agg=5); m=trimesh.Trimesh(v-np.array(W[b],'f4'),t); m.fix_normals(); m.vertex_normals
        m.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=c,baseColorFactor=[120,130,160,255],roughnessFactor=.75,metallicFactor=0)); sc.add_geometry(m,node_name=f'{b}__{n}',geom_name=n)
    sc.export(who+'_body.glb'); json.dump({k:dict(parent=p,pos=[float(x) for x in W[k]]) for k,(p,w) in J.items()},open(who+'_body_bones.json','w')); print('faces',sum(len(m.faces) for m in sc.geometry.values()))
