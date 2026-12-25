"""Hair and head pieces of the slim heroes. hair(k) -> pieces. Each crystal, flame, leaf, puff and wrap is its own closed 3D piece. Points are (x, y back, row)."""
import numpy as np,sys,pickle; from scipy import ndimage as nd; import wind_face as F, wind_hair as HR, wind_body as B, styles as ST
G=812.; cv,st,mix,hexc=F.cv,F.st,F.mix,F.hexc; skull=HR.skull; Vol,smin,smax,add,tube=B.Vol,B.smin,B.smax,B.add,B.tube; P3=lambda q:np.array([q[0],q[1],G-q[2]],'f8')
# ---------- crystals
def gem(tris,seed,c0=None,dark=.0,mat='ice'):
    """flat cut faces, each with its own tone, clouds inside and a thin light on the edges"""
    r=np.random.default_rng(seed); K=13; ij=[(a,b) for a in range(K) for b in range(K-a)]; ix={q:n for n,q in enumerate(ij)}; B=np.array([(a,b,K-1-a-b) for a,b in ij],'f8')/(K-1); T0=np.array([(ix[a,b],ix[a+1,b],ix[a,b+1]) for a,b in ij if a+b<K-1]+[(ix[a+1,b],ix[a+1,b+1],ix[a,b+1]) for a,b in ij if a+b<K-2]); P=np.array(tris,'f8'); m=P.reshape(-1,3).mean(0) if c0 is None else c0; Vs=[];Ns=[];Cs=[];Ts=[]
    for k,t in enumerate(P):
        nr=np.cross(t[1]-t[0],t[2]-t[0]); L=np.linalg.norm(nr); 
        if L<1e-6: continue
        nr/=L; ce=t.mean(0); cc=m if np.ndim(m)==1 else m[k]; f=1 if nr@(ce-cc)>0 else -1; nr*=f; V=B@t; hh=[L/(np.linalg.norm(t[(q+1)%3]-t[(q+2)%3])+1e-9) for q in range(3)]; ed=(B*np.array(hh)).min(1); cl=.5+.5*ST.noise(V,10.,3+seed%5,3); to=r.beta(1.1,1.2); C=mix(hexc(0,108,230),hexc(120,214,255),np.clip(to*.95+.55*(cl-.5)-dark,0,1)); C=mix(C,hexc(196,240,255),.45*st(cl,.66,.96)); C=mix(C,hexc(206,244,255),.5*(1-st(ed,0,.45))+.13*(1-st(ed,.3,3.))); Vs.append(V); Ns.append(np.tile(nr,(len(V),1))); Cs.append(C); Ts.append((T0 if f>0 else T0[:,::-1])+sum(map(len,Vs[:-1])))
    return dict(V=np.concatenate(Vs),N=np.concatenate(Ns),T=np.concatenate(Ts),C=np.concatenate(Cs),mat=mat)
def crystal(base,tip,w,th=.72,out=None,seed=0,wide=.34,n=None,b0=.02):
    """an irregular cut crystal: twisted rings of corners joined by triangles, so no two faces are alike"""
    r=np.random.default_rng(seed); a,b=P3(base),P3(tip); L=np.linalg.norm(b-a); t=(b-a)/L; o=(a+b)/2-np.array([0,5.,G-285]) if out is None else np.array(out,'f8'); o=o-(o@t)*t; o/=np.linalg.norm(o); s=np.cross(t,o); n=n or int(r.integers(4,7)); R=[]
    for q,(u,k) in enumerate(((.20,.86),(.42,1.),(.70,.58)) if w>17 else ((.22,.9),(.52,.86),(.78,.44))): an=(np.arange(n)+.5*(q%2)+r.uniform(-.22,.22,n))*2*np.pi/n; rr=k*r.uniform(.86,1.12,n); uu=u+r.uniform(-.09,.09,n); R.append([a+t*L*uu[i]+s*np.sin(an[i])*w*rr[i]+o*np.cos(an[i])*w*th*rr[i] for i in range(n)])
    b=b+s*r.uniform(-.05,.05)*L; T=[]
    for i in range(n): T.append((a,R[0][i],R[0][(i+1)%n])); T.append((b,R[2][i],R[2][(i+1)%n]))
    for q in(0,1):
        A,B_=R[q],R[q+1]
        for i in range(n):
            j=(i+1)%n
            if q==0: T+=[(A[i],A[j],B_[i]),(A[j],B_[i],B_[j])]
            else: T+=[(A[i],A[j],B_[j]),(A[i],B_[i],B_[j])]
    T=np.array(T); ax=np.array([a+t*((q.mean(0)-a)@t) for q in T]); return gem(T,seed,ax)
