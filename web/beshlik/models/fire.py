#!/usr/bin/env python3
"""Fire (Olov / Огонь), number 7: molten skin and flame hair on the shared athlete -> fire_hero.bin.
Shape and colours are both traced from the art; the viewer adds the moving heat."""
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
# ---------- colours: read from the art itself
from PIL import Image
from scipy import ndimage as nd
def _art():
    a=np.asarray(Image.open('../art/element_02_olov.jpg').convert('RGB').resize((1086,1448)),float)/255; r,g,b=a[...,0],a[...,1],a[...,2]; ok=(r>.62)&(r-b>.42)&(g>.12)&(g<.93); ok=nd.binary_erosion(ok,iterations=3); a=a**2.2
    ix=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); f=a[ix[0],ix[1]]; w=nd.gaussian_filter((~ok).astype(float),4)[...,None]; return (f*(1-w)+np.stack([nd.gaussian_filter(f[...,c],5) for c in range(3)],-1)*w).astype(F)
ART=_art()
warm=lambda k:np.clip(k,.02,1)[:,None]**V(.3,1.25,1.8)       # shadows of a flame go red, never green or grey
def pick(x,y): x=np.clip(x,0,1084.); y=np.clip(y,0,1446.); i,j=x.astype(int),y.astype(int); u,w=(x-i)[:,None],(y-j)[:,None]; return (ART[j,i]*(1-u)+ART[j,i+1]*u)*(1-w)+(ART[j+1,i]*(1-u)+ART[j+1,i+1]*u)*w
def fromart(f,v,n):
    """head: straight back onto the pixel it was traced from; on the sides the picture slides with depth, so nothing smears"""
    ao,_=shade(f,v,n); X,Y=v[:,0],v[:,1]-4.3; a,b=X*.964+Y*.267,-X*.267+Y*.964; sd=1-np.abs(n[:,2]); k=pick(640+186*a+150*v[:,2]*sd**1.5,372-186*b); w=np.clip((.42-v[:,2])/.4,0,1)[:,None]; w=w*w*(3-2*w)
    U,W=-(np.abs(X)*.5+(.35-v[:,2])*.72),Y*.82; q=pick(640+186*(U*.964+W*.267),372-186*(-U*.267+W*.964)); c=(k*(1-w)+q*w); t=np.clip((f(v,True)[1]-.18)/.55,0,1)[:,None]; t=t*t*(3-2*t)*.95; c=c*(1-t)+V(1.,.8,.13)*t; return c*warm(.35+.7*ao)      # hair: the painted flame, laid along its flow to the back
def patch(cx,cy,w,h,mid):
    """limbs: a clean piece of the painted skin wrapped round, mirrored at its borders"""
    tri=lambda t:np.abs((t+1)%4-2)-1
    def c(f,v,n):
        ao,_=shade(f,v,n); g=f(v,True)[1]; u=(np.abs(v[:,0])-mid[0]+v[:,2]*.8)*185/w; q=(v[:,1]-mid[1])*185/h; k=pick(cx+w*tri(u),cy-h*tri(q)); t=np.clip((g-.2)/.7,0,1)[:,None]; hot=V(1.,.28,.01)*(1-t)+V(1.,.62,.07)*t; m=np.clip(t*2.2,0,1); return (k*(1-m)+hot*m)*warm(.3+.75*ao)
    return c
