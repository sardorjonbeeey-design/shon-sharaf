"""Shared slim footballer: skeleton, kit, boots, face and hands. Each element adds its own skin and hair (see ice.py).
1 unit = same as Stone. He faces +z, his right hand is -x."""
import sys,numpy as np,tosh,hero
from sdf import *
from tosh import cloth,flat
J=dict(hips=(None,(0,2.0,0)),chest=('hips',(0,2.42,0)),head=('chest',(0,3.66,.0)),armR=('chest',(-.74,3.27,0)),foreR=('armR',(-1.1,2.68,0)),fistR=('foreR',(-1.33,2.16,.05)),
 legR=('hips',(-.33,1.9,0)),shinR=('legR',(-.39,1.22,.03)),bootR=('shinR',(-.41,.5,0)))
for k in('arm','fore','fist','leg','shin','boot'): p,(x,y,z)=J[k+'R']; J[k+'L']=(p[:-1]+'L' if p[-1]=='R' else p,(-x,y,z))
m1=lambda p:np.stack([-np.abs(p[:,0]),p[:,1],p[:,2]],-1).astype(F)
SG={-1:'R',1:'L'}
# ---------- shirt
AA,AB=(-.7,3.24,0),(-1.03,2.7,0); AN=V(-.52,-.854,0)
def trunk(p): d=smin(ell(p,(0,3.0,.0),(.74,.66,.52)),ell(p,(0,2.42,.03),(.735,.7,.62)),.3); return smin(d,cap(m1(p),(-.2,3.3,0),(-.62,3.27,0),.27),.2)
def slv(p): return cap(m1(p),AA,AB,.3,.335)
def cutsl(p): return (m1(p)-V(*AB))@AN
def torso(p):
    d=smin(trunk(p),smax(slv(p),cutsl(p),.025),.1); x=np.abs(p[:,0]); w=np.exp(-((x-.68)**2+(p[:,1]-2.95)**2)/.05)+.7*np.exp(-(p[:,1]-2.36)**2/.02)
    return d+.01*w*np.sin(15*p[:,1]+12*x+4*p[:,2])
def vneck(p): return np.minimum(cap(p,(0,3.62,.02),(0,4.2,.06),.33,.42),cap(p,(0,3.6,.35),(0,3.38,.62),.22,.03))
def shirt(p):
    d=smax(torso(p),2.04-p[:,1],.03); q=m1(p); d=smax(d,-np.maximum(np.maximum(cap(q,AA,(-1.1,2.58,0),.25,.3),-(cutsl(p)+.3)),.04-trunk(p)),.02); d=smax(d,-vneck(p),.02)
    return d+.009*np.exp(-((p[:,1]-2.13)/.01)**2)
def cuff(p): t=slv(p); return smax(smax(smax(t-.02,-(t+.04),.012),np.abs(cutsl(p)+.1)-.055,.015),.01-trunk(p),.02)
def collar(p): t=torso(p); return smax(smax(t-.022,-(t+.05),.012),np.abs(vneck(p)-.03)-.045,.018)
def digit(c,x,y):
    """2D distance to a block number: 1 wide = .26, 1 high = .5"""
    r=lambda cx,cy,hx,hy:np.maximum(np.abs(x-cx)-hx,np.abs(y-cy)-hy); u=np.minimum; a=.055; ch=lambda d,k=.27:np.maximum(d,(np.abs(x)+np.abs(y)-k-.09)*.707); H,WD=.25,.14
    seg=dict(t=r(0,H-a,WD,a),m=r(0,0,WD-.02,a),b=r(0,a-H,WD,a),l=r(a-WD,0,a,H),r=r(WD-a,0,a,H),lt=r(a-WD,H/2,a,H/2),lb=r(a-WD,-H/2,a,H/2),rt=r(WD-a,H/2,a,H/2),rb=r(WD-a,-H/2,a,H/2))
    if c=='1': return u(u(r(.01,0,.055,H),r(.01,a-H,.12,a*.9)),np.maximum(np.maximum(np.abs((x+.06)*.75+(y-.17)*.66)-.1,np.abs((y-.17)*.75-(x+.06)*.66)-.045),y-H))
    if c=='7': return u(seg['t'],np.maximum(np.abs((x-.03-(y)*.32)*.95)-.058,np.abs(y)-H))
    S={'0':'t b l r','3':'t m b r','4':'lt m r','5':'t lt m rb b','6':'t l m rb b','8':'t m b l r','9':'t lt m r b'}[c].split(); d=seg[S[0]]
    for k in S[1:]: d=u(d,seg[k])
    return d if c=='4' else ch(d)
