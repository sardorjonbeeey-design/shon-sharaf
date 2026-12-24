"""What makes each slim footballer himself: painted skin, hair and extras. Shape, hands, kit, boots and face outlines are shared (hero2.py, face.py)."""
from body2 import *
HC=np.array([0,5.12,-.16]); nz=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def edges(p,q,L,w):
    """0..1 near the painted borders of the cells"""
    V,F,ang=L; T=V[F]; k=np.zeros(len(p))
    for i in range(3): A,B_=T[q,i],T[q,(i+1)%3]; e=B_-A; u=np.clip(((p-A)*e).sum(1)/((e*e).sum(1)+1e-12),0,1); d=np.linalg.norm(p-A-u[:,None]*e,axis=1); k=np.maximum(k,np.clip(1-d/w,0,1))
    return k
ridge=lambda p,s,o,w:np.clip(1-np.abs(fbm(p,s,o)-.5)/w,0,1)
warp=lambda p,s,a,o=0:p+a*np.stack([fbm(p,s,o),fbm(p,s,o+3),fbm(p,s,o+9)],1)-a/2
mix=lambda c,to,k:c+(np.array(to,'f8')-c)*np.asarray(k)[:,None]
def cells(p,size,seed=1,stretch=(1,.62,1),wob=.30):
    """soft organic cells (lava, scales): random number of the cell and closeness 0..1 to its border"""
    g=np.random.default_rng(seed); w=warp(p*np.array(stretch),2.2/size*.35,wob*size*2); lo,hi=np.array([-3.2,-.8,-3.2]),np.array([3.2,8.,3.2]); n=np.ceil((hi-lo)/size).astype(int); G3=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3); P=lo+(G3+g.uniform(.08,.92,G3.shape))*size; d,k=cKDTree(P).query(w,k=2,workers=2); return g.random(len(P))[k[:,0]],1-np.clip((d[:,1]-d[:,0])/(size*.5),0,1)
def fire(p,q,L,seed=1,deep=0.):
    u=nz(p-HC); hr=np.where(p[:,1]>4.15,np.maximum(st(5.22,5.62,p[:,1]+.10*np.abs(p[:,0])+.25*(fbm(p,3.)-.5)),st(.62,.85,np.abs(p[:,0]))*st(.4,.0,p[:,2])),0); a,e=cells(p,.25,5); t=.36+.22*a+.55*(fbm(p,2.6)-.5)+.30*e**2.-.40*hr-deep; c=lerp(np.clip(t,0,1),[(0,(200,34,0)),(.25,(232,70,0)),(.5,(252,116,0)),(.75,(255,152,8)),(1,(255,186,28))]); return mix(c,(255,216,70),.30*np.clip((e-.84)/.16,0,1)**1.3)
def zigzag(g,a,h,da,dh,n,br=.45,w=1.):
    """one branching bolt in a flat plane: pieces (x0,y0,x1,y1,width)"""
    L=[]; 
    for i in range(n):
        q=(a+da*g.uniform(.4,1.)*(1 if i%2 else -1)+g.uniform(-.3,.3)*da,h+dh*g.uniform(.6,1.4)); L.append((a,h,*q,w*(1-.6*i/n)))
        if g.random()<br and i<n-1:
            b=q; sg=g.choice([-1,1])
            for m in range(int(g.integers(1,4))): c=(b[0]+sg*da*g.uniform(.3,1.1)*(1 if m%2==0 else -.4),b[1]+dh*g.uniform(.4,.9)); L.append((*b,*c,w*.55*(1-.25*m))); b=c
        a,h=q
    return L
def seg_d(X,L,wrap=0.):
    """distance to the bolt, already divided by its width"""
    d=np.full(len(X),9.)
    for x0,y0,x1,y1,w in L:
        A=np.array([x0,y0]); e=np.array([x1,y1])-A; r=X-A
        if wrap: r=r.copy(); r[:,0]=(r[:,0]+wrap/2)%wrap-wrap/2
        t=np.clip(r@e/(e@e),0,1); d=np.minimum(d,np.linalg.norm(r-t[:,None]*e,axis=1)/w)
    return d
def bolts_on(p):
    """0..1 lightning drawn round the forearm and the shin; 1 = bright core, soft light beside it"""
    q=p.copy(); q[:,0]=-np.abs(p[:,0]); d=np.full(len(p),9.)
    for a,b,rad,sd,lo,hi in((R['elb'],R['wri'],.27,4,-.42,.86),(R['knee'],R['ank'],.30,9,-.22,.92)):
        ax=nz(b-a); l=np.linalg.norm(b-a); x=nz(np.cross(ax,[0,0,1.])); z=np.cross(x,ax); r=q-a; h=r@ax; an=np.arctan2(r@z,r@x)*rad; ok=(h>lo*l-.1)&(h<hi*l+.1)&(np.linalg.norm(r-h[:,None]*ax,axis=1)<.62)
        g=np.random.default_rng(sd); W_=2*np.pi*rad; L=[]
        for k in range(4): L+=zigzag(g,W_*(k+.3)/4,lo*l+.03*k,.11,(hi-lo)*l/7,7,.55)
        if ok.any(): d[ok]=np.minimum(d[ok],seg_d(np.stack([an[ok],h[ok]],1),L,W_))
    return d
def bolts_head(p):
    """thin bolts that run down the cloud from the two big ones"""
    u=nz(p-HC); X=np.stack([np.arctan2(np.abs(u[:,0]),u[:,2]+1e-9),np.arcsin(np.clip(u[:,1],-1,1))],1); g=np.random.default_rng(21); L=[]
    for a,n,s_ in((.98,4,.75),(1.55,6,.8),(2.35,5,.7)): L+=zigzag(g,a,.72,.10,-.17,n,.6,s_)
    return seg_d(X,L)
