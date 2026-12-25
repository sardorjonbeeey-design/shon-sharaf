"""Surface styles: what a hero is made of. style(V,N,T,part) -> V,N,C. Real relief on the mesh and colours fixed on it. Units 1 = 1 cm."""
import numpy as np; from scipy import ndimage as nd; from scipy.spatial import cKDTree; import wind_face as F
mix,st,hexc=F.mix,F.st,F.hexc
_G=np.random.default_rng(5).uniform(-1,1,(32,32,32))
def noise(P,s,seed=0,oct=1):
    r=0; a=1.
    for k in range(oct): q=(np.asarray(P)/s*2**k+seed*7.31+k*3.7)%32; r=r+a*nd.map_coordinates(_G,q.T,order=1,mode='grid-wrap'); a*=.5
    return r
def spread(V,d,seed):
    """points spread evenly over a surface, about d apart"""
    r=np.random.default_rng(seed); i=r.permutation(len(V))[:60000]; Q=V[i]; t=cKDTree(Q); dead=np.zeros(len(Q),bool); keep=[]
    for j in range(len(Q)):
        if dead[j]: continue
        keep.append(j); dead[t.query_ball_point(Q[j],d)]=True
    return i[np.array(keep)]
def cells(V,d,seed,stretch=(1,1,1)):
    """cells over the surface: distance to the nearest border (0 = on it) and a random number for each cell"""
    q=V*np.array(stretch); i=spread(q,d,seed); D,j=cKDTree(q[i]).query(q,k=2); a,b=q[i][j[:,0]],q[i][j[:,1]]; e=b-a; L=np.linalg.norm(e,axis=1)+1e-9; bd=np.abs((((a+b)/2-q)*e).sum(1)/L); rnd=np.random.default_rng(seed+1).uniform(0,1,len(i)); return bd,rnd[j[:,0]],D[:,0]
def smoothn(V,N,T,it=14):
    from scipy.sparse import coo_matrix
    A=N.copy(); n=len(V); e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; M=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr(); M=M+M.T; dg=np.asarray(M.sum(1)).ravel()+1e-9
    for _ in range(it): A=.4*A+.6*(M@A)/dg[:,None]
    return A/(np.linalg.norm(A,axis=1,keepdims=True)+1e-9)
def facets(V,N,T,d,seed,most=2.6,sc=(1,1,1)):
    """cuts the surface into flat triangles like a gem: points spread on it, joined where their cells meet; every vertex drops onto its flat face"""
    A=smoothn(V,N,T); sc=np.array(sc); i=spread(V*sc,d,seed); Q=V[i]; lab=cKDTree(Q*sc).query(V*sc)[1]; L=np.sort(lab[T],1); L=L[(L[:,0]!=L[:,1])&(L[:,1]!=L[:,2])]; L=np.unique(L,axis=0); n=len(Q); own=[[] for _ in range(n)]
    for k,t in enumerate(L):
        for q in t: own[q].append(k)
    m=max(1,max(map(len,own))); W=np.full((n,m),-1); 
    for k,o in enumerate(own): W[k,:len(o)]=o
    c=W[lab]; ok=c>=0; tri=L[np.maximum(c,0)]; a,b,e=Q[tri[...,0]],Q[tri[...,1]],Q[tri[...,2]]; n_=np.cross(b-a,e-a); ar=np.linalg.norm(n_,axis=-1,keepdims=True)+1e-9; n_=n_/ar; sg=np.sign((n_*A[:,None]).sum(-1,keepdims=True)); n_=n_*np.where(sg==0,1,sg); co=(n_*A[:,None]).sum(-1); s=((a-V[:,None])*n_).sum(-1)/np.maximum(co,.3); P=V[:,None]+A[:,None]*s[...,None]
    def ba(p,q,r_): return (np.cross(q-p,P-p)*np.cross(q-p,r_-p)).sum(-1)/(np.linalg.norm(np.cross(q-p,r_-p),axis=-1)+1e-9)/(np.linalg.norm(q-p,axis=-1)+1e-9)
    ed=np.minimum(np.minimum(ba(a,b,e),ba(b,e,a)),ba(e,a,b)); ed=np.where(ok&(co>.3),ed,-99.); w=ed.argmax(1); r=np.arange(len(V)); g=ed[r,w]>-2.5; h=np.where(g,np.clip(s[r,w],-most,most*.6),0); M=np.where(g[:,None],n_[r,w],A); M=M*.93+A*.07; M/=np.linalg.norm(M,axis=1,keepdims=True); return V+A*h[:,None],M,np.where(g,np.maximum(ed[r,w],0),0),np.random.default_rng(seed).uniform(0,1,len(L)+1)[np.where(g,c[r,w],0)]
