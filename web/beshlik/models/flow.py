"""Shapes the elements share on top of the slim body: curved strands, soft limbs, open hands, tubes, ribbons, leaves, drawn outlines."""
from athlete import *
class Tongue:
    """one lick of flame: a smooth curved, tapering body along control points"""
    def __init__(s,pts,w,thin=.85,n=22,root=1.):
        P=np.array(pts,float); m=len(P); t=np.linspace(0,m-1,n); i=np.minimum(t.astype(int),m-2); u=(t-i)[:,None]; G=lambda k:P[np.clip(k,0,m-1)]; a,b,c,d=G(i-1),G(i),G(i+1),G(i+2)
        s.c=(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)).astype(F); x=np.linspace(0,1,n); s.r=(w*(1.02-.25*x)*(1-x**1.7)**1.05+.012).astype(F); y=np.clip(x/.38,0,1); s.r*=(root+(1-root)*y*y*(3-2*y)).astype(F); s.x=x; s.th=thin; s.lo=s.c.min(0)-w*1.2-.2; s.hi=s.c.max(0)+w*1.2+.2
    def __call__(s,p):
        d=np.full(len(p),.2,F); t=np.zeros(len(p),F); k=((p>s.lo)&(p<s.hi)).all(1)
        if k.any():
            q=p[k]; D=np.full(len(q),9,F); X=np.zeros(len(q),F)
            for i in range(len(s.c)-1):
                a,b=s.c[i],s.c[i+1]; ab=b-a; h=np.clip((q-a)@ab/(ab@ab),0,1); e=q-a-h[:,None]*ab; r=s.r[i]+(s.r[i+1]-s.r[i])*h; z=np.sqrt(e[:,0]**2+e[:,1]**2+(e[:,2]/s.th)**2)-r; w=z<D; D[w]=z[w]; X[w]=s.x[i]+(s.x[i+1]-s.x[i])*h[w]
            d[k]=np.minimum(D*s.th**.5,.2); t[k]=X
        return d,t
def flames(core,T,k=.05,keep=None):
    def f(p,tip=False):
        d=core(p) if core else np.full(len(p),9,F); g=np.zeros(len(p),F)
        for q in T:
            a,t=q(p); a=smax(a,-keep(p),.28) if keep else a; w=np.clip(.5+(d-a)/(2*k),0,1); g=g*(1-w)+t*w; d=smin(d,a,k)
        return (d,g) if tip else d
    return f
def soft(polys,k=42,j=.02):
    def f(p):
        d=np.full(len(p),9,F)
        for N,o,_ in polys: a=p@N.T-o; m=a.max(1); d=smin(d,m+np.log(np.exp((a-m[:,None])*k).sum(1))/k,j)
        return d
    return f
def limb(B,seed):
    G=[soft([poly(b,(-1.9,-.3,-.8),(1.9,3.6,.8),26,seed+i,sink=.0,jit=.12)],60) for i,b in enumerate(B)]
    def f(p):
        a=b=np.full(len(p),9,F)
        for x,g in zip(B,G): a=smin(a,x(p),.06); b=smin(b,g(p),.04)
        return a*.5+b*.5
    return f
def far(q,p):
    """strand distance that stays out of the way when it is not near (keeps the crevice shading honest)"""
    t=q(p)[0]; return np.where(t>.195,9.,t).astype(F)
def hairs(T,g,n=2,w=.3,out=.62):
    """thin strands riding on top of thick ones"""
    o=[]
    for q in T:
        c=q.c; d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-6; r=q.r.max(); x=np.linspace(0,1,len(c))[:,None]
        for i in range(n):
            a=g.uniform(-.9,.9) if n<3 else -.95+1.9*i/(n-1); e=np.cross(d,[0,0,1.]); e/=np.linalg.norm(e,axis=1)[:,None]+1e-6; f=np.cross(e,d); f*=np.where(f[:,2:]<0,-1,1); p=c+(e*np.sin(a)+f*np.cos(a))*(q.r*out)[:,None]+e*(.05*np.sin(x*7+g.uniform(0,6))*x); ext=(p[-1]-p[-3])*g.uniform(.4,1.6); p=np.vstack([p[::3],p[-1]+ext]); o.append(Tongue(p,r*w*g.uniform(.8,1.25),n=20))
    return o
