"""fx.py : what flies round each hero in his picture (added after the pose, every bit a separate piece): flames, lightning, ribbons, sand, smoke, bolts and nuts, drops, leaves, shards"""
import numpy as np, wind_face as F, styles as ST; from wind_body import tube
A=np.array; hx=lambda *k:A(k,'f8')/255; mix=F.mix; st=F.st
def pts(D,rx,n,r,lo=None):
    import re; V=np.concatenate([np.c_[e['V'],e['N']] for k,e in D.items() if re.match(rx,k)]); 
    if lo is not None: V=V[(V[:,2]>lo[0])&(V[:,2]<lo[1])]
    return V[r.integers(0,len(V),n)]
def add(O,n,V,T,C,mat): O[n]=dict(V=V,T=T,N=F.normals(V,T),C=np.tile(C,(len(V),1)) if np.ndim(C)==1 else C,mat=mat)
def path(P,rs,nu=90,nv=18,ref=(.13,-1,.2)): V,T,u,a,_=tube(P,rs,nu=nu,nv=nv,ref=ref); return V,T,u
def tongue(O,n,p,nrm,L,w,seed,cols,mat,lean=(-.35,.05,1.),wav=.22,flat=.5):
    """a tongue of fire or smoke: leaves the skin, bends up and curls to a point"""
    r=np.random.default_rng(seed); q=np.linspace(0,1,14); l=A(lean,'f8'); l/=np.linalg.norm(l); s=np.cross(l,nrm); s/=np.linalg.norm(s)+1e-9; ph=r.uniform(0,6); P=[p-nrm*w*.5]; 
    for t in q[1:]: d=nrm*(1-t)**2*.7+l*(.45+t)+s*wav*3*np.sin(ph+t*7)*(.3+t); P.append(P[-1]+d/np.linalg.norm(d)*L/13)
    k=np.sin(np.pi*np.clip(.18+.82*q,0,1))**.75*(1-.25*q)+.012; V,T,u=path(P,[(w*z,w*flat*z) for z in k],nu=110,nv=22,ref=tuple(s)); g=np.clip(u+.10*ST.noise(V,9.,seed%7,2),0,1); C=mix(cols[0],cols[1],st(g,0,.5)); C=mix(C,cols[2],st(g,.45,1.)); add(O,n,V,T,C,mat)
def arc(O,n,a,b,out,seed,w=1.7,m=9,jag=.30,mat='bolt',col=(255,216,28)):
    """a spark: a jagged line from a to b that bows outward, with one side branch"""
    r=np.random.default_rng(seed); L=np.linalg.norm(b-a)+np.linalg.norm(out); t=np.linspace(0,1,m); P=a+(b-a)*t[:,None]+out*np.sin(np.pi*t)[:,None]; tt=np.gradient(P,axis=0); tt/=np.linalg.norm(tt,axis=1,keepdims=True)+1e-9; sd=np.cross(tt,[0,1,.05]); sd/=np.linalg.norm(sd,axis=1,keepdims=True)+1e-9; al=(np.where(np.arange(m)%2,1,-1)*r.uniform(.35,1.,m)*L*.085)[:,None]; P[1:-1]+=(sd*al)[1:-1]+tt[1:-1]*r.uniform(-.03,.03,(m-2,1))*L
    def poly(P,w,nm):
        VV,TT,k=[],[],0
        for i in range(len(P)-1):
            d=P[i+1]-P[i]; l=np.linalg.norm(d)+1e-9; d/=l; x=np.cross(d,[.3,.5,.8]); x/=np.linalg.norm(x); y=np.cross(d,x); f=np.linspace(0,2*np.pi,9)[:-1]; e=lambda j:w*(.25+.75*np.sin(np.pi*np.clip((j+.35)/(len(P)-.3),0,1))**.5); c=[P[i]-d*w*.3,P[i+1]+d*w*.3]; V=np.concatenate([c[z]+e(i+z)*(np.cos(f)[:,None]*x+np.sin(f)[:,None]*y) for z in(0,1)]); T=[(j,(j+1)%8,8+(j+1)%8) for j in range(8)]+[(j,8+(j+1)%8,8+j) for j in range(8)]+[(0,j+1,j) for j in range(1,7)]+[(8,8+j,9+j) for j in range(1,7)]; VV.append(V); TT.append(A(T)+k); k+=16
        add(O,nm,np.concatenate(VV),np.concatenate(TT),hx(*col),mat)
    poly(P,w,n); i=int(r.integers(2,m-3)); d=(P[i]-P[i-1]); Q=[P[i]]; 
    for _ in range(3): Q.append(Q[-1]+(d/np.linalg.norm(d)*.6+out/(np.linalg.norm(out)+1e-9)*.6+r.normal(size=3)*[.7,.1,.7])*L*.10)
    poly(A(Q),w*.7,n+'b')