def ice(V,N,T,part,d=None):
    d=d or dict(head=20.,arm=13.,leg=14.,hand=10.5,neck=13.).get(part,12.); W,M,ed,r=facets(V,N,T,d,3+len(V)%7,3.4,dict(arm=(1,1,.55),leg=(1,1,.5),head=(1,1,.72)).get(part,(1,1,1))); cl=.5+.5*noise(W,9.,1,3); C=mix(hexc(22,104,226),hexc(96,186,255),np.clip(r*.8+cl*.4-.12,0,1)); C=mix(C,hexc(160,220,255),.45*st(cl,.66,.98)); C=mix(C,hexc(226,246,255),(.12+.6*st(noise(W,15.,12),-.2,.5))*(1-st(ed,.0,.42))+.24*(1-st(ed,.3,2.6))); vein=np.abs(noise(W,11.,4,2)); C=mix(C,hexc(196,234,255),.4*(1-st(vein,.0,.035))); return W,M,C
def fire(V,N,T,part):
    d=dict(head=19.,hand=9.).get(part,13.); q=V+3.4*np.stack([noise(V,11.,1),noise(V,11.,2),noise(V,11.,3)],1); bd,r,_=cells(q,d,4,(1.2,1.2,.66)); b=st(bd,0,5.); soft=part=='head'; W=V+N*((.35 if soft else .8)*(b-.5))[:,None]; M=F.normals(W,T); deep=mix(hexc(250,104,10),hexc(232,58,6),r); C=mix(hexc(255,158,18),deep,b if not soft else .25+.6*b*st(V[:,2],470,560)); C=mix(C,hexc(255,206,56),(.42 if soft else .75)*(1-st(bd,.0,.9))); 
    if soft: C=mix(C,hexc(255,176,34),.75*(1-st(V[:,2],446,486)))
    return W,M,mix(C,hexc(255,196,48),.3*st(noise(V,7.,8,2),.45,.9))
def water(V,N,T,part):
    a=noise(V*[1,1,.55],13.,1,2); h=.9*a; W=V+N*h[:,None]; M=F.normals(W,T); fl=np.abs(noise(V*[1,1,.45]+3*noise(V,17.,2)[:,None],10.,3,2)); C=mix(hexc(4,172,240),hexc(52,214,254),.5+.5*a); C=mix(C,hexc(150,236,255),.85*(1-st(fl,.0,.07))); C=mix(C,hexc(0,140,226),.35*st(-a,.1,.7)); return W,M,C
def cloud(V,N,T,part):
    a=noise(V,14. if part!='hand' else 9.,1); b=noise(V,5.,2,2); W=V+N*(1.5*a+.35*b)[:,None]; M=F.normals(W,T); C=mix(hexc(66,50,138),hexc(108,88,190),np.clip(.5+.55*a+.25*b,0,1)); return W,M,C
def sand(V,N,T,part):
    a=noise(V,12.,1,2); g=noise(V,1.5,2,2); W=V+N*(.5*a+.16*g)[:,None]; M=F.normals(W,T); C=mix(hexc(226,166,66),hexc(250,206,112),np.clip(.5+.4*a+.35*g,0,1)); cr=np.abs(noise(V,11.,6,2)); C=mix(C,hexc(255,232,166),.6*(1-st(cr,.0,.045))); sp=noise(V,1.15,9); C=mix(C,hexc(255,240,196),.8*st(sp,.62,.8)); return W,M,C
def shadow(V,N,T,part):
    d=dict(hand=8.).get(part,11.5); bd,r,_=cells(V+2.5*np.stack([noise(V,9.,1),noise(V,9.,2),noise(V,9.,3)],1),d,8,(1.2,1.2,.62)); W=V+N*(.7*st(bd,0,3.)-.3)[:,None]; M=F.normals(W,T); C=mix(hexc(52,20,150),mix(hexc(22,6,78),hexc(38,14,118),r),st(bd,.3,4.)); C=mix(C,hexc(112,58,232),(.35+.5*st(noise(V,16.,11),-.3,.5))*(1-st(bd,.05,.55))); return W,M,C
def bark(V,N,T,part):
    face=part=='head'; d=dict(head=15.,hand=9.).get(part,12.); q=V+np.stack([3*noise(V*[1,1,.5],13.,1),3*noise(V*[1,1,.5],13.,2),0*V[:,0]],1); bd,r,_=cells(q,d,6,(1.3,1.3,.3 if face else .36)); b=st(bd,0,2.4); gr=noise(V*[1,1,.16]+1.2*noise(V,9.,7)[:,None]*[1,1,0],2.1,4,2); W=V+N*((.5 if face else 1.5)*(b-.75)+(.13 if face else .3)*gr)[:,None]; M=F.normals(W,T); C=mix(hexc(128,82,44),mix(hexc(188,128,74),hexc(216,158,98),r),b if not face else .62+.38*b); C=mix(C,hexc(132,84,46),.36*st(-gr,.35,.95)); C=mix(C,hexc(226,176,118),.4*st(gr,.35,.9)); return W,M,C
STYLE=dict(ice=ice,fire=fire,water=water,lightning=cloud,sand=sand,shadow=shadow,tree=bark)
MAT=dict(ice='ice',fire='lava',water='water',lightning='fuzz',sand='sand',shadow='dark',tree='wood')
