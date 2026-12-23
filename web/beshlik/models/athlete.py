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
def trunk(p):
    """boy's build: broad square shoulders, one flat chest plate, straight sides narrowing a little to the hem"""
    q=m1(p); d=smin(ell(p,(0,3.08,.0),(.9,.56,.5)),ell(p,(0,2.55,.01),(.70,.72,.52)),.3); d=smin(d,ell(p,(0,3.1,.1),(.68,.42,.46)),.25); d=smin(d,ell(p,(0,3.14,-.12),(.7,.44,.44)),.25)
    d=smin(d,ell(p,(0,2.2,-.02),(.65,.42,.55)),.25); return smin(d,cap(q,(-.2,3.3,-.01),(-.7,3.26,-.01),.32),.2)
def slv(p): return cap(m1(p),AA,AB,.35,.35)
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
    if c=='4':
        s=lambda ax_,ay,bx_,by,w:(lambda h:np.sqrt((x-ax_-h*(bx_-ax_))**2+(y-ay-h*(by-ay))**2)-w)(np.clip(((x-ax_)*(bx_-ax_)+(y-ay)*(by-ay))/((bx_-ax_)**2+(by-ay)**2),0,1)); return np.maximum(u(u(r(.045,0,.055,.3),r(-.005,-.105,.17,.05)),s(.02,.3,-.15,-.09,.05)),np.abs(y)-H)
    S={'0':'t b l r','3':'t m b r','4':'lt m r','5':'t lt m rb b','6':'t l m rb b','8':'t m b l r','9':'t lt m r b'}[c].split(); d=seg[S[0]]
    for k in S[1:]: d=u(d,seg[k])
    return d if c=='4' else ch(d)
def number(txt):
    def f(p):
        k=1.38 if len(txt)==1 else 1.16; x=np.where(p[:,2]>0,p[:,0],-p[:,0])/k; y=(p[:,1]-2.88)/k; n=len(txt); d=np.full(len(p),9.,F)
        for i,c in enumerate(txt): d=np.minimum(d,digit(c,x-(i-(n-1)/2)*.33,y))
        t=torso(p); return smax(np.maximum(t-.012,-(t+.03)),d*k,.008)
    return f
# ---------- shorts
HN=V(-.1,-.99,.03); HO=V(-.44,1.26,.02); hem=lambda p:(m1(p)-HO)@HN
DZ=V(1,1,1/1.16)              # legs are deeper than they are wide
def pants(p): q=m1(p); return smin(smin(ell(p,(0,2.1,.02),(.61,.46,.5)),ell(p,(0,2.04,-.05),(.58,.42,.48)),.2),cap((q*DZ).astype(F),(-.3,1.98,.01),(-.42,1.25,.03),.35,.365),.1)+.008*np.sin(12*np.abs(p[:,0])+13*p[:,1])*np.exp(-(np.abs(p[:,0])-.12)**2/.03)
def shorts(p):
    s=hem(p); d=smax(pants(p),s,.02); d=smax(d,-np.maximum(cap((m1(p)*DZ).astype(F),(-.34,1.85,.02),(-.43,1.02,.03),.315,.335),-(s+.25)),.02); d=smax(d,p[:,1]-2.33,.02); return d+.007*np.exp(-((s+.08)/.009)**2)+.008*np.exp(-(p[:,0]/.009)**2)*(p[:,2]>0)