def ribbon(O,n,P,w,cols,mat,thin=.10,nu=420):
    """a flat band that swings round the body, wide in the middle, pointed at the ends"""
    P=A(P,'f8'); q=np.linspace(0,1,len(P)); k=np.sin(np.pi*np.clip(q,.004,.996))**.55; V,T,u,a,_=tube(P,[(w*z,w*thin*z+.15) for z in k],nu=nu,nv=36,ref=(0,.25,1)); g=.5+.5*np.sin(u*34+3*ST.noise(V,22.,3,2)); C=mix(cols[0],cols[1],g); C=mix(C,cols[2],.7*st(np.abs(np.cos(a)),.86,1.)); add(O,n,V,T,C,mat)
def screen(P,k=1.38): return [((x-195)*k,y,(497-p)*k) for x,p,y in P]
def swoosh(O,n,P,w,cols,mat,thick=.12,nu=420):
    """a ribbon drawn as in the picture: (picture x, picture y, depth), its flat side to the viewer"""
    from scipy.interpolate import make_interp_spline as sp
    P=A(screen(P),'f8'); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; P=sp(s_,P,k=3)(np.linspace(0,s_[-1],40)); q=np.linspace(0,1,40); z=np.sin(np.pi*np.clip(q,.003,.997))**.6*(1+.18*np.sin(q*15)); V,T,u,a,_=tube(P,[(w*thick*e+.12,w*e) for e in z],nu=nu,nv=40,ref=(0,-1,0)); g=.5+.5*np.sin(np.sin(a)*4.2+u*5+1.5*ST.noise(V,30.,3,2)); C=mix(cols[0],cols[1],g); C=mix(C,cols[2],.75*st(np.abs(np.sin(a)),.88,1.)); add(O,n,V,T,C,mat)
def helix(z0,z1,r0,r1,a0,turn,n=16,c=(0,0),sq=.62): t=np.linspace(0,1,n); an=np.radians(a0)+t*turn*2*np.pi; R=r0+(r1-r0)*t; return np.stack([c[0]+R*np.cos(an),c[1]+R*sq*np.sin(an),z0+(z1-z0)*t+7*np.sin(t*9)],1)
def grain(O,n,c,r_,seed,cols,mat,el=1.):
    r=np.random.default_rng(seed); t=np.linspace(0,np.pi,9)[:,None]; f=np.linspace(0,2*np.pi,13)[None]; d=np.stack([np.sin(t)*np.cos(f),np.sin(t)*np.sin(f),(np.cos(t)+0*f)*el],-1); V,T=F.grid_mesh(d*r_*(1+(.05 if mat=='water' else .25)*np.sin(3*d[...,:1]*4+seed))); from scipy.spatial.transform import Rotation as R; V=R.random(random_state=seed).apply(V)+c; T=F.orient(V,T,lambda m:m-c); add(O,n,V,T,mix(*cols[:2],np.full(len(V),r.uniform(0,1))),mat)
