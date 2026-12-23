#!/usr/bin/env python3
"""Step 1 of a character: skeleton + body sizes. 1 unit = 1 head. Writes stone_body.glb: one solid per bone, origin at its joint.
Sizes measured from art/element_03_tosh.jpg with the picture's perspective taken out."""
import numpy as np,trimesh,fast_simplification
from multiprocessing import Pool
from skimage.measure import marching_cubes
V=lambda *a: np.array(a,float)
# joint: parent, world position at rest (character faces +z, his right hand is -x)
UP=.42   # leg length added under the hips
J=dict(hips=(None,(0,1.72,0)),chest=('hips',(0,2.3,0)),head=('chest',(0,3.68,.16)),
 armR=('chest',(-1.2,3.42,0)),foreR=('armR',(-1.68,2.66,0)),fistR=('foreR',(-1.92,1.95,.08)),
 legR=('hips',(-.56,1.55,0)),shinR=('legR',(-.68,1.2-UP,.04)),bootR=('shinR',(-.7,.46-UP,0)))
for k in('arm','fore','fist','leg','shin','boot'): p,(x,y,z)=J[k+'R']; y=y; J[k+'L']=(p[:-1]+'L' if p[-1]=='R' else p,(-x,y,z))
J={k:(p,(x,y+UP,z)) for k,(p,(x,y,z)) in J.items()}
ln=lambda q: np.sqrt((q*q).sum(-1))
def ell(p,c,r): q=(p-V(*c)); k0=ln(q/V(*r)); k1=ln(q/V(*r)**2)+1e-9; return k0*(k0-1)/k1
def cone(p,a,b,ra,rb,s=(1,1,1)): # tapered limb
    a,b,s=V(*a),V(*b),V(*s); q=(p-a)/s; d=(b-a)/s; t=np.clip((q@d)/(d@d),0,1); return (ln(q-t[...,None]*d)-(ra+(rb-ra)*t))*s.min()
def rbox(p,c,h,r): q=np.abs(p-V(*c))-V(*h)+r; return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k/4
def smax(a,b,k): return -smin(-a,-b,k)
def side(f,s): return lambda p: f(p*V(-s,1,1))      # drawn for the right (-x) side, mirrored for the left
def torso(p):
    d=smin(ell(p,(0,3.0,.04),(1.32,.9,.86)),ell(p,(0,2.3,.1),(1.06,.74,.82)),.5); d=smin(d,cone(p,(-.95,3.36,0),(.95,3.36,0),.42,.42),.35)
    return smax(smax(d,1.82-p[...,1],.06),p[...,1]-3.8,.12)
def sleeve(p): d=cone(p,(-1.1,3.4,0),(-1.62,2.72,0),.54,.64); n=V(-.55,-.83,0); return smax(d,(p-V(-1.56,2.8,0))@(n/ln(n)),.05)
def cuff(p): n=V(-.55,-.83,0); n=n/ln(n); h=(p-V(-1.56,2.8,0))@n; return smax(cone(p,(-1.1,3.4,0),(-1.62,2.72,0),.565,.665),np.abs(h+.06)-.085,.04)
def shorts(p): d=ell(p,(0,1.94,.06),(1.02,.6,.8)); return smax(d,1.45-p[...,1],.06)
def shortleg(p): d=cone(p,(-.54,1.75,.03),(-.68,1.1,.05),.54,.61,(1,1,1.02)); return smax(d,1.12-p[...,1]+.12*(p[...,0]+.6),.05)
def boot(p): return boot0((p-V(-.7,0,0))/1.13+V(-.62,0,0))*1.13
def boot0(p):
    d=cone(p,(-.62,.36,-.22),(-.66,.3,.62),.36,.38,(1.05,.9,1)); d=smin(d,cone(p,(-.62,.4,-.08),(-.62,.66,-.08),.34,.36),.2); d=smax(d,.1-p[...,1],.05)
    sole=smax(cone(p,(-.62,.16,-.24),(-.66,.16,.64),.41,.45),np.abs(p[...,1]-.15)-.075,.05); d=smin(d,sole,.03)
    for x,z in[(-.84,-.35),(-.42,-.35),(-.9,.45),(-.42,.45),(-.66,.85),(-.88,.12),(-.42,.12)]: d=np.minimum(d,cone(p,(x,.09,z),(x,.035,z),.075,.05))
    return d
