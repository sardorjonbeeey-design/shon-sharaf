#!/usr/bin/env python3
"""mhead.py <scratch> <id> : sculpted head shape (tsg/out/<id>_head.npz) -> model space, face area tucked behind the clean face parts, painted from the four sheet views -> mhead/<id>.npz (v,f,c)"""
import sys,json,numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
S,K=sys.argv[1:3]; s=.0101; J=json.load(open(S+'/tsg/in/heads.json'))[K]; N=J['N']
EYE=dict(water=(203.4,329.),fire=(185.2,319.3),shadow=(184.6,336.)); E2=dict(ice=(.500,.690),lightning=(.505,.690),wind=(.556,.680),tree=(.504,.660),sand=(.520,.646))
c,row=EYE.get(K) or (J['cx']-N/2+E2[K][0]*N,J['cy']-N/2+E2[K][1]*N)
d=np.load(f'{S}/tsg/out/{K}_head.npz'); v,f=d['v'].astype('f8'),d['t'].astype('i8')
# keep the biggest piece and the pieces near it
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
n=len(v); A=sp.coo_matrix((np.ones(len(f)*3),(f.ravel(),np.roll(f,1,1).ravel())),(n,n)); _,l=cc(A,False); cnt=np.bincount(l); ok=cnt[l]>max(400,.004*n); m=np.cumsum(ok)-1; f=m[f[ok[f].all(1)]]; v=v[ok]
def views():
    a=np.asarray(Image.open(f'../art/turn/{K}.jpg').convert('RGB'),'f4'); bg=np.median(a[:14].reshape(-1,3),0); M=nd.binary_opening(np.abs(a-bg).max(-1)>16); M=nd.binary_closing(M,iterations=2); L,_=nd.label(M); b=[]
    for o in nd.find_objects(L):
        if o[0].stop-o[0].start>500: b.append((o[1].start,o[1].stop,L[(o[0].start+o[0].stop)//2-60:(o[0].start+o[0].stop)//2+60,o[1]].max(),o[0].start))
    b=[q for q in sorted(b)][:4]; R=[]
    for x0,x1,q,y0 in b:
        H=nd.binary_fill_holes(L[:J['neck']-6,x0:x1]==q); xs=np.flatnonzero(H.any(0)); ys=np.flatnonzero(H.any(1)); R.append((x0+xs[0],x0+xs[-1]+1,ys[0],ys[-1]+1,H,x0))
    return a,R
a,R=views(); x0,x1,y0,y1=R[0][:4]
top=v[:,1].max(); k=(y1-y0)*s/ (top-v[:,1].min()) ; kx=(x1-x0)*s/np.ptp(v[:,0]); print(K,'scale from height',round(k,3),'from width',round(kx,3),'faces',len(f)); k=(k+kx)/2
P=np.stack([(v[:,0]-(v[:,0].max()+v[:,0].min())/2)*kx+((x0+x1)/2-c)*s,4.95-(y0-row)*s-(top-v[:,1])*k,v[:,2]*k],1)
# polish: volume-keeping smoothing
A=sp.coo_matrix((np.ones(len(f)*6),(np.r_[f.ravel(),np.roll(f,1,1).ravel()],np.r_[np.roll(f,1,1).ravel(),f.ravel()])),(len(P),len(P))).tocsr(); A.data[:]=1; D=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(6 if K not in('ice',) else 2):
    for w in(.5,-.52): P=P+w*(D@P-P)
def normals(P): q=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); n=np.zeros_like(P); [np.add.at(n,f[:,i],q) for i in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]
n=normals(P)
if ((P-P.mean(0))*n).sum(1).mean()<0: f=f[:,::-1]; n=-n
# depth: his forehead and cheeks where the clean skull has them
from face import field
sk=np.load(S+'/skull_ice.npz')['v']; zf=field(sk,2); q=(np.abs(P[:,0])<.55)&(P[:,1]>4.55)&(P[:,1]<5.25)&(n[:,2]>.5)&(P[:,2]>0); dz=np.median(zf(P[q,0],P[q,1])-P[q,2]); P[:,2]+=dz; print('  depth shift',round(float(dz),3),'spread',np.percentile(zf(P[q,0],P[q,1])-P[q,2],[5,95]).round(3))
# ---------- paint from the sheet: every point looks up the view it faces
def look(i,u,y):
    xx0,xx1,yy0,yy1,H,ox=R[i]; r=nd.binary_erosion(H,iterations=3); ii=nd.distance_transform_edt(~r,return_distances=False,return_indices=True); iy=np.clip(y,0,H.shape[0]-1); ix=np.clip(u-ox,0,H.shape[1]-1); jy,jx=ii[0][iy.astype(int),ix.astype(int)],ii[1][iy.astype(int),ix.astype(int)]; inn=r[iy.astype(int),ix.astype(int)]; yy=np.where(inn,iy,jy); xx=np.where(inn,ix,jx)+ox; return np.stack([nd.map_coordinates(a[...,k_],[yy,xx],order=1,mode='nearest') for k_ in range(3)],1)
Y=row-(P[:,1]-4.95)/s; z0,z1=P[:,2].min(),P[:,2].max(); X0,X1=P[:,0].min(),P[:,0].max(); U=[c+P[:,0]/s,R[1][0]+(z1-P[:,2])/(z1-z0)*(R[1][1]-R[1][0]),R[2][0]+(X1-P[:,0])/(X1-X0)*(R[2][1]-R[2][0]),R[3][0]+(P[:,2]-z0)/(z1-z0)*(R[3][1]-R[3][0])]
ns=n.copy()
for _ in range(12): ns=D@ns
ns/=np.maximum(np.linalg.norm(ns,axis=1),1e-9)[:,None]; W=np.stack([ns[:,2]*1.25,ns[:,0],-ns[:,2],-ns[:,0]],1); W=np.clip(W,0,None)**5+1e-6
# the sides show his face at the edge: keep it off the hair
face=(np.abs(P[:,0])<.78)&(P[:,1]<5.42)&(P[:,2]>.1); C=[look(i,U[i],Y) for i in range(4)]
W/=W.sum(1)[:,None]
for _ in range(4): W=D@W
col=sum(W[:,i:i+1]*C[i] for i in range(4))
# ---------- the face itself comes from the clean separate parts: tuck this surface just behind them
st=lambda a_,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a_)/(b_-a_),0,1)); r=np.maximum(np.abs(P[:,0])/.93,np.where(P[:,1]>4.9,(P[:,1]-4.9)/.60,(4.9-P[:,1])/.95)); w=(1-st(.80,1.02,r))*(P[:,2]>.0)*(n[:,2]>-.2); back={'shadow':.55}.get(K,.05); tgt=np.minimum(P[:,2],zf(P[:,0],P[:,1])-back); P[:,2]=P[:,2]*(1-w)+tgt*w
import os; os.makedirs(S+'/mhead',exist_ok=True); np.savez(f'{S}/mhead/{K}.npz',v=((P-[0,4.30,-.10])*1.15+[0,4.37,-.10]).astype('f4'),f=f.astype('i4'),c=np.clip(col/255,0,1).astype('f4')); print('  saved',len(P))