def shard(O,n,c,r_,seed,cols,mat):
    """a small flat-faced flake"""
    r=np.random.default_rng(seed); from scipy.spatial.transform import Rotation as R; P=A([(0,0,1.7),(0,0,-1.5),(.8,0,.1),(-.7,.1,-.1),(0,.45,.1),(.1,-.45,0)])*r.uniform(.8,1.2,(6,1)); P=R.random(random_state=seed).apply(P)*r_+c; T=A([(0,2,4),(0,4,3),(0,3,5),(0,5,2),(1,4,2),(1,3,4),(1,5,3),(1,2,5)]); V=P[T].reshape(-1,3); T=np.arange(24).reshape(8,3); T=F.orient(V,T,lambda m:m-c); k=np.repeat(r.uniform(0,1,8),3); add(O,n,V,T,mix(cols[0],cols[1],k),mat)
def hexpart(O,n,c,r_,seed,bolt):
    """a steel nut, or a bolt with a thread"""
    from scipy.spatial.transform import Rotation as R; import heavy_kit as H; q=R.random(random_state=seed); f=np.linspace(0,2*np.pi,97); hx_=lambda a:np.cos(np.pi/6)/np.cos((a+np.pi/6)%(np.pi/3)-np.pi/6); rows=[]
    if bolt: prof=[(0,0,1),(.9,0,1),(1.0,.10,1),(1.0,.62,1),(.9,.72,1),(.50,.72,0)]+[(.50+.07*(i%2),.75+i*.13,0) for i in range(17)]+[(.40,3.0,0),(0,3.0,0)]
    else: prof=[(.46,0,0),(.9,0,1),(1.,.10,1),(1.,.62,1),(.9,.72,1),(.46,.72,0),(.46,0,0)]
    pr=[]
    for i,(a,z,h) in enumerate(prof): pr+= [(a,z,h)]*2
    X=A([[((hx_(f) if h else 1)*a*np.cos(f)),((hx_(f) if h else 1)*a*np.sin(f)),0*f+z] for a,z,h in pr]).transpose(0,2,1); X=X-[0,0,1.2 if bolt else .36]; V,T=F.grid_mesh(q.apply(X.reshape(-1,3)).reshape(X.shape)*r_+c); N=F.normals(V,T); V,N,C=H.steel(V,N,T,'',.18); O[n]=dict(V=V,N=N,T=T,C=C,mat='metal'); 
    if (((V-V.mean(0))*N).sum(1)).mean()<0: O[n]['T']=T[:,::-1]; O[n]['N']=-N