def limb_at(part,u,a,s,h=0.):
    import body_kit as K
    p=limbpt(K.ARM if part=='Arm' else K.LEG,K.ARMR if part=='Arm' else K.LEGR,u,a,s,h); q=limbpt(K.ARM if part=='Arm' else K.LEG,K.ARMR if part=='Arm' else K.LEGR,u,a,s,h+10); return p,(q-p)/10
ICE_C=[((0,-74,286),(0,24,130),36,.62),((0,-20,205),(0,66,150),30,.6),((0,22,215),(0,112,160),33,.6),((0,42,245),(0,142,203),33,.6),((0,48,280),(0,146,252),30,.6),((0,42,315),(0,126,310),25,.6),((0,28,342),(0,86,356),19,.6)]
ICE_P=[((25,-68,276),(55,20,157),27,.6),((48,-50,272),(107,22,202),26,.6),((62,-28,288),(128,30,255),20,.62),((60,-4,312),(113,30,307),16,.65),((55,4,336),(86,36,346),13,.7),((42,-22,232),(80,58,185),21,.65),((28,20,216),(54,112,182),28,.6),((48,14,240),(98,92,222),26,.6),((26,42,252),(46,140,230),27,.6),((48,28,276),(97,104,272),24,.6),((24,46,292),(40,140,288),24,.6),((46,26,312),(80,102,318),20,.6),((21,36,330),(38,108,338),19,.6),((40,20,338),(62,74,350),15,.65),((61,6,262),(116,62,240),19,.6),((61,6,298),(108,68,296),17,.6),((14,-10,214),(30,86,148),24,.6)]
def hair_ice():
    D={}; r=np.random.default_rng(12); big=[]
    for i,(a,b,w,th) in enumerate(ICE_C): D[f'Crystal_{i+1}']=crystal(a,b,w*1.08,th*1.1,seed=i+3); big.append((a,b,w))
    for i,(a,b,w,th) in enumerate(ICE_P):
        for nm,s in(('R',-1),('L',1)): z=r.uniform(.86,1.14); A=np.array(a)*[s,1,1]; B_=A+(np.array(b)*[s,1,1]-A)*z+r.uniform(-5,5,3); D[f'Crystal_{i+1}_{nm}']=crystal(A,B_,w*r.uniform(.95,1.25),th*1.12,seed=i*2+(s>0)+20); big.append((A,B_,w))
    # smaller shards of every size growing between the big ones
    k=0
    for a,b,w in big:
        a,b=np.array(a,'f8'),np.array(b,'f8'); d=b-a; L=np.linalg.norm(d); d/=L; e=np.cross(d,[0,0,1.]); e/=np.linalg.norm(e)+1e-9; f=np.cross(d,e)
        for m in range(2):
            an=r.uniform(0,6.3); sd=e*np.cos(an)+f*np.sin(an); p=a+d*L*r.uniform(.10,.34)+sd*w*.45; l=L*r.uniform(.34,.62); q=p+(d+sd*r.uniform(.35,.8))/1.2*l
            if q[1]<-52 and q[2]>262 or (p[1]<-40 and p[2]>268): continue
            k+=1; D[f'Shard_{k}']=crystal(p,q,w*r.uniform(.34,.55),r.uniform(.65,.95),seed=200+k)
    for nm,s in(('R',-1),('L',1)):
        D['Ear_'+nm]=crystal((s*56,0,336),(s*76,20,286),15,.55,(s,-.35,0),seed=90+s)
        for part,L_ in(('Arm',((.42,1.5,20,6.5),(.52,2.2,25,8),(.60,1.2,18,6),(.70,1.9,22,7),(.50,3.2,18,6.5),(.66,2.8,15,5))),('Leg',((.42,1.5,20,8),(.50,2.3,27,9.5),(.58,1.3,22,8),(.64,2.9,20,7.5),(.44,3.3,18,7.5),(.55,.3,13,7)))):
            for m,(u,a,l,w) in enumerate(L_): p,nn=limb_at(part,u,a,s,-4.); q=p+nn*l*.72+np.array([0,.10*l,.85*l]); D[f'{part}_Crystal_{m+1}_{nm}']=crystal((p[0],p[1],G-p[2]),(q[0],q[1],G-q[2]),w,.8,nn,seed=300+m+10*(s>0)+(50 if part=='Leg' else 0))
    for i,(x,y,p,l) in enumerate(((-168,-20,196,9),(-150,10,150,6),(150,-14,170,8),(172,6,250,6),(-176,0,300,7),(166,-10,360,8),(-160,-30,420,6.5),(-120,-40,110,5),(118,0,120,6.5),(176,-20,470,5))): q=np.array([.3*np.sin(i*2.),.2,1.]); q=q/np.linalg.norm(q)*l*1.5; D[f'Chip_{i+1}']=crystal((x-q[0],y-q[1],p+q[2]),(x+q[0],y+q[1],p-q[2]),l*.72,.85,(0,-1,.1),seed=400+i,n=5)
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
    """one flowing body of water: a wave that sweeps over the head and curls, foam lying on it, splashes and drops"""
    D={}; q=lambda x,y,p:np.array([x,y,G-p],'f8'); v=Vol((-172,-92,G-352),(136,142,G-112),1.2); X=v.P; g=(np.sqrt((X[0]/75)**2+((X[1]-7)/71)**2+((X[2]-(G-270))/79)**2)-1)*71
    CH=[([(70,-14,206),(32,-36,188),(-14,-44,178),(-60,-42,178),(-100,-34,190),(-130,-28,216),(-144,-24,248),(-139,-24,277),(-121,-26,290),(-105,-28,281),(-106,-28,266),(-113,-28,262)],[36,41,41,38,33,27,21,15.5,11.5,8.5,6.,3.]),
     ([(40,30,196),(-6,34,180),(-56,30,182),(-98,20,200),(-120,8,232)],[36,40,38,31,18]),
     ([(6,-6,178),(-10,-8,156),(-30,-10,142),(-48,-12,140),(-57,-12,149)],[27,17,10,6,2.6]),([(48,-2,176),(40,-4,152),(24,-6,134),(6,-8,127),(-5,-8,134)],[27,18,11,6,2.4]),([(76,8,196),(92,8,176),(96,6,158),(88,4,146)],[24,14,8,2.6]),
     ([(56,-6,206),(86,2,236),(98,8,270),(98,10,298),(108,8,316),(119,4,312)],[36,30,23,15,8,2.8]),([(70,-22,240),(88,-22,268),(102,-24,284),(112,-26,278)],[17,12,7,2.6]),
     ([(0,42,236),(0,48,280),(0,40,318)],[50,45,30]),([(-34,34,246),(-52,40,292),(-66,48,322),(-82,58,336),(-98,66,332)],[36,26,15,7.5,1.6]),([(40,36,246),(56,42,292),(70,50,322),(86,60,336),(102,68,331)],[36,26,15,7.5,1.6]),([(-20,58,280),(-34,66,316),(-50,74,340),(-66,82,346)],[30,22,12,1.8]),([(16,60,280),(28,70,318),(40,80,344),(56,90,350)],[30,22,12,1.8]),([(0,62,250),(-2,66,300),(-8,72,338),(-18,80,354)],[40,30,16,2.]),
     ([(-58,-8,282),(-74,-4,306),(-90,2,322),(-108,8,320)],[15,10,6,1.5]),([(-58,4,314),(-72,12,336),(-88,20,348),(-103,26,343)],[13,8.5,5,1.4]),([(60,6,318),(74,14,338),(90,22,348),(104,28,342)],[13,8.5,5,1.4])]
    for P,R in CH: g=smin(g,B.chain(X,[q(*p) for p in P],R,6.),8.)
    V,T=v.mesh(g,.9); N=F.normals(V,T); row=G-V[:,2]; w=V+7*np.stack([ST.noise(V,34.,2),ST.noise(V,34.,3),ST.noise(V,34.,4)],1); right=st(V[:,0],40,92)*st(row,196,236); t=1.*(.55*(G-w[:,2])+.62*w[:,1]-.10*w[:,0])+right*0; rd=np.sin(t*.135+1.6*ST.noise(V,40.,6))*.75+np.sin(t*.33+2.2*ST.noise(V,32.,5))*.35; W=V+N*(1.15*rd)[:,None]; M=F.normals(W,T); C=mix(hexc(0,136,220),hexc(26,198,248),np.clip(.52+.35*rd+.30*N[:,2],0,1)); C=mix(C,hexc(132,240,255),.70*st(rd,.42,.95)); C=mix(C,hexc(0,96,190),.55*st(-rd,.45,1.)); ln=np.abs(np.sin(t*.105+1.9*ST.noise(V,46.,7)+.5*ST.noise(V,14.,8))); C=mix(C,hexc(172,248,255),.62*(1-st(ln,.02,.13))); D['Wave']=dict(V=W,N=M,T=T,C=C,mat='water')
    # foam: thick at the crest, ends in round fingers
    fr=lambda s_,k:ST.noise(V,s_,k,1); e=.8*fr(26.,3)+.45*fr(12.,6); a1=(V[:,0]-(26+.30*(row-150)))/22; a1=np.minimum(a1,(300-row)/20)+0; a1=np.minimum(a1,(N[:,2]+.75)/.5); a2=np.minimum((N[:,2]-.42)/.34,(232-row)/22); a2=np.minimum(a2,(40-V[:,1])/22); a2=np.minimum(a2,(134-np.abs(V[:,0]))/10); f=np.maximum(a1,a2)+1.15*e-.25; m=np.clip(f/.8,0,1); lump=ST.noise(V,9.,5,2); th=-1.2+m**.5*(8.5+2.6*lump); W=V+N*th[:,None]; W=W+0*N; k=(m>.004)[T].any(1); T2=T[k]; ui,i=np.unique(T2,return_inverse=True); W,T2=W[ui],i.reshape(-1,3); n_=len(W); from scipy.sparse import coo_matrix; E=np.r_[T2[:,[0,1]],T2[:,[1,2]],T2[:,[2,0]]]; A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n_,n_)).tocsr(); A=A+A.T; dg=np.asarray(A.sum(1)).ravel()
    for _ in range(3): W=.5*W+.5*(A@W)/dg[:,None]
    N2=F.normals(W,T2); C=mix(hexc(150,214,250),hexc(252,254,255),np.clip(.50+.5*m[ui]+.18*lump[ui]+.15*N2[:,2],0,1)); C=mix(C,hexc(96,200,246),.6*(1-st(m[ui],.0,.35))); D['Foam']=dict(V=W,N=N2,T=T2,C=C,mat='foam')
    col=lambda V,N,n:mix(hexc(0,150,228),hexc(150,240,255),np.clip(.45+.6*N[:,2]+.2*n,0,1))
    for i,(x,y,p,l,a) in enumerate(((-150,-30,190,7,.6),(-160,-20,250,4.5,2.),(-146,-26,316,9.5,2.6),(148,-10,190,6,.4),(156,0,262,5,1.2),(140,-14,330,7.5,2.2),(-168,-10,400,5,.3),(158,-20,430,5.5,1.),(-100,-20,136,4.5,1.8),(110,0,134,5,2.9),(-176,-30,480,4,.5),(172,-10,520,4.6,2.))): t=np.linspace(-1,1,6); P=[(x+l*1.5*b_*np.cos(a)+l*.7*b_*b_*np.sin(a),y,p+l*1.5*b_*np.sin(a)-l*.7*b_*b_*np.cos(a),l*(.92-.50*(b_+1)/2)) for b_ in t]; D[f'Chip_{i+1}']=blobs(P,l*.8,col,'water',.55,.0)
    r=np.random.default_rng(4)
    for nm,s in(('R',-1),('L',1)):
        for part in('Arm','Leg'):
            for m in range(5): p,nn=limb_at(part,r.uniform(.4,.86),r.uniform(-1.6,1.9),s,-1.6); R_=r.uniform(2.2,4.4); D[f'{part}_Bubble_{m+1}_{nm}']=blobs([(p[0],p[1],G-p[2],R_)],1.,lambda V,N,n:mix(hexc(40,196,250),hexc(214,250,255),st(N[:,2]-.4*N[:,1],.1,1.)),'water',.45,0.)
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
def leaf(o,d,n,L,W,sd,tone=0.):
    """a broad puffy leaf with a soft point, a midrib and side veins"""
    r=np.random.default_rng(sd); o,d,n=[np.array(q,'f8') for q in(o,d,n)]; d/=np.linalg.norm(d); n-=(n@d)*d; n/=np.linalg.norm(n); s=np.cross(d,n); u=np.linspace(0,1,38)[:,None]; v=np.linspace(-1,1,23)[None]; w=W*np.where(u<.42,np.sin(np.pi/2*np.clip(u/.42,0,1))**.6,(1-np.clip((u-.42)/.58,0,1)**1.7)**.95); se=np.abs(((u*5.+.1)%1)*2-1); w=w*(1+.055*(se-.5)*(np.abs(v)>.7)*np.sin(np.pi*u)); dr=r.uniform(.10,.30); puff_=.46*W*(1-np.abs(v)**2.2)*np.sin(np.pi*u)**.7; V=o+d*(L*u+0*v)[...,None]+s*(w*v)[...,None]+n*(puff_-dr*L*u**2-1.3*np.exp(-(v/.085)**2)*np.sin(np.pi*u)**.4-.6*np.exp(-(((u*5-1.1*np.abs(v))%1-.5)/.11)**2)*np.sin(np.pi*u))[...,None]; V1,T1=F.grid_mesh(V); T1=F.orient(V1,T1,lambda m:n+0*m); N1=F.normals(V1,T1); m=len(V1); u_=np.broadcast_to(u,V.shape[:2]).ravel(); v_=np.broadcast_to(v,V.shape[:2]).ravel(); C=mix(hexc(10,72,26),hexc(128,214,54),np.clip(-.04+.95*u_+tone+r.uniform(-.10,.12),0,1)); C=mix(C,hexc(186,242,110),.42*np.exp(-(v_/.07)**2)*(1-u_*.4)+.55*st(np.abs(v_),.84,1.)*st(u_,.2,.6)+.5*st(u_,.86,1.)); return dict(V=np.r_[V1,V1-N1*1.],N=np.r_[N1,-N1],T=np.r_[T1,T1[:,::-1]+m],C=np.r_[C,C*.55],mat='leaf')
