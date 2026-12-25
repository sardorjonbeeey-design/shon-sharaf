"""WIND, detail 2: the hair. Every curl is its own closed 3D piece, swept along a 3D curve; the sheet only tells where the curls go.
A curl = points (x, y back, row of the sheet), its half width, thickness and how many strands are carved in it."""
import numpy as np; from scipy.interpolate import CubicSpline as CS; from scipy import ndimage as nd; import wind_face as F
G=812.; mix,hexc,st=F.mix,F.hexc,F.st
ROOT,MID,TIP,CREST=hexc(58,194,190),hexc(136,234,224),hexc(196,250,241),hexc(244,255,252)
def skull(al,p,o=0.):
    """point on the bare head at an angle (0 = straight back, 90 = his left side), lifted by o"""
    w,b,f=F.WI(p),F.BA(p),F.FR(p); s,c=np.sin(al),np.cos(al); d=np.where(c>0,-b,f); return np.stack([s*(w+o),c*(np.maximum(d,1)+o),p-0*al],-1)
def lock(pts,w,th=.52,strands=3,seed=0,nu=110,nv=40,w0=.45,peak=.42,out=None,twist=0.):
    P=np.array(pts,'f8'); P=np.c_[P[:,0],P[:,1],G-P[:,2]]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.7)]; c=CS(s,P)(np.linspace(0,s[-1],600)); e=c[[0,-1]].copy(); c=nd.gaussian_filter1d(c,13,axis=0,mode='nearest'); c[-1]=c[-1]*.4+e[1]*.6; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; u=np.linspace(0,1,nu); c=np.stack([np.interp(u*L[-1],L,c[:,j]) for j in range(3)],1); t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)
    n=(c[0]-np.array([0,2,545.])) if out is None else np.array(out,'f8'); N=[]
    for i in range(nu): n=n-(n@t[i])*t[i]; n/=np.linalg.norm(n)+1e-9; N.append(n)
    N=np.array(N); B=np.cross(t,N); a=np.radians(twist)*u; N,B=N*np.cos(a)[:,None]+B*np.sin(a)[:,None],B*np.cos(a)[:,None]-N*np.sin(a)[:,None]
    prof=np.where(u<peak,w0+(1-w0)*np.sin(np.pi/2*u/peak)**1.2,np.clip(np.cos(np.pi/2*np.clip((u-peak)/(1-peak),0,1)),0,1)**.85); prof=np.maximum(prof*np.minimum(1,(u*14+.02))**.5,.004); r=w*prof
    k=1/np.maximum(np.linalg.norm(np.gradient(t,axis=0),axis=1)/np.linalg.norm(np.gradient(c,axis=0),axis=1),1e-4); r=np.minimum(r,np.maximum(nd.gaussian_filter1d(nd.minimum_filter1d(np.minimum(k,200),5),4)*.95,.02)) # never thicker than the bend allows
    f=np.linspace(0,2*np.pi,nv+1); x,y=np.cos(f),np.sin(f); rng=np.random.default_rng(seed); ph=rng.uniform(-.25,.25); gx=[(j+1)/strands*2-1+ph/strands for j in range(strands-1)]; gr=sum(np.exp(-((x-g-0.)/.10)**2) for g in gx) if gx else 0*x; gr=gr*(np.abs(y)>.15); wav=.10*np.sin(u*7+seed)[:,None]
    X=np.sign(x)*np.abs(x)**.92; Y=np.sign(y)*np.abs(y)**.85*np.where(y>0,1.,.75); cr=1-.24*gr[None]*np.clip(np.sin(np.pi*np.clip(u,0,1))**.5,0,1)[:,None]; V=c[:,None]+B[:,None]*(r[:,None]*X[None]*(1-.03*gr))[...,None]+N[:,None]*(r[:,None]*th*Y[None]*cr)[...,None]
    V,T=F.grid_mesh(V); T=F.orient(V,T,lambda q:q-c[np.argmin(((q[:,None]-c[None,::6])**2).sum(-1),1)*6]); Nn=F.normals(V,T); U=np.repeat(u,nv+1); q=np.tile(gr,nu); yy=np.tile(y,nu); xx=np.tile(np.abs(x),nu)
    C=mix(ROOT,MID,st(U,.0,.35)); C=mix(C,TIP,st(U,.35,.95)); C=mix(C,CREST,.55*np.clip(yy,0,1)**1.5*(1-q)*st(U,.08,.4)); C=mix(C,ROOT,.55*np.clip(q,0,1)*(1-.5*U)); C=mix(C,CREST,.45*st(xx,.88,1.)*st(U,.1,.5)); C=mix(C,ROOT,.35*np.clip(-yy,0,1)*(1-U)); deep=np.linalg.norm((V-[0,2,540.])/[1.05,1.,1.1],axis=1); C=mix(C,hexc(72,204,198),.5*(1-st(deep,64,106))); return dict(V=V,N=Nn,T=T,C=C,mat='hair')