def stripes(p): d=pants(p); a=np.arctan2(p[:,2]-.02,np.abs(p[:,0])-.1); return smax(np.maximum(np.maximum(d-.014,-(d+.02)),np.maximum(hem(p)+.015,p[:,1]-2.25)),np.minimum(np.abs(a-.62)-.065,np.abs(a-.88)-.065)*.42,.008)
# ---------- boots: Stone's boot, smaller
hero.BK=.76; tosh.bl=lambda p,s:(np.stack([(p[:,0]-s*.42)*s,p[:,1],p[:,2]-.03],-1)/hero.BK).astype(F)
def boot(s):
    """clean low boot: padded collar, tall smooth tongue, two eyelet strips, three round laces"""
    last=hero.last
    def f(p):
        q=tosh.bl(p,s); u0=smax(last(q),.14-q[:,1],.03); x,y,z=q.T; ax=np.abs(x); top=.58+.42*np.clip(z+.08,0,.4)+.1*np.clip(-z-.3,0,.3); al=lambda y0,z0:(z-z0)*.93-(y-y0)*.37
        d=smax(u0,y-top,.04); d=smax(d,-cap(q,(0,.5,-.12),(0,1.2,-.12),.28,.33),.04); d=smin(d,smax(np.abs(u0-.008)-.055,np.abs(y-top+.045)-.065,.07),.05)
        a=al(.7,.42); d=smin(d,smax(np.abs(u0-.004)-.022,smax(np.abs(ax-.235-.02*a)-.075,np.abs(a-.15)-.27,.04),.02),.02)                     # eyelet strips
        d=d+.008*np.exp(-(al(.6,.62)+.9*ax**2-.16)**2/.00012)*(y>.27)
        ty=(y-.76)*.985+(z-.37)*-.17; tz=(z-.37)*.985+(y-.76)*.17+.3*x*x; e=np.stack([ax-.13,np.abs(ty)-.11],1); t2=ln(np.maximum(e,0))+np.minimum(e.max(1),0)-.11; d=smin(d,smax(t2,np.abs(tz)-.062,.055),.03)
        for k in(0,.165,.33):
            w=np.sqrt((u0-.034-.03*np.clip(1-(ax/.26)**2,0,1))**2+(a-k+.35*x*x)**2+np.maximum(ax-.25,0)**2)-.04; d=smin(d,w,.012)
        q2=q.copy(); q2[:,1]=.25; d=smin(d,smax(last(q2)-.03,np.abs(y-.175)-.065,.035),.018)
        for i,j in((-.27,.72),(.27,.72),(0,.9),(-.35,.32),(.35,.32),(-.26,-.32),(.26,-.32)): d=np.minimum(d,smax(ln((q-V(i,0,j))[:,[0,2]])-.07-.3*np.clip(y,0,.12),np.abs(y-.07)-.07,.015))
        return d
    return f
def flash(s):
    """two slanted patches on the side"""
    def f(p):
        q=tosh.bl(p,s); k=q[:,2]+.6*(q[:,1]-.4); y=q[:,1]; a=np.maximum(np.abs(k-.02)-.07,np.abs(y-.37)-.075); b=np.maximum(np.abs(k-.19)-.05,np.abs(y-.41)-.1); return np.maximum(np.abs(hero.last(q))-.012,np.maximum(np.minimum(a,b),.1-np.abs(q[:,0])))
    return f
# ---------- face: smooth head everything sits on, eyes, brows, grin
def face0(p): return smax(smin(ell(p,(0,4.53,-.02),(.92,.7,.79)),ell(p,(0,4.06,.1),(.5,.42,.58)),.2),p[:,2]-.7+.32*p[:,0]**2+.12*(p[:,1]-4.3)**2,.2)
BUMPS=[((0,4.225,.64),(.12,.095,.135)),((-.4,4.16,.37),(.22,.17,.24)),((.4,4.16,.37),(.22,.17,.24)),((0,3.785,.43),(.23,.15,.225))]        # nose, cheeks, chin: the profile
def face(p):
    d=face0(p)
    for c,r in BUMPS: d=smin(d,ell(p,c,r),.12)
    return d
EX,EY,EA,EB,BY,BS=.35,4.43,.25,.255,4.505,.56; browl=lambda ax:BY+BS*(ax-EX)            # straight brow line, low at the nose
def eye2(p): ax=np.abs(p[:,0]); return np.maximum((np.sqrt(((ax-EX)/EA)**2+((p[:,1]-EY)/EB)**2)-1)*.22,(p[:,1]-browl(ax)-.03)*.87)
def side(f,s): return lambda p:np.maximum(f(p),-s*p[:,0])
def eye(p): d=face(p); return smax(np.maximum(np.abs(d+.03)-.042,.1-p[:,2]),eye2(p),.012)
def eyecol(iris,pup=(.004,.016,.09),line=(.006,.022,.13),white=(.93,.96,1.),sh=((.28,.42,.8),(.55,.68,.95)),hi=(.8,.93,1.)):
    """iris close to the nose and cut by the brow; dark line only on the outer side"""
    st=lambda d,e=.006:np.clip(.5-d/(2*e),0,1)[:,None]; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    def g(f,v,n):
        x=np.abs(v[:,0])-EX; y=v[:,1]-EY; m=eye2(v); mix=lambda c,q,k:c*(1-q)+np.asarray(k)*q; E=lambda cx,cy,a,b:(np.sqrt(((x-cx)/a)**2+((y-cy)/b)**2)-1)*min(a,b); top=browl(x+EX)-v[:,1]
        c=np.tile(V(*white),(len(v),1)); c=mix(c,(.55*(1-sm(.0,.12,top)))[:,None],V(*sh[0])); c=mix(c,(.3*sm(.08,.2,-y+.25*x))[:,None],V(*sh[1]))
        I=V(*iris); k=sm(-.17,.1,y)[:,None]; q=st(E(-.045,-.015,.122,.175)); c=mix(c,q,I*(1.25*(1-k)+.28*k)); q=q*(1-st(E(-.045,-.022,.098,.148),.012)); c=mix(c,q*.55,I*.3)
        q=st(E(-.045,.02,.066,.122)); c=mix(c,q,V(*pup)); q=np.exp(-((x+.045-.06*np.sign(v[:,0]))**2/.0006+(y-.045)**2/.0011))[:,None]*.75; c=mix(c,q,V(*hi))
        q=1-st(m+.005+.04*sm(.02,.19,x)*sm(-.24,.0,y)); return mix(c,q,V(*line))
    return g