SK={'uppe':patch(365,640,32,28,(1.,2.8)),'fore':patch(335,680,30,45,(1.2,2.45)),'thig':patch(500,890,48,50,(.38,1.6)),'shin':patch(680,1090,32,65,(.4,.7)),'ankl':patch(680,1130,28,40,(.4,.4)),'fist':patch(350,785,40,45,(1.4,2.)),'neck':patch(585,515,30,12,(0,3.6))}
# ---------- hair: every lick traced in picture pixels (root -> tip), half width in pixels, depth root -> tip
def px(x,y,z): a,b=(x-640)/186,(372-y)/186; return (a*.964-b*.267,4.3+a*.267+b*.964,z)
def lick(P,w,z0,z1,**k): n=len(P)-1; return Tongue([px(x,y,z0+(z1-z0)*i/n) for i,(x,y) in enumerate(P)],w/176,**k)
# everything grows from the hairline and streams straight back (-z), the same on both sides; small wobble keeps it alive
MID=[([(0,4.96,.42),(.03,5.42,.2),(-.05,5.76,-.25),(.05,6.0,-.8),(-.03,6.38,-1.2)],.3),([(0,5.1,0),(.02,5.42,-.5),(-.04,5.55,-1.1),(.04,5.85,-1.75)],.42),([(0,4.6,-.3),(.03,4.68,-.9),(-.05,4.75,-1.35),(.05,5.02,-1.9)],.42),([(0,4.15,-.3),(-.03,4.1,-.8),(.04,4.16,-1.1),(0,4.34,-1.5)],.3)]
PAIR=[([(.28,4.94,.4),(.37,5.36,.16),(.4,5.66,-.3),(.34,5.82,-.85),(.42,6.14,-1.3)],.3),([(.55,4.85,.36),(.71,5.15,.05),(.77,5.36,-.45),(.7,5.47,-.95),(.8,5.74,-1.45)],.28),([(.7,4.65,.22),(.88,4.8,-.12),(.94,4.93,-.55),(.86,5.02,-1.),(.95,5.24,-1.5)],.26),([(.72,4.4,.1),(.88,4.42,-.2),(.93,4.5,-.6),(.84,4.6,-1.),(.92,4.78,-1.42)],.22),([(.48,4.14,-.05),(.6,4.1,-.3),(.66,4.12,-.6),(.62,4.2,-.95),(.7,4.34,-1.3)],.17),
 ([(.3,4.9,-.1),(.36,5.08,-.7),(.3,5.15,-1.2),(.37,5.42,-1.75)],.4),([(.35,4.4,-.3),(.41,4.36,-.85),(.35,4.42,-1.2),(.41,4.64,-1.65)],.34),
 ([(.14,5.0,.22),(.14,5.5,.2),(.3,5.95,-.02),(.24,6.62,-.24)],.31),([(.36,4.95,.15),(.56,5.4,.08),(.56,5.8,-.12),(.84,6.36,-.34)],.3),([(.5,4.85,.08),(.84,5.18,-.02),(.92,5.5,-.2),(1.24,5.96,-.42)],.27),([(.55,4.65,.02),(.92,4.86,-.08),(1.06,5.1,-.26),(1.42,5.42,-.46)],.24),([(.55,4.4,-.02),(.86,4.46,-.12),(1.02,4.62,-.28),(1.34,4.82,-.46)],.19),([(.5,4.2,-.08),(.7,4.18,-.18),(.84,4.27,-.32),(1.08,4.42,-.48)],.13)]
def mass(p):
    y,z=p[:,1],p[:,2]; b=np.clip(-z,0,2); q=np.stack([p[:,0],y-.16*b,z],1)          # rises towards the back
    return smin(ell(q,(0,4.7,-.2),(.92,.78,.74)),ell(q,(0,4.72,-.6),(.7,.58,.6)),.2)
def wave(P_,grow,amp,ph):
    """longer lick with a flame's S-bend, stronger towards the tip"""
    P_=np.array(P_,float); P_=P_[0]+(P_-P_[0])*grow; t=np.linspace(0,len(P_)-1,9); i=np.minimum(t.astype(int),len(P_)-2); u=(t-i)[:,None]; Q=P_[i]*(1-u)+P_[i+1]*u
    d=Q[-1]-Q[0]; e=np.cross(d,[0,0,1.]) if abs(d[1])>abs(d[2]) else np.cross(d,[1.,0,0]); e/=np.linalg.norm(e); x=t/t[-1]; return Q+e*(amp*(.25+1.1*x)*np.minimum(1,x*3)*np.sin(x*7.+ph))[:,None]
