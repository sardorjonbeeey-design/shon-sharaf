"""Solid that has the sheet's front outline AND its side outline at the same time (used for hair, arms, fists, legs)."""
import numpy as np; from scipy import ndimage as nd; from skimage import measure
MS=2.5
def norm_sd(mask,cap,s=.8):
    d=nd.gaussian_filter(nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask),s); m=np.maximum(np.minimum(d.max(1),cap),2.); m=nd.gaussian_filter1d(m,MS,mode='nearest'); return d/m[:,None],m
def field(F,Sd,cap,e,shift=None):
    """F[p,x], Sd[p,y] masks -> f[p,x,y], >0 inside; e: 2 = round section, near 1 = slim tips"""
    a,ma=norm_sd(F,cap); b,mb=norm_sd(Sd,cap); A=np.repeat(a[:,:,None],Sd.shape[1],2)
    if shift is not None: # tips that point backwards wander left and right instead of lining up
        P,X,Y=np.mgrid[0:F.shape[0],0:F.shape[1],0:Sd.shape[1]]; A2=nd.map_coordinates(a,[P,np.clip(X-shift(P,Y),0,F.shape[1]-1)],order=1); A=np.where(A>0,np.maximum(A2,.0),A); A=np.where(np.repeat(a[:,:,None],Sd.shape[1],2)<=0,-abs(A),A)
    B=b[:,None,:]; t=(np.clip(1-A,0,None)**e+np.clip(1-B,0,None)**e)**(1/e); return (1-t)*np.minimum(ma,mb)[:,None,None]
def mesh(f,lvl=0.):
    V,T,_,_=measure.marching_cubes(np.pad(f,1,constant_values=-9.),lvl); return V-1,T
def normals(V,T):
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.zeros_like(V); [np.add.at(N,T[:,k],n) for k in range(3)]; return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9)
def smooth(V,T,it,w=None,lam=.5):
    from scipy.sparse import coo_matrix
    e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; M=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2).tocsr(); M.data[:]=1; d=np.asarray(M.sum(1)).ravel()[:,None]; w=1. if w is None else w[:,None]
    for _ in range(it): V=V+lam*w*(M@V/d-V); V=V-(lam+.03)*w*(M@V/d-V)
    return V
