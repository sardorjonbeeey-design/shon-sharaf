"""Tools for building a character out of separate, clean objects: exact cuts along any drawn line, thin raised pieces, faceting, texture baking."""
import numpy as np, trimesh
from scipy.spatial import cKDTree
class M:
    """a mesh: v positions, f faces, n normals, plus optional uv"""
    def __init__(s,v,f): s.v=np.asarray(v,'f8'); s.f=np.asarray(f,'i8'); s.uv=None
    @property
    def n(s):
        c=np.cross(s.v[s.f[:,1]]-s.v[s.f[:,0]],s.v[s.f[:,2]]-s.v[s.f[:,0]]); n=np.zeros_like(s.v)
        for i in range(3): np.add.at(n,s.f[:,i],c)
        l=np.linalg.norm(n,axis=1,keepdims=True); return np.where(l>1e-14,n/np.maximum(l,1e-14),[0,1,0])
    def copy(s): return M(s.v.copy(),s.f.copy())
    def tidy(s): u,i=np.unique(s.f,return_inverse=True); s.v=s.v[u]; s.f=i.reshape(-1,3); return s
    def tm(s): return trimesh.Trimesh(s.v,s.f,process=False)
    def smooth(s,k=5,lam=.5,mu=-.53,keep=None):
        A=adj(s); v0=s.v.copy()
        for i in range(k):
            for a in(lam,mu): s.v+=a*(A@s.v-s.v)
        if keep is not None: s.v=np.where(keep[:,None],v0,s.v)
        return s
def adj(m):
    from scipy import sparse
    e=np.concatenate([m.f[:,[0,1]],m.f[:,[1,2]],m.f[:,[2,0]]]); n=len(m.v); A=sparse.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); A.data[:]=1; return sparse.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def load(path,small=.004):
    d=np.load(path); m=trimesh.Trimesh(d['v'],d['t'],process=True)
    if m.volume<0: m.invert()
    c=m.split(only_watertight=False); a=max(x.area for x in c); m=trimesh.util.concatenate([x for x in c if x.area>small*a]); return M(m.vertices,m.faces)
