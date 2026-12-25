"""the sleeve edge round the right arm, read from the original: rel(points) = how far a point is above the edge along the arm (minus: on the bare arm)"""
import numpy as np; from scipy.spatial import cKDTree
def make(P,J):
    sh,el=J['sh'],J['el']; u=(el-sh)/np.linalg.norm(el-sh); e1=np.cross(u,[0,1,0]); e1/=np.linalg.norm(e1); e2=np.cross(u,e1); co=lambda p:((p-sh)@u,np.arctan2((p-sh)@e2,(p-sh)@e1))
    c=P['Cuff_R']['v']; wn=P['Cuff_R']['wn']; b=c[(cKDTree(P['Arm_R']['v']).query(c)[0]<.004)&(np.abs(wn[:,1])>.62)]; t,a=co(b); q=np.c_[np.ones(len(b)),(b-sh)@e1,(b-sh)@e2]; ok=np.ones(len(b),bool)
    for _ in range(8): f=np.linalg.lstsq(q[ok],t[ok],rcond=None)[0]; d=t-q@f; ok=np.abs(d)<max(.03,1.3*np.median(np.abs(d)))
    g=np.linspace(-np.pi,np.pi,181); w=np.exp((np.cos(g[:,None]-a[ok])-1)/.02)+1e-9; dz=np.clip((w*d[ok]).sum(1)/w.sum(1),-.02,.02); keep=np.clip(w.sum(1)/20,0,1); dz*=keep
    def rel(p): p=np.asarray(p)*np.where(np.asarray(p)[:,:1]>0,[-1,1,1],[1,1,1]); t,a=co(p); return f[0]+((p-sh)@e1)*f[1]+((p-sh)@e2)*f[2]+np.interp(a,g,dz)-t
    rel.edge=float(f[0]); return rel
