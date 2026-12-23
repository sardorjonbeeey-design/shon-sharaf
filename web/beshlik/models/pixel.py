#!/usr/bin/env python3
"""Pixel (voxel) versions of Tosh: tosh_px1.glb = stone in cubes, kit smooth; tosh_px2.glb = everything in cubes"""
import numpy as np,trimesh
from multiprocessing import Pool
from tosh import P,run
from sdf import *
D=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]])
PRI=['pupil','eye','one','collar','cuffs','stripes','flash','shoulder','headrock','fist','boot','shin','shirt','shorts']
def cells(a):
    i,c=a; c=c*.62 if P[i][0]=='headrock' and c>.1 else c; n,g,f,lo,hi,h,k,col,m=P[i]
    lo,hi=np.floor(np.array(lo)/c-1).astype(int),np.ceil(np.array(hi)/c+1).astype(int)
    ijk=np.stack(np.meshgrid(*[np.arange(a,b) for a,b in zip(lo,hi)],indexing='ij'),-1).reshape(-1,3); p=((ijk+.5)*c).astype(F)
    d=f(p); thin=n in('one','collar','cuffs','stripes') or n[:5] in('flash','pupil'); s=(d<(c*.42 if thin else c*.12))&~((n[:4]=='shin')&(p[:,1]>1.36))
    ijk,p,d=ijk[s],p[s],d[s]; e=.02; nn=np.stack([f(p+V(*q)*e)-f(p-V(*q)*e) for q in np.eye(3)],-1); nn/=ln(nn)[:,None]+1e-6
    v=(p-nn*d[:,None]).astype(F); cl=np.clip(col(f,v,nn),0,1); lum=cl.mean(1)+1e-4; q=np.exp(np.round(np.log(lum)*2.1)/2.1); cl=np.clip(cl*(q/lum)[:,None],0,1)
    return i,ijk,cl,c
def cubes(ijk,cl,solid,c):
    V_,N_,C_,T_=[],[],[],[]; b=0
    key=lambda a:(a[:,0]+500)*4000000+(a[:,1]+500)*2000+a[:,2]+500
    for d in D:
        s=~np.isin(key(ijk+d),solid); a=ijk[s]; m=len(a)
        if not m: continue
        ax=np.abs(d).argmax(); u,w=np.eye(3)[(ax+1)%3],np.eye(3)[(ax+2)%3]; o=(a+.5+d*.5)
        q=np.stack([o-(u+w)/2,o+(u-w)/2,o+(u+w)/2,o-(u-w)/2],1)*c; t=np.array([[0,1,2],[0,2,3]]) if d[ax]>0 else np.array([[0,2,1],[0,3,2]])
        V_.append(q.reshape(-1,3)); N_.append(np.tile(d,(4*m,1))); C_.append(np.repeat(cl[s],4,0)); T_.append((t[None]+4*np.arange(m)[:,None,None]+b).reshape(-1,3)); b+=4*m
    return map(np.concatenate,(V_,T_,N_,C_))
def add(sc,i,v,t,n,c,mat):
    m=trimesh.Trimesh(v,t,vertex_normals=n,process=False); m.visual=trimesh.visual.ColorVisuals(m,vertex_colors=np.c_[(c*255).astype(np.uint8),np.full(len(c),255,np.uint8)])
    sc.add_geometry(m,node_name=f'{P[i][1]}__{P[i][0]}__{mat}',geom_name=P[i][0])
if __name__=='__main__':
    key=lambda a:(a[:,0]+500)*4000000+(a[:,1]+500)*2000+a[:,2]+500
    with Pool(4) as pool:
        for name,c,full in(('tosh_px1',.118,0),('tosh_px2',.078,1)):
            sc=trimesh.Scene(); vx=[i for i in range(len(P)) if full or P[i][-1]=='rock']
            R=sorted(pool.map(cells,[(i,c) for i in vx],chunksize=1),key=lambda r:next(k for k,x in enumerate(PRI) if P[r[0]][0].startswith(x))); used=np.array([],int)
            for i,a,cl,c in R:
                if P[i][0]=='headrock' and not full: used=used[:0]
                k=key(a); s=~np.isin(k,used); a,cl,k=a[s],cl[s],k[s]; used=np.r_[used,k]
                if len(a): add(sc,i,*cubes(a,cl,k,c),'eye' if P[i][-1]=='eye' else 'vox')
            if not full:
                for i,v,t,n,cl in pool.imap_unordered(run,[i for i in range(len(P)) if i not in vx]): add(sc,i,v,t,n,cl,P[i][-1])
            sc.export(name+'.glb'); print(name,len(used))