def cut(m,g):
    """split along g=0 (one number per vertex) -> (g<0 part, g>0 part); triangles are cut exactly, so the border is as smooth as the line"""
    g=np.where(np.abs(g)<1e-9,1e-9,np.asarray(g,'f8')); s=g[m.f]>0; k=s.sum(1); A=[m.f[k==0]]; B=[m.f[k==3]]; V=[m.v]; n0=len(m.v); E={}
    for one in(1,2):
        F=m.f[k==one]
        if not len(F): continue
        lone=(s[k==one]==(one==1)).argmax(1); r=np.arange(len(F)); a,b,c=F[r,lone],F[r,(lone+1)%3],F[r,(lone+2)%3]
        def mid(p,q):
            lo,hi=np.minimum(p,q),np.maximum(p,q); t=g[lo]/(g[lo]-g[hi]); return np.stack([lo,hi],1),m.v[lo]+(m.v[hi]-m.v[lo])*t[:,None]
        (e1,p1),(e2,p2)=mid(a,b),mid(a,c); base=sum(len(x) for x in V); V+=[p1,p2]; i1=base+r; i2=base+len(F)+r; tip=np.stack([a,i1,i2],1); quad=np.concatenate([np.stack([i1,b,c],1),np.stack([i1,c,i2],1)])
        (B if one==1 else A).append(tip); (A if one==1 else B).append(quad)
    v=np.concatenate(V); out=[]
    for F in(A,B):
        F=np.concatenate(F); u,i=np.unique(np.round(v,7),axis=0,return_inverse=True); F=i.ravel()[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; out.append(M(u,F).tidy() if len(F) else None)
    return out
def shell(m,h,down=.01):
    """turn an open patch into a solid raised piece of thickness h"""
    n=m.n; N=len(m.v); e=np.concatenate([m.f[:,[0,1]],m.f[:,[1,2]],m.f[:,[2,0]]]); k=np.sort(e,1); _,i,c=np.unique(k,axis=0,return_index=True,return_counts=True); b=e[i[c==1]]; f=[m.f,m.f[:,::-1]+N,np.stack([b[:,1],b[:,0],b[:,0]+N],1),np.stack([b[:,1],b[:,0]+N,b[:,1]+N],1)]; return M(np.concatenate([m.v+n*h,m.v-n*down]),np.concatenate(f))
def poly(p,P):
    """signed distance of 2D points to a closed polygon (negative inside)"""
    P=np.asarray(P,'f8'); a=P; b=np.roll(P,-1,0); d=np.full(len(p),1e9); w=np.zeros(len(p),int)
    for q,r in zip(a,b):
        if np.abs(r-q).max()<1e-9: continue
        e=r-q; x=p-q; t=np.clip(x@e/(e@e),0,1); d=np.minimum(d,np.linalg.norm(x-t[:,None]*e,axis=1)); c=(q[1]>p[:,1])!=(r[1]>p[:,1]); w+=np.where(c&(p[:,0]<(r[0]-q[0])*(p[:,1]-q[1])/((r[1]-q[1])+1e-15)+q[0]),1 if r[1]>q[1] else -1,0)
    return np.where(w!=0,-d,d)
def line(p,P):
    """distance of points to an open polyline, and how far along it (0..1)"""
    P=np.asarray(P,'f8'); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; d=np.full(len(p),1e9); s=np.zeros(len(p))
    for i in range(len(P)-1):
        e=P[i+1]-P[i]; t=np.clip((p-P[i])@e/(e@e),0,1); q=np.linalg.norm(p-P[i]-t[:,None]*e,axis=1); k=q<d; d[k]=q[k]; s[k]=(L[i]+t[k]*(L[i+1]-L[i]))/L[-1]
    return d,s
def glyphs(text,font,size):
    """text as polygons (outer and holes), centred on 0, `size` high -> field(p): negative inside the letters"""
    from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
    F=TTFont(font); S=F.getGlyphSet(); C=F.getBestCmap(); x=0; polys=[]
    for ch in text:
        pen=DecomposingRecordingPen(S); S[C[ord(ch)]].draw(pen); cur=[]
        for op,a in pen.value:
            if op=='moveTo': cur=[a[0]]
            elif op=='lineTo': cur.append(a[0])
            elif op in('qCurveTo','curveTo'):
                pts=[cur[-1],*a]
                if op=='qCurveTo':
                    on=[]; q=list(a); p0=cur[-1]
                    for i in range(len(q)-1):
                        c=q[i]; e=q[i+1] if i==len(q)-2 else ((q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2)
                        for t in np.linspace(0,1,9)[1:]: cur.append(tuple((1-t)**2*np.array(p0)+2*t*(1-t)*np.array(c)+t*t*np.array(e)))
                        p0=e
                else:
                    P=np.array(pts,'f8')
                    for t in np.linspace(0,1,13)[1:]: cur.append(tuple((1-t)**3*P[0]+3*t*(1-t)**2*P[1]+3*t*t*(1-t)*P[2]+t**3*P[3]))
            elif op=='closePath' and len(cur)>2: polys.append(np.array(cur,'f8')+[x,0])
        x+=S[C[ord(ch)]].width
    A=np.concatenate(polys); lo,hi=A.min(0),A.max(0); k=size/(hi[1]-lo[1]); polys=[(q-(lo+hi)/2)*k for q in polys]
    def field(p):
        ar=[.5*np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]) for q in polys]; o=np.sign(ar[int(np.argmax(np.abs(ar)))])
        out=np.min([poly(p,q) for q,a in zip(polys,ar) if a*o>0],0); hol=[poly(p,q) for q,a in zip(polys,ar) if a*o<0]; return np.maximum(out,-np.min(hol,0)) if hol else out
    return field
def facet(m,r,k=1.,seed=0,minrad=None):
    """cut the surface into flat crystal faces about r wide; returns face id and distance to the nearest face border per vertex"""
    g=np.random.default_rng(seed); i=g.permutation(len(m.v)); pts=[]; n=m.n; t=cKDTree(m.v); free=np.ones(len(m.v),bool); S=[]
    for a in i:
        if free[a]: S.append(a); free[t.query_ball_point(m.v[a],r*g.uniform(.8,1.25))]=False
    S=np.array(S); c,cn=m.v[S],np.stack([n[t.query_ball_point(m.v[a],r*.6)].mean(0) for a in S]); cn/=np.linalg.norm(cn,axis=1,keepdims=True)
    T=cKDTree(c); d,j=T.query(m.v,k=min(10,len(c))); h=np.einsum('ijk,ijk->ij',c[j]-m.v[:,None],cn[j]); al=np.einsum('ijk,ik->ij',cn[j],n)   # height of each neighbouring plane above the point, along the plane's normal
    h=np.where((al>.35)&(d<r*2.1),h/np.maximum(al,.35),9); q=np.sort(h,1); w=h.argmin(1); lim=np.clip(q[:,0],-r*.45,r*.35); m.v=m.v+n*lim[:,None]*k; return j[np.arange(len(j)),w],q[:,1]-q[:,0],c,cn