def lightning(p,q,L,seed=1,deep=0.):
    t=.5+.95*(fbm(p,2.4,seed)-.5)+.40*(fbm(p,7.,seed+3)-.5)+.10*(noise(p,18)-.5)-deep; c=lerp(np.clip(t,0,1),[(0,(38,28,102)),(.45,(66,55,152)),(1,(106,95,198))])
    d=np.where(p[:,1]<4.05,bolts_on(p),bolts_head(p)*1.15 if deep==-.001 else 9.) ; return mix(mix(c,(226,140,40),.55*np.exp(-(d/.030)**1.3)),(255,226,52),st(.016,.009,d))
def water(p,q,L,seed=1,deep=0.):
    w=warp(p*[1,.55,1],1.8,.6); t=.46+1.0*(fbm(w,1.9,seed)-.5)-deep; c=lerp(np.clip(t,0,1),[(0,(0,110,226)),(.45,(6,160,246)),(1,(66,208,255))]); return mix(c,(190,244,255),.6*ridge(w,2.6,5,.022)+.22*ridge(w,2.6,5,.09))
def wind(p,q,L,seed=1,deep=0.):
    w=warp(p,1.6,.7); s=.5+.5*np.sin((w[:,1]*3.2+w[:,0]*2.+w[:,2]*1.4)*3.); t=.40+.42*s+.4*(fbm(w,2.2)-.5)-deep; c=lerp(np.clip(t,0,1),[(0,(40,170,166)),(.5,(84,208,196)),(1,(158,238,222))]); return mix(c,(236,255,250),.35*np.clip((s-.82)/.18,0,1))
def sand(p,q,L,seed=1,deep=0.):
    t=.5+.8*(fbm(p,3.0,seed)-.5)+.55*(noise(p,26)-.5)+.35*(noise(p,60,4)-.5)-deep; c=lerp(np.clip(t,0,1),[(0,(206,138,44)),(.5,(242,184,84)),(1,(255,222,140))])
    b=(p[:,1]+.10*p[:,0]+.05*np.sin(p[:,2]*5))*5.; k=np.clip(1-np.abs(b-np.round(b))/.10,0,1)*st(1.95,1.8,p[:,1])*st(.7,.8,p[:,1]); return mix(c,(140,78,14),.55*k)
def shadow(p,q,L,seed=1,deep=0.):
    w=warp(p*[1,.6,1],2.,.5); t=.32+.9*(fbm(w,2.2,seed)-.5)-deep; c=lerp(np.clip(t,0,1),[(0,(12,4,44)),(.5,(40,14,120)),(1,(84,40,200))]); return mix(c,(136,74,250),.7*ridge(w,2.3,7,.035)+.25*ridge(w,2.3,7,.12))
def tree(p,q,L,seed=1,deep=0.):
    w=warp(p,3.,.10); r=w*[1,.22,1]; t=.5+.95*(fbm(r,4.2,seed)-.5)+.25*(noise(w*[1,.3,1],22)-.5)-deep; c=lerp(np.clip(t,0,1),[(0,(122,76,38)),(.5,(178,118,66)),(1,(220,164,102))]); return mix(c,(84,46,20),.7*ridge(r,3.6,3,.016))
G_=dict
SKINS=dict(
 fire=G_(num='7',fn=fire,mouth='beam',iris=[(176,46,0),(255,176,20)],brow=(.030,.012,.008),line=(.10,.018,.004),pupil=(.045,.008,.002),glint=(1.,.86,.55),rim=(1.,.62,.10),shade=(236,214,204),rough=.8,glow=.60,wave=1),
 lightning=G_(num='11',fn=lightning,iris=[(244,176,0),(255,240,40)],brow=(.020,.010,.05),line=(.022,.010,.06),pupil=(.03,.012,.05),glint=(1,1,.8),rim=(.11,.055,.32),shade=(206,204,232),rough=.85,glow=.12,mouth='open',headk=(1.15,.07),fist=1.30,eye=(.300,.140,.186)),
 water=G_(num='8',fn=water,iris=[(0,84,190),(40,200,255)],brow=(.006,.035,.20),line=(.004,.07,.34),pupil=(.004,.025,.15),glint=(.8,.97,1.),rim=(.36,.84,1.),shade=(176,222,250),rough=.10,glow=.30,wave=1),
 wind=G_(num='9',fn=wind,iris=[(0,120,70),(70,226,150)],brow=(.02,.20,.20),line=(.012,.10,.11),pupil=(.004,.05,.035),glint=(.9,1,.95),rim=(.30,.80,.70),shade=(186,234,228),rough=.6,glow=.12,mouth='smile',wink=1,wave=1),
 sand=G_(num='6',fn=sand,iris=[(190,84,0),(255,190,30)],brow=(.10,.040,.010),line=(.14,.055,.012),pupil=(.06,.02,.004),glint=(1,.95,.8),rim=(.80,.47,.13),shade=(236,220,200),rough=.95,glow=.10),
 shadow=G_(num='13',fn=shadow,iris=[(0,0,0),(0,0,0)],brow=(0,0,0),line=(.004,.001,.02),pupil=(0,0,0),glint=(1,1,1),rim=(.2,.06,.6),shade=(220,200,255),rough=.6,glow=.42,mouth='grin',void=1,wave=1),
 tree=G_(num='4',fn=tree,iris=[(6,92,14),(90,206,50)],brow=(.030,.014,.006),line=(.045,.018,.006),pupil=(.004,.03,.006),glint=(1,1,.95),rim=(.20,.095,.038),shade=(220,222,206),rough=.85,glow=.08,mouth='line'))
