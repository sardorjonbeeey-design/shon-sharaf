"""Smaller files without losing anything: neighbours are written next to each other as small differences, bytes of one kind together, then gzip.
hero(z) puts triangles in walking order and points in order of first use. A point cut by its picture (same place, other UV) is stored once with a repeat mark. The page (stage.js: unpack) puts it back exactly."""
import numpy as np
def order(F): # walk from a triangle to its neighbour, so points come back soon
    e={}
    for t,(a,b,c) in enumerate(F.tolist()):
        for k in((a,b),(b,c),(c,a)): e.setdefault((min(k),max(k)),[]).append(t)
    seen=np.zeros(len(F),bool); out=[]; T=F.tolist()
    for s in range(len(F)):
        if seen[s]: continue
        st=[s]
        while st:
            t=st.pop()
            if seen[t]: continue
            seen[t]=True; out.append(t); a,b,c=T[t]
            for k in((a,b),(b,c),(c,a)):
                for q in e[(min(k),max(k))]:
                    if not seen[q]: st.append(q)
    return np.array(out)
def zig(d): d=d.astype('i8'); return np.where(d<0,-2*d-1,2*d)
def planes(a,w): # rows of whole numbers -> all low bytes, then all high bytes
    a=a.astype('<u%d'%w); return np.frombuffer(a.tobytes(),'u1').reshape(-1,w).T.ravel()
def delta(a,w): # each column as steps from the point before, wrapped to w bytes
    a=a.astype('i8').reshape(len(a),-1); d=np.diff(a,axis=0,prepend=np.zeros((1,a.shape[1]),'i8')); m=1<<(8*w); d=(d+m//2)%m-m//2; return planes(zig(d).T.ravel()%(m),w)
def index(F): # how far back from the newest point; 0 = a new one
    hw=0; o=np.empty(F.size,'i8')
    for i,v in enumerate(F.ravel().tolist()):
        o[i]=hw-v
        if v==hw: hw+=1
    assert o.min()>=0 and o.max()<65536*2; return o
def hero(F,T,P,NR,UV,C,I,W,K,own=False): # P,UV u2; NR,C,I,W,K u1; T = part ranges [layer,name,first,count]. Returns one byte block and its sizes
    paint=UV.sum(1)>0; pt=np.zeros(len(P),'i4')
    for j,(_,_,a,c) in enumerate(T): pt[np.unique(F[a//3:(a+c)//3])]=j
    C=C.copy()
    for j in range(len(T)): m=(pt==j)&paint; C[m]=np.round(C[m].mean(0)) if m.any() else 0 # painted parts take their colour from the picture
    _,src=np.unique(np.c_[P,NR,I,W,K[:,None],C,pt[:,None]].astype('i8'),axis=0,return_inverse=True); src=src.ravel(); G=[]
    for _,_,a,c in T: f=F[a//3:(a+c)//3]; G.append(f[order(src[f])])
    F=np.concatenate(G); u,first=np.unique(F.ravel(),return_index=True); new=u[np.argsort(first)]; mp=np.empty(len(P),'i8'); mp[new]=np.arange(len(new)); F=mp[F]; s=src[new]; seen={}; ref=np.empty(len(new),'i8'); base=[]
    for i,q in enumerate(s.tolist()):
        if q in seen: ref[i]=len(base)-seen[q]
        else: seen[q]=len(base); base.append(new[i]); ref[i]=0
    b=np.array(base); ix=index(F); wi=3 if ix.max()>65535 else 2; one=lambda a,w:planes(a.ravel(),w) if w<3 else np.concatenate([planes(a.ravel()%65536,2),(a.ravel()>>16).astype('u1')])
    parts=[one(ix,wi),one(ref,wi),delta(UV[new],2),delta(P[b],2),delta(C[b],1),delta(I[b],1),delta(W[b],1),delta(K[b],1)]+([delta(NR[b],1)] if own else []) # own: the hero brings his light directions (hero_polish.py)
    return np.concatenate(parts).astype('u1'),dict(t=len(F),n=len(new),m=len(b),w=wi,**({'nn':1} if own else {}))
def plain(F,P): # stadium shapes: only places
    F=F[order(F)]; u,first=np.unique(F.ravel(),return_index=True); new=u[np.argsort(first)]; mp=np.zeros(len(P),'i8'); mp[new]=np.arange(len(new)); ix=index(mp[F]); wi=3 if ix.max()>65535 else 2; a=planes(ix%65536,2); a=a if wi<3 else np.concatenate([a,(ix>>16).astype('u1')])
    return np.concatenate([a,delta(P[new],2)]).astype('u1'),dict(t=len(F),n=len(new),w=wi)
