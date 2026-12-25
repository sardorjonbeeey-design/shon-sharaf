"""Hair and head pieces of the slim heroes. hair(k) -> pieces. Each crystal, flame, leaf, puff and wrap is its own closed 3D piece. Points are (x, y back, row)."""
import numpy as np,sys,pickle; from scipy import ndimage as nd; import wind_face as F, wind_hair as HR, wind_body as B, styles as ST
G=812.; cv,st,mix,hexc=F.cv,F.st,F.mix,F.hexc; skull=HR.skull; Vol,smin,smax,add,tube=B.Vol,B.smin,B.smax,B.add,B.tube; P3=lambda q:np.array([q[0],q[1],G-q[2]],'f8')
# ---------- crystals
def crystal(base,tip,w,th=.72,out=None,seed=0,wide=.34,n=6,b0=.02):
    r=np.random.default_rng(seed); a,b=P3(base),P3(tip); L=np.linalg.norm(b-a); t=(b-a)/L; o=(a+b)/2-np.array([0,5.,G-285]) if out is None else np.array(out,'f8'); o=o-(o@t)*t; o/=np.linalg.norm(o); s=np.cross(t,o); an=np.linspace(0,2*np.pi,n,endpoint=False)+r.uniform(-.16,.16,n); R=np.stack([np.sin(an)*w,np.cos(an)*w*th],1)*r.uniform(.92,1.08,(n,1)); wu=wide+r.uniform(-.05,.05,n); rg=[a+(R[i,0]*b0)*s+(R[i,1]*b0)*o for i in range(n)]; mid=[a+t*L*wu[i]+R[i,0]*s+R[i,1]*o for i in range(n)]; hi=[a+t*L*(wu[i]+.30+r.uniform(-.05,.05))+R[i,0]*.70*s+R[i,1]*.74*o for i in range(n)]; Vs,Ts,Ns,Cs=[],[],[],[]; k=0; K=15; g=np.linspace(0,1,K); Ux,Uy=np.meshgrid(g,g,indexing='ij')
    def patch(p,q,c,d,tone,uv0,uv1):
        nonlocal k; V=(p*(1-Ux[...,None])*(1-Uy[...,None])+q*Ux[...,None]*(1-Uy[...,None])+c*Ux[...,None]*Uy[...,None]+d*(1-Ux[...,None])*Uy[...,None]).reshape(-1,3); nr=np.cross(q-p+c-d,d-p+c-q); nr/=np.linalg.norm(nr)+1e-9; ce=(p+q+c+d)/4; ax=a+t*((ce-a)@t); nr=nr if nr@(ce-ax)>0 else -nr; i=np.arange(K*K).reshape(K,K); q_=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); T=np.r_[q_[:,:3],q_[:,[0,2,3]]]; nt=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])@nr; T=np.where((nt<0)[:,None],T[:,::-1],T); v=uv0+(uv1-uv0)*Uy.ravel(); wd=(np.linalg.norm(q-p)*(1-Uy)+np.linalg.norm(c-d)*Uy).ravel(); ed=np.minimum(Ux,1-Ux).ravel()*wd; ed2=np.minimum(ed,np.where(uv1<.99,(1-Uy).ravel()*np.linalg.norm(d-p),99)); cl=.5+.5*ST.noise(V,11.,3+seed%5,3); C=mix(hexc(20,100,226),hexc(100,190,255),np.clip(tone*1.15+.45*(cl-.5)+.34*v-.04,0,1)); C=mix(C,hexc(170,224,255),.5*st(cl,.66,.96)); C=mix(C,hexc(10,74,200),.45*(1-st(v,0,.3))); vein=np.abs(ST.noise(V,13.,6,2)); C=mix(C,hexc(206,240,255),.45*(1-st(vein,0,.03))); C=mix(C,hexc(234,248,255),.75*(1-st(ed2,.0,.6))+.22*(1-st(ed2,.3,3.4))); Vs.append(V); Ts.append(T+k); Ns.append(np.tile(nr,(K*K,1))); Cs.append(C); k+=K*K
    tn=r.uniform(.05,.75,(n,2))
    for i in range(n): j=(i+1)%n; patch(rg[i],rg[j],mid[j],mid[i],tn[i,0]*.8,0,.34); patch(mid[i],mid[j],hi[j],hi[i],tn[i,0],.34,.64); patch(hi[i],hi[j],b,b,tn[i,1],.64,1.)
    return dict(V=np.concatenate(Vs),T=np.concatenate(Ts),N=np.concatenate(Ns),C=np.concatenate(Cs),mat='ice')
ICE_C=[((0,-74,286),(0,24,130),36,.62),((0,-20,205),(0,66,150),30,.6),((0,22,215),(0,112,160),33,.6),((0,42,245),(0,142,203),33,.6),((0,48,280),(0,146,252),30,.6),((0,42,315),(0,126,310),25,.6),((0,28,342),(0,86,356),19,.6)]
ICE_P=[((25,-68,276),(55,20,157),27,.6),((48,-50,272),(107,22,202),26,.6),((62,-28,288),(128,30,255),20,.62),((60,-4,312),(113,30,307),16,.65),((55,4,336),(86,36,346),13,.7),((42,-22,232),(80,58,185),21,.65),((28,20,216),(54,112,182),28,.6),((48,14,240),(98,92,222),26,.6),((26,42,252),(46,140,230),27,.6),((48,28,276),(97,104,272),24,.6),((24,46,292),(40,140,288),24,.6),((46,26,312),(80,102,318),20,.6),((21,36,330),(38,108,338),19,.6),((40,20,338),(62,74,350),15,.65),((61,6,262),(116,62,240),19,.6),((61,6,298),(108,68,296),17,.6),((14,-10,214),(30,86,148),24,.6)]
def hair_ice():
    D={}
    for i,(a,b,w,th) in enumerate(ICE_C): D[f'Crystal_{i+1}']=crystal(a,b,w,th,seed=i+3)
    for i,(a,b,w,th) in enumerate(ICE_P):
        for nm,s in(('R',-1),('L',1)): r=np.random.default_rng(i*2+(s>0)+50); D[f'Crystal_{i+1}_{nm}']=crystal((a[0]*s,a[1],a[2]),(b[0]*s+r.uniform(-4,4),b[1]+r.uniform(-4,4),b[2]+r.uniform(-4,4)),w,th,seed=i*2+(s>0)+20)
    for nm,s in(('R',-1),('L',1)): D['Ear_'+nm]=crystal((s*58,2,330),(s*70,16,292),13,.5,(s,-.2,0),seed=90+s,b0=.6)
    return D