def number(txt):
    def f(p):
        k=1.05; x=np.where(p[:,2]>0,p[:,0],-p[:,0])/k; y=(p[:,1]-2.88)/k; n=len(txt); d=np.full(len(p),9.,F)
        for i,c in enumerate(txt): d=np.minimum(d,digit(c,x-(i-(n-1)/2)*.33,y))
        t=torso(p); return smax(np.maximum(t-.012,-(t+.03)),d*k,.008)
    return f
# ---------- shorts
HN=V(-.1,-.99,.03); HO=V(-.44,1.37,.02); hem=lambda p:(m1(p)-HO)@HN
def pants(p): return smin(ell(p,(0,2.1,.02),(.64,.46,.52)),cap(m1(p),(-.32,1.98,.01),(-.46,1.25,.02),.36,.39),.1)+.008*np.sin(12*np.abs(p[:,0])+13*p[:,1])*np.exp(-(np.abs(p[:,0])-.12)**2/.03)
def shorts(p):
    s=hem(p); d=smax(pants(p),s,.02); d=smax(d,-np.maximum(cap(m1(p),(-.36,1.85,.02),(-.465,1.15,.02),.33,.35),-(s+.25)),.02); d=smax(d,p[:,1]-2.33,.02); return d+.007*np.exp(-((s+.08)/.009)**2)+.008*np.exp(-(p[:,0]/.009)**2)*(p[:,2]>0)
def stripes(p): d=pants(p); a=np.arctan2(p[:,2]-.02,np.abs(p[:,0])-.1); return smax(np.maximum(np.maximum(d-.014,-(d+.02)),np.maximum(hem(p)+.015,p[:,1]-2.25)),np.minimum(np.abs(a-.62)-.065,np.abs(a-.88)-.065)*.42,.008)
# ---------- boots: Stone's boot, smaller
hero.BK=.76; tosh.bl=lambda p,s:(np.stack([(p[:,0]-s*.42)*s,p[:,1],p[:,2]-.03],-1)/hero.BK).astype(F)
# ---------- face: smooth head everything sits on, eyes, brows, grin
def face(p): return smax(smin(ell(p,(0,4.5,-.02),(.81,.73,.72)),ell(p,(0,4.1,.07),(.67,.42,.58)),.2),p[:,2]-.61+.16*p[:,0]**2,.22)     # flatter front, so the features sit on it
EX,EY,EA,EB=.325,4.45,.215,.235; browl=lambda ax:4.565+.62*(ax-EX)-.3*(ax-EX)**2
def eye2(p): ax=np.abs(p[:,0]); return np.maximum((np.sqrt(((ax-EX)/EA)**2+((p[:,1]-EY)/EB)**2)-1)*.2,(p[:,1]-browl(ax)-.03)*.9)
def side(f,s): return lambda p:np.maximum(f(p),-s*p[:,0])
def eye(p): d=face(p); return smax(np.maximum(np.abs(d+.03)-.042,.1-p[:,2]),eye2(p),.012)
def eyecol(iris,pup=(.004,.012,.05),line=(.006,.014,.06),white=(.93,.96,1.)):
    st=lambda d,e=.007:np.clip(.5-d/(2*e),0,1)[:,None]
    def g(f,v,n):
        x=(np.abs(v[:,0])-EX+.035); y=v[:,1]-EY+.0; m=eye2(v); c=np.tile(V(*white),(len(v),1))*(1-.28*np.clip((y-.0)/.16,0,1))[:,None]; E=lambda cx,cy,a,b:(np.sqrt(((x-cx)/a)**2+((y-cy)/b)**2)-1)*min(a,b)
        I=V(*iris); q=st(E(0,-.005,.125,.17)); ir=I*(.35+.95*np.clip(.5-y/.3,0,1))[:,None]; c=c*(1-q)+ir*q; q=st(E(0,-.005,.125,.17))*(1-st(E(0,-.005,.105,.148))); c=c*(1-q)+I*.18*q; q=st(E(0,.01,.058,.092)); c=c*(1-q)+V(*pup)*q
        sx=np.sign(v[:,0]); gx=x*sx; q=np.maximum(st((np.sqrt(((gx+.045)/.036)**2+((y-.065)/.044)**2)-1)*.036),st((np.sqrt(((gx-.045)/.018)**2+((y+.075)/.022)**2)-1)*.018)); c=c*(1-q)+V(1,1,1)*q; q=1-st(m+.009+.02*np.clip((y+.02)/.1,0,1)); return c*(1-q)+V(*line)*q
    return g