def brow(p):
    """wedge: thick blunt outer end, sharp point at the nose, resting on the eye"""
    ax=np.abs(p[:,0]); d=face(p); t=np.clip((ax-.06)/.52,0,1); y=(p[:,1]-browl(ax))*.87; w=smax(smax(-y-.012,y-(.022+.105*t**.8),.012),smax(.062-ax,(ax-.605)+.35*(y-.05),.01),.014)
    return smax(smax(w,d-(.022+.03*t),.022),np.maximum(-d-.05,.1-p[:,2]),.01)
mt=lambda x:4.08+.28*x*x+.08*x; mb=lambda x:3.865+1.35*x*x+.08*x
def mouth2(p): x=p[:,0]; y=p[:,1]; return np.maximum((y-mt(x))/np.sqrt(1+(.6*x)**2),(mb(x)-y)/np.sqrt(1+(3.1*x)**2))
def mouth(p): d=face(p); return smax(np.maximum(np.abs(d+.03)-.042,.1-p[:,2]),mouth2(p),.01)
def grin(line=(.006,.022,.13),white=(.95,.97,1.),gap=(.16,.27,.62)):
    """two clean rows of teeth, dark corners"""
    def g(f,v,n):
        x,y=v[:,0],v[:,1]; m=mouth2(v); T=smax(m+.02,np.abs(x+.0)-.375,.05); c=np.tile(V(*white),(len(v),1))*(1-.2*np.clip((y-mt(x)+.07)/.07,0,1))[:,None]; q=np.exp(-((y-(mt(x)*.5+mb(x)*.5))/.008)**2)[:,None]*.75; c=c*(1-q)+V(*gap)*q; q=np.clip(.5+T/.01,0,1)[:,None]; return c*(1-q)+V(*line)*q
    return g
# ---------- body volumes for the skin: (name, bone, distance, low, high)
def limbs(s):
    c=lambda a,b,r1,r2:(lambda p:cap(p,(s*a[0],a[1],a[2]),(s*b[0],b[1],b[2]),r1,r2)); e=lambda q,r:(lambda p:ell(p,(s*q[0],q[1],q[2]),r)); k=SG[s]
    return [('upper'+k,'arm'+k,[c((.9,3.0,0),(1.1,2.68,0),.19,.255),e((1.03,2.78,.06),(.24,.27,.27))]),('fore'+k,'fore'+k,[c((1.1,2.72,0),(1.31,2.22,.04),.27,.23),e((1.18,2.52,.0),(.31,.36,.32))]),
     ('thigh'+k,'leg'+k,[c((.385,1.4,.02),(.39,1.24,.03),.265,.245),e((.38,1.38,.05),(.265,.3,.31))]),('shin'+k,'shin'+k,[c((.39,1.24,.03),(.42,.0,-.06),.245,.236),e((.41,.9,-.11),(.3,.37,.31)),e((.39,1.17,.08),(.2,.2,.2))])]