# ---------- flames: soft tongues that follow a wind over the head
def flow(root,d,L,sway,ph,lift=5.,curl=.0,n=9,up=0.):
    """a path that starts on the head, stays outside it, and swings from side to side"""
    p=np.array(root,'f8'); d=np.array(d,'f8'); d/=np.linalg.norm(d); o=[p.copy()]; h=L/n; ce=np.array([0,3.,285.])
    for i in range(n):
        u=(i+1)/n; ra=(p-ce)/np.array([68.,62,80]); ra/=np.linalg.norm(ra)+1e-9; sd=np.cross(d,ra); sd/=np.linalg.norm(sd)+1e-9; q=d+sd*sway*np.cos(ph+u*6.4)+np.array([0,0,-1.])*(curl*u**2+up*u); q/=np.linalg.norm(q); p=p+q*h; r,al=p[2],np.arctan2(p[0],p[1])
        if 206<r<368: s=skull(al,np.array(r),lift*(.4+u)); m=np.hypot(p[0],p[1]); ms=np.hypot(s[0],s[1]); p[:2]=p[:2]*(max(m,ms)/max(m,1e-6))
        elif r<=206 and r>206-lift and np.hypot(p[0],p[1])<30: p[2]=206-lift
        o.append(p.copy())
    return o
def tongue(pts,w,th,cols,seed=0,strands=2,twist=0.,out=None,mat='lava',peak=.36,w0=.6,edge=.62):
    e=HR.lock(pts,w,th,strands,seed=seed,peak=peak,w0=w0,twist=twist,out=out,nu=110,nv=40); U=np.repeat(np.linspace(0,1,110),41); f=np.tile(np.linspace(0,2*np.pi,41),110); x,y=np.abs(np.cos(f)),np.sin(f); c0,c1,c2,c3=cols; n=ST.noise(e['V'],16.,seed%7,2); C=mix(c0,c1,np.clip(st(U,.1,.8)+.3*n,0,1)); C=mix(C,c2,np.clip(st(U,.6,1.)+.15*n,0,1)); rim=st(x,edge,.97)*(.35+.65*st(U,.05,.5)); C=mix(C,c2,.95*rim); C=mix(C,c3,.8*st(x,.84,1.)*st(U,.12,.5)); C=mix(C,c0,.4*np.clip(-y,0,1)*(1-U)); return dict(V=e['V'],N=e['N'],T=e['T'],C=C,mat=mat)
FIRE=(hexc(236,58,4),hexc(253,116,8),hexc(255,190,30),hexc(255,232,110)); SMOKE=(hexc(34,10,112),hexc(82,34,206),hexc(138,80,255),hexc(192,150,255))
def cap(style,mat,o=6.,rows=(204,362),hole=None,n=(150,240)):
    """a shell over the skull so nothing shows between the locks"""
    r=np.linspace(0,1,n[0]); a=np.linspace(0,2*np.pi,n[1]+1); 
    p=rows[0]-o+(rows[1]-rows[0]+o)*r[:,None]**1.3; al=a[None]+0*p; P=skull(al,np.maximum(p,206.3),o*np.minimum(1,r*8)[:,None]**.5); P[...,2]=p; P[0,:,:2]=0.; V,T=F.grid_mesh(np.stack([P[...,0],P[...,1],G-P[...,2]],-1)); q=np.c_[V[:,0],G-V[:,2]]
    if hole is not None: k=~((V[:,1]<-2)&(hole(np.abs(q[:,0]),V[:,1])<q[:,1])); T=T[k[T].all(1)]; u,i=np.unique(T,return_inverse=True); V,T=V[u],i.reshape(-1,3)
    T=F.orient(V,T,lambda c:c-[0,3,G-285]); V,N,C=style(V,F.normals(V,T),T,'hair'); return dict(V=V,N=N,T=T,C=C,mat=mat)