def brow(p):
    ax=np.abs(p[:,0]); d=face(p); t=np.clip((ax-.09)/.5,0,1); y=p[:,1]-browl(ax)-.055; return smax(smax(np.abs(d+.01)-.052,np.abs(y-.012)-(.088-.062*t),.02),np.maximum(np.maximum(.085-ax,ax-.6),.1-p[:,2]),.02)
mt=lambda x:4.08+.28*x*x+.08*x; mb=lambda x:3.865+1.35*x*x+.08*x
def mouth2(p): x=p[:,0]; y=p[:,1]; return np.maximum((y-mt(x))/np.sqrt(1+(.6*x)**2),(mb(x)-y)/np.sqrt(1+(3.1*x)**2))
def mouth(p): d=face(p); return smax(np.maximum(np.abs(d+.03)-.042,.1-p[:,2]),mouth2(p),.01)
def grin(line=(.006,.014,.06)):
    def g(f,v,n):
        m=mouth2(v); x=v[:,0]; c=np.tile(V(.95,.97,1.),(len(v),1))*(1-.22*np.clip((v[:,1]-mt(x)+.07)/.07,0,1))[:,None]; q=np.exp(-((v[:,1]-(mt(x)*.52+mb(x)*.48))/.0065)**2)[:,None]*.45; c=c*(1-q)+V(.3,.4,.65)*q; q=np.clip(.5+(m+.014)/.01,0,1)[:,None]; return c*(1-q)+V(*line)*q
    return g
# ---------- body volumes for the skin: (name, bone, distance, low, high)
def limbs(s):
    c=lambda a,b,r1,r2:(lambda p:cap(p,(s*a[0],a[1],a[2]),(s*b[0],b[1],b[2]),r1,r2)); e=lambda q,r:(lambda p:ell(p,(s*q[0],q[1],q[2]),r)); k=SG[s]
    return [('upper'+k,'arm'+k,[c((.9,3.0,0),(1.1,2.68,0),.17,.235)]),('fore'+k,'fore'+k,[c((1.1,2.72,0),(1.31,2.22,.04),.25,.2),e((1.16,2.56,.02),(.27,.33,.27))]),
     ('thigh'+k,'leg'+k,[c((.35,1.95,0),(.39,1.24,.03),.24,.275)]),('shin'+k,'shin'+k,[c((.39,1.24,.03),(.42,.0,-.06),.262,.236),e((.4,.98,-.03),(.3,.38,.3))])]
def fist(s):
    """closed hand: palm, four fingers in one curled row, thumb across the front"""
    e=lambda q,r:(lambda p:ell(p,(s*q[0],q[1],q[2]),r)); o=[e((1.41,1.98,.0),(.27,.31,.3))]
    for i in range(4): o.append(e((1.47-.0*i,2.0-.045*abs(i-1.2),.21-.135*i+.0),(.17,.24,.085)) if False else e((1.32+.115*i-.06,1.9+.02*(1.5-abs(i-1.5)),.2),(.095,.2,.18)))
    return o+[e((1.2,2.0,.2),(.11,.2,.13)),e((1.3,2.06,.31),(.2,.1,.1))]
def poly(body,lo,hi,n,seed,sink=.012,jit=.1):
    """cut-gem version of a rounded shape: flat facets around it"""
    g=np.random.default_rng(seed); p=g.uniform(lo,hi,(6000,3)).astype(F); E=np.eye(3,dtype=F)*.01; gr=lambda q:(lambda v:v/(ln(v)[:,None]+1e-9))(np.stack([body(q+e)-body(q-e) for e in E],-1))
    for _ in range(7): p=(p-gr(p)*body(p)[:,None]).astype(F)
    p=p[np.abs(body(p))<.01]; ix=[int(g.integers(len(p)))]; d=ln(p-p[ix[0]])
    for _ in range(n-1): i=int((d*g.uniform(.8,1.1,len(p))).argmax()); ix.append(i); d=np.minimum(d,ln(p-p[i])*g.uniform(.7,1.25))
    c=p[ix]; N=gr(c)+g.normal(size=(n,3))*jit; N/=ln(N)[:,None]; return N.astype(F),((c*N).sum(1)-sink*g.uniform(.2,1.8,n)).astype(F),g.uniform(0,1,n).astype(F)