# ---- locks: a flat tapered tongue swept along a curve; u = along, v = across (one strip of a shared picture)
def lock(P,w,th,prof,nr=22,ns=12,k=0,nk=4,c=HC,out=None):
    from scipy.interpolate import CubicSpline
    P=np.array(P,'f8'); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L/=L[-1]; t=np.linspace(0,1,nr); f=CubicSpline(L,P); C=f(t); T=nz(f(t,1)); N=C-c if out is None else np.tile(out,(nr,1)); N=nz(N-(N*T).sum(1)[:,None]*T); X=np.cross(T,N); a=np.linspace(0,2*np.pi,ns,endpoint=False); r=np.interp(t,[x for x,_ in prof],[y for _,y in prof]); 
    v=C[:,None]+(np.cos(a)*r[:,None]*w)[...,None]*X[:,None]+(np.sin(a)*r[:,None]*th)[...,None]*N[:,None]; uv=np.stack(np.broadcast_arrays(np.clip(t,.004,.996)[:,None],(k+.5+.48*np.cos(a))/nk),-1).reshape(-1,2); i=np.arange(nr*ns).reshape(nr,ns); j=np.roll(i,-1,1); F=np.concatenate([np.stack([i[:-1],j[:-1],i[1:]],-1).reshape(-1,3),np.stack([j[:-1],j[1:],i[1:]],-1).reshape(-1,3),np.stack([np.full(ns-2,i[0,0]),i[0,2:],i[0,1:-1]],1)]); m=M(v.reshape(-1,3),F)
    if m.tm().volume<0: m.f=m.f[:,::-1]
    m.uv=uv; return m
def bundle(L): o=np.cumsum([0]+[len(m.v) for m in L]); q=M(np.concatenate([m.v for m in L]),np.concatenate([m.f+a for m,a in zip(L,o)])); q.uv=np.concatenate([m.uv for m in L]); return q
def strip(fn,nk=4,W_=512,H_=96):
    """picture of nk different locks: fn(t along, e = 0 middle..1 edge, x across, k) -> colour"""
    t,x=np.meshgrid((np.arange(W_)+.5)/W_,(np.arange(H_)+.5)/H_*2-1); return Image.fromarray(np.concatenate([fn(t.ravel(),np.abs(x.ravel())/.96,x.ravel(),k).reshape(H_,W_,3) for k in range(nk)]).clip(0,255).astype('u1'))
sp=lambda t,x,k,a=3.,b=1.:np.stack([t*a+k*7.3,x*b+k*3.1,np.full_like(t,k*2.7)],1)
def flame(ramp,edge,ew=.80,a=.55):
    def fn(t,e,x,k): q=warp(sp(t,x,k,2.6,1.1),1.6,.5); s=.12+.42*t+a*np.clip(e,0,1)**2.6*(.55+.45*t)+.75*(fbm(q*[1,1.6,1],1.6)-.5); c=lerp(np.clip(s,0,1),ramp); c=mix(c,edge,.75*ridge(q,1.5,4,.03)*(1-t*.5)); return mix(c,edge,np.clip((e-ew)/(1-ew),0,1)**.8*.9)
    return fn
FL=[(0,.04),(.07,.45),(.16,.82),(.30,1.),(.52,.80),(.72,.50),(.88,.22),(1,.015)]
def roots(n,face,seed=3):
    """even directions over the skull, the face left free"""
    i=np.arange(n)+.5; y=1-2*i/n; a=np.pi*(1+5**.5)*i; r=np.sqrt(1-y*y); d=np.stack([np.cos(a)*r,y,np.sin(a)*r],1); return d[[not face(*q) for q in d]]
def onskull(S,d):
    D=np.load(S+'/skull_ice.npz')['v']-HC; u=nz(D); i=cKDTree(u).query(d)[1]; return HC+D[i]
face_=lambda x,y,z:(z>.05 and y<.50+.10*abs(x)-.0 and abs(x)<.93-.1*(y>.2)) or y<-.80
def tongues(S,n,seed,flow,size,k0=0,root=None):
    """flame-like hair over the whole head. flow(d) -> direction, size(d) -> (length, width)"""
    g=np.random.default_rng(seed); L=[]
    for d in roots(n,face_):
        o=root(d) if root else onskull(S,d)-d*.10; f=nz(flow(d)); l,w=size(d); l*=g.uniform(.82,1.22); sd=nz(np.cross(f,d)+1e-6); a=g.choice([-1,1])*g.uniform(.10,.17)*l; up=np.array([0,1.,0]); P=[o,o+f*l*.30+d*.13+sd*a*.8,o+f*l*.62+d*.10-sd*a*.7,o+f*l*.86+up*.05*l-sd*a*.2,o+f*l+up*.16*l+sd*a*.9]; L.append(lock(P,w,w*.36,FL,k=int(g.integers(4))))
    return L
def split3(L):
    """front / top / back / sides as separate objects"""
    P={}
    for m in L: c=m.v[:12].mean(0)-HC; k='Front' if c[2]>.25 and c[1]>.2 else 'Top' if c[1]>.62 else 'Back' if c[2]<-.35 else ('Side_R' if c[0]<0 else 'Side_L'); P.setdefault('Hair_'+k,[]).append(m)
    return {k:bundle(v) for k,v in P.items()}
one=lambda m,b:W(m,**{b:1.})
def put(G,add,parts,tex,rough,glow,bone='head',mat='Hair'):
    mt=G.material(mat,tex=G.image(tex),rough=rough,glow=glow)
    for k,m in parts.items(): add(k,m,mt,one(m,bone),m.uv)