HAIRLINE=cv([(0,262),(20,262),(40,266),(55,280),(63,320),(66,352),(90,362)])
def flames(cols,mat,seed,front=((-58,112,17,284),(-43,126,18,280),(-25,140,20,276),(-7,150,21,274),(12,150,21,274),(30,138,20,277),(47,124,18,281),(59,110,16,286),(-34,116,19,242),(-12,124,21,238),(10,124,21,238),(33,114,19,242),(-52,104,18,256),(52,104,18,256)),big=1.,small=True,lift=0.):
    """big S-shaped tongues in rings, then thin licks between them; all rise and stream back"""
    D={}; r=np.random.default_rng(seed); k=0; rows=((213,6,0,1.),(226,10,.3,1.),(246,12,0,1.),(268,13,.25,.95),(290,13,.1,.85),(312,12,.35,.75),(334,11,.0,.62),(350,9,.3,.5)); ring=[(p,al,z,0) for p,m,of,z in rows for al in(np.arange(m)+of)/m*2*np.pi-np.pi]
    if small: ring+=[(p+11,al+.2,z*.72,1) for p,m,of,z in rows for al in(np.arange(m)+of)/m*2*np.pi-np.pi]
    for p,al,z,thin in ring:
        al+=r.uniform(-.13,.13); fr=-np.cos(al); root=skull(np.array(al),np.array(float(p)),-9. if not thin else -3.); x=root[0]/64
        if fr>.30 and p>236: continue
        if fr>-.02 and p>258 and abs(x)<.94: continue
        low=float(st(np.array(float(p)),255,350)); d=np.array([x*(.85+.1*low),.72+.45*low+.35*max(fr,0),-(1.02-.72*low)]); L=(30+78*z)*r.uniform(.85,1.2)*big*(1 if not thin else .95); w=(5.5+13.5*z)*r.uniform(.88,1.15)*(1 if not thin else .52); ph=r.uniform(0,6.3); D[f'Flame_{k+1}']=tongue(flow(root,d,L,r.uniform(.75,1.15),ph,4+lift+4*r.random()+3*thin,r.uniform(.2,.9),n=12),w,r.uniform(.46,.6),cols,seed=k,mat=mat,twist=r.uniform(-50,50),peak=.40,w0=.25,strands=1+(not thin)); k+=1
    for x,L,w,ro in front:
        y=-F.FR(np.array(ro-12.))*np.sqrt(max(0,1-(x/65)**2))+7; D[f'Flame_{k+1}']=tongue(flow((x,y,ro),(x/75,.50,-1.),L*big,r.uniform(.42,.7),2.2+k*1.9,5.+lift,.5,n=12),w,.5,cols,seed=k,mat=mat,twist=r.uniform(-20,20),out=(x/60,-1,.5),peak=.42,w0=.2); k+=1
    return D
def fire_cap(V,N,T,part): n=ST.noise(V*[1,1,.5],12.,3,2); return V,N,mix(hexc(240,74,6),hexc(255,142,16),np.clip(.35+.6*n,0,1))
def hair_fire():
    D=flames(FIRE,'lava',4); D['Hair_Core']=cap(fire_cap,'lava',5.,hole=lambda x,y:np.where(y<-14,HAIRLINE(x),400)); D.update(limbflames(FIRE,'lava',9)); return D
def limbflames(cols,mat,seed):
    """small flames that lick off the forearms and calves"""
    D={}; r=np.random.default_rng(seed); import body_kit as K; pc=lambda L,Rr,u:(np.array([np.interp(u,np.linspace(0,1,len(L)),[q[i] for q in L]) for i in range(3)]),np.interp(u,np.linspace(0,1,len(Rr)),[q[0] for q in Rr]))
    for part,L_,R_,us in(('Arm',K.ARM,K.ARMR,(.35,.5,.62,.74,.86,.95)),('Leg',K.LEG,K.LEGR,(.35,.46,.56,.66,.76,.84))):
        for nm,s in(('R',-1),('L',1)):
            for j,u in enumerate(us):
                c,ra=pc(L_,R_,u); a=j*2.4+r.uniform(-.3,.3)+(0 if s>0 else 1); o=np.array([np.cos(a),np.sin(a),0]); o=o if o[0]>-.35 else o*[-.6,1,1]; q=c+o*ra*.72; l=r.uniform(24,36); pts=[q,q+o*l*.22+[0,0,-l*.25],q+o*l*.36+[0,0,-l*.6],q+o*l*.30+[0,0,-l*.92],q+o*l*.46+[0,0,-l*1.2]]; pts=[np.array(p_)*[s,1,1] for p_ in pts]; D[f'{part}_Flame_{j+1}_{nm}']=tongue(pts,r.uniform(7,9.5),.5,cols,seed=j,mat=mat,strands=1,out=(o[0]*s,o[1],.1))
    return D
# ---------- shadow: a hood of smoke
def hoodpt(al,p,o=13.): p=np.asarray(p,'f8'); q=skull(np.asarray(al),np.minimum(p,338.),o); k=1-.36*st(p,356,398); return np.stack([q[...,0]*k,(q[...,1]-6)*k+6,p+0*q[...,0]],-1)
def hair_shadow():
    op=np.array([(0,270),(14,274),(32,285),(50,300),(61,316),(60,334),(53,355),(40,371),(21,382),(0,386)],'f8'); u=np.linspace(0,1,120); s_=np.r_[0,np.cumsum(np.hypot(*np.diff(op,axis=0).T))]; hc=np.stack([np.interp(u*s_[-1],s_,op[:,i]) for i in(0,1)],1); hc=nd.gaussian_filter1d(hc,3,axis=0,mode='nearest'); full=np.r_[hc,(hc*[-1,1])[::-1][1:-1]]; D={}
    r=np.linspace(0,1,190); a=np.linspace(0,2*np.pi,281); p=192+(398-192)*r[:,None]**1.15+0*a; P=hoodpt(a[None]+0*p,np.maximum(p,206.3),13.*np.minimum(1,r*8)[:,None]**.5); P[...,2]=p; P[0,:,:2]=0; V,T=F.grid_mesh(np.stack([P[...,0],P[...,1],G-P[...,2]],-1)); ins=(F.sdist(full,np.c_[V[:,0],G-V[:,2]])>0)&(V[:,1]<4); T=T[~ins[T].any(1)]; ui,i=np.unique(T,return_inverse=True); V,T=V[ui],i.reshape(-1,3); T=F.orient(V,T,lambda c:c-[0,5,G-290]); n=ST.noise(V*[1,1,.6],17.,3,2); add(D,'Hood',V,T,mix(hexc(56,20,164),hexc(108,52,238),np.clip(.42+.7*n,0,1)),'smoke')
    def rim(q): x,p=q[:,0],q[:,1]; w=(np.array([float(F.WI(np.array(min(b,338.)))) for b in p])+13)*(1-.36*st(p,356,398)); P=hoodpt(np.pi-np.arcsin(np.clip(x/w,-1,1)),p); return np.c_[P[:,0],P[:,1],G-p]
    R=rim(full); R=np.r_[R[-6:],R,R[:7]]; V,T,u_,a_,_=tube(R[::2],[(8.,6.5)]*len(R[::2]),nu=420,nv=48); n=ST.noise(V,14.,5,2); add(D,'Hood_Rim',V,T,mix(hexc(96,44,226),hexc(164,110,255),np.clip(.45+.7*n,0,1)),'smoke')
    D.update(flames(SMOKE,'smoke',11,front=((-66,96,19,318),(-54,106,20,294),(-38,116,22,276),(-15,126,23,264),(10,128,23,263),(34,116,22,274),(52,106,20,292),(66,96,19,316),(-34,104,21,240),(-10,114,22,236),(14,112,22,236),(36,104,21,242)),big=1.05,lift=9.)); return D