def around(r,n,x=(120,215),z=(40,600),y=(-60,60)): s=np.where(r.random(n)<.5,-1,1); return np.stack([s*r.uniform(*x,n),r.uniform(*y,n),r.uniform(*z,n)],1)
def make(k,D):
    O={}; r=np.random.default_rng(len(k)*7)
    if k in('fire','shadow'): # long loose tongues that leave the hair
        h=pts(D,'Flame|Hood$|Hair_Core',4000,r); c=h[:,:3].mean(0); h=h[(h[:,2]>c[2]-60)&(h[:,1]>-40)&(h[:,3:]@A([-.5,.2,.7])>.1)]; cl=((hx(255,96,10),hx(255,160,24),hx(255,232,110)),'lava') if k=='fire' else ((hx(74,28,170),hx(140,70,250),hx(214,168,255)),'smoke')
        for i in range(26 if k=='fire' else 44): q=h[r.integers(len(h))]; L=r.uniform(50,105) if k=='fire' else r.uniform(60,150); tongue(O,f'FX_Hair_{i}',q[:3]-q[3:]*4,q[3:],L,L*(.15 if k=='fire' else .10),200+i,cl[0],cl[1],lean=(-.62,.1,.8),wav=.36 if k=='fire' else .5)
    if k=='fire':
        cols=(hx(255,96,10),hx(255,150,20),hx(255,222,92))
        for i,q in enumerate(pts(D,'(Arm|Palm|Finger)_.*',40,r)): L=r.uniform(34,84); tongue(O,f'FX_Flame_{i}',q[:3],q[3:],L,L*.19,i,cols,'lava')
        for i,q in enumerate(pts(D,'Leg_[RL]',26,r,(60,178))): L=r.uniform(20,46); tongue(O,f'FX_LegFlame_{i}',q[:3],q[3:],L,L*.17,50+i,cols,'lava')
        b=D['Ball']; v=b['V']; c=v.mean(0); w=v[(v[:,2]<c[2]+34)&(np.hypot(v[:,0]-c[0],(v[:,1]-c[1]).clip(None,0)*0)>42)]
        for i in range(22): p=w[r.integers(len(w))]; n=(p-c)/np.linalg.norm(p-c); L=r.uniform(26,58); tongue(O,f'FX_BallFlame_{i}',p,n,L,L*.17,90+i,cols,'lava',lean=(np.sign(n[0])*.75,.4,1))
        for i,c in enumerate(around(r,46)): shard(O,f'FX_Ember_{i}',c,r.uniform(1.6,4.6),i,(hx(255,90,8),hx(255,190,60)),'bolt')
    if k=='lightning':
        for j,(rx,n,L) in enumerate((('(Palm|Finger|Thumb).*_R',9,64),('(Palm|Finger|Thumb).*_L',8,58),('Arm_[RL]',8,60),('Leg_R',5,70),('Leg_L',5,70),('Puff',12,84))):
            a=pts(D,rx,900,r); a=a[~((a[:,1]<20)&(np.abs(a[:,0])<95)&(a[:,2]>400))] if 'Puff' in rx else a; a=a[(np.abs(a[:,0])>42)|(a[:,2]>300)][:400]
            for i in range(n): p=a[i]; d=np.linalg.norm(a[:,:3]-p[:3],axis=1); c=np.flatnonzero((d>L*.95)&(d<L*2.2)&(a[:,3:]@p[3:]>.0)); q=a[c[0]] if len(c) else a[i+n]; o=(p[3:]+q[3:])*.5; arc(O,f'FX_Arc_{j}_{i}',p[:3]+p[3:]*1.2,q[:3]+q[3:]*1.2,o*L*r.uniform(.30,.80),j*40+i,w=r.uniform(1.3,2.5))
        for i,q in enumerate([q for q in pts(D,'Puff.*|Palm_[RL]|Leg_[RL]',60,r) if not(q[1]<20 and abs(q[0])<95 and q[2]>400)][:18]): arc(O,f'FX_Free_{i}',q[:3],q[:3]+q[3:]*r.uniform(40,95)+A([0,0,r.uniform(-20,40)]),r.normal(size=3)*14,900+i,w=2.)
    if k=='water':
        for i,c in enumerate(around(r,20,x=(110,190),z=(60,520))): grain(O,f'FX_Drop_{i}',c,r.uniform(2.5,8.),i,(hx(40,176,240),hx(150,236,255)),'water',1.25)
    if k=='wind':
        cl=(hx(110,230,214),hx(176,250,234),hx(240,255,250))
        for i,(P,w) in enumerate(((((150,60,40),(110,48,30),(84,72,20),(98,92,10)),10),(((160,44,50),(120,22,40),(88,30,30),(76,52,20)),9),(((150,86,40),(112,92,30),(92,116,20),(66,112,14)),9),(((230,50,50),(262,34,40),(286,52,30),(272,70,20)),8),(((250,90,40),(284,92,30),(304,112,20),(288,128,10)),8),(((190,36,60),(168,12,50),(136,14,40),(128,32,30)),9))): swoosh(O,f'FX_Curl_{i}',P,w,cl,'air',.55,200)
        cols=(hx(96,232,196),hx(172,250,226),hx(232,255,248)); swoosh(O,'FX_Ribbon_1',[(36,84,-10),(34,112,-16),(62,146,-10),(118,170,10),(170,176,20)],15,cols,'air'); swoosh(O,'FX_Ribbon_2',[(214,184,-62),(268,186,-60),(330,206,-50),(358,246,-20),(330,286,40),(262,310,90),(170,316,100),(122,300,90)],17,cols,'air'); swoosh(O,'FX_Ribbon_3',[(74,284,20),(38,318,-30),(44,358,-60),(104,384,20),(196,392,90),(292,380,80),(338,346,40)],12,cols,'air'); swoosh(O,'FX_Ribbon_4',[(262,284,90),(322,312,60),(350,362,0),(330,408,-30),(276,440,-40)],12,cols,'air')
        import hair_kit as K
        for i,c in enumerate(((-196,-20,520),(170,-30,430),(176,-50,270),(-150,-60,250),(-176,-50,170))): a=r.uniform(0,6); O[f'FX_Leaf_{i}']=K.leaf(c,(np.cos(a),-.2,np.sin(a)),(-.4*np.sin(a),-1,.4),r.uniform(26,40),9.,i,.1)
    if k=='sand':
        cols=(hx(196,132,44),hx(240,190,96),hx(255,226,150)); s=(hx(206,140,46),hx(250,204,112)); swoosh(O,'FX_Swirl_1',[(96,322,40),(66,346,-20),(72,384,-70),(140,408,-84),(216,424,-76),(266,428,-40),(276,408,30),(236,388,80)],11,cols,'sand',.3); swoosh(O,'FX_Swirl_2',[(236,246,90),(292,254,70),(330,278,30),(312,304,0),(262,316,20)],9,cols,'sand',.3); swoosh(O,'FX_Swirl_3',[(122,104,20),(78,108,0),(62,128,-20),(84,146,-30),(122,152,-10)],11,cols,'sand',.35)
        for i,c in enumerate(around(r,120,x=(70,205),z=(20,560))): grain(O,f'FX_Grain_{i}',c,abs(r.normal())*2.2+1.,i,s,'sand')
        h=pts(D,'(Palm|Finger).*_R',90,r); 
        for i,q in enumerate(h): grain(O,f'FX_Fall_{i}',q[:3]+[r.normal()*4,r.normal()*4,-10-abs(r.normal())*52],r.uniform(.9,3.),300+i,s,'sand')
    if k=='shadow':
        cols=(hx(44,14,96),hx(112,48,230),hx(196,140,255))
        for i,q in enumerate(pts(D,'(Arm|Palm|Finger)_.*',46,r)): L=r.uniform(50,130); tongue(O,f'FX_Smoke_{i}',q[:3],q[3:],L,L*.085,i,cols,'smoke',lean=(np.sign(q[0])*.45,.1,1),wav=.42)
        for i,q in enumerate(pts(D,'Leg_[RL]',26,r,(60,178))): L=r.uniform(36,84); tongue(O,f'FX_LegSmoke_{i}',q[:3],q[3:],L,L*.10,70+i,cols,'smoke',wav=.42)
        for i,c in enumerate(around(r,26)): shard(O,f'FX_Spark_{i}',c,r.uniform(1.2,3.),i,(hx(130,60,255),hx(210,160,255)),'bolt')
    if k=='iron':
        for i,(x,y,z,b,s) in enumerate(((-150,0,520,1,11),(-196,0,470,1,10),(-120,20,560,0,9),(-206,-20,392,0,9),(-196,-30,190,0,10),(-204,0,110,0,9),(150,20,500,0,11),(186,0,430,1,10),(200,-10,360,1,9),(196,-20,270,0,10),(190,-20,170,1,9),(206,0,90,0,9),(-214,10,280,1,8))): hexpart(O,f'FX_{"Bolt" if b else "Nut"}_{i}',A([x,y,z],'f8'),s*1.15,i+3,b)
    if k=='tree':
        import hair_kit as K
        for i,c in enumerate(around(r,15,x=(125,205),z=(50,480))): a=r.uniform(0,6); O[f'FX_Leaf_{i}']=K.leaf(c,(np.cos(a),-.2,np.sin(a)),(-.4*np.sin(a),-1,.4),r.uniform(20,34),r.uniform(7,11),i,.1)
    if k in('ice','stone'):
        c_=(hx(40,140,240),hx(190,234,255)) if k=='ice' else (hx(96,106,132),hx(190,202,226))
        for i,c in enumerate(around(r,34 if k=='ice' else 18)): shard(O,f'FX_Shard_{i}',c,r.uniform(1.6,6.5),i,c_,'ice' if k=='ice' else 'rock')
    return O