# ---------- ready meshes: no field, exact triangles
class Raw:
    """triangles made directly: v, t, colour; normals from the faces (flat) or averaged"""
    def __init__(s,v,t,c,flat_=False):
        v=np.asarray(v,F); t=np.asarray(t,int); c=np.broadcast_to(np.asarray(c,F),(len(v),3)).copy()
        if flat_: c=c[t.reshape(-1)]; v=v[t.reshape(-1)]; t=np.arange(len(v)).reshape(-1,3)
        s.v,s.t,s.c=v,t,np.clip(c,0,1); fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); n=np.zeros_like(v)
        for q in range(3): np.add.at(n,t[:,q],fn)
        s.n=(n/np.maximum(ln(n),1e-12)[:,None]).astype(F)
    def __call__(s,p): return np.full(len(p),9,F)
    def exact(s,tone): return s.v,s.t,s.n,s.c
def join(L): 
    k=0; V_,T_,C_=[],[],[]
    for v,t,c in L: V_.append(v); T_.append(np.asarray(t)+k); C_.append(np.broadcast_to(np.asarray(c,F),(len(v),3))); k+=len(v)
    return np.vstack(V_),np.vstack(T_),np.vstack(C_)
def frames(P_):
    P_=np.array(P_,float); d=np.gradient(P_,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; a=np.array([.21,.35,.91]); N=[]
    for u in d: a=a-u*(a@u); a/=np.linalg.norm(a)+1e-9; N.append(a.copy())
    N=np.array(N); return P_,d,N,np.cross(d,N)
def spline(P_,n):
    P_=np.array(P_,float); m=len(P_); t=np.linspace(0,m-1,n); i=np.minimum(t.astype(int),m-2); u=(t-i)[:,None]; G=lambda k:P_[np.clip(k,0,m-1)]; a,b,c,d=G(i-1),G(i),G(i+1),G(i+2); return .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
def tube(P_,r,col,k=6):
    P_,d,N,B=frames(P_); n=len(P_); r=np.broadcast_to(np.asarray(r,float),(n,)); a=np.arange(k)*2*np.pi/k; v=(P_[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*N[:,None]+np.sin(a)[None,:,None]*B[:,None])).reshape(-1,3); t=[]
    for i in range(n-1):
        for j in range(k): p,q=i*k+j,i*k+(j+1)%k; t+=[(p,q,p+k),(q,q+k,p+k)]
    return v,np.array(t),col
def zig(a,b,n,amp,g):
    """jagged spark between two points"""
    a,b=np.array(a,float),np.array(b,float); x=np.linspace(0,1,n); w=np.sin(x*np.pi)[:,None]**.4; return a+(b-a)*x[:,None]+g.normal(size=(n,3))*amp*w
def ribbon(P_,w,col,up=(0,1,0),th=.02,n=60):
    """flat band with a little thickness; w = half width along the length"""
    P_=spline(P_,n); d=np.gradient(P_,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; u=np.array(up,float); e=u-d*(d@u)[:,None]; e/=np.linalg.norm(e,axis=1)[:,None]; f=np.cross(d,e); w=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(w)),w)[:,None]
    S=[(e*w,.0),(f*th*.8,0),(-e*w,0),(-f*th*.8,0)]; v=np.stack([P_+q for q,_ in S],1).reshape(-1,3); t=[]
    for i in range(n-1):
        for j in range(4): p,q=i*4+j,i*4+(j+1)%4; t+=[(p,q,p+4),(q,q+4,p+4)]
    return v,np.array(t),col
def leafmesh(base,tip,w,out,col,g,fold=.35,bend=.25):
    """pointed leaf: folded along the middle rib, faceted"""
    a,b=np.array(base,float),np.array(tip,float); u=b-a; L=np.linalg.norm(u); u/=L; f=np.array(out,float); f-=f@u*u; f/=np.linalg.norm(f)+1e-9; e=np.cross(u,f); X=[0,.16,.45,.78,1.]; W=[.25,.8,1.,.68,0.]; v=[];c=[]
    for x,q in zip(X,W):
        m=a+u*L*x+f*L*bend*(4*x*(1-x))*.5
        for s in(-1,0,1): v.append(m+e*s*w*q-f*(fold*w*abs(s)*q)); c.append(np.array(col)*(1.12 if s else .8)*(.36+.85*x)*g.uniform(.92,1.08))
    t=[]
    for i in range(4):
        for j in(0,1): p=i*3+j; t+=[(p,p+1,p+3),(p+1,p+4,p+3)]
    v=np.array(v); k=len(v); v=np.vstack([v,v-f*.035]); c=np.array(c); c=np.vstack([c,c*.45]); t=np.array(t); return v,np.vstack([t,t[:,::-1]+k]),c