def face_shadow():
    import face_kit as K
    void=lambda V,N,T,p:(V,N,mix(hexc(14,4,44),hexc(34,12,92),np.clip(st(np.abs(V[:,0]),30,70)*.8+.25*ST.noise(V,14.,2),0,1))); D=K.face('shadow',void,'dark',((255,255,255),)*4,((90,20,200),(120,40,230)),((20,8,60),(30,12,80)),(10,2,30),chin=9,kind='smirk',nose=.25,lids=([(-61,308),(-49,318.5),(-30,334),(-11,348.5)],[(-61,308),(-58.5,329),(-49,344),(-33,352.5),(-19,352.5),(-11,348.5)]),lips=([(-37,360.5),(-20,368),(0,370.5),(20,368),(37,360.5)],[(-37,360.5),(0,376),(37,360.5)]))
    for n in list(D):
        if n.startswith(('Iris','Pupil','Glint','Brow','Lip')): D.pop(n)
        elif n.startswith('Eye_White'): e=D[n]; d=np.clip((e['V'][:,2]-(G-353))/40,0,1); s=1 if n.endswith('L') else -1; q=np.c_[e['V'][:,0]*s,G-e['V'][:,2]]; b=F.sdist(F.loop([(61,308),(49,318.5),(30,334),(11,348.5)],[(61,308),(58.5,329),(49,344),(33,352.5),(19,352.5),(11,348.5)]),q); e['C']=mix(hexc(240,60,255),hexc(255,226,255),st(b,.5,8)); e['mat']='glow'
    sk=D['_skin'][0]; w=np.linspace(-37,37,90); U=np.interp(w,[-37,-20,0,20,37],[360.5,368,370.5,368,360.5]); e_=np.clip(1-(w/37)**2,0,1); V,T=F.stroke(sk,np.c_[w,U-.4],np.c_[w,U+6.4*e_**.8],1.4,base=.6); T=F.orient(V,T,F.toward); D['Teeth_Up']=dict(V=V,N=F.normals(V,T),T=T,C=mix(hexc(214,206,255),hexc(150,130,240),st(np.abs(V[:,0]),18,38)),mat='teeth'); return D
# ---------- water: a breaking wave
WATER=(hexc(0,124,214),hexc(6,186,246),hexc(84,226,255),hexc(196,248,255))
def blobs(L,k,col,mat,R=1.1,amp=1.2,s=9.):
    L=np.array(L,'f8'); c=np.c_[L[:,0],L[:,1],G-L[:,2]]; m=L[:,3].max()+6; v=Vol(c.min(0)-m,c.max(0)+m,R); g=None
    for q,r_ in zip(c,L[:,3]): d=np.sqrt(sum((v.P[i]-q[i])**2 for i in range(3)))-r_; g=d if g is None else smin(g,d,k)
    V,T=v.mesh(g,.8); N=F.normals(V,T); n=ST.noise(V,s,4,2); V=V+N*(amp*n)[:,None]; N=F.normals(V,T); return dict(V=V,T=T,N=N,C=col(V,N,n),mat=mat)