# the curls that make his outline from the front, traced by eye (x, y, row)
o=-5
HERO=dict(
 Left_Big=([(16,-30,205),(-22,-44,194),(-58,-38,184),(-88,-24,197),(-114,-12,213),(-133,-6,203),(-136,-4,183),(-124,-6,169),(-104,-8,165)],26,3,dict(out=(-.2,-.75,.6),th=.62)),
 Fringe_Left=([(38,-40,216),(14,-62,214),(-18,-72,219),(-47,-68,240),(-72,-54,256),(-98,-38,264),(-122,-28,264),(-134,-24,252),(-127,-24,241),(-116,-25,242)],21,3,dict(out=(-.1,-.9,.45))),
 Fringe_Mid=([(-4,-30,200),(14,-58,208),(30,-72,226),(31,-77,246),(19,-76,264)],16,2,dict(out=(.1,-.8,.6))),
 Fringe_Right=([(20,-34,204),(44,-56,220),(62,-56,240),(82,-44,262),(103,-32,268),(116,-26,256),(115,-24,240),(106,-24,229)],20,3,dict(out=(.35,-.75,.5))),
 Side_Left=([(-46,-44,238),(-70,-36,268),(-96,-22,281),(-118,-14,286),(-127,-12,299),(-117,-12,311),(-105,-13,306)],15,2,dict(out=(-.6,-.7,.2))),
 Side_Right=([(56,-42,246),(74,-32,276),(80,-24,304),(82,-20,326),(92,-18,337),(103,-18,328),(103,-18,316)],14,2,dict(out=(.7,-.6,.2))),
 Ear_Left=([(-56,-36,262),(-70,-30,290),(-72,-24,316),(-78,-18,334),(-90,-15,339),(-99,-14,329),(-96,-14,320)],13,2,dict(out=(-.7,-.6,.1))),
 Cheek_Left=([(-52,-44,252),(-65,-38,280),(-66,-37,300),(-57,-45,315),(-44,-54,319)],9.5,2,dict(out=(-.7,-.6,.2))),
 Cheek_Right=([(50,-46,250),(65,-40,276),(68,-36,298),(62,-42,314),(52,-50,322)],9,2,dict(out=(.7,-.6,.2))),
 Top_Left=([(16,-24,206),(-14,-26,184),(-40,-22,170),(-62,-16,154),(-70,-14,136),(-58,-14,122),(-40,-16,120),(-27,-18,128)],21,3,dict(out=(-.3,-.8,.5),th=.85)),
 Top_Right=([(-4,-20,204),(26,-28,194),(56,-24,181),(72,-18,160),(68,-15,138),(48,-15,124),(26,-18,126),(14,-21,140),(22,-23,152)],25,3,dict(out=(.2,-.85,.5),th=.85)),
 Top_Mid=([(-20,-10,200),(0,-6,178),(16,2,160),(24,8,142),(14,12,128),(0,14,130)],18,2,dict(out=(0,-.6,.8),th=.9)),
 Right_Up=([(34,-18,206),(60,-18,208),(86,-12,212),(107,-6,204),(116,-4,188),(110,-4,172),(100,-4,166)],20,3,dict(out=(.3,-.7,.6),th=.7)),
 Brow_Flick=([(66,-46,236),(82,-46,254),(72,-56,262),(56,-64,266),(44,-68,272)],8,2,dict(out=(.5,-.8,.2))))
HERO.update(
 Fill_Left=([(8,-46,208),(-30,-48,206),(-62,-36,219),(-90,-16,236),(-110,-4,238),(-118,0,224),(-111,0,214)],24,3,dict(out=(-.3,-.6,.7),th=.62)),
 Fill_Right=([(34,-32,206),(62,-22,220),(88,-4,237),(108,6,239),(117,8,225),(111,8,214)],22,3,dict(out=(.4,-.5,.7),th=.62)),
 Fill_Back=([(6,28,198),(-18,62,206),(-14,88,226),(10,100,243),(34,100,246),(50,95,234),(45,92,222)],25,3,dict(out=(0,.6,.8),th=.6)),
 Fill_Back_2=([(12,44,200),(30,78,214),(20,98,236),(-6,107,256),(-32,104,264),(-46,98,254)],23,3,dict(out=(0,.7,.7),th=.55)),
 Fringe_Base=([(52,-46,226),(22,-66,226),(-14,-70,232),(-44,-60,246),(-64,-46,264),(-74,-34,282)],19,3,dict(out=(0,-.85,.5),th=.45)),
 Crown_Left=([(8,-26,200),(-24,-14,184),(-60,2,186),(-90,14,202),(-110,18,198),(-114,16,180),(-105,14,170)],24,3,dict(out=(-.3,-.3,.9),th=.7)),
 Crown_Right=([(4,-18,198),(36,-4,182),(68,10,188),(94,20,204),(112,22,196),(114,20,178),(105,18,168)],23,3,dict(out=(.3,-.3,.9),th=.7)),
 Crown_Mid=([(4,-44,206),(6,-20,184),(4,14,174),(0,46,180),(-6,74,200),(-14,88,224)],30,4,dict(out=(0,-.5,.9),th=.6)),
 Back_Top=([(10,4,196),(10,40,182),(8,74,184),(6,100,186),(6,114,172),(6,108,156),(6,97,152)],21,3,dict(out=(0,.1,1),th=.75)),
 Back_Top_Left=([(-22,8,198),(-32,46,192),(-40,82,206),(-44,110,212),(-46,126,200),(-46,122,184),(-46,112,180)],20,3,dict(out=(-.2,.1,1),th=.7)),
 Back_Top_Right=([(30,8,198),(40,44,194),(46,78,210),(50,104,220),(52,122,210),(52,120,194),(52,110,188)],20,3,dict(out=(.2,.1,1),th=.7)),
 Back_Mid=([(-4,54,206),(-8,82,226),(-14,108,250),(-18,128,252),(-20,136,238),(-20,130,226)],18,3,dict(out=(0,.6,.8),th=.7)))