# ---------- outlines drawn in picture pixels
def pixels(cx,cy,tilt,k=154.,y0=4.43):
    """art pixel (900 wide) -> model x,y: (cx,cy) is the point between the eyes, tilt the lean of the head"""
    c,s=np.cos(tilt),np.sin(tilt)
    def f(x,y): a,b=(x-cx)/k,(cy-y)/k; return a*c-b*s,y0+a*s+b*c
    return f
def sdpoly(x,y,V_):
    V_=np.array(V_,float); d=np.full(len(x),1e9); s=np.ones(len(x)); n=len(V_)
    for i in range(n):
        a,b=V_[i],V_[i-1]; e=b-a; wx,wy=x-a[0],y-a[1]; h=np.clip((wx*e[0]+wy*e[1])/(e@e),0,1); d=np.minimum(d,(wx-e[0]*h)**2+(wy-e[1]*h)**2); c1,c2,c3=y>=a[1],y<b[1],e[0]*wy>e[1]*wx; s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return (s*np.sqrt(d)).astype(F)
def slab(V_,z,th,bev=.07,slope=0.):
    """outline cut out of a plate at depth z, edges bevelled; slope leans it back with height"""
    def f(p): q=z+slope*(p[:,1]-V_[0][1]) if slope else z; d=sdpoly(p[:,0],p[:,1],V_); h=np.abs(p[:,2]-q)-th; return np.maximum(np.maximum(d,h),(d+h+bev)*.707)
    return f
def earclip(P_):
    P_=[np.array(q,float) for q in P_]; ix=list(range(len(P_))); cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); T_=[]
    while len(ix)>3:
        for k in range(len(ix)):
            i,j,l=ix[k-1],ix[k],ix[(k+1)%len(ix)]; a,b,c=P_[i],P_[j],P_[l]
            if cr(a,b,c)<=1e-9: continue
            if any(cr(a,b,P_[m])>=0 and cr(b,c,P_[m])>=0 and cr(c,a,P_[m])>=0 for m in ix if m not in(i,j,l)): continue
            T_.append((i,j,l)); ix.pop(k); break
        else: break
    return T_+[tuple(ix)]
def prism(P_,z,th,inset,slope,col,edge):
    """crisp plate from an outline: bright flat faces, bevelled rim"""
    P_=np.array(P_,float); a=np.sum(P_[:,0]*np.roll(P_[:,1],-1)-np.roll(P_[:,0],-1)*P_[:,1]); P_=P_ if a>0 else P_[::-1]; n=len(P_); e=np.roll(P_,-1,0)-P_; e/=np.linalg.norm(e,axis=1)[:,None]; q=np.stack([-e[:,1],e[:,0]],1); b=q+np.roll(q,1,0); b/=np.maximum((b*np.roll(q,1,0)).sum(1),.45)[:,None]; I=P_+b*inset; T_=earclip(P_); y0=P_[:,1].min(); Z=lambda Q:z+slope*(Q[:,1]-y0)
    L=[np.c_[I,Z(I)+th],np.c_[P_,Z(P_)+th*.2],np.c_[P_,Z(P_)-th*.2],np.c_[I,Z(I)-th]]; v=np.vstack(L); c=np.vstack([np.tile(k,(n,1)) for k in(col,edge,edge,col)]); t=[tuple(x) for x in T_]+[(i+3*n,l+3*n,j+3*n) for i,j,l in T_]
    for k in range(3):
        for i in range(n): j=(i+1)%n; t+=[(k*n+j,k*n+i,(k+1)*n+i),(k*n+j,(k+1)*n+i,(k+1)*n+j)]
    return v,np.array(t),c