def sprout(D,nm,p,d,n,L): D[nm]=leaf(p,d,n,L,L*.42,int(abs(p[0])*7)%97,.15)
def hair_tree():
    """a wide crown built from puffy clumps, each a rosette of broad leaves; apples sit between them"""
    import body_kit as K
    D={}; r=np.random.default_rng(8); ce=np.array([0,12.,G-240]); k=0; CL=[(0,-66,212,40),(-40,-60,218,40),(40,-60,218,40),(0,-52,180,50),(-52,-46,190,52),(52,-46,190,52),(-100,-26,222,54),(100,-26,222,54),(-114,-12,272,50),(114,-12,272,50),(-100,2,318,44),(100,2,318,44),(-26,-2,150,52),(30,0,150,52),(-82,14,176,54),(82,14,176,54),(-116,34,234,54),(116,34,234,54),(-104,48,296,50),(104,48,296,50),(0,60,156,54),(-58,72,186,56),(58,72,186,56),(-66,94,246,58),(66,94,246,58),(0,106,214,58),(0,112,276,56),(-56,86,312,50),(56,86,312,50),(0,84,338,40)]
    for ci,(x,y,p,R) in enumerate(CL):
        c=np.array([x,y,G-p],'f8'); o=(c-ce)/[1,1,1.05]; o/=np.linalg.norm(o); o=o+[0,-.12,.18]; o/=np.linalg.norm(o); a=np.cross(o,[.13,.2,1.]); a/=np.linalg.norm(a); b=np.cross(o,a); V,T=F.grid_mesh(c+np.stack([(np.sin(t)*np.cos(f)*a[i]+np.sin(t)*np.sin(f)*b[i]+np.cos(t)*o[i])*R*.60 for i in range(3)],-1)) if False else (None,None)
        t=np.linspace(0,np.pi,26)[:,None]; f=np.linspace(0,2*np.pi,49)[None]; V,T=F.grid_mesh(c-o*R*.18+(R*.66)*(np.sin(t)*np.cos(f))[...,None]*a+(R*.66)*(np.sin(t)*np.sin(f))[...,None]*b+(R*.66)*(np.cos(t)+0*f)[...,None]*o); add(D,f'Clump_{ci+1}',V,F.orient(V,T,lambda m:m-c),np.tile(hexc(24,92,28),(len(V),1)),'leaf')
        for ring,(ph,m,ln) in enumerate(((.12,3,.92),(.55,6,.98),(1.02,8,1.02),(1.46,9,1.02))):
            for q in range(m):
                an=(q+.5*(ring%2)+r.uniform(-.18,.18))*2*np.pi/m; ph_=ph+r.uniform(-.08,.08); mm=o*np.cos(ph_)+(a*np.cos(an)+b*np.sin(an))*np.sin(ph_); d=-o*np.sin(ph_)+(a*np.cos(an)+b*np.sin(an))*np.cos(ph_); L=R*ln*r.uniform(.9,1.12); base=c+mm*R*(.62+.02*ring); d=d+mm*r.uniform(.30,.85); d/=np.linalg.norm(d); e=base+d*L; er=G-e[2]; br=G-base[2]; lim=274+.42*max(0,abs(e[0])-16)
                if (e[1]<6 and abs(e[0])<67 and er>lim) or (base[1]<0 and abs(base[0])<58 and br>256): continue
                if er>372: continue
                k+=1; D[f'Leaf_{k}']=leaf(base-d*L*.12,d,mm,L,L*r.uniform(.42,.52),ci*50+q+ring*13,.16-.10*ring+.10*o[2])
    for i,(x,y,p) in enumerate(((-92,-72,226),(74,-82,200),(-124,-46,296),(122,-46,288),(112,84,222),(-104,92,204),(-96,104,300),(36,142,250),(104,92,312))):
        c=np.array([x,y,G-p],'f8'); R=24.; t=np.linspace(0,np.pi,80)[:,None]; f=np.linspace(0,2*np.pi,141); rad=R*(1-.34*np.exp(-(t/.40)**2)-.18*np.exp(-((np.pi-t)/.38)**2)+.035*np.cos(5*f)*st(t[:,0],1.9,2.9)[:,None]); V,T=F.grid_mesh(np.stack([c[0]+rad*np.sin(t)*np.cos(f)*1.06,c[1]+rad*np.sin(t)*np.sin(f)*1.06,c[2]+rad*np.cos(t)],-1)); T=F.orient(V,T,lambda q:q-c); g=ST.noise(V*[1,1,.18],4.,i,2); C=mix(hexc(200,20,22),hexc(240,62,44),np.clip(.5+.55*g+.2*(V[:,2]-c[2])/R,0,1)); C=mix(C,hexc(248,186,84),.55*st((V[:,2]-c[2])/R,.60,.84)); add(D,f'Apple_{i+1}',V,T,C,'apple'); V,T,_,_,_=tube([c+[0,0,R*.5],c+[.6,0,R*.95],c+[3.4,-.5,R*1.42]],[(1.8,1.8),(1.5,1.5),(2.3,2.3)],nu=30,nv=20); add(D,f'Apple_Stem_{i+1}',V,T,np.tile(hexc(96,60,26),(len(V),1)),'wood'); sprout(D,f'Apple_Leaf_{i+1}',c+[1.5,0,R*1.0],(1,-.2,.45),(-.3,-.5,1),17.)
    for nm,s in(('R',-1),('L',1)):
        for part,L_,R_,u0,u1,w,ph,th in(('Arm',K.ARM,K.ARMR,.46,.80,1.25,.2,4.6),('Arm2',K.ARM,K.ARMR,.84,.54,1.0,3.4,4.),('Leg',K.LEG,K.LEGR,.36,.60,1.2,.5,5.2),('Leg2',K.LEG,K.LEGR,.78,.58,1.05,3.,4.6)):
            x=np.linspace(0,1,40); en=np.minimum(1,np.sin(np.pi*np.clip(x,.02,.98))*4.)**.6; V,T,_,_,_=tube([limbpt(L_,R_,u0+(u1-u0)*q+.012*np.sin(q*17),ph+w*2*np.pi*q,s,2.2) for q in x],[(th*e,th*e) for e in en],nu=240,nv=30); n_=ST.noise(V,7.,2,2); add(D,f'Vine_{part}_{nm}',V,T,mix(hexc(70,120,26),hexc(146,190,56),np.clip(.5+.6*n_+.25*F.normals(V,T)[:,2],0,1)),'leaf')
            for m,q in enumerate((.12,.55,.93)): p=limbpt(L_,R_,u0+(u1-u0)*q,ph+w*2*np.pi*q,s,4.); p2=limbpt(L_,R_,u0+(u1-u0)*q,ph+w*2*np.pi*q,s,14.); nn=(p2-p)/10; sprout(D,f'Vine_{part}_Leaf_{m+1}_{nm}',p,nn*.8+np.array([0,0,.8 if m%2 else .5]),nn*.4+np.array([0,-.8,.3]),17+4*(m==1))
        V,T,u,a,_=tube([(s*58,4,G-326),(s*72,12,G-318),(s*88,22,G-304),(s*102,30,G-288)],[(15,6),(14,5.5),(8.5,3.6),(.6,.5)],nu=80,nv=60,ref=(0,-.6,.8)); V,N,C=ST.bark(V,F.normals(V,T),T,'head'); D['Ear_'+nm]=dict(V=V,N=N,T=T,C=C,mat='wood')
    for n_,e_ in D.items():
        if n_.startswith(('Clump','Leaf','Apple')): e_['V']=(e_['V']-[0,0,G-240])*[1.13,1.04,.95]+[0,0,G-240]
    for i,(x,y,p,a) in enumerate(((-172,-20,236,.4),(168,-10,206,2.4),(-168,-30,420,1.),(166,-20,404,2.8),(-160,-10,540,.2),(160,-30,560,2.))): D[f'Chip_{i+1}']=leaf((x,y,G-p),(np.cos(a),-.2,np.sin(a)),(-.4*np.sin(a),-1,.4),26,9.5,i,.2)
    return D
def headfit(D):
    """the head as big as in the pictures and close to the collar"""
    for n,e in D.items():
        if not n.startswith(('Arm','Leg','Vine','Chip')): e['V']=(e['V']-[0,8,G-372])*1.13+[0,8,G-379]
    return D
def hair(k): return headfit(globals()['hair_'+k]())
if __name__=='__main__':
    import time
    for k in sys.argv[2:]:
        t=time.time(); D=hair(k)
        if k=='shadow': E=headfit({a:b for a,b in face_shadow().items() if a!='_skin'}); pickle.dump(E,open(f'{sys.argv[1]}/shadow_face.pkl','wb'))
        pickle.dump(D,open(f'{sys.argv[1]}/{k}_hair.pkl','wb')); print(k,round(time.time()-t),'s',len(D),sum(len(e['T']) for e in D.values()))