back=np.array([0,0,-1.]); up=np.array([0,1.,0])
FIRE=flame([(0,(226,56,0)),(.20,(250,104,0)),(.40,(255,146,4)),(.62,(255,184,20)),(1,(255,212,54))],(255,232,104),ew=.80,a=.40)
VIOL=flame([(0,(26,6,86)),(.30,(58,20,160)),(.55,(96,42,226)),(.80,(134,78,252)),(1,(176,124,255))],(178,126,255),a=.42)
def limb_tongues(add,G,tex,rough,glow,s=1.,seed=5):
    """small flames that grow out of forearms and shins"""
    g=np.random.default_rng(seed); mt=G.material('Limb_Flames',tex=G.image(tex),rough=rough,glow=glow)
    for a,b,bn,rad,nm,n in((R['elb'],R['wri'],'fore',.235,'Flame_Arm',7),(R['knee'],R['ank'],'shin',.27,'Flame_Leg',8)):
        L=[]; ax=nz(b-a)
        for i in range(n):
            t=.10+.85*(i+.5)/n; h=2.4*i+g.uniform(-.4,.4); x=nz(np.cross(ax,[0,0,1.])); o=x*np.cos(h)+np.cross(ax,x)*np.sin(h); c=a+(b-a)*t; l=s*g.uniform(.34,.56); w=l*.30; f=nz(up*.85+o*.55); q=c+o*rad*.78; sd=nz(np.cross(f,o)); e=g.choice([-1,1])*.12*l; L.append(lock([q-up*.10,q+f*l*.4+o*.03+sd*e,q+f*l*.75-sd*e,q+f*l+up*.06+sd*e*.6],w,w*.42,FL,nr=14,ns=10,k=int(g.integers(4)),c=c))
        m=bundle(L); [add(nm+'_'+k,z,mt,one(z,bn+k),z.uv) for k,z in(('R',m),('L',mirror(m)))]
def shell(S,grow):
    """a full head of hair as one volume: grow(u) = how far it stands off the skull in direction u, sweep = shift of that point"""
    V=np.load(S+'/skull_ice.npz')['v']; D=V-HC; r=np.linalg.norm(D,axis=1); T=cKDTree(D/r[:,None]); 
    def f(u): u=np.atleast_2d(u); d,i=T.query(u,k=6,workers=2); w=1/(d+1e-3); a,b=grow(u); return HC+u*((r[i]*w).sum(1)/w.sum(1)+a)[:,None]+b
    return f
def swept(f,n,face,seed,flow,size,prof,lift=(.0,.06),amp=.075,leave=.55,flick=(1.6,.9),nr=44,ns=16,thick=.34):
    """long S-shaped flames: each lies on the volume f, follows the flow, then leaves it and curls at the tip"""
    g=np.random.default_rng(seed); L=[]; N=22
    for d in roots(n,face):
        l,w=size(d); l*=g.uniform(.85,1.18); w*=g.uniform(.88,1.12); sd=g.choice([-1,1]); ph=g.uniform(-.5,.5); u=d; q=f(u)[0]; C=[]; U=[]; X=[]; T=None
        for i in range(N+1):
            t=i/N; h=lift[0]+(lift[1]-lift[0])*t; C.append(q+u*h); U.append(u); a=flow(u); a=nz(a-u*(a@u))
            if t<leave: T=a; X.append(np.cross(a,u)); q=f(nz(q+a*l/N-HC))[0]; T=nz(q+0*q-C[-1]+u*h)
            else: T=nz(T+(u*flick[0]+up*flick[1])/N*2.2); X.append(X[-1]); q=q+T*l/N
            u=nz(q-HC)
        t=np.linspace(0,1,N+1); o=sd*amp*l*np.sin(2*np.pi*t*1.05+ph)*(.55+1.0*t)-sd*amp*l*np.sin(ph)*.55
        P=np.array(C)+np.array(X)*o[:,None]; L.append(lock(P,w,w*thick,prof,nr=nr,ns=ns,k=int(g.integers(4))))
    return L