# ---------- hands
HC=np.array([1.4,1.97,.03])
def openhand(s,curl=.25,spread=.3,tip=.8,r=.098,L=.36,claw=False,nf=4):
    """open hand hanging from the wrist: palm, four fingers fanned out, thumb to the front; palm looks at the body"""
    K=1.25; zs=np.linspace(-.21,.2,nf); chains=[]
    for i,z in enumerate(zs):
        a=(z/.2)*spread; l=L*(1-.16*abs(i-1.3)/1.3); p0=np.array([1.43,1.86,z*.95]); d=np.array([-.12,-np.cos(a),np.sin(a)]); p1=p0+d*l*.55; d2=d+np.array([-curl*1.6,0,0]); d2/=np.linalg.norm(d2); p2=p1+d2*l*.55; C=[p0,p1,p2]
        if claw: d3=d2+np.array([-1.1*curl-.35,-.1,0]); d3/=np.linalg.norm(d3); C.append(p2+d3*l*.5)
        chains.append(C)
    chains.append([np.array([1.4,2.08,.18]),np.array([1.34,1.98,.4]),np.array([1.27,1.82,.52])]+([np.array([1.16,1.7,.55])] if claw else []))
    def f(p):
        q=((p*V(s,1,1)-HC)/K+HC).astype(F); d=smin(box(q,(1.42,2.0,.0),(.115,.21,.25),.11),cap(q,(1.33,2.3,.03),(1.4,2.1,.02),.17,.17),.1)
        for C in chains:
            n=len(C)-1; t=np.full(len(q),9,F)
            for i in range(n): r0,r1=[(r*(1.05-(1.05-tip)*j/n) if not claw else r*[1.05,1.,.72,.12][j]) for j in(i,i+1)]; t=smin(t,cap(q,C[i],C[i+1],r0,r1),.02)
            d=smin(d,t,.045)
        return d*K
    return f
def sfist(s,k=55): return soft(fist(s),k)
def put_(P,n,b,f,h,k,col,mat,s=0,box_=None):
    """add a part, its bounds found by sampling"""
    lo,hi=box_ or ((-.1,-.1,-1.1),(2.1,4.2,1.1)); q=np.stack(np.meshgrid(*[np.arange(a,b_,.05) for a,b_ in zip(lo,hi)],indexing='ij'),-1).reshape(-1,3).astype(F)
    if s: q=q*V(s,1,1)
    g=q[f(q)<.06]; P.append((n,b,f,g.min(0)-.09,g.max(0)+.09,h,k,col,mat))
def body(P,hands,col,mat,wrap=None,neck=True,rough=0.,kh=16000,kl=12000,cut=60):
    """arms, legs, ankles and neck as soft muscle; hands = {-1: field, 1: field}; wrap(name, field, side) may add detail"""
    w=wrap or (lambda n,f,s:f)
    if neck: put_(P,'neck','chest',w('neck',lambda p:cap(p,(0,3.35,-.02),(0,3.95,.0),.29,.27),0),.014,3000,col,mat,0,((-.5,2.9,-.5),(.5,4.4,.5)))
    for s in(-1,1):
        k=SG[s]
        for i,(n,b,B_) in enumerate(limbs(s)): L_=limb(B_,70+7*i+s) if cut else (lambda p,B_=B_:smin(B_[0](p),B_[1](p),.1) if len(B_)>1 else B_[0](p)); put_(P,n,b,w(n[:-1],(lambda p,L_=L_:smax(L_(p),.2-p[:,1],.02)) if n[:4]=='shin' else L_,s),.0125,kl,col,mat,s)
        put_(P,'ankle'+k,'boot'+k,lambda p,s=s:smax(cap(p,(s*.42,.3,-.055),(s*.415,.47,-.05),.262,.25),.2-p[:,1],.02),.0125,2500,col,mat,s); put_(P,'fist'+k,'fist'+k,w('fist',hands[s],s),.0095,kh,col,mat,s)
def painted(top,bot,paint,xr=.5):
    """any mouth: between two curves, painted by paint(x, y, m) with m = distance inside"""
    m2=lambda p:np.maximum(p[:,1]-top(p[:,0]),bot(p[:,0])-p[:,1])*.85
    f=lambda p:smax(np.maximum(np.abs(face(p)+.03)-.042,.1-p[:,2]),np.maximum(m2(p),np.abs(p[:,0])-xr),.01); return ('mouth','head',f,(-.65,3.65,.2),(.65,4.5,.95),.0055,26000,lambda f_,v,n:paint(v[:,0],v[:,1],m2(v)),'eye')