def hair_water():
    D={}; sty=lambda V,N,T,p:ST.water(V,N,T,'hair'); D['Hair_Core']=cap(sty,'water',7.,hole=lambda x,y:np.where(y<-14,HAIRLINE(x),400)); lk=lambda nm,p,w,sd,**k:D.__setitem__(nm,tongue(p,w,k.pop('th',.55),WATER,seed=sd,mat='water',strands=k.pop('strands',3),**dict(dict(peak=.45,w0=.35,edge=.78),**k)))
    lk('Curl_Big',[(56,-26,218),(22,-46,194),(-26,-52,182),(-72,-42,184),(-108,-30,204),(-130,-22,236),(-127,-20,266),(-109,-20,278),(-97,-20,266),(-103,-20,254)],34,1,out=(-.1,-.7,.7),th=.62,strands=4); lk('Curl_Mid',[(48,-46,236),(16,-66,226),(-26,-66,226),(-64,-50,240),(-92,-36,264),(-104,-30,292),(-98,-28,304)],22,2,out=(-.2,-.9,.4)); lk('Fringe',[(40,-58,256),(10,-76,246),(-24,-72,250),(-52,-56,268),(-68,-44,290)],14,3,out=(-.1,-.9,.3)); lk('Fringe_L',[(18,-64,240),(40,-62,250),(60,-44,270),(78,-28,292),(98,-18,300)],13,4,out=(.4,-.9,.3)); lk('Crest',[(74,4,226),(56,-6,190),(18,-12,166),(-22,-10,160),(-50,-6,174),(-50,-6,192)],30,5,out=(0,-.5,.9),th=.7); lk('Crest_Back',[(80,40,240),(56,46,206),(14,46,180),(-36,40,176),(-84,28,192),(-112,18,220),(-116,14,244)],33,6,out=(0,.3,1),th=.6,strands=4)
    r=np.random.default_rng(3)
    for i,(p,L) in enumerate(((222,1.),(244,1.05),(266,1.1),(288,1.1),(310,1.),(330,.9),(348,.7))):
        al=np.radians(np.linspace(78,-64-10*L,9)); pts=[tuple(skull(np.array(a),np.array(min(366.,p+10*np.sin((q-2)*.9)+(0 if q<7 else (q-6)*5))),7.+(0 if q<7 else (q-6)*13.))) for q,a in enumerate(al)]; lk(f'Back_{i+1}',pts,21-1.2*i,10+i,th=.5)
    for nm,s in(('R',-1),('L',1)):
        for i,(p,y0,l,w,up) in enumerate(((290,4,50,15,-20),(318,2,40,12,-14),(343,8,30,9,-9))): lk(f'Side_{i+1}_{nm}',[(54*s,y0-10,p-12),(66*s,y0+6,p),((67+l*.3)*s,y0+24,p+6),((67+l*.62)*s,y0+38,p+2),((67+l*.82)*s,y0+46,p+up)],w,20+i+4*(s>0),strands=2,out=(s,-.5,.2),th=.45)
    fo=lambda V,N,n:mix(mix(hexc(176,222,250),hexc(250,253,255),np.clip(.62+.5*N[:,2]+.3*n,0,1)),hexc(120,206,248),.5*st(-N[:,2],.2,.9)); D['Foam_Big']=blobs([(20,-30,176,19),(46,-24,170,23),(74,-10,182,25),(96,0,206,24),(110,6,234,19),(62,-42,200,19),(86,-30,226,17),(47,-56,226,11),(103,-12,262,12),(34,14,166,22),(66,28,180,26),(94,36,216,22),(58,58,196,22),(88,58,236,16),(24,48,174,18),(4,0,166,15),(72,-48,238,10),(112,0,274,8),(76,72,262,10),(36,72,212,12),(16,72,196,13),(100,50,246,12)],15.,fo,'foam',1.1,1.6,9.); fc=np.array([(6,-50,172,12),(-20,-56,166,11),(-46,-55,164,12.5),(-72,-47,169,12),(-98,-37,182,12.5),(-119,-30,201,11),(-133,-26,224,8.5),(-138,-24,240,5)],'f8'); t_=np.linspace(0,1,30); fc=np.stack([np.interp(t_,np.linspace(0,1,8),fc[:,i]) for i in range(4)],1); fc[:,3]*=1+.24*np.sin(np.arange(30)*1.9); fc[:,2]+=2.5*np.sin(np.arange(30)*2.7); D['Foam_Curl']=blobs([tuple(q) for q in fc]+[(-52,-60,182,8),(-88,-50,194,8),(-20,-62,182,7)],9.,fo,'foam',.9,1.,7.)
    for i,(x,y,p,q) in enumerate(((-128,-30,176,5),(-142,-20,200,3.4),(122,-10,186,5.5),(134,6,206,3.6),(20,-20,138,4.6),(-14,-24,142,3.2),(-148,-20,262,3.4))): D[f'Drop_{i+1}']=blobs([(x,y,p,q)],1.,lambda V,N,n:mix(WATER[1],WATER[3],np.clip(.5+.6*N[:,2],0,1)),'water',.6,.0)
    return D
# ---------- thunder: a storm cloud and two bolts
PUFF=[(0,6,206,44),(0,58,226,45),(0,74,284,47),(0,54,344,33)]; PUFF2=[(43,-2,220,37),(76,4,250,36),(94,10,288,33),(86,14,326,30),(62,12,352,25),(44,52,244,40),(76,42,268,35),(48,64,298,41),(82,44,316,31),(38,56,336,34),(26,-26,226,28),(54,-26,246,24)]
def puff(x,y,p,R,sd): t=np.linspace(0,np.pi,90); f=np.linspace(0,2*np.pi,181); V,T=F.grid_mesh(np.stack([x+R*np.sin(t)[:,None]*np.cos(f),y+R*np.sin(t)[:,None]*np.sin(f),G-p+R*np.cos(t)[:,None]+0*f],-1)); c=np.array([x,y,G-p]); T=F.orient(V,T,lambda m:m-c); V=c+(V-c)*(1+.045*ST.noise(V,17.,sd%9,2)+.012*ST.noise(V,5.,sd%5))[:,None]; N=F.normals(V,T); n=ST.noise(V,12.,sd%6,2); C=mix(hexc(62,46,132),hexc(116,96,200),np.clip(.42+.34*N[:,2]+.4*n,0,1)); return dict(V=V,N=N,T=T,C=C,mat='fuzz')
def bolt(s,sc=1.):
    q=np.array([(99,128),(32,177),(58,188),(33,228),(64,244),(106,192),(80,183)],'f8'); v=Vol((24,-22,G-250),(112,8,G-122),.75); X,Z=np.meshgrid(v.ax[0],v.ax[2],indexing='ij'); d=-F.sdist(q,np.c_[X.ravel(),(G-Z).ravel()]).reshape(X.shape); y=v.P[1]+7; g=np.maximum(d[:,None,:]+.75*np.maximum(np.abs(y)-3.5,0),np.abs(y)-9.); V,T=v.mesh(g,.45); c_,s_=np.cos(.62),np.sin(.62); q_=V-[62,-7,0]; V=np.c_[q_[:,0]*c_-q_[:,1]*s_+58,q_[:,0]*s_+q_[:,1]*c_+4,V[:,2]-2]; V=V*[s,1,1]; T=T if s>0 else T[:,::-1]; N=F.normals(V,T); return dict(V=V,N=N,T=T,C=mix(hexc(255,196,10),hexc(255,240,60),np.clip(.45+.6*N[:,2]-.3*N[:,1],0,1)),mat='bolt')