def block(a,b,w,t,c,g):
    """chamfered block from a to b (half width w across, half thickness t) as cutting planes"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); u=(b-a)/L; z=np.array([0,0,1.]) if abs(u[2])<.7 else np.array([0,1.,0]); k=np.cross(u,z); k/=np.linalg.norm(k); z=np.cross(k,u); m=(a+b)/2; A=[(u,L/2+t*.8),(k,t),(z,w)]; N,o=[],[]
    for v,h in A:
        for e in(-1,1): N.append(e*v); o.append(e*v@m+h)
    for i,j in((0,1),(0,2),(1,2)):
        for e in(-1,1):
            for f in(-1,1): n=(e*A[i][0]+f*A[j][0])/2**.5; N.append(n); o.append(n@m+(A[i][1]+A[j][1]-c*g.uniform(.75,1.3))/2**.5)
    return np.array(N),np.array(o),g.uniform(.15,.9,len(o))
def fist(s):
    """closed hand, thumb to the front: palm, three chunky fingers folded under it, thumb across them -> convex pieces"""
    C=np.array([1.4,1.97,.03]); K=1.27; g=np.random.default_rng(11); palm=lambda q:smax(ell(q,(1.41,2.04,.02),(.25,.3,.33)),np.abs(q[:,0]-1.41)-.19,.09); o=[poly(palm,(1.1,1.7,-.4),(1.7,2.4,.4),38,55,sink=.012,jit=.08)]
    for i in range(3):
        z=.19-.19*i; e=.03*abs(i-.8); o+=[block((1.56,2.0,z),(1.52,1.79+e,z),.088,.075,.04,g),block((1.5,1.75+e,z),(1.27,1.765+e,z),.088,.088,.045,g),block((1.24,1.81+e,z),(1.235,1.95,z),.084,.07,.04,g)]
    o+=[block((1.3,2.13,.24),(1.25,2.0,.335),.095,.085,.045,g),block((1.26,1.98,.345),(1.42,1.86,.35),.09,.078,.045,g)]
    return [((N*[s,1,1]).astype(F),(K*d+(N@C)*(1-K)).astype(F),t.astype(F)) for N,d,t in o]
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
    A2=A+np.pi/n; R2=np.cos(A2)[:,None]*e+np.sin(A2)[:,None]*f*flat_; R2/=np.linalg.norm(R2,axis=1)[:,None]; k=R2@np.stack([e,f],1); R=np.vstack([R,R2]); W=np.r_[W,np.sqrt((k[:,0]*w)**2+(k[:,1]*w*flat_)**2)*g.uniform(.98,1.1,n)]; n*=2      # slivers along the edges
    T=R*(L*(1-belly))+u*W[:,None]; T/=np.linalg.norm(T,axis=1)[:,None]; D=R*(L*belly)-u*W[:,None]*.55; D/=np.linalg.norm(D,axis=1)[:,None]; N=np.vstack([T,D]); o=np.r_[(T@b),((m+R*W[:,None])*D).sum(1)]; return N.astype(F),o.astype(F),g.uniform(0,1,2*n).astype(F)
def leaf(base,tip,w,seed,out=(0,0,1),flat_=.55,belly=.42):
    """broad crystal blade: pointed root, wide belly, sharp tip, ridge facing `out`"""
    g=np.random.default_rng(seed); a,b=np.array(base,float),np.array(tip,float); L=np.linalg.norm(b-a); u=(b-a)/L; f=np.array(out,float); f-=f@u*u; f/=np.linalg.norm(f); e=np.cross(u,f); N,o=[],[]
    def ring(A,cut):
        for t in A:
            t+=g.uniform(-.13,.13); r=np.sin(t)*e+np.cos(t)*f; h=np.hypot(w*np.sin(t),w*flat_*np.cos(t))*g.uniform(.92,1.06); k=belly+g.uniform(-.09,.09)
            if cut: n=r+u*g.uniform(-.12,.2); n/=np.linalg.norm(n); N.append(n); o.append((a+u*L*k+r*h*.93)@n); continue
            n=r*L*(1-k)+u*h; n/=np.linalg.norm(n); N.append(n); o.append(n@b); n=r*L*k-u*h; n/=np.linalg.norm(n); N.append(n); o.append(n@a)
    ring([.55,-.55,1.35,-1.35,2.4,-2.4],False); ring([.05],True); N,o=np.array(N),np.array(o); return N.astype(F),o.astype(F),g.uniform(0,1,len(o)).astype(F)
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
    edge=.009; lift=.16; line=(.6,.92,1.); groove=0
    def exact(s,tone):
        from scipy.spatial import HalfspaceIntersection
        from scipy.optimize import linprog
        VV,TT,NN,CC=[],[],[],[]; k=0; s.sizes=[]
        for N,o,t in s.q:
            s.sizes.append(-k)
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
            s.sizes[-1]+=k
        v,c=np.vstack(VV).astype(F),np.vstack(CC)
        if s.groove:                                                # darker where two pieces meet, so fingers read
            who=np.concatenate([np.full(z,i) for i,z in enumerate(s.sizes)]); D=np.stack([(v@N.T-o).max(1) for N,o,_ in s.q],1); D[np.arange(len(v)),who]=9; c=c*np.clip(.25+.75*np.clip(D.min(1)/s.groove,0,1),0,1)[:,None]**V(1.25,.9,.55)
        return v,np.vstack(TT),np.vstack(NN).astype(F),np.clip(c,0,1).astype(F)
class Skin(Facets):
    """cut facets wrapped onto the smooth head, so eyes and mouth lie flush on it"""
    edge=.0055; lift=.1; line=(.3,.72,1.)
    def exact(s,tone):
        v,t,n,c=Facets.exact(s,tone)
        for _ in range(3):
            a,b,d=t.T; e=np.vstack([np.c_[a,b],np.c_[b,d],np.c_[d,a]]); u,i=np.unique(np.sort(e,1),axis=0,return_inverse=True); i=i.reshape(-1); m=len(t); k=len(v); ab,bd,da=i[:m]+k,i[m:2*m]+k,i[2*m:]+k; h=lambda x:np.vstack([x,(x[u[:,0]]+x[u[:,1]])/2]); v,n,c=h(v),h(n),h(c); t=np.vstack([np.c_[a,ab,da],np.c_[ab,b,bd],np.c_[da,bd,d],np.c_[ab,bd,da]])
        E=np.eye(3,dtype=F)*.01; gr=lambda q:(lambda w:w/(ln(w)[:,None]+1e-9))(np.stack([face(q+e)-face(q-e) for e in E],-1)); v=v.astype(F); f0=face(v)
        for _ in range(4): v=(v-gr(v)*(face(v)-.06*f0)[:,None]).astype(F)
        n=n*.45+gr(v)*.55; return v,t,(n/ln(n)[:,None]).astype(F),c
def kit(num):
    blue,wh=cloth((.007,.05,.5)),cloth((.72,.75,.9)); a=lambda s,lo,hi:((min(s*lo[0],s*hi[0]),lo[1],lo[2]),(max(s*lo[0],s*hi[0]),hi[1],hi[2]))
    P=[('shirt','shirt',shirt,(-1.55,1.95,-.85),(1.55,3.75,.85),.0145,24000,blue,'cloth'),('cuffs','shirt',cuff,(-1.6,2.4,-.6),(1.6,3.3,.6),.011,9000,wh,'cloth'),('collar','shirt',collar,(-.6,3.1,-.6),(.6,3.8,.75),.0095,8000,wh,'cloth'),('num','shirt',number(num),(-.5,2.42,-.85),(.5,3.34,.85),.0062,9000,wh,'cloth'),
     ('shorts','pants',shorts,(-1.,1.08,-.75),(1.,2.45,.75),.0135,18000,wh,'cloth'),('stripes','pants',stripes,(-1.,1.08,-.2),(1.,2.4,.75),.0095,7000,blue,'cloth')]
    for s in(-1,1): k=SG[s]; P+=[('boot'+k,'boot'+k,hero.sc(boot(s)),*a(s,(.0,-.02,-.6),(.86,.92,.92)),.0076,60000,hero.leather,'boot'),('flash'+k,'boot'+k,hero.sc(flash(s)),*a(s,(.0,.05,-.6),(.86,.65,.9)),.0088,7000,flat((.36,.47,.8)),'boot')]
    return P
def features(iris,browc,eyes={},teeth={}):
    return [('eye'+SG[s],'head',side(eye,s),(min(0,s*.68),4.05,.2),(max(0,s*.68),4.8,.95),.006,26000,eyecol(iris,**eyes),'eye') for s in(-1,1)]+[('brows','head',brow,(-.7,4.25,.2),(.7,4.95,.95),.0095,6000,flat(browc),'brow'),('mouth','head',mouth,(-.6,3.75,.2),(.6,4.45,.9),.0052,30000,grin(**teeth),'eye')]
TH,SHN=.45,.28                # longer thighs and shins, measured on the art: hips at 44% of the height
def longer(v):
    """longer thighs, and the natural S of a standing body: knees soft, seat back, chest up, head forward"""
    v=np.array(v,F); v[...,2]+=np.interp(v[...,1],[.5,1.22,1.9,2.5,3.05,3.45,3.75],[0,.03,.0,.0,.015,-.01,.05]).astype(F); y=v[...,1].copy(); v[...,1]+=TH*np.clip((y-1.22)/.68,0,1)+SHN*np.clip((y-.8)/.36,0,1); return v
def build(name,P): hero.WARP=longer; hero.P=tosh.P=P; hero.core=trunk; hero.SLV=(.02,.2,.4); tosh.LO=V(-3,-.1,-1.4); tosh.SHP=(121,130,62); hero.build(name,{k:(p,longer(w)) for k,(p,w) in J.items()})