def shard(base,tip,w,seed,flat_=.8,belly=.36):
    """long crystal: widest near the base, sharp at the tip"""
    g=np.random.default_rng(seed); a,b=np.array(base,float),np.array(tip,float); L=np.linalg.norm(b-a); u=(b-a)/L; e=np.cross(u,[.13,.21,1.]); e/=np.linalg.norm(e); f=np.cross(u,e); n=6; A=np.arange(n)*2*np.pi/n+g.uniform(0,1)+g.uniform(-.2,.2,n)
    R=np.cos(A)[:,None]*e+np.sin(A)[:,None]*f*flat_; R/=np.linalg.norm(R,axis=1)[:,None]; W=w*g.uniform(.82,1.12,n)*np.where(np.abs(np.sin(A))>.6,flat_,1); m=a+u*L*belly
    T=R*(L*(1-belly))+u*W[:,None]; T/=np.linalg.norm(T,axis=1)[:,None]; D=R*(L*belly)-u*W[:,None]*.55; D/=np.linalg.norm(D,axis=1)[:,None]; N=np.vstack([T,D]); o=np.r_[(T@b),((m+R*W[:,None])*D).sum(1)]; return N.astype(F),o.astype(F),g.uniform(0,1,2*n).astype(F)
class Gem:
    """union of convex cut shapes; second result = random tone of the facet you touch"""
    def __init__(s,polys,clip=None): s.q=polys; s.clip=clip
    def __call__(s,p,ids=False):
        out=np.full(len(p),9,F); who=np.zeros(len(p),F)
        for N,o,t in s.q:
            a=p@N.T-o; mx=a.max(1); near=np.abs(mx)<.1; d=mx.copy()
            if near.any(): d[near]=mx[near]+np.log(np.exp((a[near]-mx[near,None])*320).sum(1))/320
            w=d<out; out[w]=d[w]
            if ids: who[w]=t[a[w].argmax(1)]
        if s.clip: out=np.maximum(out,s.clip(p))
        return (out,who) if ids else out
class Facets(Gem):
    """the same shapes, but every facet is an exact flat polygon with a bright line along its edges"""
    edge=.009; lift=.16; line=(.6,.92,1.)
    def exact(s,tone):
        from scipy.spatial import HalfspaceIntersection
        from scipy.optimize import linprog
        VV,TT,NN,CC=[],[],[],[]; k=0
        for N,o,t in s.q:
            r=linprog([0,0,0,-1],A_ub=np.c_[N,np.ones(len(N))],b_ub=o,bounds=[(None,None)]*3+[(0,None)]); X=HalfspaceIntersection(np.c_[N,-o].astype(float),r.x[:3]).intersections; X=X[np.isfinite(X).all(1)]
            for n,d,q in zip(N,o,t):
                p=X[np.abs(X@n-d)<1e-5]
                if len(p)<3: continue
                c=p.mean(0); e=np.cross(n,[.31,.87,.39]); e/=np.linalg.norm(e); f=np.cross(n,e); p=p[np.argsort(np.arctan2((p-c)@f,(p-c)@e))]; p=p[np.linalg.norm(p-np.roll(p,1,0),axis=1)>1e-5]; m=len(p)
                if m<3: continue
                c=p.mean(0); R=np.linalg.norm(p-c,axis=1); w=p+(c-p)*np.minimum(.4,s.edge/np.maximum(R,1e-6)*1.4)[:,None]; a=np.arange(m); j=np.roll(a,-1); top=c+n*s.lift*R.min(); v=[p,w]; L=np.tile(np.array(s.line),(m,1)); col=[L,tone(np.full(1,q),w)]; nn=[np.tile(n,(2*m,1))]; T=[np.c_[a,j,m+j],np.c_[a,m+j,m+a]]; kk=2*m
                g=np.random.default_rng(int(abs(d)*1e6)%99991)
                for x in range(m):                                  # low pyramid: triangular glints inside each facet
                    y=np.vstack([w[x],w[j[x]],top]); z=np.cross(y[1]-y[0],y[2]-y[0]); z/=np.linalg.norm(z)+1e-12; v.append(y); nn.append(np.tile(z,(3,1))); col.append(tone(np.full(1,q+g.uniform(-.22,.22)),y)); T.append([[kk,kk+1,kk+2]]); kk+=3
                VV.append(np.vstack(v));TT.append(np.vstack(T)+k);NN.append(np.vstack(nn));CC.append(np.vstack(col));k+=kk
        return np.vstack(VV).astype(F),np.vstack(TT),np.vstack(NN).astype(F),np.clip(np.vstack(CC),0,1).astype(F)
