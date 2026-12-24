"""Shared slim footballer: skeleton, limbs, and the skins. Units: feet at y=0, about 6.9 tall, +z = face, +x = his left. The right side is built, the left is its mirror."""
import numpy as np, xatlas
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from parts import *
R=dict(sho=(-.80,4.02,-.02),elb=(-1.12,3.24,-.05),wri=(-1.40,2.66,.05),knu=(-1.53,2.2,.1),hip=(-.40,2.62,0),knee=(-.52,1.62,.04),ank=(-.62,.74,-.12),toe=(-.72,.0,.62))
R={k:np.array(v,'f8') for k,v in R.items()}; FX=np.array([-1.,1,1])
B={'hips':(None,np.array([0,2.72,0.])),'chest':('hips',np.array([0,3.2,0.])),'head':('chest',np.array([0,4.34,-.02]))}
for s in'RL':
    x=lambda k:R[k]*(1 if s=='R' else FX)
    B.update({'arm'+s:('chest',x('sho')),'fore'+s:('arm'+s,x('elb')),'fist'+s:('fore'+s,x('wri')),'leg'+s:('hips',x('hip')),'shin'+s:('leg'+s,x('knee')),'boot'+s:('shin'+s,x('ank'))})
NM=list(B); ID={k:i for i,k in enumerate(NM)}; st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,'f8')-a)/(b-a),0,1))
def W(m,**w):
    """weights from bone -> array (or number)"""
    A=np.zeros((len(m.v),len(NM)))
    for k,a in w.items(): A[:,ID[k]]=a
    i=np.argsort(-A,1)[:,:4]; w=np.take_along_axis(A,i,1); return i,w/w.sum(1,keepdims=True)
def mirror(m): q=M(m.v*FX,m.f[:,::-1]); q.uv=m.uv; return q
def tube(P,prof,nr=170,ns=150,ax=np.array([1.,0,0]),cap=True):
    """sweep along a smooth curve through P. prof(t,a) -> radius, t=0..1 along, a=angle (0 = +ax side, 90 = front)"""
    from scipy.interpolate import CubicSpline
    P=np.array(P); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L/=L[-1]; c=CubicSpline(L,P,bc_type='natural'); t=np.linspace(0,1,nr); C=c(t); T=c(t,1); T/=np.linalg.norm(T,axis=1,keepdims=True); X=ax-(T@ax)[:,None]*T; X/=np.linalg.norm(X,axis=1,keepdims=True); Z=np.cross(X,T); Z*=np.sign(Z[:,2:].mean()); a=np.linspace(0,2*np.pi,ns,endpoint=False); tt,aa=np.meshgrid(t,a,indexing='ij'); r=prof(tt,aa); v=C[:,None]+r[...,None]*(np.cos(aa)[...,None]*X[:,None]+np.sin(aa)[...,None]*Z[:,None]); v=v.reshape(-1,3); i=np.arange(nr*ns).reshape(nr,ns); j=np.roll(i,-1,1); f=np.concatenate([np.stack([i[:-1],j[:-1],i[1:]],-1).reshape(-1,3),np.stack([j[:-1],j[1:],i[1:]],-1).reshape(-1,3)])
    if cap: v=np.r_[v,C[:1],C[-1:]]; n=nr*ns; f=np.concatenate([f,np.stack([j[0],i[0],np.full(ns,n)],1),np.stack([i[-1],j[-1],np.full(ns,n+1)],1)])
    m=M(v,f)
    if m.tm().volume<0: m.f=m.f[:,::-1]
    return m
def ip(t,*kv): from scipy.interpolate import PchipInterpolator as Q; a=np.array(kv); return Q(a[:,0],a[:,1])(t)
bump=lambda t,a,t0,w,a0,wa,h:h*np.exp(-((t-t0)/w)**2)*np.exp(-((np.angle(np.exp(1j*(a-a0))))/wa)**2)
def arm(k=1.):   # bone angles: 0 = towards the body, 90 = front
    F=lambda t,a:k*(ip(t,(0,.25),(.12,.295),(.3,.285),(.5,.225),(.56,.23),(.7,.27),(.88,.215),(1,.185))+bump(t,a,.27,.13,np.pi/2,.8,.045)+bump(t,a,.27,.14,-np.pi/2,.9,.03)+bump(t,a,.66,.12,np.pi,.9,.035))
    return tube([R['sho']+[.05,.06,0],(R['sho']+R['elb'])/2+[-.01,0,0],R['elb'],(R['elb']+R['wri'])/2+[-.01,0,.02],R['wri']+(R['wri']-R['elb'])*.02],F)