# the back: long waves that run over the head (angle, row, how far off the head)
BACK=[([(-30,198,6),(-48,224,14),(-28,250,22),(6,266,28),(34,266,32),(48,250,36),(38,235,38),(25,240,38)],25,3),
 ([(8,198,6),(32,216,14),(60,226,24),(86,240,36),(100,238,56),(106,220,66),(99,206,62)],21,3),([(-18,200,5),(-60,216,14),(-88,236,30),(-103,232,52),(-108,212,62),(-101,199,58)],21,3),
 ([(-44,226,8),(-70,256,18),(-90,277,34),(-104,273,56),(-109,254,62),(-102,244,56)],19,3),([(44,236,8),(66,264,18),(90,285,34),(104,281,56),(108,262,62),(101,252,56)],19,3),
 ([(-6,248,10),(-32,280,18),(-54,304,26),(-74,311,42),(-84,298,54),(-79,286,54)],19,3),([(18,262,10),(36,292,20),(56,312,28),(74,317,44),(84,304,54),(80,292,54)],18,3),
 ([(-14,264,10),(8,292,20),(-2,320,24),(-24,334,30),(-35,324,40),(-29,313,42)],18,3),([(34,276,8),(24,310,16),(4,338,20),(-8,356,24)],14,2),
 ([(-46,286,6),(-46,318,14),(-36,344,20),(-42,360,30)],13,2),([(56,292,6),(52,322,14),(40,346,20),(46,360,30)],13,2),([(-78,292,5),(-72,324,14),(-66,346,24),(-74,358,36)],12,2),([(82,296,5),(74,326,14),(68,346,24),(76,358,36)],12,2),([(6,300,8),(12,328,16),(22,350,22),(16,362,30)],12,2)]
def pieces():
    D={}
    for i,(k,(p,w,n,kw)) in enumerate(HERO.items()): D['Hair_'+k]=lock(p,w,strands=n,seed=i,**kw)
    for i,(q,w,n) in enumerate(BACK):
        a=np.array(q,'f8'); u=np.arange(len(a)); v=np.linspace(0,len(a)-1,5*len(a)-4); a=CS(u,a)(v); P=skull(np.radians(a[:,0]),a[:,1],a[:,2]); d=np.radians(q[0][0]); D[f'Hair_Back_{i+1}']=lock(P[::2],w,strands=n,seed=40+i,out=(np.sin(d),np.cos(d),.5),th=.6)
    # what is under the curls: a soft cap that follows the head, so skin never shows through
    al=np.linspace(-np.pi,np.pi,181); rows=np.linspace(204,336,70); A,B=np.meshgrid(al,rows,indexing='ij'); fr=np.abs(A); hl=np.interp(fr,[0,1.2,1.75,2.1,2.5,np.pi],[340,338,302,268,252,250]); P=np.minimum(B,204+(B-204)*(hl-204)/(336-204)); q=skull(A,P,0.); of=6.5*st(hl-P,0,14)+.4*np.sin(A*17+P*.08)*st(hl-P,4,20)-1.5; q=skull(A,P,of); V=np.stack([q[...,0],q[...,1],G-q[...,2]+of*.8*(1-(P-204)/140)],-1); V,T=F.grid_mesh(V); T=F.orient(V,T,lambda c:c-[0,2,545]); t=st((hl-P).ravel(),0,40); D['Hair_Cap']=dict(V=V,N=F.normals(V,T),T=T,C=mix(ROOT,hexc(96,216,216),t),mat='hair'); return D
if __name__=='__main__':
    import sys,pickle; D=pieces(); pickle.dump(D,open(sys.argv[1],'wb')); print(len(D),'pieces',sum(len(v['T']) for v in D.values()),'tris')