def limbpt(L_,R_,u,a,s,h=0.):
    L_,R_=np.array(L_,'f8'),np.array(R_,'f8'); w=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L_,axis=0),axis=1))]; w/=w[-1]; f=lambda A,t:np.array([np.interp(t,w,A[:,i]) for i in range(A.shape[1])]); c,r_=f(L_,u),f(R_,u); return np.array([(c[0]+np.sin(a)*(r_[1]+h))*s,c[1]-np.cos(a)*(r_[0]+h),G-c[2]])
def hair_lightning():
    import body_kit as K
    D={f'Puff_{i+1}':puff(*q,i) for i,q in enumerate(PUFF)}
    for nm,s in(('R',-1),('L',1)):
        for i,(x,y,p,R) in enumerate(PUFF2): D[f'Puff_{i+5}_{nm}']=puff(x*s,y,p,R,i+9*(s>0))
        D['Bolt_'+nm]=bolt(s)
        for part,L_,R_,sd in(('Arm',K.ARM,K.ARMR,3),('Leg',K.LEG,K.LEGR,8)):
            r=np.random.default_rng(sd+(s>0)*0); u0,u1=(.3,.98) if part=='Arm' else (.16,.86)
            for j,a0 in enumerate((.2,2.1,4.1)):
                n=9; us=np.linspace(u0+.05*j,u1-.06*j,n); an=a0+np.cumsum(r.uniform(.22,.62,n)*np.where(np.arange(n)%2,1,-1)*1.); mk=lambda us,an,w:tube([limbpt(L_,R_,u,a,s,.7) for u,a in zip(np.interp(np.linspace(0,1,46),np.linspace(0,1,len(us)),us),np.interp(np.linspace(0,1,46),np.linspace(0,1,len(us)),an))],[(w*q,w*q) for q in np.sin(np.linspace(.12,np.pi-.05,46))**.6+.1],nu=140,nv=14); V,T,_,_,_=mk(us,an,1.5); add(D,f'{part}_Spark_{j+1}_{nm}',V,T,np.tile(hexc(255,214,24),(len(V),1)),'bolt'); k=3+j; V,T,_,_,_=mk([us[k],us[k]+.07,us[k]+.12,us[k]+.2],[an[k],an[k]+.5,an[k]+.35,an[k]+.95],1.1); add(D,f'{part}_Spark_{j+1}b_{nm}',V,T,np.tile(hexc(255,214,24),(len(V),1)),'bolt')
    return D
# ---------- sand: a wrapped turban
def band(c,rx,ry,tx,ty,hh,dd,sd,k=1.,nu=320,nv=60,folds=2,wob=1.,rf=None,lf=None):
    """a strip of cloth round a centre: tx, ty tilt it sideways / to the front; folds run along it; rf(row) shrinks it with height, lf(row) leans it"""
    a=np.linspace(0,2*np.pi,nu+1); b=np.linspace(0,2*np.pi,nv+1); s,co=np.sin(a),-np.cos(a); w=1+wob*(.12*np.sin(2*a+sd)+.05*np.sin(4*a+2*sd)); row=c[2]+tx*s-ty*co+wob*2.*np.sin(3*a+sd); m=1. if rf is None else rf(row); C=np.stack([c[0]+rx*m*s,c[1]+ry*m*co,G-row],1); n=np.stack([s/rx,co/ry,0*a],1); n/=np.linalg.norm(n,axis=1,keepdims=True); lean=np.full(nu+1,float(k)) if lf is None else lf(row); up=np.stack([-n[:,0]*lean,-n[:,1]*lean,np.ones_like(a)],1); up/=np.linalg.norm(up,axis=1,keepdims=True); o=np.cross(np.gradient(C,axis=0),up); o/=np.linalg.norm(o,axis=1,keepdims=True); o*=np.sign((o*n).sum(1,keepdims=True)); y=np.sin(b); fl=(.13*np.cos(folds*np.pi*y[None]+1.1*np.sin(a*2+sd)[:,None])+.05*np.cos(5*y[None]+2*np.sin(a*3+sd)[:,None]))*(np.cos(b)>0)*np.abs(np.cos(b))**.3; V=C[:,None]+up[:,None]*((hh*w)[:,None]*y)[...,None]+o[:,None]*(dd*np.sign(np.cos(b))*np.abs(np.cos(b))**.62*(1+fl)+dd*fl*.5)[...,None]; V,T=F.grid_mesh(V); T=F.orient(V,T,lambda m:m-C[np.argmin(((m[:,None]-C[None,::8])**2).sum(-1),1)*8]); return V,T,fl.ravel()