def leg(k=1.):
    F=lambda t,a:k*(ip(t,(0,.36),(.2,.365),(.42,.30),(.52,.275),(.6,.28),(.74,.30),(.9,.235),(1,.225))+bump(t,a,.3,.16,np.pi/2,.9,.03)+bump(t,a,.52,.05,np.pi/2,.7,.028)+bump(t,a,.7,.12,-np.pi/2,.9,.06))
    return tube([R['hip']+[.02,.05,0],(R['hip']+R['knee'])/2+[-.01,0,.03],R['knee'],(R['knee']+R['ank'])/2+[-.01,0,-.05],R['ank']+[0,-.22,.0]],F)
def chain(m,a,b,c,r=.16):
    """weights of a limb: bone a until joint b, then bone c"""
    q=B[b][1]; e=q-B[a][1]; e2=B[c][1]-q; e=e/np.linalg.norm(e)+e2/np.linalg.norm(e2); e/=np.linalg.norm(e); return st(-r,r,(m.v-q)@e)
# ---- skins, painted per texel
def unwrap(m):
    vm,f,uv=xatlas.parametrize(m.v.astype('f4'),m.f.astype('u4')); q=M(m.v[vm],f); q.uv=uv.astype('f8'); q.src=vm; q.N=m.n[vm]; q.fid=getattr(m,'fid',np.zeros(len(f),'i4')); return q
def texels(m,TX):
    """per texel: position, normal, and the number of the crystal face it lies on (if the mesh has one)"""
    A=np.c_[m.v,m.N,getattr(m,'ao',np.zeros(len(m.v)))]; out=np.zeros((TX,TX,7),'f4'); on=np.zeros((TX,TX),bool); idm=np.zeros((TX,TX),'i4'); T=m.uv[m.f]*TX-.5; fid=getattr(m,'fid',np.zeros(len(m.f),'i4'))
    for t,q,z in zip(m.f,T,fid):
        a,b=np.maximum(np.floor(q.min(0)).astype(int),0),np.minimum(np.ceil(q.max(0)).astype(int),TX-1); X,Y=np.meshgrid(np.arange(a[0],b[0]+1),np.arange(a[1],b[1]+1)); e1,e2=q[1]-q[0],q[2]-q[0]; k=e1[0]*e2[1]-e1[1]*e2[0]
        if abs(k)<1e-9: continue
        x,y=X-q[0,0],Y-q[0,1]; w1=(x*e2[1]-y*e2[0])/k; w2=(e1[0]*y-e1[1]*x)/k; i=(w1>-.05)&(w2>-.05)&(w1+w2<1.05); out[Y[i],X[i]]=np.stack([1-w1[i]-w2[i],w1[i],w2[i]],1)@A[t]; on[Y[i],X[i]]=1; idm[Y[i],X[i]]=z
    return out,on,idm
def fill(tex,on): i=nd.distance_transform_edt(~on,return_distances=False,return_indices=True); return tex[i[0],i[1]]
_g=np.random.default_rng(3).random((32,32,32)).astype('f4')
def noise(p,s,o=0): return nd.map_coordinates(_g,((p*s+o)%32).T,order=1,mode='grid-wrap')
def fbm(p,s,o=0): return .55*noise(p,s,o)+.3*noise(p,s*2.1,o+5)+.15*noise(p,s*4.3,o+11)
def lerp(x,pts):
    """colour ramp"""
    a=np.array([q[0] for q in pts]); c=np.array([q[1] for q in pts],'f8'); return np.stack([np.interp(x,a,c[:,i]) for i in range(3)],-1)
def ice(p,q,L,seed=1,deep=0.):
    """painted ice: q = crystal face of each texel, L = the low crystal. Every face has its own blue, soft clouds, a fine pale line where two faces really meet at an angle"""
    V,F,ang=L; g=np.random.default_rng(seed); a=g.random(len(F)); dr=g.normal(size=(len(F),3)); T=V[F]; c=T.mean(1); r=np.linalg.norm(T[:,0]-c,axis=1); x=np.einsum('ij,ij->i',p-c[q],dr[q])/(r[q]+1e-9)
    t=.55*a[q]+.12*x+.6*(fbm(p,2.2)-.5)+.24-deep; col=lerp(np.clip(t,0,1),[(0,(24,112,236)),(.3,(52,148,255)),(.62,(98,186,255)),(1,(170,225,255))]); v=np.abs(fbm(p,2.6,7)-.5); col+=(np.array([215,240,255])-col)*(.28*np.clip(1-v/.014,0,1))[:,None]; k=np.zeros(len(p))
    for i in range(3):
        A,Bq=T[q,i],T[q,(i+1)%3]; e=Bq-A; u=np.clip(((p-A)*e).sum(1)/((e*e).sum(1)+1e-12),0,1); d=np.linalg.norm(p-A-u[:,None]*e,axis=1); s=ang[q,i]; k=np.maximum(k,np.clip(1-d/.022,0,1)**1.3*s); k=np.maximum(k,.3*np.clip(1-d/.09,0,1)**2*s)
    return col+(np.array([196,240,255])-col)*(.72*np.minimum(k,1.15))[:,None]