def hair_fire(S,G,add):
    hair=lambda u:st(-.10,.50,np.maximum(np.maximum(u[:,1]-.46-.05*np.abs(u[:,0]),np.abs(u[:,0])-.80),.02-u[:,2]))
    def grow(u): h=hair(u); y=np.clip(u[:,1],0,1); b=np.clip(-u[:,2],0,1); return -.03+h*(.06+.20*y+.24*np.clip(u[:,1],0,1)**3*np.clip(1-1.5*np.abs(u[:,0]),0,1)+.40*b*(.75+.25*y)+.14*np.abs(u[:,0])),np.stack([0*y,h*(.12*y+.06*b),-h*.14*y],1)
    f0=shell(S,grow); s=trimesh.creation.icosphere(6); m=M(f0(np.asarray(s.vertices)),s.faces); m.smooth(14); u=unwrap(m); T_=cKDTree(nz(m.v-HC)); R_=np.linalg.norm(m.v-HC,axis=1)
    def f(u): d,i=T_.query(np.atleast_2d(u),k=6); w=1/(d+1e-3); u=np.atleast_2d(u); return HC+u*((R_[i]*w).sum(1)/w.sum(1))[:,None]
    add('Hair_Base',u,G.material('Hair_Base',tex=G.image(paint(u,2048,lambda p,n,z:fire(p,None,None,1,-.04))),rough=.8,glow=.60),one(u,'head'),u.uv)
    fc=lambda x,y,z:(z>.02 and y<.46+.10*abs(x) and abs(x)<.80) or y<-.86
    flow=lambda u:up*(.86-.2*max(u[1],0))+back*(.78+.30*max(u[1],0))+np.array([u[0]*.45*(u[1]<.3),0,0]); size=lambda d:(1.42+.22*max(d[1],0)+.08*max(-d[2],0)-.50*max(-d[1],0),.235+.05*max(d[1],0)-.07*max(-d[1],0))
    pf=[(0,.02),(.07,.30),(.18,.74),(.32,1.),(.48,.96),(.62,.78),(.75,.55),(.87,.33),(.95,.16),(1,.02)]
    A=swept(f,40,fc,4,flow,size,pf,lift=(-.03,.05),amp=.095,leave=.72,flick=(1.2,.5),thick=.26)+swept(f,30,fc,9,flow,lambda d:tuple(np.array(size(d))*[.66,.60]),pf,lift=(-.03,.04),amp=.11,leave=.70,flick=(1.6,.5),thick=.28)
    # the bold flames that draw the outline: crown and sides face the front, the ridge down the back faces the side
    g=np.random.default_rng(2); hp=[(0,.55),(.12,.86),(.28,1.),(.44,.90),(.60,.66),(.75,.42),(.88,.23),(.96,.11),(1,.02)]
    def hero(u,d,l,w,out,sd):
        u=nz(np.array(u,'f8')); d=nz(np.array(d,'f8')); o=np.array(out,'f8'); x=np.cross(d,o)*sd; p=f(u)[0]-u*.16; t=np.linspace(0,1,9); P=p+d*(l*t)[:,None]+x*(l*.15*np.sin(2*np.pi*t*.98-.25)*(.45+.95*t))[:,None]; A.append(lock(P,w,w*.42,hp,nr=40,ns=16,k=int(g.integers(4)),out=o))
    Z=[0,0,1.]
    for x,z,l,w,sd in((0,.12,1.02,.27,1),(-.34,.16,.80,.22,1),(.36,.10,.84,.23,-1),(-.66,.0,.72,.20,1),(.68,-.04,.70,.20,-1),(.14,-.42,.92,.24,-1),(-.20,-.55,.86,.24,1)): hero((x,1,z),(x*.75,1,-.18),l,w,[.55*sd,0,.85],sd)
    for k,(y,z,l,w) in enumerate(((.56,.02,.92,.24),(.22,-.05,.94,.24),(-.10,-.02,.84,.21),(-.38,-.08,.70,.17),(-.60,-.12,.52,.13))):
        for sg in(-1,1): hero((sg,y+.05*sg,z+.22*((k%2)*2-1)+.10),(sg*.74,.62,-.50),l*g.uniform(1.0,1.16),w*1.08,[sg*.80,0,.62],-sg)
    for a,y,l,w in((.35,1.0,.92,.25),(.95,.72,.86,.23),(.18,.55,.95,.25),(.70,.34,.92,.24),(1.05,.12,.84,.22),(.32,.10,.88,.23),(.72,-.16,.78,.20),(.20,-.34,.66,.18),(1.0,-.34,.64,.17),(.55,-.58,.50,.14)):
        for sg in(-1,1): b=a+.10*sg; c,q=np.cos(b),np.sin(b); hero((sg*q,y+.07*sg,-c),(sg*q*.42,.66,-.40-.45*c),l*g.uniform(.9,1.12),w,[sg*(q+.35),0,-c],sg)
    t=strip(FIRE); put(G,add,split3(A),t,.8,.66); limb_tongues(add,G,t,.8,.66,1.15)
def hood():
    """a cloak hood: egg shape with a pointed opening for the face"""
    s=trimesh.creation.icosphere(6); u=np.asarray(s.vertices); r=np.array([1.10,1.16,1.14]); v=HC+[0,.06,-.10]+u*r; v[:,2]+=.10*st(.2,1,u[:,2]); v[:,1]+=.16*st(.6,1,u[:,1]); m=M(v,s.faces); return m
def hair_shadow(S,G,add):
    from face import arc,ribbon,field
    O=np.r_[arc([(0,5.74),(.30,5.58),(.60,5.28),(.76,4.92),(.70,4.55),(.44,4.26),(0,4.14)],40)[:-1],arc([(0,4.14),(-.44,4.26),(-.70,4.55),(-.76,4.92),(-.60,5.28),(-.30,5.58),(0,5.74)],40)[:-1]]
    m=hood(); f=np.where(m.v[:,2]>0,poly(m.v[:,:2],O),1.); z=field(m.v,1); m=cut(m,-f)[0]; u=unwrap(m); im=paint(u,1024,lambda p,n,q:shadow(p,None,None,3,-.18)); im=im; add('Hood',u,G.material('Hood',tex=G.image(im),rough=.6,glow=.5,double=True),one(u,'head'),u.uv); r=ribbon(O[::2],z,.035,.0,.05); add('Hood_Edge',r,G.material('Hood_Edge',(.18,.06,.72),.5,glow=.5),one(r,'head'))
    f=lambda d:.40*d+up*(.85+.2*max(d[1],0))+back*(.45-.2*max(d[1],0)); z=lambda d:(.80+.42*max(d[1],0)-.12*max(-d[1],0),.22); g=[]
    f=lambda d:(.40+.45*(d[1]<.25))*d+up*(.85+.2*max(d[1],0))+back*(.45-.2*max(d[1],0)); g=tongues(S,104,8,f,lambda d:(.74+.46*max(d[1],0)-.10*max(-d[1],0),.25),root=lambda d:HC+[0,.06,-.10]+d*np.array([1.03,1.09,1.07]))
    t=strip(VIOL); put(G,add,split3(g),t,.6,.55); limb_tongues(add,G,t,.6,.5,.8,9)