def cloth(D,nm,V,T,q): V,N,C=ST.sand(V,F.normals(V,T),T,'cloth'); D[nm]=dict(V=V,N=N,T=T,C=mix(np.minimum(C*1.05,1),hexc(196,134,48),np.clip(.12-3.4*q,0,.6)),mat='sand')
def hair_sand():
    import body_kit as K
    D={}; el=lambda p:np.sqrt(max(.05,1-((p-240)/(104 if p<240 else 118))**2)); sty=lambda V,N,T,p:(lambda a:(a[0],a[1],a[2]*.72))(ST.sand(V,N,T,'x')); D['Turban_Core']=dict(puff(0,12,226,1.,0)); t=np.linspace(0,np.pi,60); f=np.linspace(0,2*np.pi,121); V,T=F.grid_mesh(np.stack([98*np.sin(t)[:,None]*np.cos(f),14+84*np.sin(t)[:,None]*np.sin(f),G-(228-78*np.cos(t)[:,None]*-1*-1+0*f-(12*np.sin(t)[:,None]*np.sin(f)*-1))],-1)); T=F.orient(V,T,lambda m:m-[0,14,G-228]); V,N,C=sty(V,F.normals(V,T),T,''); D['Turban_Core']=dict(V=V,N=N,T=T,C=C,mat='sand')
    rf=lambda p:np.sqrt(np.maximum(.03,1-np.where(p<246,np.abs(p-246)/106,np.abs(p-246)/136)**2.1)); lf=lambda p:np.clip((246-p)/62.,-.75,1.7); C0=(0,14,0)
    for i,(p,tx,ty,h) in enumerate(((293,7,-40,18),(272,-13,-37,20),(250,15,-31,21),(227,-17,-24,21),(205,16,-16,20),(184,-12,-9,18),(166,8,-3,14))): V,T,q=band((0,14,p),106,88,tx,ty,h,11,i*1.7,rf=rf,lf=lf); cloth(D,f'Turban_{i+1}',V,T,q)
    V,T,q=band((5,18,152),27,25,5,-4,14,17,2.,k=1.,folds=1); cloth(D,'Turban_Top',V,T,q); D['Turban_Knob']=blobs([(5,18,149,20),(14,14,144,12),(-6,22,145,13)],12.,lambda V,N,n:mix(hexc(226,166,70),hexc(252,212,122),np.clip(.5+.5*n+.2*N[:,2],0,1)),'sand',1.,1.2,9.)
    for i,(t0,sd,dd) in enumerate(((36,1.,17),(-40,4.,20))): V,T,q=band((0,14,250),106,88,t0,-32,17,dd,sd,rf=rf,lf=lf); e=st(V[:,1],-6,40)[:,None]; c_=np.array([0,14,0])*1.; V[:,:2]=c_[:2]+(V[:,:2]-c_[:2])*(.86+.14*e); cloth(D,f'Turban_Cross_{i+1}',V,T,q)
    P=[(-46,88,300),(-64,106,306),(-82,116,320),(-94,120,340),(-92,120,360),(-101,122,378),(-100,124,391)]; V,T,u,a,_=tube([(x,y,G-r_) for x,y,r_ in P],[(6,12),(7,17),(7,21),(6.5,21),(6.5,19),(6,23),(3.5,25)],nu=170,nv=120,relief=lambda u,a:.07*np.cos(4*a+4*u)); cloth(D,'Turban_Tail',V,T,.05*np.cos(4*a+4*u)); D['Turban_Knot']=blobs([(-42,88,298,15),(-52,95,304,12)],8.,lambda V,N,n:mix(hexc(222,162,66),hexc(250,208,118),np.clip(.5+.5*n+.2*N[:,2],0,1)),'sand',.9,1.4,7.)
    for nm,s in(('R',-1),('L',1)):
        for i,u in enumerate((.36,.47,.58,.69,.80)): c=[np.interp(u,np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(K.LEG,'f8'),axis=0),axis=1))]/np.linalg.norm(np.diff(np.array(K.LEG,'f8'),axis=0),axis=1).sum(),[q[j] for q in K.LEG]) for j in range(3)]; rr=[np.interp(u,np.linspace(0,1,len(K.LEGR)),[q[j] for q in K.LEGR]) for j in(0,1)]; V,T,q=band((c[0]*s,c[1],c[2]),rr[1]*1.,rr[0]*1.,(5 if i%2 else -4)*s,3,10.5,3.6,i+s,k=.0,nu=200,nv=40,folds=1,wob=.6); cloth(D,f'Leg_Wrap_{i+1}_{nm}',V,T,q)
    return D
# ---------- tree: a crown of leaves with apples, vines on the limbs
def leaf(o,d,n,L,W,sd):
    r=np.random.default_rng(sd); o,d,n=[np.array(q,'f8') for q in(o,d,n)]; d/=np.linalg.norm(d); n-=(n@d)*d; n/=np.linalg.norm(n); s=np.cross(d,n); u=np.linspace(0,1,44)[:,None]; v=np.linspace(-1,1,25)[None]; w=W*np.sin(np.pi*np.clip(u,0,1)**.78)**.82*(1+.05*np.abs(((u*8+.15*np.abs(v))%1)*2-1)*(np.abs(v)>.75)); dr=r.uniform(.10,.24); cup=.22*W*(np.abs(v)**1.5)*np.sin(np.pi*u); V=o+d*(L*(u-.10*u*u+0*v))[...,None]+s*(w*v)[...,None]+n*(-dr*L*u**2*1.3+.12*L*np.sin(np.pi*u)-cup+.9*np.exp(-(v/.07)**2)*np.sin(np.pi*u)**.5-.55*np.exp(-(((u*7-1.4*np.abs(v))%1-.5)/.10)**2)*np.sin(np.pi*u))[...,None]; V1,T1=F.grid_mesh(V); T1=F.orient(V1,T1,lambda m:n+0*m); N1=F.normals(V1,T1); m=len(V1); u_=np.broadcast_to(u,V.shape[:2]).ravel(); v_=np.broadcast_to(v,V.shape[:2]).ravel(); vein=np.maximum(np.exp(-(v_/.055)**2),.7*np.exp(-(((u_*7-1.4*np.abs(v_))%1-.5)/.09)**2)*(np.abs(v_)<.9)); to=r.uniform(-.15,.2); C=mix(hexc(48,146,28),hexc(138,222,52),np.clip(.22+.62*u_+to,0,1)); C=mix(C,hexc(186,242,98),.6*vein); C=mix(C,hexc(150,222,64),.4*st(np.abs(v_),.86,1.)); return dict(V=np.r_[V1,V1-N1*.9],N=np.r_[N1,-N1],T=np.r_[T1,T1[:,::-1]+m],C=np.r_[C,C*.6],mat='leaf')
