"""arena.py <scratch> <view> <out.png> [w h spp] : the detailed 3v3 stadium. Views: main, goal, outside, fans, top"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
S,view,out=sys.argv[1:4]; W_,H_,SPP=(int(q) for q in (sys.argv[4:7] or (720,480,16))); TEX=S+'/tex/'; WEB=view=='web'
if WEB: import web_export as WX; from web_export import tubes,box,ball,many
reset(); sc=bpy.context.scene; g=np.random.default_rng(11)
L,WD=30.,18.; R=ring(18.6,12.6,5.4,.5); P,N,_=R; n=len(P)
VW=dict(main=dict(loc=(-18.2,-11.2,10.6),to=(3.8,1.8,2.5),lens=21,exp=-.75),goal=dict(loc=(4.2,-5.0,1.35),to=(12.0,.1,2.15),lens=29,exp=-.75),outside=dict(loc=(-58,-66,21),to=(0,0,7.5),lens=33,exp=.45),fans=dict(loc=(-6.5,-3.0,5.4),to=(-3.5,20,5.0),lens=50,exp=-.7),top=dict(loc=(0,-2,62),to=(0,0,0),lens=30,exp=-.5),heroes=dict(loc=(5.6,-5.6,1.5),to=(11.4,-.8,1.75),lens=34,exp=-.75))
def nodes(M): return M.node_tree.nodes,M.node_tree.links,next(q for q in M.node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs
def img(M,file,uv=True,e=0.,ext='REPEAT'):
    N_,L_,B=nodes(M); t=N_.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(TEX+file,check_existing=True); t.extension=ext; L_.new(t.outputs[0],B['Base Color'])
    if e: L_.new(t.outputs[0],B['Emission Color']); B['Emission Strength'].default_value=e
    return t
# ------------------------------------------------------------------ pitch: real grass blades, colour from one drawing
def grassmat(name,k,r):
    M=mat(name,(80,150,50),r); N_,L_,B=nodes(M); t=img(M,'pitch.png',ext='EXTEND'); q=N_.new('ShaderNodeNewGeometry'); m=N_.new('ShaderNodeMapping'); m.vector_type='POINT'; m.inputs['Scale'].default_value=(1/36,1/24,1); m.inputs['Location'].default_value=(.5,.5,0); L_.new(q.outputs['Position'],m.inputs[0]); L_.new(m.outputs[0],t.inputs[0]); h=N_.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=k; L_.new(t.outputs[0],h.inputs['Color']); L_.new(h.outputs[0],B['Base Color']); return M
gx,gy=17.8,11.8; mesh('Pitch',[(-gx,-gy,.0),(gx,-gy,.0),(gx,gy,.0),(-gx,gy,.0)],[(0,1,2,3)],grassmat('soil',.62,.95))
def tile(m,seed):
    q=np.random.default_rng(seed); x,y=q.uniform(-.5,.5,(2,m)); a=q.uniform(0,2*PI,m); h=q.uniform(.028,.05,m); w=q.uniform(.004,.007,m); b=q.uniform(-.018,.018,(2,m)); V=np.stack([np.stack([x-w*np.cos(a),y-w*np.sin(a),0*x],1),np.stack([x+w*np.cos(a),y+w*np.sin(a),0*x],1),np.stack([x+b[0],y+b[1],h],1)],1).reshape(-1,3); o=mesh('Grass',V,np.arange(3*m).reshape(-1,3),grassmat('blades',1.22,.6)); return o
gt=[] if WEB else [tile(9000 if view in('goal','heroes') else 4200,i) for i in range(3)]
for i,x in enumerate([] if WEB else np.arange(-gx+.5,gx)):
    for j,y in enumerate(np.arange(-gy+.5,gy)): o=bpy.data.objects.new('Grass',gt[(i*7+j*3)%3].data); o.location=(x,y,0); o.rotation_euler=(0,0,PI/2*((i*5+j*11)%4)); sc.collection.objects.link(o)
for o in gt: bpy.data.objects.remove(o)
GW,GH=3.6,2.1 # 2026-12-26: a second step smaller (.87) for more room (4.1 x 2.4, HS .31 before; 4.8 x 2.8, HS .37 first).
# goal and Stone sizes come from balance.py
goal(-L/2,-1,GW,GH,1.5); goal(L/2,1,GW,GH,1.5)
for x in(-L/2,L/2):
    for y in(-WD/2,WD/2): tubes('Corner_Pole',[((x,y,0),(x,y,1.5))],.025,mat('pole',(250,214,60),.4),10); s_=-np.sign(x); mesh('Corner_Flag',[(x,y,1.5),(x,y,1.12),(x+s_*.42,y+.08,1.30)],[(0,1,2)],mat('flagred',(226,40,46),.7))
mesh('Track',[(-30,-24,-.02),(30,-24,-.02),(30,24,-.02),(-30,24,-.02)],[(0,1,2,3)],mat('track',(44,52,74),.6,noise=.1,scale=4.))
# ------------------------------------------------------------------ LED boards with pictures that run round the ring
def ledring(name,off,z0,z1,file,length,e,lean=0.,back=True):
    Q=P+N*off; D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[Q,Q[:1]],axis=0),axis=1))]; k=max(round(D[-1]/length),1); u=D/D[-1]*k; QQ=np.r_[Q,Q[:1]]; NN=np.r_[N,N[:1]]; V=np.r_[np.c_[QQ,np.full(n+1,z0)],np.c_[QQ+NN*lean,np.full(n+1,z1)]]; F=[(i,i+1,n+2+i,n+1+i) for i in range(n)]; M=mat(name,(20,20,20),.25,coat=.4); img(M,file,e=e); o=mesh(name,V,F,M); uv=o.data.uv_layers.new(name='UV'); U=np.r_[np.c_[-u,0*u],np.c_[-u,0*u+1]]; li=np.empty(len(o.data.loops),'i4'); o.data.loops.foreach_get('vertex_index',li); uv.data.foreach_set('uv',U[li].astype('f4').ravel())
    if back: sweep(name+'_Case',R,[(off+.02,z0-.08),(off+.02+lean,z1+.05),(off+.22+lean,z1+.05),(off+.22,z0-.08)],mat('dark',(22,26,38),.4,.3))
ledring('LED_Pitch',-.75,.10,.98,'led.png',56.,1.5,.10)
# ------------------------------------------------------------------ seats and people
def capsule(a,b,r0,r1,nu=8,cap=2):
    a,b=np.array(a,'f8'),np.array(b,'f8'); d=(b-a)/np.linalg.norm(b-a); u=np.cross(d,[1.,0,0] if abs(d[0])<.9 else [0,1.,0]); u/=np.linalg.norm(u); w=np.cross(d,u); A=np.arange(nu)*2*PI/nu; rows=[]
    for t in np.linspace(-PI/2,0,cap+1): rows.append((a+d*r0*math.sin(t),max(r0*math.cos(t),1e-3)))
    for t in np.linspace(0,PI/2,cap+1): rows.append((b+d*r1*math.sin(t),max(r1*math.cos(t),1e-3)))
    V=np.concatenate([c+r*(np.cos(A)[:,None]*u+np.sin(A)[:,None]*w) for c,r in rows]); m=len(rows); F=np.array([[i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j] for i in range(m-1) for j in range(nu)]); return V,F
if WEB: capsule=WX.capsule
def person(pose):
    """parts: 0 skin 1 hair 2 shirt 3 trousers 4 shoes 5 scarf"""
    up=pose in('cheer','one','scarf'); z=.0 if not up else .0; X=[]; A=lambda p,q:X.append((p,q)); hip=.47 if not up else .84; sh=hip+.42
    if up: [A(3,capsule((s*.09,0,hip),(s*.10,-.02,.10),.085,.06)) for s in(-1,1)]; [A(4,capsule((s*.10,.02,.05),(s*.10,-.12,.05),.05,.045,6,1)) for s in(-1,1)]
    else: [A(3,capsule((s*.09,.06,hip),(s*.10,-.30,hip+.01),.085,.07)) for s in(-1,1)]; [A(3,capsule((s*.10,-.31,hip),(s*.10,-.28,.10),.065,.05)) for s in(-1,1)]; [A(4,capsule((s*.10,-.27,.05),(s*.10,-.38,.05),.05,.045,6,1)) for s in(-1,1)]
    b=.05 if not up else 0.; A(2,capsule((0,b,hip+.04),(0,b,sh-.05),.15,.175,10,3)); A(0,capsule((0,b-.01,sh+.05),(0,b-.02,sh+.12),.05,.05,8,1)); hd=(0,b-.03,sh+.235); V,F=ball(.118,hd,12,9,1.15); A(0,(V,F)); V,F=ball(.128,(0,b-.008,sh+.262),12,9,1.12); keep=np.array([not(V[f][:,1].mean()<b-.07 and V[f][:,2].mean()<sh+.30) for f in F]); A(1,(V,F[keep]))
    [A(1,ball(.018,(s*.042,b-.135,sh+.245),6,5,1.5)) for s in(-1,1)]
    J=lambda s:(s*.20,b,sh-.05)
    H=dict(sit=lambda s:((s*.27,b-.10,sh-.27),(s*.11,b-.33,hip+.10)),clap=lambda s:((s*.29,b-.14,sh-.22),(s*.03,b-.34,sh-.05)),cheer=lambda s:((s*.36,b-.04,sh+.16),(s*.30,b-.06,sh+.44)),one=lambda s:((s*.34,b-.04,sh+.15),(s*.24,b-.08,sh+.45)) if s>0 else ((s*.30,b-.02,sh-.27),(s*.26,b-.12,sh-.48)),scarf=lambda s:((s*.35,b-.04,sh+.14),(s*.33,b-.07,sh+.40)))[pose]
    for s in(-1,1): e,h=H(s); A(2,capsule(J(s),e,.068,.055)); A(0,capsule(e,h,.047,.038)); A(0,ball(.052,h,7,5))
    if pose=='scarf': z_=sh+.40; V,F=bx((.86,.02,.15),(0,b-.09,z_-.05)); A(5,(V,F))
    elif pose in('sit','one'): V,F=capsule((-.10,b-.02,sh+.05),(.10,b-.02,sh+.05),.075,.075,8,2); A(5,(V,F))
    V=[];F=[];K=[];m=0
    for p,(v,f) in X: V.append(v); F.append(f+m); K+=[p]*len(v); m+=len(v)
    return np.concatenate(V),np.concatenate(F),np.array(K)
PEOPLE={k:person(k) for k in('sit','clap','cheer','one','scarf')}
SK=[(255,214,180),(240,190,150),(214,158,116),(160,108,72),(112,74,50)]; HR=[(34,24,20),(66,42,26),(120,78,40),(196,150,80),(24,24,30)]; TR=[(34,44,80),(40,40,46),(90,84,78),(60,80,120)]
def crowd(T,home):
    """T: list of (x,y,z,rot,scale)"""
    if not len(T): return
    T=np.array(T); k=g.choice(5,len(T),p=[.34,.22,.18,.12,.14])
    for i,p in enumerate(PEOPLE):
        t=T[k==i]; V,F,K=PEOPLE[p]; m=len(t)
        if not m: continue
        pal=np.zeros((m,6,3)); c=lambda O:np.array([lin(q) for q in O]); pal[:,0]=c(SK)[g.choice(5,m,p=[.3,.3,.2,.12,.08])]; pal[:,1]=c(HR)[g.integers(0,5,m)]; hm=home(t); A=c([(24,92,226),(20,70,190),(245,247,252),(70,160,255)]); B_=c([(236,52,36),(255,120,24),(250,196,50),(245,247,252)]); pal[:,2]=np.where(hm[:,None],A[g.integers(0,4,m)],B_[g.integers(0,4,m)]); pal[:,3]=c(TR)[g.integers(0,4,m)]; pal[:,4]=c([(236,238,242),(30,30,34)])[g.integers(0,2,m)]; pal[:,5]=np.where(hm[:,None],c([(245,247,252),(24,92,226)])[g.integers(0,2,m)],c([(255,205,50),(236,52,36)])[g.integers(0,2,m)]); pal*=g.uniform(.85,1.1,(m,1,1))
        if WEB: many('Fans_'+p,V,F,t,mat('fanskin',attr=True,r=.62),None,True); WX.INST[-1].update(part=K,pal=pal); continue
        o=many('Fans_'+p,V,F,t,mat('fanskin',attr=True,r=.62),None,True); a=o.data.attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([pal[:,K].reshape(-1,3),np.ones((m*len(K),1))],1).astype('f4').ravel())
def bucket():
    pr=[(-.23,.415),(-.21,.445),(-.05,.43),(.10,.435),(.175,.475),(.205,.56),(.235,.70),(.255,.80),(.262,.825)]; us=np.linspace(-1,1,7); V=[]
    for back in(0,1):
        for i,(y,z) in enumerate(pr):
            for u in us: w=.225*(1-.10*(i>=7)-.05*(i==0)); V.append((u*w,y-(.045*u*u if i>4 else 0)+back*(.028 if i>4 else 0),z+(.03*u*u if i<=4 else 0)-back*(.028 if i<=4 else 0)))
    m,k=len(pr),7; F=[]; q=m*k
    for i in range(m-1):
        for j in range(k-1): a=i*k+j; F+=[(a,a+1,a+k+1,a+k),(q+a,q+a+k,q+a+k+1,q+a+1)]
    for i in range(m-1): F+=[(i*k,(i+1)*k,q+(i+1)*k,q+i*k),(i*k+k-1,q+i*k+k-1,q+(i+1)*k+k-1,(i+1)*k+k-1)]
    for j in range(k-1): F+=[(j,q+j,q+j+1,j+1),((m-1)*k+j,(m-1)*k+j+1,q+(m-1)*k+j+1,q+(m-1)*k+j)]
    return np.array(V),np.array(F)
SEATV,SEATF=WX.seat() if WEB else bucket(); LEG=join(bx((.05,.26,.05),(0,.02,.385)),bx((.05,.05,.30),(0,.16,.24)))
AIS=22; con=mat('concrete',(112,120,140),.78,noise=.12,scale=1.4,bump=.08); steel=mat('steel',(196,202,212),.28,.85); yel=mat('nosing',(255,204,40),.6); white=mat('whitesteel',(232,236,244),.38,.25,coat=.2); VOM=[(i,2) for i in range(AIS//2,n,AIS*2)]
def tier(off,base,rows,rise,dep,vom=False,ring_off=True):
    pr=[(off,base-1.2 if off>2 else 0),(off,base)]
    for i in range(rows): pr+=[(off+i*dep,base+i*rise),(off+(i+1)*dep,base+i*rise)]
    e=off+rows*dep; zt=base+rows*rise; pr+=[(e,zt+.2),(e+.25,zt+.2),(e+.25,base-1.2 if off>2 else 0)]; sweep('Tier',R,pr,con); T=[[],[],[]]; FN=[]; ST=[]; NS=[]; RL=[]
    for i in range(rows):
        k=off+(i+.55)*dep; Q=P+N*k; D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[Q,Q[:1]],axis=0),axis=1))]; m=int(D[-1]/.53); t=(np.arange(m)+.5)*D[-1]/m; id_=np.interp(t,D,np.arange(n+1)); i0=id_.astype(int)%n; f=(id_%1)[:,None]; q=Q[i0]*(1-f)+Q[(i0+1)%n]*f; nn=N[i0]*(1-f)+N[(i0+1)%n]*f; rz=np.arctan2(nn[:,1],nn[:,0])-PI/2; z=base+i*rise; ph=id_%AIS; dist=np.minimum(ph,AIS-ph)*D[-1]/n; ok=dist>.62
        if vom: ok&=~((1<=i)&(i<=4)&(np.abs((id_-AIS/2+AIS)%(2*AIS)-AIS)*D[-1]/n<1.35))
        for a,r_,u in zip(q[ok],rz[ok],id_[ok]):
            c=0 if (int(u//AIS)%4) else 1; c=2 if (i in(rows-1,)) else c; T[c].append((*a,z,r_,1.)); 
            if g.random()<.90: FN.append((*(a+g.normal(0,.015,2)),z,r_+g.normal(0,.16),g.uniform(.93,1.08)))
        for u in range(0,n,AIS):
            a=P[u]; b=N[u]; rz=math.atan2(b[1],b[0])-PI/2
            if i<rows-1: ST.append((*(a+b*(off+(i+1)*dep-.16)),z+rise/4,rz,1.)); NS.append((*(a+b*(off+(i+1)*dep-.31)),z+rise/2+.004,rz,1.))
            NS.append((*(a+b*(off+i*dep+.03)),z+.004,rz,1.))
            if i%2==0 and i>0: x=a+b*(off+(i+.1)*dep); y=a+b*(off+(i+1.7)*dep); RL+=[((*x,z),(*x,z+.95)),((*x,z+.95),(*y,z+1.6*rise+.95)),((*y,z+1.6*rise),(*y,z+1.6*rise+.95))]
    for t,c in zip(T,((22,74,196),(236,240,248),(255,196,40))):
        if t: many('Seats',SEATV,SEATF,t,mat('seat%d%d%d'%c,c,.32,coat=.35),None,True)
    many('Seat_Legs',*LEG,sum(T,[]),mat('leg',(70,78,96),.4,.6)); many('Stairs',*bx((1.05,.32,rise/2),(0,0,0)),ST,con); many('Stair_Edge',*bx((1.05,.06,.012),(0,0,0)),NS,yel); tubes('Handrail',RL,.022,steel,8); crowd(FN,lambda t:(t[:,0]<1.5+g.normal(0,1.2,len(t))))
    if vom: # entrances: concrete frame, lit passage
        w=2.5; 
        for u in range(AIS//2,n,AIS*2):
            a=P[u]; b=N[u]; rz=math.atan2(b[1],b[0])-PI/2; c,s=math.cos(rz),math.sin(rz); at=lambda x,y,z:(a[0]+b[0]*(off+y)+x*c,a[1]+b[1]*(off+y)+x*s,z); y0,y1=dep*1.0,dep*5.0; z0=base+rise; ht=2.35
            for sx in(-1,1): box('Entrance_Wall',(.2,y1-y0+.2,ht),at(sx*w/2,(y0+y1)/2,z0+ht/2),con,rz,.02)
            box('Entrance_Roof',(w+.2,y1-y0+.35,.2),at(0,(y0+y1)/2,z0+ht),con,rz,.02); box('Entrance_Dark',(w-.2,.05,ht-.1),at(0,y1-.25,z0+ht/2),mat('warmhall',(255,196,120),.6,e=1.5),rz,0); box('Entrance_Sign',(w-.5,.05,.15),at(0,y0-.20,z0+ht),mat('exitgreen',(40,220,110),.4,e=2.2),rz,.01); box('Entrance_Floor',(w,y1-y0,.03),at(0,(y0+y1)/2,z0+.02),mat('hallfloor2',(96,102,118),.5),rz,0); tubes('Entrance_Rail',[(at(sx*w/2,y0-.05,z0+ht+.1),at(sx*w/2,y0-.05,z0+ht+1.0)) for sx in(-1,1)]+[(at(-w/2,y0-.05,z0+ht+1.),at(w/2,y0-.05,z0+ht+1.))],.03,steel,8)
    return e,zt
def glassrail(off,z,h=1.0,every=4):
    sweep('Glass',R,[(off,z),(off,z+h),(off+.03,z+h),(off+.03,z)],mat('glass',(190,224,255),.04,alpha=.16,coat=1.)); Q=P+N*(off+.015); tubes('Glass_Posts',[((*Q[i],z-.05),(*Q[i],z+h)) for i in range(0,n,every)]+[((*Q[i],z+h),(*Q[(i+1)%n],z+h)) for i in range(n)],.028,steel,8)
sweep('Front_Wall',R,[(-.06,0),(-.06,1.35),(.06,1.35),(.06,0)],mat('wallblue',(16,44,128),.45,coat=.3)); e1,z1=tier(0.,1.1,9,.40,.80,True); glassrail(-.02,1.35,.55)
sweep('Concourse',R,[(e1+.2,z1-.2),(e1+.2,z1+.05),(e1+2.2,z1+.05),(e1+2.2,z1-.2)],con); b2=z1+3.0; o2=e1+.5
sweep('Upper_Beam',R,[(o2-.35,b2-1.35),(o2-.35,b2+.12),(o2+.1,b2+.12),(o2+.1,b2-1.35)],mat('wallblue')); ledring('Ribbon',o2-.38,b2-1.15,b2-.15,'led.png',84.,1.25,0,False); sweep('Box_Glow',R,[(e1+2.1,z1+.1),(e1+2.1,b2-1.5),(e1+2.2,b2-1.5),(e1+2.2,z1+.1)],mat('loungeglow',(255,206,140),.5,e=.9)); C_=P+N*(e1+1.2); tubes('Concourse_Posts',[((*C_[i],z1),(*C_[i],b2-.6)) for i in range(4,n,8)],.13,white,12); CT=[(*(P[i]+N[i]*(e1+1.0+g.uniform(-.2,.8))),z1+.05,math.atan2(N[i][1],N[i][0])-PI/2+g.normal(0,.7),1.) for i in range(0,n) if g.random()<.45]; crowd(CT,lambda t:g.random(len(t))<.5)
e2,z2=tier(o2,b2,9,.52,.80); glassrail(o2+.02,b2+.12,.75)
# ------------------------------------------------------------------ roof: trusses, ribs, glass edge, light ring
zr=z2+4.2; ri,ro=e1+1.2,e2+3.0; zi,zo=zr+1.5,zr; top=lambda o:zo+(zi-zo)*(ro-o)/(ro-ri)+1.0*np.sin(np.clip((ro-o)/(ro-ri),0,1)*PI)*.55
O=np.linspace(ro,ri+2.4,9); sweep('Roof_Skin',R,[(o,top(o)) for o in O]+[(o,top(o)-.10) for o in O[::-1]],mat('roofskin',(226,232,242),.42,.15,coat=.2),True); G=np.linspace(ri+2.4,ri,4); sweep('Roof_Glass',R,[(o,top(o)) for o in G]+[(o,top(o)-.05) for o in G[::-1]],mat('roofglass',(150,206,255),.05,alpha=.30,coat=1.),True)
sg=[]; ch=[]; wb=[]; pt=lambda i,o,z:(*(P[i]+N[i]*o),z)
for i in range(0,n,2): q=np.linspace(ro,ri+2.4,9); sg+=[(pt(i,a,top(a)+.03),pt(i,b,top(b)+.03)) for a,b in zip(q[:-1],q[1:])]
for i in range(0,n,8):
    q=np.linspace(ro,ri,11); lo=lambda o:top(o)-.35-1.25*math.sin(max(0,min(1,(o-ri)/(ro-ri)))*PI*.62+.15); ch+=[(pt(i,a,top(a)-.16),pt(i,b,top(b)-.16)) for a,b in zip(q[:-1],q[1:])]+[(pt(i,a,lo(a)),pt(i,b,lo(b))) for a,b in zip(q[:-1],q[1:])]; wb+=[(pt(i,q[j],top(q[j])-.16),pt(i,q[j],lo(q[j]))) for j in range(11)]+[(pt(i,q[j],top(q[j])-.16),pt(i,q[j+1],lo(q[j+1]))) for j in range(10)]; ch+=[(pt(i,e2+.7,0),pt(i,e2+.7,top(e2+.7)-1.2)),(pt(i,e2+.7,z2+1.),pt(i,e2-1.6,lo(e2-1.6)))]
tubes('Roof_Seams',sg,.035,white,6); tubes('Truss_Chords',ch,.10,white,10); tubes('Truss_Web',wb,.05,white,8); rg=[]
for a,z in((ri+.1,top(ri)-.2),(ri+.1,top(ri)-1.3),(ri+1.1,top(ri+1.1)-.2),(ri+1.1,top(ri+1.1)-1.3)): rg+=[(pt(i,a,z),pt((i+1)%n,a,z)) for i in range(n)]
rg+=[(pt(i,ri+.1,top(ri)-(.2 if i%4 else 1.3)),pt((i+2)%n,ri+.1,top(ri)-(1.3 if i%4 else .2))) for i in range(0,n,2)]+[(pt(i,ri+.1,top(ri)-1.3),pt(i,ri+1.1,top(ri+1.1)-1.3)) for i in range(0,n,2)]; tubes('Light_Ring',rg,.055,white,8); sweep('Edge_Light',R,[(ri-.06,top(ri)-.02),(ri-.06,top(ri)+.12),(ri+.05,top(ri)+.12),(ri+.05,top(ri)-.02)],mat('edgelight',(120,196,255),.3,e=7.))
LP=[];LC=[];SP=[]; zl=top(ri)-1.55
for i in range(3,n,7):
    a=P[i]+N[i]*(ri+.25); rz=math.atan2(N[i][1],N[i][0])-PI/2
    LC.append((*a,zl,rz,1.)); LP.append((*a,zl,rz,1.))
    if (i//7)%4==0: SP.append((*(P[(i+3)%n]+N[(i+3)%n]*(ri+1.6)),zl-.5,rz,1.))
def lampset():
    V=[];F=[];m=0; t=math.radians(38)
    for a in np.linspace(-.84,.84,5):
        for b in(-.17,.17): v,f=ball(.145,(0,0,0),14,8); v=v*[1,.35,1]+[a,-.10,b]; y,z=v[:,1].copy(),v[:,2].copy(); v[:,1]=y*math.cos(t)-z*math.sin(t); v[:,2]=y*math.sin(t)+z*math.cos(t); V.append(v); F.append(f+m); m+=len(v)
    return np.concatenate(V),np.concatenate(F)
def casing():
    v,f=bx((2.1,.16,.78),(0,.04,0)); t=math.radians(38); y,z=v[:,1].copy(),v[:,2].copy(); v=v.copy(); v[:,1]=y*math.cos(t)-z*math.sin(t); v[:,2]=y*math.sin(t)+z*math.cos(t); return v,f
many('Floodlights',*lampset(),LP,mat('flood',(255,248,232),.3,e=38.),None,True); many('Flood_Case',*casing(),LC,mat('dark')); SPK=join(*[bx((.9,.5,.26),(0,-.05*j,-.29*j)) for j in range(5)]); many('Speakers',*SPK,SP,mat('dark'))
for i in range(3,n,7):
    a=P[i]+N[i]*(ri+.25); s=bpy.data.lights.new('Spot','SPOT'); s.energy=8200; s.spot_size=1.25; s.spot_blend=.9; s.color=(1,.955,.89); s.shadow_soft_size=.7; o=bpy.data.objects.new('Spot',s); sc.collection.objects.link(o); o.location=(*a,zl-.3); t=Vector((-N[i][0]*2-0+a[0]*.18,a[1]*.12,0)); o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler()
for i in range(0,n,8): area(pt(i,(e2+ri)/2,top((e2+ri)/2)-1.7),pt(i,(e1+e2)/2-1,b2),2.2,130,(.72,.84,1))
for i in range(4,n,12): area(pt(i,e1+.6,b2-1.3),pt(i,e1-3,1.5),1.6,90,(1,.86,.66))
# light beams
def beams():
    M=bpy.data.materials.new('beam'); M.use_nodes=True; N_,L_=M.node_tree.nodes,M.node_tree.links; N_.clear(); ou=N_.new('ShaderNodeOutputMaterial'); ad=N_.new('ShaderNodeAddShader'); tr=N_.new('ShaderNodeBsdfTransparent'); em=N_.new('ShaderNodeEmission'); em.inputs[0].default_value=(.75,.87,1,1); at=N_.new('ShaderNodeAttribute'); at.attribute_name='Col'; lw=N_.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; iv=N_.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1.; L_.new(lw.outputs['Facing'],iv.inputs[1]); pw=N_.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.2; L_.new(iv.outputs[0],pw.inputs[0]); mu=N_.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L_.new(pw.outputs[0],mu.inputs[0]); sp=N_.new('ShaderNodeSeparateColor'); L_.new(at.outputs['Color'],sp.inputs[0]); L_.new(sp.outputs[0],mu.inputs[1]); L_.new(mu.outputs[0],em.inputs[1]); L_.new(tr.outputs[0],ad.inputs[0]); L_.new(em.outputs[0],ad.inputs[1]); L_.new(ad.outputs[0],ou.inputs[0])
    for i in range(3,n,14):
        a=np.array((*(P[i]+N[i]*(ri+.2)),zl-.1))
        if np.linalg.norm(a-np.array(VW[view]['loc']))<19: continue
        b=np.array((a[0]*.30,a[1]*.15,.5)); d=b-a; u=np.cross(d,[0,0,1.]); u/=np.linalg.norm(u); w=np.cross(d,u); w/=np.linalg.norm(w); A=np.arange(28)*2*PI/28; V=[];C=[]
        for t in np.linspace(0,1,14): r=.55+4.0*t; V.append(a+d*t+r*(np.cos(A)[:,None]*u+np.sin(A)[:,None]*w)); C+=[[.055*(1-t)**1.8*min(1,t*9)]*3]*28
        o=mesh('Beam',np.concatenate(V),np.array([[k*28+j,k*28+(j+1)%28,(k+1)*28+(j+1)%28,(k+1)*28+j] for k in range(13) for j in range(28)]),M,True,np.array(C)); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
if view in('main','goal','heroes'): beams()
# ------------------------------------------------------------------ scoreboards
def board(x,y,z,rz,w=9.,h=4.05,tilt=.12):
    box('Score_Frame',(w+.5,.5,h+.5),(x,y,z),mat('dark'),rz,.08,-tilt); M=mat('scorepic',(20,20,20),.25); (None if M.node_tree.nodes.get('Image Texture') else img(M,'score.png',e=1.5,ext='EXTEND')); o=mesh('Score',[(-w/2,-.27,-h/2),(w/2,-.27,-h/2),(w/2,-.27,h/2),(-w/2,-.27,h/2)],[(0,1,2,3)],M); uv=o.data.uv_layers.new(name='UV'); uv.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],'f4')); o.location=(x,y,z); o.rotation_euler=(-tilt,0,rz); c,s=math.cos(rz),math.sin(rz); tubes('Score_Hang',[((x+u*c,y+u*s,z+h/2),(x+u*c,y+u*s,z+h/2+2.2)) for u in(-3,-1,1,3)],.06,white,8)
xb=18.6+ri+1.9; board(xb,0,zl-2.1,-PI/2); board(-xb,0,zl-2.1,PI/2)
# ------------------------------------------------------------------ pitch side: benches, tunnel, cameras, photographers
for x in(-5.4,5.4): dugout(x,11.35,0,4.2,(22,74,196) if x<0 else (226,50,40)); crowd([(x+(i-2.5)*.62,11.5,.0,0.,1.05) for i in range(6)],lambda t,x=x:np.full(len(t),x<0))
box('Tunnel',(3.0,1.6,2.6),(0,12.4,1.3),mat('wallblue'),0,.08); box('Tunnel_In',(2.4,.06,2.1),(0,11.58,1.06),mat('tunnelin',(20,40,110),.4,e=.35),0,0); box('Tunnel_Top',(3.3,1.9,.22),(0,12.3,2.7),mat('edgeblue',(60,150,255),.3,e=2.),0,.05)
def camera(x,y,rz,h=1.5):
    m=mat('camblack',(18,20,26),.35,.2); c,s=math.cos(rz),math.sin(rz); f=lambda a,b,z:(x+a*c-b*s,y+a*s+b*c,z); tubes('Tripod',[(f(0,0,h-.2),f(.42*math.cos(t),.42*math.sin(t),0)) for t in(.5,2.6,4.7)],.025,m,8); box('Cam',(.26,.62,.30),(x,y,h),m,rz,.03); tubes('Lens',[(f(0,-.3,h),f(0,-.62,h))],.09,m,16); tubes('Lens_Glass',[(f(0,-.62,h),f(0,-.64,h))],.075,mat('lensglass',(60,110,190),.05,.4),16); crowd([(*f(0,.55,0)[:2],0,rz,1.05)],lambda t:np.array([True]))
camera(-17.0,-7.2,PI/2+PI*.0-2.6); camera(17.0,7.2,PI/2*-1-.4); camera(-9,-11.0,PI)
sweep('Back_Panel',R,[(e2+.45,z2),(e2+.45,z2+3.1),(e2+.6,z2+3.1),(e2+.6,z2)],mat('backpanel',(18,34,92),.5,coat=.2)); [sweep('Back_Line',R,[(e2+.42,z),(e2+.42,z+.09),(e2+.46,z+.09),(e2+.46,z)],mat('edgelight')) for z in(z2+1.35,z2+2.85)]
# ------------------------------------------------------------------ outside: glass wall, fins, doors, plaza
fz=top(ro)-.3; sweep('Glass_Wall',R,[(e2+.9,0),(e2+1.4,fz),(e2+1.5,fz),(e2+1.0,0)],windows('curtain',(34,60,110),1.1,3.1,1.5,.62)); sweep('Floor_Bands',R,[(e2+1.0,3.7),(e2+1.0,4.0),(e2+1.75,4.0),(e2+1.75,3.7)],white); sweep('Floor_Band2',R,[(e2+1.1,7.9),(e2+1.1,8.2),(e2+1.8,8.2),(e2+1.8,7.9)],white)
zz=np.linspace(0,1,15); fo=1.5+2.3*np.sin(zz*PI*.62+.12)**1.6-.2*zz; FV=[];th=.07
for sx in(-1,1): FV+=[(sx*th,.55*t,3.9+t*(fz-3.9+.9)) for t in zz]+[(sx*th,f,3.9+t*(fz-3.9+.9)) for t,f in zip(zz,fo)]
k=15; FF=[(i,i+1,k+i+1,k+i) for i in range(14)]+[(2*k+i,3*k+i,3*k+i+1,2*k+i+1) for i in range(14)]+[(k+i,k+i+1,3*k+i+1,3*k+i) for i in range(14)]+[(i,2*k+i,2*k+i+1,i+1) for i in range(14)]+[(0,k,3*k,2*k),(k-1,3*k-1,4*k-1,2*k-1)][:2]; D_=P+N*(e2+1.2); D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[D_,D_[:1]],axis=0),axis=1))]; mm=int(D[-1]/1.15); ii=np.interp(np.arange(mm)*D[-1]/mm,D,np.arange(n+1)); FT=[]
for u in ii: a=int(u)%n; f=u%1; nn=N[a]*(1-f)+N[(a+1)%n]*f; q_=P[a]*(1-f)+P[(a+1)%n]*f; nn=nn/np.linalg.norm(nn); FT.append((*(q_+nn*(e2+1.2)),0,math.atan2(nn[1],nn[0])-PI/2,1.))
many('Fins',np.array(FV),np.array(FF),FT,white,None,False)
EV=[];
for sx in(-1,1): EV+=[(sx*.035,f+.02,3.9+t*(fz-3.9+.9)) for t,f in zip(zz,fo)]
many('Fin_Light',np.array(EV),np.array([(i,i+1,k+i+1,k+i) for i in range(14)]),FT,mat('finlight',(60,150,255),.3,e=5.)); [box('Gate',(3.4,.5,3.1),pt(i,e2+1.35,1.55),mat('gatewarm',(255,206,140),.5,e=1.6),math.atan2(N[i][1],N[i][0])-PI/2,.05) for i in range(AIS//2,n,AIS)]; [box('Canopy',(4.6,2.6,.2),pt(i,e2+2.5,3.45),white,math.atan2(N[i][1],N[i][0])-PI/2,.05) for i in range(AIS//2,n,AIS)]
gm=mat('plaza',(120,126,142),.35,noise=.12,scale=.5,coat=.25); mesh('Plaza',[(-160,-160,-.05),(160,-160,-.05),(160,160,-.05),(-160,160,-.05)],[(0,1,2,3)],gm)
for d in(6.5,10,14): sweep('Paving_Ring',R,[(e2+d,-.045),(e2+d,-.03),(e2+d+.35,-.03),(e2+d+.35,-.045)],mat('paveline',(210,216,228),.4))
if view in('outside','web'):
    PL=[];q=np.random.default_rng(5)
    for i in range(6,n,14): a=pt(i,e2+11.5,0); PL.append(a); tubes('Lamp_Post',[(a,(a[0],a[1],5.4))],.07,mat('dark'),10); mesh('Lamp_Ball',*ball(.32,(a[0],a[1],5.6),18,12),mat('lampball',(255,226,176),.3,e=14.),True); l=bpy.data.lights.new('P','POINT'); l.energy=420; l.color=(1,.84,.6); l.shadow_soft_size=.3; o=bpy.data.objects.new('P',l); o.location=(a[0],a[1],5.1); sc.collection.objects.link(o)
    crowd([(*pt(q.integers(0,n),e2+q.uniform(3.5,17),0)[:2],-.03,q.uniform(0,6.28),1.) for _ in range(420)],lambda t:t[:,0]<0)
    for i in range(0,n,13): a=pt(i,e2+15.5,0); tree(a[0],a[1],q.uniform(5,7),(58,120,60)); box('Planter',(2,2,.5),(a[0],a[1],.2),con,0,.08)
    for i in range(9,n,14): a=pt(i,e2+9,0); tubes('Flag_Pole',[(a,(a[0],a[1],8))],.06,steel,10); d=np.linspace(0,1,9); V=[(a[0]+1.9*t,a[1]+.22*math.sin(t*7)*t,z) for z in(7.8,6.6) for t in d]; mesh('Flag',V,[(j,j+1,10+j,9+j) for j in range(8)],mat('flag%d'%(i%2),((24,92,226),(236,70,30))[i%2],.6,e=.15),True)
    for _ in range(70): a=q.uniform(0,2*PI); r=q.uniform(120,175); h=q.uniform(12,46); box('City',(q.uniform(9,18),q.uniform(9,18),h),(r*math.cos(a),r*math.sin(a),h/2),windows('city%d'%(_%3),((92,104,150),(112,104,146),(84,98,140))[_%3],1.8,1.9,.9,.34),0,0)
# ------------------------------------------------------------------ heroes and ball
def hero(k,x,y,rz,h=None):
    f=f'{S}/hb/{k}.blend'
    if not os.path.exists(f): return
    with bpy.data.libraries.load(f) as (a,b): b.objects=a.objects
    for M in {m for o in b.objects if o and o.type=='MESH' for m in o.data.materials if m and m.use_nodes}: # colours were chosen by the world normal: use the hero's own one, so he can turn
        N_,L_=M.node_tree.nodes,M.node_tree.links
        for q in [q for q in N_ if q.type=='NEW_GEOMETRY']:
            T=[l.to_socket for l in q.outputs['Normal'].links]
            if T:
                v=N_.new('ShaderNodeVectorTransform'); v.vector_type='NORMAL'; v.convert_from='WORLD'; v.convert_to='OBJECT'; L_.new(q.outputs['Normal'],v.inputs[0]); [L_.new(v.outputs[0],t) for t in T]
    e=bpy.data.objects.new('Hero_'+k,None); sc.collection.objects.link(e)
    for o in b.objects:
        if o and o.type=='MESH': sc.collection.objects.link(o); o.parent=e if o.parent is None else o.parent
    e.scale=(HS,)*3; e.location=(x,y,.035); e.rotation_euler=(0,0,rz)
HS=.27

if view=='main': hero('stone',12.9,0,-PI/2+.25); hero('ice',-.6,-2.6,PI/2-.2); hero('fire',4.2,3.4,-PI/2+.45)
if view in('goal','heroes'): hero('stone',13.0,.3,-PI/2+.42); hero('ice',7.9,.9,PI/2-.75)

def ballm(x,y,r=.24):
    v,f=ball(r,(x,y,r+.03),40,24); o=mesh('Ball',v,f,mat('ballwhite',(250,250,252),.22,coat=.6),True); t=(1+5**.5)/2; D=np.array([[0,a,b*t] for a in(-1,1) for b in(-1,1)]+[[a,b*t,0] for a in(-1,1) for b in(-1,1)]+[[b*t,0,a] for a in(-1,1) for b in(-1,1)],'f8'); D/=np.linalg.norm(D,axis=1,keepdims=True)
    for d in D: # own design: blue discs with a gold ring
        u=np.cross(d,[.3,.5,.8]); u/=np.linalg.norm(u); w=np.cross(d,u); A=np.arange(28)*2*PI/28; c_=lambda q:(lambda v:v/np.linalg.norm(v,axis=1,keepdims=True)*r*1.006+[x,y,r+.03])(d+q*(np.cos(A)[:,None]*u+np.sin(A)[:,None]*w))
        for q0,q1,m_ in((.001,.20,('ballblue',(24,84,220))),(.20,.26,('ballgold',(255,196,40))),(.26,.40,('ballblue',(24,84,220)))): mesh('Ball_Patch',np.r_[c_(q0),c_(q1)],[(k,(k+1)%28,28+(k+1)%28,28+k) for k in range(28)],mat(*m_,.25,coat=.6),True)
if not WEB: ballm(*((.15,-3.0) if view=='main' else (8.75,.45)))
sky((16,30,92),(214,128,150),.75,(.5,(.70,.80,1),(50,0,-50))) if view=='outside' else sky((6,10,30),(26,38,88),.35)
if WEB: WX.save(out,S,os.environ.get('HEROES','stone,ice,fire').split(','),HS); sys.exit()
V=VW[view]
shoot(out,w=W_,h=H_,spp=SPP,**V)