def hair_wind(S,G,add):
    g=np.random.default_rng(6); L=[]; pf=[(0,.04),(.08,.5),(.22,1.),(.42,.92),(.62,.62),(.82,.34),(1,.03)]
    def fn(t,e,x,k): s=.5+.5*np.sin(x*8+t*5+k+2*fbm(sp(t,x,k,2,.8),1.5)); c=lerp(np.clip(.18+.40*t+.40*s*(.4+.6*e),0,1),[(0,(24,140,142)),(.4,(70,196,186)),(.75,(130,232,216)),(1,(206,252,242))]); return mix(c,(238,255,252),np.clip((e-.8)/.2,0,1)*.7)
    for d in roots(74,face_):
        o=onskull(S,d)-d*.08; f=nz(.62*d+up*(.45+.3*max(d[1],0))+back*.45); l=(.86+.26*max(d[1],0)-.18*max(-d[1],0))*g.uniform(.85,1.2); s=g.choice([-1,1]); sd=nz(np.cross(f,d)+1e-6)*s; w=.25*l+.02; r=.20*l; c=o+f*l*.78+sd*r*.2; P=[o,o+f*l*.32+d*.10-sd*.16*l,o+f*l*.60+d*.10-sd*.10*l]+[c+f*r*np.sin(a)-sd*r*np.cos(a)*(1-a/12) for a in(.9,1.9,2.9,3.8)]; L.append(lock(P,w,w*.50,pf,nr=30,k=int(g.integers(4))))
    put(G,add,split3(L),strip(fn),.6,.14)
    # scarf: a soft ring round the collar and a tail down the back
    t=np.linspace(0,2*np.pi,60); mt=G.material('Scarf',tex=G.image(strip(fn)),rough=.7,glow=.10); a=[lock(np.stack([.56*np.cos(t)*k,4.16+h+.05*np.sin(2*t)-.06*np.sin(t),-.04+.50*np.sin(t)*k],1),.13,.10,[(0,1),(1,1)],nr=90,ns=14,k=i,c=np.array([0,4.16+h,-.04])) for i,(h,k) in enumerate(((0,1.02),(.12,.90)))]; m=bundle(a); add('Scarf',m,mt,W(m,chest=.6,head=.4),m.uv)
    m=lock([(.10,4.18,-.55),(.16,3.92,-.80),(.10,3.55,-.86),(.20,3.12,-.98)],.24,.05,[(0,.6),(.2,.9),(.8,1.1),(.97,1.),(1,.7)],nr=30,k=2,out=back); add('Scarf_Tail',m,mt,one(m,'chest'),m.uv)
def balls(C,r,k=.10):
    C=np.array(C); r=np.array(r)
    def f(p): d=np.linalg.norm(p[:,None]-C[None],axis=2)-r; return -k*np.log(np.exp(-np.clip(d,-1,1.5)/k).sum(1)+1e-30)
    return f
def blob(C,r,k,res,pad=.12):
    from kit import surface
    C=np.array(C); r=np.array(r); f=balls(C,r,k); F=lambda p:np.concatenate([f(p[i:i+60000]) for i in range(0,len(p),60000)]); return surface(F,tuple((C-r[:,None]).min(0)-pad),tuple((C+r[:,None]).max(0)+pad),res)
def hair_water(S,G,add):
    g=np.random.default_rng(12); L=[]; pf=[(0,.03),(.08,.45),(.22,1.),(.5,.95),(.75,.62),(.92,.28),(1,.03)]
    def fn(t,e,x,k): s=.5+.5*np.sin(x*9+3*fbm(sp(t,x,k,1.6,.8),1.5)+k*2); c=lerp(np.clip(.15+.30*t+.42*s,0,1),[(0,(0,104,214)),(.4,(8,154,242)),(.75,(60,204,255)),(1,(170,242,255))]); return mix(c,(214,250,255),np.clip((e-.84)/.16,0,1)*.8)
    side=np.array([-1.,0,0])
    for d in roots(80,face_):
        o=onskull(S,d)-d*.09; f=nz(.30*d+up*(.45+.35*max(d[1],0))+back*.42+side*(.50*(d[1]>.1)+.0)+(.35*d if d[1]<.1 else 0)); l=(.82+.22*max(d[1],0)-.10*max(-d[1],0))*g.uniform(.85,1.15); sd=nz(np.cross(f,d)+1e-6)*g.choice([-1,1]); w=.27*l+.02; L.append(lock([o,o+f*l*.34+d*.14,o+f*l*.68+d*.12+sd*.05*l,o+f*l*.92-d*.02+sd*.14*l,o+f*l*.98-d*.16-up*.05+sd*.20*l],w,w*.42,pf,nr=24,k=int(g.integers(4))))
    P=split3(L); a=np.linspace(0,1.55*np.pi,9); cx,cy=-1.12,5.42; cur=[(-.05,6.02,.30),(-.55,6.16,.32),(-.95,6.0,.30)]+[(cx-(.42-.045*i)*np.sin(q)*.95,cy+(.42-.045*i)*np.cos(q),.28-.02*i) for i,q in enumerate(a)]; q=lock(cur,.34,.20,[(0,.3),(.18,1.),(.5,.85),(.8,.5),(1,.05)],nr=64,ns=18,k=1,out=np.array([0,.0,1.])); q.v=q.v; P['Hair_Curl']=q; put(G,add,P,strip(fn),.10,.34)
    C=[];r=[]
    for x,y,z,s in((.10,6.42,.22,.24),(.42,6.40,.16,.27),(.74,6.18,.10,.25),(.98,5.90,.02,.22),(1.12,5.60,-.10,.18),(-.22,6.46,.16,.19),(.30,6.44,-.22,.25),(.68,6.20,-.34,.26),(1.0,5.84,-.42,.23),(.12,6.34,-.60,.22),(.52,6.12,-.76,.24),(.86,5.72,-.80,.20),(-.30,6.36,-.40,.18),(1.16,5.36,-.40,.15),(.62,5.70,-1.05,.18),(.20,6.02,-1.0,.17)):
        for _ in range(7): C.append(np.array([x,y,z])+g.normal(size=3)*[.15,.10,.15]); r.append(s*g.uniform(.35,.85))
    m=blob(C,r,.030,.026); m.smooth(2); u=unwrap(m); im=paint(u,1024,lambda p,n,z:mix(np.tile([232,246,255.],(len(p),1)),(120,206,255),np.clip(.9*(.55-fbm(p,5.))+.35*np.clip(-n[:,1],0,1),0,1))); add('Foam',u,G.material('Foam',tex=G.image(im),rough=.55,glow=.25),one(u,'head'),u.uv)