class Skin(Facets):
    """cut facets wrapped onto the smooth head, so eyes and mouth lie flush on it"""
    edge=.0055; lift=.1; line=(.3,.72,1.)
    def exact(s,tone):
        v,t,n,c=Facets.exact(s,tone)
        for _ in range(2):
            a,b,d=t.T; e=np.vstack([np.c_[a,b],np.c_[b,d],np.c_[d,a]]); u,i=np.unique(np.sort(e,1),axis=0,return_inverse=True); i=i.reshape(-1); m=len(t); k=len(v); ab,bd,da=i[:m]+k,i[m:2*m]+k,i[2*m:]+k; h=lambda x:np.vstack([x,(x[u[:,0]]+x[u[:,1]])/2]); v,n,c=h(v),h(n),h(c); t=np.vstack([np.c_[a,ab,da],np.c_[ab,b,bd],np.c_[da,bd,d],np.c_[ab,bd,da]])
        E=np.eye(3,dtype=F)*.01; gr=lambda q:(lambda w:w/(ln(w)[:,None]+1e-9))(np.stack([face(q+e)-face(q-e) for e in E],-1)); v=v.astype(F); f0=face(v)
        for _ in range(4): v=(v-gr(v)*(face(v)-.06*f0)[:,None]).astype(F)
        n=n*.45+gr(v)*.55; return v,t,(n/ln(n)[:,None]).astype(F),c
def kit(num):
    blue,wh=cloth((.007,.05,.5)),cloth((.72,.75,.9)); a=lambda s,lo,hi:((min(s*lo[0],s*hi[0]),lo[1],lo[2]),(max(s*lo[0],s*hi[0]),hi[1],hi[2]))
    P=[('shirt','shirt',shirt,(-1.55,1.95,-.75),(1.55,3.75,.75),.0145,24000,blue,'cloth'),('cuffs','shirt',cuff,(-1.6,2.4,-.6),(1.6,3.3,.6),.011,9000,wh,'cloth'),('collar','shirt',collar,(-.6,3.1,-.6),(.6,3.8,.75),.0095,8000,wh,'cloth'),('num','shirt',number(num),(-.45,2.5,-.75),(.45,3.25,.75),.0062,9000,wh,'cloth'),
     ('shorts','pants',shorts,(-1.,1.2,-.65),(1.,2.45,.65),.0135,18000,wh,'cloth'),('stripes','pants',stripes,(-1.,1.2,-.2),(1.,2.4,.65),.0095,7000,blue,'cloth')]
    for s in(-1,1): k=SG[s]; P+=[('boot'+k,'boot'+k,hero.sc(hero.boot(s)),*a(s,(.0,-.02,-.6),(.86,.92,.92)),.0076,60000,hero.leather,'boot'),('flash'+k,'boot'+k,hero.sc(hero.flash(s)),*a(s,(.0,.05,-.6),(.86,.65,.9)),.0088,7000,flat((.36,.47,.8)),'boot')]
    return P
def features(iris,browc):
    return [('eye'+SG[s],'head',side(eye,s),(min(0,s*.68),4.05,.2),(max(0,s*.68),4.8,.95),.006,26000,eyecol(iris),'eye') for s in(-1,1)]+[('brows','head',brow,(-.7,4.25,.2),(.7,4.95,.95),.0095,6000,flat(browc),'brow'),('mouth','head',mouth,(-.6,3.75,.2),(.6,4.45,.9),.0052,30000,grin(),'eye')]
TH=.25                        # longer thighs: everything above the knee moves up
def longer(v): v=np.array(v,F); v[...,1]+=TH*np.clip((v[...,1]-1.22)/.68,0,1); return v
def build(name,P): hero.WARP=longer; hero.P=tosh.P=P; hero.core=trunk; hero.SLV=(.02,.2,.4); tosh.LO=V(-3,-.1,-1.4); tosh.SHP=(121,130,62); hero.build(name,{k:(p,longer(w)) for k,(p,w) in J.items()})