def hair_tree():
    import body_kit as K
    D={}; ce=np.array([0,12.,G-252]); ra=np.array([112.,98.,108.]); t=np.linspace(0,np.pi,90); f=np.linspace(0,2*np.pi,161); q=np.stack([np.sin(t)[:,None]*np.cos(f),np.sin(t)[:,None]*np.sin(f),np.cos(t)[:,None]+0*f],-1); V,T=F.grid_mesh(ce+q*ra*.80); op=lambda V:(V[:,1]<-8)&(np.abs(V[:,0])<66)&(G-V[:,2]>250); T=T[~op(V)[T].any(1)]; ui,i=np.unique(T,return_inverse=True); V,T=V[ui],i.reshape(-1,3); T=F.orient(V,T,lambda m:m-ce); add(D,'Crown_Core',V,T,np.tile(hexc(22,78,20),(len(V),1)),'leaf'); r=np.random.default_rng(5); n=300; k=0
    for i in range(n):
        z=1-2*(i+.5)/n; a=i*2.39996; s=np.sqrt(1-z*z); m=np.array([s*np.cos(a),s*np.sin(a),z]); p=ce+m*ra*(.80 if i%2 else .90); row=G-p[2]
        if row>352: continue
        dn=np.array([m[0]*.55,m[1]*.55-.06,-1.]) if z<.93 else np.array([np.cos(a),np.sin(a),-.1]); d=dn-(dn@m)*m; d/=np.linalg.norm(d)+1e-9; d=d+m*r.uniform(.42,.85)+np.cross(m,d)*r.uniform(-.35,.35); L=r.uniform(50,66)*(1. if i%2 else .92); W=L*r.uniform(.30,.36); e=p+d/np.linalg.norm(d)*L
        if p[1]<10 and abs(e[0])<66 and G-e[2]>280: continue
        if p[1]<0 and abs(p[0])<62 and row>262: continue
        k+=1; D[f'Leaf_{k}']=leaf(p-m*4,d,m+.15*r.normal(size=3),L,W,i)
    ap=lambda x,y,row:np.array([x,y,G-row],'f8')
    for i,(x,y,p) in enumerate(((-88,-52,232),(74,-62,198),(-116,-8,300),(112,-14,292),(86,70,226),(-72,78,206),(-80,78,306),(30,108,262))):
        c=ap(x,y,p); m=(c-ce)/ra; c=ce+m/np.linalg.norm(m)*ra*1.08; R=18.; t=np.linspace(0,np.pi,70); f=np.linspace(0,2*np.pi,121); th=t[:,None]; rad=R*(1+.05*np.cos(5*f)*np.sin(th/2+.9)**6*0+.0*f)*(1-.30*np.exp(-(th/.42)**2)-.14*np.exp(-((np.pi-th)/.40)**2)); V,T=F.grid_mesh(np.stack([c[0]+rad*np.sin(th)*np.cos(f)*1.05,c[1]+rad*np.sin(th)*np.sin(f)*1.05,c[2]+rad*np.cos(th)],-1)); T=F.orient(V,T,lambda q:q-c); g=ST.noise(V*[1,1,.2],4.,i,2); C=mix(hexc(206,22,24),hexc(238,56,40),np.clip(.5+.5*g,0,1)); C=mix(C,hexc(250,170,70),.6*st((V[:,2]-c[2])/R,.62,.86)); add(D,f'Apple_{i+1}',V,T,C,'apple'); V,T,_,_,_=tube([c+[0,0,R*.55],c+[.6,0,R*.95],c+[3.,-.5,R*1.38]],[(1.7,1.7),(1.5,1.5),(2.1,2.1)],nu=30,nv=20); add(D,f'Apple_Stem_{i+1}',V,T,np.tile(hexc(92,58,26),(len(V),1)),'wood')
    for nm,s in(('R',-1),('L',1)):
        for part,L_,R_,u0,u1,w,ph in(('Arm',K.ARM,K.ARMR,.42,.86,2.1,.4),('Arm2',K.ARM,K.ARMR,.80,.44,2.2,2.6),('Leg',K.LEG,K.LEGR,.34,.62,1.6,.8),('Leg2',K.LEG,K.LEGR,.66,.42,1.4,3.),('Leg3',K.LEG,K.LEGR,.70,.86,1.5,0.)): x=np.linspace(0,1,40); V,T,_,_,_=tube([limbpt(L_,R_,u0+(u1-u0)*q,ph+w*2*np.pi*q,s,1.6) for q in x],[(3.3*e,3.3*e) for e in np.minimum(1,np.sin(np.pi*np.clip(x,.03,.97))*3.)**.6],nu=240,nv=28); n_=ST.noise(V,6.,2,2); add(D,f'Vine_{part}_{nm}',V,T,mix(hexc(70,142,24),hexc(140,204,48),np.clip(.5+.7*n_,0,1)),'leaf')
        V,T,u,a,_=tube([(s*60,6,G-318),(s*72,14,G-312),(s*84,24,G-300),(s*92,32,G-288)],[(13,5),(12,4.5),(7,3),(.6,.5)],nu=60,nv=50,ref=(0,-.6,.8)); V,N,C=ST.bark(V,F.normals(V,T),T,'hand'); D['Ear_'+nm]=dict(V=V,N=N,T=T,C=C,mat='wood')
    return D
def hair(k): return globals()['hair_'+k]()
if __name__=='__main__':
    import time
    for k in sys.argv[2:]:
        t=time.time(); D=hair(k)
        if k=='shadow': E=face_shadow(); E.pop('_skin'); pickle.dump(E,open(f'{sys.argv[1]}/shadow_face.pkl','wb'))
        pickle.dump(D,open(f'{sys.argv[1]}/{k}_hair.pkl','wb')); print(k,round(time.time()-t),'s',len(D),sum(len(e['T']) for e in D.values()))