def bolt(sg):
    """big cut-crystal bolt; stands at 45 degrees so it reads as a bolt from the front and from the side"""
    from hero2 import plate
    P=np.array([(1.056,6.75),(.83,6.31),(1.13,6.16),(.80,5.72),(.88,5.50),(.40,5.70),(.61,6.10),(.386,6.25)]); P=(np.c_[P[:,0]/.707,P[:,1]]-[.85,5.5])*1.16+[.80,5.60]; q=plate(P,lambda x,y:np.zeros_like(x),.02,.02,.013); n=len(q.v)//2; e=np.clip(-poly(q.v[:n,:2],P),0,1); h=.022+np.minimum(e*.95,.105); v=q.v.copy(); v[:n,2]=h; v[n:,2]=-h; u,y,t=v.T
    m=M(np.stack([u*.707+t*.707,y,.66-u*.707+t*.707],1),q.f); m.f=m.f if m.tm().volume>0 else m.f[:,::-1]; m=m if sg>0 else mirror(m); return m
def hair_lightning(S,G,add):
    B=[(0,5.80,.06,.41),(0,5.47,.23,.27),(.38,5.90,-.50,.32),(.28,5.55,.18,.24),(.60,5.48,.09,.35),(.95,5.46,-.28,.34),(1.12,5.12,-.20,.25),(.80,5.22,-.62,.52),(.92,5.04,-.20,.24),(1.00,4.80,-.34,.33),(.80,4.58,-.28,.22),(.68,4.42,-.30,.24),(.66,4.68,-.05,.24),(.55,5.80,-.66,.36),(0,5.90,-.55,.40),(.42,5.42,-1.00,.36),(0,5.55,-1.08,.34),(.42,4.92,-.96,.40),(0,5.02,-1.10,.36),(.68,5.02,-.80,.38),(.34,4.58,-.72,.32),(0,4.56,-.82,.30),(.84,5.18,-.62,.36)]
    C=[];r=[]
    for x,y,z,a in B:
        for sg in((1,-1) if x else (1,)): C.append((x*sg,y,z)); r.append(a)
    m=blob(C,r,.026,.024); m.v=m.v+m.n*(.020*(fbm(m.v,4.2)-.5)+.016*(fbm(m.v,10.)-.5))[:,None]; m.smooth(1); u=unwrap(m); u.ao=hollow(m,.10)[u.src]; u.aoc=(.46,.42,.66)
    im=paint(u,2048,lambda p,n,z:mix(lightning(p,None,None,4,-.001),(150,128,226),.42*np.clip(.25+n[:,1],0,1)**1.4)); add('Cloud',u,G.material('Cloud',tex=G.image(im),rough=.95,glow=.12),one(u,'head'),u.uv)
    bm=G.material('Bolt',(1.,.76,.004),.24,glow=.40)
    for s_,sg in(('L',1),('R',-1)): q=bolt(sg); add('Bolt_'+s_,q,bm,one(q,'head'))
def hair_sand(S,G,add):
    g=np.random.default_rng(8); L=[]; cc=np.array([0,5.52,-.20]); rr=np.array([1.13,.98,1.16])
    def fn(t,e,x,k): q=sp(t*6,x,k,3,1.); s=.62-.42*e**2+.4*(fbm(q,1.6)-.5)+.35*(noise(q,14)-.5); return mix(lerp(np.clip(s,0,1),[(0,(182,116,32)),(.5,(238,180,78)),(1,(255,224,142))]),(150,88,18),.5*ridge(q*[.3,1.6,1],1.4,3,.03))
    def ring(n,h,w,th,k,t0=0,t1=2*np.pi,lift=0.):
        n=nz(np.array(n,'f8')); a=nz(np.cross(n,[0,0,1.])); b=np.cross(n,a); s=np.sqrt(max(1-h*h,.02)); t=np.linspace(t0,t1,70); u=n*h+s*(a*np.cos(t)[:,None]+b*np.sin(t)[:,None]); q=lock(cc+u*rr*(1+lift),w,th,[(0,.95),(.5,1.),(1,.95)],nr=110,ns=12,k=k,c=cc); q.uv[:,0]=q.uv[:,0]; return q
    for i,(n,h) in enumerate((((.05,1,-.46),-.36),((-.16,1,-.42),-.20),((.20,1,-.40),-.04),((-.24,1,-.34),.12),((.26,1,-.30),.28),((-.20,1,-.26),.44),((.30,1,-.20),.58),((-.10,1,-.10),.72),((.2,1,-.1),.85),((-.1,1,-.2),.94),((.0,1,-.05),.985))): L.append(ring(n,h,.205,.085,i%4,lift=.012*(i%3)))
    for i,(n,h) in enumerate((((.62,1,-.30),.22),((-.62,1,-.36),.24),((.62,1,-.9),.40))): L.append(ring(n,h,.20,.085,(i+1)%4,lift=.05))
    base=trimesh.creation.icosphere(5); v=np.asarray(base.vertices)*rr*.985+cc; q=M(v,base.faces); q=cut(q,4.72-v[:,1]+.80*st(-.9,.75,v[:,2]))[0]; 
    m=bundle(L); f=lambda p:p; t=strip(fn); mt=G.material('Turban',tex=G.image(t),rough=.95,glow=.16); add('Turban',m,mt,one(m,'head'),m.uv); add('Turban_Under',q,G.material('Turban_Under',(.50,.26,.06),.95),one(q,'head'))
    m=bundle([lock([(-.62,5.35,-1.0),(-1.0,5.42,-1.12),(-1.22,5.16,-1.10),(-1.24,4.78,-1.02),(-1.36,4.42,-.98)],.24,.10,[(0,.3),(.2,.75),(.6,1.),(.86,.95),(.96,.6),(1,.03)],nr=36,k=1,out=back),lock([(-.4,6.2,-.55),(-.62,6.52,-.70),(-.40,6.74,-.86)],.26,.13,[(0,.6),(.4,1),(.85,.5),(1,.03)],nr=18,k=2)]); add('Turban_Tail',m,mt,one(m,'head'),m.uv)
