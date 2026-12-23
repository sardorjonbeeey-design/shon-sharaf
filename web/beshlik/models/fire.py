#!/usr/bin/env python3
"""Fire (Olov / Огонь), number 7: molten skin and flame hair on the shared athlete -> fire_hero.bin.
Shape and colours are both traced from the art; the viewer adds the moving heat."""
from athlete import *
class Tongue:
    """one lick of flame: a smooth curved, tapering body along control points"""
    def __init__(s,pts,w,thin=.85,n=22):
        P=np.array(pts,float); m=len(P); t=np.linspace(0,m-1,n); i=np.minimum(t.astype(int),m-2); u=(t-i)[:,None]; G=lambda k:P[np.clip(k,0,m-1)]; a,b,c,d=G(i-1),G(i),G(i+1),G(i+2)
        s.c=(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)).astype(F); x=np.linspace(0,1,n); s.r=(w*(1.02-.25*x)*(1-x**1.7)**1.05+.012).astype(F); s.x=x; s.th=thin; s.lo=s.c.min(0)-w*1.2-.2; s.hi=s.c.max(0)+w*1.2+.2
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
    ao,_=shade(f,v,n); X,Y=v[:,0],v[:,1]-4.3; a,b=X*.964+Y*.267,-X*.267+Y*.964; sd=1-np.abs(n[:,2]); return pick(640+186*a+150*v[:,2]*sd**1.5,372-186*b)*warm(.35+.7*ao)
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
H=[([(640,300),(575,215),(500,165),(425,120),(388,70),(398,20)],44,.36,-.65),([(560,295),(480,215),(395,205),(320,195),(268,150),(258,92)],44,-.02,-.95),([(680,280),(620,195),(560,125),(500,92),(445,95)],34,.38,-.5),
 ([(695,300),(670,195),(658,112),(626,58),(566,36)],40,.34,-.5),([(735,320),(782,235),(778,175),(752,125),(745,62)],36,.28,-.2),([(600,265),(560,190),(490,180),(440,155),(425,118)],22,.1,.08),([(665,300),(640,240),(590,200),(575,150)],22,.2,.16),([(750,345),(808,300),(818,250),(842,186)],25,.2,-.15),
 ([(745,400),(822,355),(846,300),(892,222)],30,.14,-.2),([(735,440),(800,420),(828,400),(876,370)],22,.08,-.15),([(505,335),(445,305),(385,315),(325,300),(303,242)],38,-.02,-.95),([(500,390),(420,365),(365,355),(318,325),(294,278)],30,-.05,-.9),
 ([(530,420),(440,400),(395,402),(348,368)],24,-.05,-.8),([(610,425),(530,440),(465,447),(440,448),(412,432)],18,-.15,-.75)]
B=[([(620,300),(530,200),(450,150),(395,105),(385,55)],50,-.1,-.55),([(560,335),(440,240),(360,235),(300,200),(285,150)],44,-.2,-1.15),([(690,290),(655,180),(610,125),(550,100)],46,-.1,-.6),([(735,320),(765,240),(745,195),(725,150)],38,-.1,-.5),([(560,365),(440,325),(370,335),(320,290)],40,-.25,-1.15),
 ([(745,390),(805,350),(818,300)],30,-.1,-.5),([(560,410),(440,395),(400,400),(365,372)],32,-.25,-1.05),([(740,430),(785,418),(812,392)],22,-.15,-.5),([(640,300),(580,215),(510,180),(450,110)],48,-.3,-1.05),([(690,340),(690,250),(670,190),(615,140)],44,-.3,-1.),([(600,380),(500,320),(430,310),(380,255)],44,-.3,-1.05),([(680,400),(705,330),(690,275)],40,-.35,-.95),([(610,440),(520,420),(480,425),(445,390)],32,-.3,-.9),([(690,450),(725,430),(755,392)],28,-.25,-.8)]
# the body of the flame: broad overlapping sheets, so the licks above are only its edges
M=[([(655,330),(600,235),(535,170),(470,125)],96,-.08,-.6),([(590,360),(480,300),(400,285),(345,262)],62,-.2,-.85),([(700,320),(690,215),(660,150),(630,110)],80,.02,-.4),([(690,330),(690,250),(660,190),(620,150)],90,-.15,-.75),([(620,340),(560,260),(500,215),(450,180)],90,-.2,-.8),([(700,400),(720,330),(715,270)],64,-.1,-.6),([(600,430),(530,370),(480,330)],64,-.2,-.75),([(570,410),(470,375),(405,365)],46,-.25,-.8)]
# strands lying along both sides of the head, temple -> back, so the profile flows
SD=[([(s*.6,4.86,.42),(s*.84,4.95,.08),(s*.98,5.12,-.36),(s*1.0,5.4,-.8),(s*1.08,5.6,-1.15)],.24) for s in(-1,1)]+[([(s*.7,4.62,.26),(s*.9,4.62,-.06),(s*1.02,4.72,-.48),(s*1.0,4.95,-.86),(s*1.08,5.1,-1.2)],.23) for s in(-1,1)]+\
   [([(s*.68,4.38,.16),(s*.86,4.32,-.14),(s*.95,4.38,-.52),(s*.9,4.58,-.86),(s*.96,4.72,-1.12)],.2) for s in(-1,1)]+[([(s*.58,4.12,.08),(s*.74,4.04,-.18),(s*.8,4.06,-.5),(s*.74,4.2,-.8),(s*.78,4.3,-1.02)],.17) for s in(-1,1)]
def head():
    def keep(p):                                             # leave the face free, fading into the hair above the brows
        x=np.abs(p[:,0]); return np.maximum(np.maximum(x-.68,p[:,1]-4.7-.3*x),.0-p[:,2])
    return flames(face,[lick(*a,n=14) for a in M]+[lick(*a) for a in H]+[lick(*a) for a in B]+[Tongue([(x*(.86 if x>0 else 1),y,z) for x,y,z in P_],w*(.72 if P_[0][0]>0 else .9)) for P_,w in SD],.05,keep)
DK=(.022,.006,.003); P=kit('7')+features((1.1,.21,.003),DK,dict(pup=(.03,.006,.002),line=DK,white=(.95,.92,.9),sh=((.62,.42,.34),(.85,.74,.66)),hi=(1.,.85,.6)),dict(line=DK,white=(.97,.94,.91),gap=(.5,.3,.22)))
P.append(('skull','head',head(),(-2.75,3.3,-1.4),(1.7,7.,1.),.0135,95000,fromart,'flame'))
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
