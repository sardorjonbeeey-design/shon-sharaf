"""Small signed-distance sculpting kit: shapes -> mesh with baked colour, normals and crevice shading."""
import numpy as np
from skimage.measure import marching_cubes
import fast_simplification
F=np.float32
def V(*a): return np.array(a,F)
def ln(v): return np.sqrt((v*v).sum(-1))
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r):
    q=(p-V(*c)); r=V(*r); k0=ln(q/r); k1=ln(q/(r*r))+1e-6; return k0*(k0-1)/k1
def cap(p,a,b,r1,r2=None):
    a,b=V(*a),V(*b); r2=r1 if r2 is None else r2; ab=b-a
    t=np.clip(((p-a)@ab)/(ab@ab),0,1); return ln(p-a-t[:,None]*ab)-(r1+(r2-r1)*t)
def plane(p,n,o): n=V(*n); n=n/np.sqrt(n@n); return (p-V(*o))@n
def box(p,c,h,r):
    q=np.abs(p-V(*c))-(V(*h)-r); return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def noise(p,f,seed=0):
    g=np.random.default_rng(seed); o=np.zeros(len(p),F); a=1.
    for k in range(3):
        for _ in range(3):
            d=g.normal(size=3); d*=f/np.sqrt(d@d); o+=a*np.sin(p@d.astype(F)+g.uniform(0,6.28)+1.3*np.sin(p@(d[[1,2,0]]*.7).astype(F)))
        a*=.5; f*=2.1
    return o/3
def rot(g):
    q,_=np.linalg.qr(g.normal(size=(3,3))); return q.astype(F)
class Rocks:
    """Union of bevelled blocky boulders; hard joins leave natural cracks."""
    def __init__(s,items,seed,core=()):
        g=np.random.default_rng(seed); s.b=[]; s.core=core
        for c,r in items:
            r=np.ones(3)*r if np.isscalar(r) else np.array(r)
            R=rot(g); ax=np.vstack([R,-R]); d=g.uniform(.76,.86,6)
            ex=g.normal(size=(11,3)); ex/=np.linalg.norm(ex,axis=1)[:,None]
            s.b.append((V(*c),r.astype(F),np.vstack([ax,ex]).astype(F),np.r_[d,g.uniform(.84,.95,11)].astype(F),g.uniform(-1,1)))
    def __call__(s,p,ids=False):
        out=np.full(len(p),9,F); who=np.zeros(len(p),F)
        for f in s.core: out=np.minimum(out,f(p))
        for c,r,n,d,t in s.b:
            q=(p-c)/r; m=r.min(); far=(ln(q)-1)*m; near=far<.12; v=np.maximum(far,.02)
            if near.any():
                a=(q[near]@n.T-d)*30; mx=a.max(1); v[near]=(mx+np.log(np.exp(a-mx[:,None]).sum(1)))/30*m
            w=v<out; out[w]=v[w]; who[w]=t
        return (out,who) if ids else out
def around(c,r,n,size,seed,skip=None):
    g=np.random.default_rng(seed); o=[]
    for i in range(n):
        y=1-2*(i+.5)/n; a=i*2.39996+g.uniform(-.25,.25); h=np.sqrt(1-y*y); d=np.array([h*np.cos(a),y,h*np.sin(a)])
        q=np.array(c)+d*np.array(r)
        if skip is None or not skip(q): o.append((q,size*g.uniform(.82,1.2)*np.array([g.uniform(.9,1.15) for _ in range(3)])))
    return o
def mesh(f,lo,hi,h,faces):
    ax=[np.arange(l,u+h,h,dtype=F) for l,u in zip(lo,hi)]; nx,ny,nz=map(len,ax); vol=np.empty((nx,ny,nz),F)
    Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij'); st=6
    for i in range(0,nx,st):
        xs=ax[0][i:i+st]; P=np.empty((len(xs),ny,nz,3),F); P[...,0]=xs[:,None,None]; P[...,1]=Y; P[...,2]=Z
        vol[i:i+st]=f(P.reshape(-1,3)).reshape(len(xs),ny,nz)
    vol[[0,-1]]=np.maximum(vol[[0,-1]],.01); vol[:,[0,-1]]=np.maximum(vol[:,[0,-1]],.01); vol[:,:,[0,-1]]=np.maximum(vol[:,:,[0,-1]],.01)
    v,t,_,_=marching_cubes(vol,0); v=v.astype(F)*h+V(*lo); t=t[:,::-1].astype(np.int32)
    if len(t)>faces: v,t=fast_simplification.simplify(v,t,target_count=faces)
    v=v.astype(F); e=h*.6; n=np.stack([f(v+V(*d)*e)-f(v-V(*d)*e) for d in np.eye(3)],-1); n/=ln(n)[:,None]+1e-9
    if ((v[t[:,1]]-v[t[:,0]])*np.cross(n[t[:,0]],v[t[:,2]]-v[t[:,0]])).sum()>0: t=t[:,::-1]
    return v,t,n
def shade(f,v,n):
    """occlusion 0..1 and signed edge measure (+ ridge, - crack)"""
    ao=np.ones(len(v),F)
    for h in(.05,.12,.25): ao-=np.clip(h-f(v+n*h),0,h)/h*.3
    e=.022; return np.clip(ao,.12,1),np.clip((f(v+n*e)+f(v-n*e))/e,-1,1)