def fist(p):
    d=ell(p,(-2.02,1.5,.1),(.7,.74,.72))
    for i in range(3): d=smin(d,ell(p,(-2.02,1.76-.32*i,.72-.09*abs(i-.8)),(.42,.2,.2)),.05)          # knuckles
    return smin(d,ell(p,(-1.5,1.42,.42),(.22,.36,.3)),.05)                                           # thumb
F=dict(shirt=('chest',torso,'blue',.045),shorts=('hips',shorts,'white',.045),
 skull=('head',lambda p: smin(ell(p,(0,4.12,.2),(.5,.5,.49)),ell(p,(0,3.86,.26),(.47,.34,.43)),.2),'rock',.035),
 brow=('head',lambda p: smin(cone(p,(-.33,4.24,.57),(-.05,4.22,.68),.105,.1),cone(p,(.05,4.22,.68),(.33,4.24,.57),.1,.105),.03),'rock2',.022))
for S,s in(('R',-1),('L',1)):
    m=lambda f,s=s: (lambda p: f(np.stack([p[...,0]*(-s),p[...,1],p[...,2]],-1)))
    F.update({f'eye{S}':('head',m(lambda p: smax(ell(p,(-.19,4.08,.645),(.155,.12,.08)),p[...,1]-4.13,.01)),'eye',.018),f'pupil{S}':('head',m(lambda p: smax(ell(p,(-.15,4.09,.712),(.058,.065,.03)),p[...,1]-4.125,.005)),'pupil',.012),
     f'sleeve{S}':('arm'+S,m(sleeve),'blue',.04),f'cuff{S}':('arm'+S,m(cuff),'white',.03),f'pad{S}':('arm'+S,m(lambda p: ell(p,(-1.26,3.72,0),(.68,.52,.68))),'rock',.04),
     f'upper{S}':('arm'+S,m(lambda p: cone(p,(-1.3,3.2,0),(-1.68,2.66,0),.42,.48)),'rock',.04),f'fore{S}':('fore'+S,m(lambda p: cone(p,(-1.68,2.66,0),(-1.95,1.95,.08),.5,.64)),'rock',.04),f'fist{S}':('fist'+S,m(fist),'rock',.035),
     f'shortleg{S}':('leg'+S,m(shortleg),'white',.035),f'thigh{S}':('leg'+S,m(lambda p: cone(p,(-.56,1.92,.02),(-.68,1.2,.05),.43,.47)),'rock',.035),f'shin{S}':('shin'+S,m(lambda p: cone(p,(-.68,1.16,.05),(-.7,.5,-.05),.48,.36)),'rock',.035),f'boot{S}':('boot'+S,m(boot),'white',.028)})
COL=dict(blue=(24,66,196),white=(226,230,245),rock=(118,126,150),rock2=(92,100,124),eye=(255,196,84),pupil=(96,44,10))
def make(n):
    b,f0,c,h=F[n]; f=f0 if n[:4] in('thig','shin','boot') else lambda p: f0(p-V(0,UP,0)); g=np.stack(np.meshgrid(np.arange(-3,3,.1),np.arange(-.1,5.6,.1),np.arange(-1.3,1.5,.1),indexing='ij'),-1); q=g[f(g)<.12]; lo,hi=q.min(0)-.12,q.max(0)+.12
    g=np.stack(np.meshgrid(*[np.arange(a,z,h) for a,z in zip(lo,hi)],indexing='ij'),-1); v,t,_,_=marching_cubes(f(g),0,spacing=(h,)*3); v=v+lo
    v,t=fast_simplification.simplify(v.astype('f4'),t.astype('u4'),target_count=min(len(t),5000),agg=5); m=trimesh.Trimesh(v-np.array(J[b][1],'f4'),t); m.fix_normals(); m.vertex_normals
    m.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=c,baseColorFactor=[*[int(255*(k/255)**2.2) for k in COL[c]],255],roughnessFactor=.75,metallicFactor=0)); return n,b,m
if __name__=='__main__':
    sc=trimesh.Scene()
    with Pool(4) as p:
        for n,b,m in p.imap(make,F): sc.add_geometry(m,node_name=f'{b}__{n}',geom_name=n)
    sc.export('stone_body.glb'); print('faces',sum(len(g.faces) for g in sc.geometry.values()))
    import json; open('stone_bones.json','w').write(json.dumps({k:dict(parent=p,pos=w) for k,(p,w) in J.items()}))