def paint(m,TX,fn): A,on,z=texels(m,TX); q=A[on]; n=q[:,3:6]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; t=np.zeros((TX,TX,3),'f4'); t[on]=fn(q[:,:3].astype('f8'),n,z[on]); a=np.clip(q[:,6],0,1)[:,None]; t[on]*=1-a*np.array(getattr(m,'aoc',(.75,.55,.3))); return Image.fromarray(fill(t,on).clip(0,255).astype('u1'))
def hollow(m,r=.07,k=3.):
    """0..1 per vertex: how deep in a crease it sits"""
    A=adj(m); n=m.n; x=m.v.copy(); step=max(4,int((r/np.median(np.linalg.norm(m.v[m.f[:,0]]-m.v[m.f[:,1]],axis=1)))**2)); 
    for _ in range(min(step,160)): x=A@x
    return np.clip(((x-m.v)*n).sum(1)/r*k,0,1)
def crystal(m,nt,k=8,seed=0,jit=.018,soft=1,agg=5):
    """rough-cut a smooth shape into about nt flat crystal faces, then refine it so that it can bend; edges stay slightly rounded"""
    import fast_simplification as fs
    g=np.random.default_rng(seed); v=m.v+m.n*(jit*2*(fbm(m.v,5.,seed)-.5)*2)[:,None]; V,F=fs.simplify(v.astype('f4'),m.f.astype('u4'),target_count=nt,agg=agg); return refine(V.astype('f8'),F.astype('i8'),k,soft)
def refine(V,F,k=7,soft=1):
    """flat cut faces V,F -> fine mesh with slightly rounded edges that remembers which face every triangle came from"""
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
    E={}; ang=np.zeros((len(F),3))
    for a,t in enumerate(F):
        for i in range(3): E.setdefault(tuple(sorted((t[i],t[(i+1)%3]))),[]).append((a,i))
    for l in E.values():
        if len(l)==2: x=st(6,30,np.degrees(np.arccos(np.clip(fn[l[0][0]]@fn[l[1][0]],-1,1)))); [ang.__setitem__(y,x) for y in l]
    b=[(i,j) for i in range(k+1) for j in range(k+1-i)]; at={x:n for n,x in enumerate(b)}; w=np.array([[k-i-j,i,j] for i,j in b])/k; tr=[]
    for i,j in b:
        if i+j<k: tr.append((at[i,j],at[i+1,j],at[i,j+1]))
        if i+j<k-1: tr.append((at[i+1,j],at[i+1,j+1],at[i,j+1]))
    P=np.einsum('bk,tkd->tbd',w,V[F]).reshape(-1,3); f=(np.array(tr)[None]+np.arange(len(F))[:,None,None]*len(b)).reshape(-1,3); fid=np.repeat(np.arange(len(F)),len(tr)); u,i=np.unique(np.round(P,6),axis=0,return_inverse=True); q=M(u,i.ravel()[f]); 
    if soft: q.smooth(soft,.35,0)
    q.fid=fid; return q,(V,F,ang)
if __name__=='__main__':
    import sys,time; t=time.time(); S=sys.argv[1]
    for nm,f,r in(('arm',arm(),130),('leg',leg(),130)):
        m,L=crystal(f,r,seed=4); u=unwrap(m); im=paint(u,1024,lambda p,n,z:ice(p,z,L)); im.save(f'{S}/turn/_{nm}_tex.png'); v=u.v-[(u.v[:,0].min()+u.v[:,0].max())/2,u.v[:,1].min(),0]; v=(v*6/v[:,1].max()).astype('f4'); import base64; b=np.array([len(v),len(u.f)],'u4').tobytes()+v.tobytes()+u.N.astype('f4').tobytes()+u.uv.astype('f4').tobytes()+u.f.astype('u4').tobytes(); open(f'{S}/turn/_{nm}_mesh.b64','w').write(base64.b64encode(b).decode()); print(nm,len(v),round(time.time()-t))