def strands():
    g=np.random.default_rng(7); T=[Tongue(wave([(0,5.0,.22),(-.06,5.55,.2),(.06,6.02,-.05),(-.1,6.74,-.24)],1.2,.09,1.),.34)]+[Tongue(wave(P_,1.18,.06,i),w,root=.3) for i,(P_,w) in enumerate(MID)]
    for P_,w in PAIR:
        for s in(-1,1): Q=np.array(P_)*V(s,1,1); k=np.linspace(0,1,len(Q))[:,None]; L=len(P_)==4; T.append(Tongue(wave(Q+g.normal(size=3)*V(.08,.15,.1)*k,1.32 if L else 1.2,(.1 if L else .07)*min(1,max(.15,(P_[0][1]-4.1)/.6)),g.uniform(0,6)),w*(1.14 if L else 1.05)*g.uniform(.9,1.08),root=.3 if len(P_)>4 else 1.))
    return T
def head():
    def keep(p):                                             # leave the face free, fading into the hair above the brows
        x=np.abs(p[:,0]); return np.maximum(np.maximum(x-.76,p[:,1]-4.7-.3*x),.0-p[:,2])
    return flames(lambda p:smin(face(p),smax(mass(p),-keep(p),.2),.06),strands(),.1,keep)
DK=(.022,.006,.003); P=kit('7')+features((1.1,.21,.003),DK,dict(pup=(.03,.006,.002),line=DK,white=(.95,.92,.9),sh=((.62,.42,.34),(.85,.74,.66)),hi=(1.,.85,.6)),dict(line=DK,white=(.97,.94,.91),gap=(.5,.3,.22)))
P.append(('skull','head',head(),(-2.15,3.3,-2.65),(2.15,7.65,1.),.0145,110000,fromart,'flame'))
P.append(('neck','chest',flames(lambda p:cap(p,(0,3.35,-.02),(0,3.95,.0),.31,.29),[]),(-.4,3.,-.4),(.4,4.3,.4),.014,3000,SK['neck'],'flame'))
# ---------- arms, fists, legs: rounded muscle with a hint of cut planes, licks trailing off them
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
def tg(s,P,w,**k): return Tongue([(s*x,y,z) for x,y,z in P],w,**k)
TL={'upper':[([(1.0,2.8,-.18),(1.2,2.98,-.34),(1.3,3.22,-.4),(1.2,3.45,-.4),(1.24,3.68,-.42)],.13)],
 'fore':[([(1.2,2.55,-.12),(1.46,2.6,-.2),(1.6,2.8,-.24),(1.52,3.02,-.26),(1.6,3.28,-.28)],.15),([(1.28,2.28,-.1),(1.54,2.26,-.16),(1.68,2.42,-.2),(1.64,2.6,-.2),(1.74,2.8,-.22)],.12),([(1.15,2.5,-.2),(1.2,2.6,-.42),(1.14,2.8,-.5),(1.2,3.02,-.56)],.11)],
 'shin':[([(.52,.45,-.12),(.72,.5,-.18),(.84,.68,-.2),(.78,.88,-.22),(.86,1.12,-.24)],.12),([(.3,.5,-.18),(.14,.56,-.24),(.05,.72,-.27),(.1,.9,-.28),(.03,1.08,-.3)],.09),([(.4,.4,-.25),(.42,.52,-.42),(.36,.74,-.48),(.42,.98,-.54)],.11)]}
def put(n,b,f,h,k,s):
    q=np.stack(np.meshgrid(np.arange(-.1,2.,.05),np.arange(-.1,3.9,.05),np.arange(-.9,.8,.05),indexing='ij'),-1).reshape(-1,3).astype(F)*V(s,1,1); g=q[f(q)<.06]; P.append((n,b,f,g.min(0)-.1,g.max(0)+.1,h,k,SK[n[:4]],'flame'))
for s in(-1,1):
    for i,(n,b,B_) in enumerate(limbs(s)): L_=limb(B_,70+7*i+s); put(n,b,flames((lambda p,L_=L_:smax(L_(p),.2-p[:,1],.02)) if n[:4]=='shin' else L_,[tg(s,P_,w) for P_,w in TL.get(n[:-1],[])],.04),.0125,14000,s)
    put('ankle'+SG[s],'boot'+SG[s],flames(lambda p,s=s:smax(cap(p,(s*.42,.3,-.055),(s*.415,.47,-.05),.262,.25),.2-p[:,1],.02),[]),.0125,3000,s)
    put('fist'+SG[s],'fist'+SG[s],flames(soft(fist(s),55),[]),.0095,20000,s)
if __name__=='__main__': build('fire',P)