def leaf(o,d,n,s,k):
    """one leaf: folded along the middle, tip bent down"""
    x=nz(np.cross(d,n)); t=np.linspace(0,1,9); w=s*.36*np.array([.05,.55,.85,1.,.96,.80,.56,.28,.01]); c=o+d*s*t[:,None]+n*(s*(.14*np.sin(np.pi*t)-.20*t*t))[:,None]; V=[];U=[]
    for a in(-1,-.5,0,.5,1): V.append(c+x*(w*a)[:,None]+n*(w*.30*abs(a))[:,None]); U.append(np.stack([np.clip(t,.01,.99),np.full(9,(k+.5+.47*a)/4)],1))
    v=np.concatenate(V); i=np.arange(9*5).reshape(5,9); F=np.concatenate([np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:]],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,3)]); m=M(v,F); m.uv=np.concatenate(U); return m
def hair_tree(S,G,add):
    g=np.random.default_rng(3); cc=np.array([0,5.52,-.20]); L={}
    def fn(t,e,x,k): s=.40+.16*k/3+.30*t+.25*(fbm(sp(t,x,k),2.)-.5)+.16*(x>0); c=lerp(np.clip(s,0,1),[(0,(26,96,20)),(.4,(58,150,34)),(.7,(98,190,52)),(1,(160,226,92))]); v=np.abs(((t*7-e*1.6)%1)-.5); return mix(mix(c,(170,226,110),.35*np.clip(1-v/.08,0,1)*(e>.06)),(196,238,140),np.clip(1-e/.07,0,1)*.8)
    fc=lambda x,y,z:(z>.10 and y<.24-.10*abs(x) and abs(x)<.78) or y<-.80
    for lay,(n,r,s) in enumerate(((120,.98,.62),(130,1.12,.60),(70,1.24,.56))):
        for d in roots(n,fc):
            d=nz(d+g.normal(size=3)*.06); o=cc+d*np.array([1.04,.98,1.05])*r; fall=nz(np.array([d[0],-.55+.1*d[1],d[2]])+g.normal(size=3)*.18); n_=nz(d+up*.15); q=nz(fall-n_*(fall@n_)+n_*.34); m=leaf(o-q*.22,q,n_,s*g.uniform(.85,1.2),int(g.integers(4))); L.setdefault('Leaves_'+('Top' if d[1]>.55 else 'Front' if d[2]>.2 else 'Back'),[]).append(m)
    mt=G.material('Leaves',tex=G.image(strip(fn)),rough=.7,glow=.16,double=True)
    for k,l in L.items(): m=bundle(l); add(k,m,mt,one(m,'head'),m.uv)
    am=G.material('Apple',(.80,.020,.015),.22,glow=.06); sm=G.material('Stem',(.10,.045,.015),.8); 
    for i,p in enumerate(((.62,6.12,.72),(-1.02,5.86,.52),(1.20,5.26,.36),(-1.26,5.22,.28),(.86,5.98,-.86),(-.80,6.00,-.92),(-1.05,5.20,-.86),(.30,6.72,-.30))):
        s=trimesh.creation.icosphere(3); v=np.asarray(s.vertices)*.20; rr=np.hypot(v[:,0],v[:,2]); v[:,1]=v[:,1]*.92-.07*np.exp(-(rr/.06)**2)*np.sign(v[:,1])*(v[:,1]>0); d=nz(np.array(p)-cc); m=M(v+np.array(p)-d*.03,s.faces); add(f'Apple_{i+1}',m,am,one(m,'head')); c=np.array(p)-d*.03; q=lock([c+[0,.10,0],c+[.01,.20,0],c+[.05,.29,.01]],.022,.022,[(0,1),(1,.8)],nr=6,ns=8,out=np.array([0,0,1.])); add(f'Stem_{i+1}',q,sm,one(q,'head'))
    # vines round forearms and shins
    vm=G.material('Vine',(.10,.42,.04),.6,glow=.05)
    for a,b,bn,r,nm,tn in((R['elb'],R['wri'],'fore',(.285,.235),'Vine_Arm',1.7),(R['knee'],R['ank'],'shin',(.335,.285),'Vine_Leg',1.6)):
        ax=nz(b-a); x=nz(np.cross(ax,[0,0,1.])); y=np.cross(ax,x); Q=[]
        for h0,sg in((0,1),(2.2,-1)): t=np.linspace(.12,.90,40); h=h0+sg*t*tn*2*np.pi; rad=r[0]+(r[1]-r[0])*t; Q.append(lock(a+(b-a)*t[:,None]+(x*np.cos(h)[:,None]+y*np.sin(h)[:,None])*rad[:,None],.045,.045,[(0,.4),(.1,1),(.9,1),(1,.3)],nr=90,ns=8,c=a+(b-a)*.5))
        m=bundle(Q); [add(nm+'_'+k,z,vm,one(z,bn+k)) for k,z in(('R',m),('L',mirror(m)))]
for v_ in SKINS.values(): v_.setdefault('face',130)
HAIR=dict(fire=hair_fire,lightning=hair_lightning,water=hair_water,wind=hair_wind,sand=hair_sand,shadow=hair_shadow,tree=hair_tree)
