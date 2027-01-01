"""street.py <scratch> <out.png> <view> [w h spp] : the STREET COURT (user's choice 2v2 street and King of the street; approved look: art/modes/board_2.jpg). Court L x W metres, boards .45 m behind the line, no goalkeeper, small goals"""
import sys,os,json; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import kit; from kit import *
S,OUT,VIEW=sys.argv[1:4]; w_,h_,spp=(int(v) for v in(sys.argv[4:7] or (852,393,24))); L,W,GAP,M=22.,14.,.45,.62; GW,GH=(1.3,.9) if VIEW=='web' else (1.6,1.0); TXD='/str1/' if VIEW=='web' else '/str/'; GX=GW/2+.38; X,Y=L/2+GAP,W/2+GAP
sc=reset(); g=np.random.default_rng(11)
def pic(n,f,r=.85,e=0.,bump=0.):
    M_=mat(n,r=r); N,K=M_.node_tree.nodes,M_.node_tree.links; B=next(q for q in N if q.type=='BSDF_PRINCIPLED').inputs; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f); K.new(t.outputs[0],B['Base Color'])
    if e: K.new(t.outputs[0],B['Emission Color']); B['Emission Strength'].default_value=e
    if bump: b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.02; K.new(t.outputs[0],b.inputs['Height']); K.new(b.outputs[0],B['Normal'])
    return M_
def card(n,V,m,uv=((0,0),(1,0),(1,1),(0,1))): o=mesh(n,V,[(0,1,2,3)],m); u=o.data.uv_layers.new(name='UVMap'); [setattr(u.data[i],'uv',c) for i,c in enumerate(uv)]; return o
def light(x,y,z,e,c,r=.12,kind='POINT'): l=bpy.data.lights.new('L',kind); l.energy=e; l.color=c; l.shadow_soft_size=r; o=bpy.data.objects.new('L',l); sc.collection.objects.link(o); o.location=(x,y,z); return o
sky((10,14,48),(70,50,120),.42)
# ---- ground
a,b=L/2+M,W/2+M; card('Court',[(-a,-b,.02),(a,-b,.02),(a,b,.02),(-a,b,.02)],pic('court',S+TXD+'street_ground.png',.72,bump=.25))
ground(mat('road',(52,54,70),.85,noise=.18,scale=.7,bump=.2),90); pv=mat('paving',(112,104,112),.8,noise=.10,scale=1.2)
T=[(x+.5*(j%2)*.9,y,.03,0,1) for j,y in enumerate(np.arange(Y+.55,Y+3.3,.62)) for x in np.arange(-19,19,.93)]; many('Paving',*bx((.90,.59,.07),(0,0,0)),T,pv)
T=[(x,y+.5*(j%2)*.9,.03,0,1) for j,x in enumerate(np.r_[np.arange(X+.55,X+3.,.62),-np.arange(X+.55,X+3.,.62)]) for y in np.arange(-9,Y-.35,.93)]; many('Paving',*bx((.59,.90,.07),(0,0,0)),T,pv)
# ---- wooden boards: three planks, posts, a worn blue and red rail on top
for n,c in(('w0',(168,112,64)),('w1',(190,130,78)),('w2',(146,94,54))): mat(n,c,.62,noise=.22,scale=9.,bump=.35)
def side(p0,p1,out):
    p0,p1=np.array(p0),np.array(p1); n=round(np.linalg.norm(p1-p0)/2.45); rz=math.atan2(*(p1-p0)[::-1]); ln=np.linalg.norm(p1-p0)/n
    for i in range(n):
        c=p0+(p1-p0)*(i+.5)/n
        for j in range(3): box('Plank',(ln-.03,.07,.27),(c[0]+out[0]*.05,c[1]+out[1]*.05,.17+j*.29),MATS['w%d'%g.integers(3)],rz+g.normal(0,.002),.018)
    for i in range(n+1): c=p0+(p1-p0)*i/n; box('Board_Post',(.13,.13,1.0),(c[0]+out[0]*.15,c[1]+out[1]*.15,.5),MATS['w2'],rz,.02)
    c=(p0+p1)/2
    for s,k in((-1,(36,96,226)),(1,(222,52,58))) if out[1] else ((1,(36,96,226) if out[0]<0 else (222,52,58)),): q=c+(p1-p0)*(s*.25 if out[1] else 0); box('Board_Rail',(ln*n*(.5 if out[1] else 1),.20,.07),(q[0]+out[0]*.08,q[1]+out[1]*.08,.95),mat('rail'+str(k),k,.42,coat=.3),rz if out[1] or 1 else 0,.02)
side((-X,Y),(X,Y),(0,1)); side((-X,-Y),(X,-Y),(0,-1))
for s in(-1,1): [side((s*X,y0),(s*X,y1),(s,0)) for y0,y1 in((-Y,-GX),(GX,Y))]
# ---- small goals in the gap of the boards
for s in(-1,1): goal(s*L/2,s,GW,GH,.85,frame=(250,250,252) ,net=(225,230,240)); box('Goal_Back',(.07,GX*2+.07,.9),(s*(X+1.0),0,.45),MATS['w1'],0,.02); [box('Goal_Side',(1.0,.07,.9),(s*(X+.5),u*GX,.45),MATS['w0'],0,.02) for u in(-1,1)]
# ---- graffiti wall behind, chain-link above it, lamps
wy=Y+3.6; card('Wall',[(-16,wy,0),(16,wy,0),(16,wy,3.0),(-16,wy,3.0)],pic('wallpic',S+TXD+'street_wall.png',.8,e=.10),((0,0),(1,0),(1,.75),(0,.75)) if 0 else ((0,0),(1,0),(1,1),(0,1))); box('Wall_Body',(32.2,.4,3.0),(0,wy+.21,1.49),mat('brickdark',(74,66,84),.85),0,0); box('Wall_Cap',(32.5,.62,.16),(0,wy+.18,3.06),mat('capstone',(150,142,150),.7),0,.03); fence(line((-16,wy+.2),(16,wy+.2),(0,1)),0,1.9,3.1,.30,(150,160,190))
# ---- houses with real windows, balconies, doors
cols=[(150,84,70),(96,104,138),(176,138,100),(86,122,128),(138,96,124),(120,90,80)]; WL=[mat('win%d'%i,c,.35,e=e) for i,(c,e) in enumerate((((255,200,116),3.2),((255,178,84),2.4),((58,72,112),0.),((44,54,90),0.),((190,220,255),1.4)))]; fr=mat('frame',(226,222,214),.5)
def house(x,y,w,d,h,c,face=0):
    m=mat('house'+str(c),c,.85,noise=.10,scale=1.5,bump=.2); R=(lambda u,v,z:(x+u,y-d/2-v,z)) if face==0 else (lambda u,v,z:(x-face*(w/2+v),y+u,z)); rz=0 if face==0 else PI/2; ln=w if face==0 else d
    box('House',(w,d,h),(x,y,h/2),m,0,.04); box('Cornice',(w+.5,d+.5,.35),(x,y,h-.05),mat('cornice',(196,186,178),.7),0,.05); box('Parapet',(w+.1,d+.1,.7),(x,y,h+.35),m,0,.03); k=int(ln/1.9); fl=int((h-1.2)/2.7)
    for f in range(fl):
        z=2.2+f*2.7; box('Ledge',(ln if face==0 else .22,.22 if face==0 else ln,.10),R(0,.08,z-1.12),mat('cornice'),0,.02)
        for i in range(k):
            u=(i-(k-1)/2)*1.9; q=g.random(); box('Window',(1.0,.06,1.35),R(u,.03,z),WL[0 if q<.30 else 1 if q<.48 else 4 if q<.53 else 2 if q<.8 else 3],rz,0); [box('Frame',s_,R(u+a_,.07,z+b_),fr,rz,.01) for s_,a_,b_ in(((.07,.08,1.45),-.52,0),((.07,.08,1.45),.52,0),((1.1,.08,.07),0,.70),((1.25,.20,.08),0,-.72),((.05,.07,1.35),0,0),((1.0,.07,.05),0,.18))]
            r=g.random()
            if r<.14 and f: box('Balcony',(1.5,.8,.10),R(u,.45,z-.78),mat('cornice'),rz,.02); tubes('Balcony_Rail',[(R(u-.72+t*.18,.82,z-.75),R(u-.72+t*.18,.82,z-.05)) for t in range(9)]+[(R(u-.74,.82,z-.05),R(u+.74,.82,z-.05))]+[(R(u+s*.74,.05,z-.05),R(u+s*.74,.82,z-.05)) for s in(-1,1)],.022,mat('iron',(40,42,58),.4,.6),6)
            elif r<.24: box('AC',(.75,.35,.5),R(u,.25,z-1.0) if f else R(u,.25,z+1.0),fr,rz,.03)
    if g.random()<.7: box('Tank_Leg',(1.2,1.2,1.),(x+w*.2,y,h+1.),mat('iron',(40,42,58),.4,.6),0,.02); mesh('Tank',*ball(.9,(x+w*.2,y,h+2.1),14,8,.9),mat('tank',(120,84,64),.7),True)
bx_=[(-19.5,9,9.2),(-10,8.4,12),(-1.2,8.2,9.4),(7.6,8.4,12.4),(17,9.4,10.)]
for i,(x,w,h) in enumerate(bx_): house(x,wy+6.5+(i%2)*.8,w,7,h,cols[i%6])
for s in(-1,1): house(s*(X+8.3),4.,8,9,10.5+s,cols[4 if s<0 else 3],face=s); house(s*(X+8.8),-6.2,8,9,8.6,cols[1 if s<0 else 2],face=s)
for x,y,w,h in((-30,34,12,19),(-12,36,11,24),(8,35,12,20),(27,34,13,26)): box('Far_House',(w,8,h),(x,y,h/2),windows('far%d'%(x%3),(50,54,92),1.5,1.9,1.3,.38),0,0)
# ---- lamps, light chains, trees, benches, bins, tyres
ir=mat('iron',(40,42,58),.4,.6); gl=mat('bulb',(255,186,92),.3,e=6.)
def lamp(x,y,to=1): tubes('Lamp_Post',[((x,y,0),(x,y,4.6)),((x,y,4.6),(x,y+to*1.0,5.0))],.07,ir,10); mesh('Lamp_Hood',*ball(.34,(x,y+to*1.0,4.98),14,8,.55),ir,True); mesh('Lamp_Bulb',*ball(.22,(x,y+to*1.0,4.84),12,8,.7),gl,True); light(x,y+to*1.0,4.5,1500,(1,.74,.42),.25)
for x in(-X-.4,0,X+.4): lamp(x,Y+1.0,-1)
for x in(-X-.6,X+.6): lamp(x,-Y-.9,1)
def chain(p0,p1,sag,n=15): p0,p1=Vector(p0),Vector(p1); P=[p0.lerp(p1,t)-Vector((0,0,sag*4*t*(1-t))) for t in np.linspace(0,1,n*2+1)]; tubes('Chain',[(tuple(a),tuple(b)) for a,b in zip(P[:-1],P[1:])],.014,ir,5); many('Chain_Bulb',*ball(.085,(0,0,-.10),8,6,1.15),[(*q,0,1) for q in P[1::2]],gl,None,True)
PH=5.4; tubes('Chain_Post',[((x,y,0),(x,y,PH)) for x in(-X-.35,-4.2,4.2,X+.35) for y in(Y+.45,)],.05,ir,8)
for a,b in((-X-.35,-4.2),(-4.2,4.2),(4.2,X+.35)): chain((a,Y+.45,PH),(b,Y+.45,PH),.75)
for a,b in((-14.5,-5),(-5,4.5),(4.5,14.5)): chain((a,wy+1.,6.9),(b,wy+1.,6.9),1.0,14)
for x,y,h in((-15.6,Y+2.2,5.2),(15.4,Y+2.4,5.6),(-14.6,-4.5,4.6),(14.8,-3.,4.8)): tree(x,y,h,(58,128,66))
wd=MATS['w1']
for x in(-8.2,-2.6,3.4,8.6): [box('Bench',(1.9,.13,.06),(x,Y+2.45+i*.16,.50),wd,0,.015) for i in range(3)]; [box('Bench_Back',(1.9,.05,.13),(x,Y+2.95,.72+i*.19),wd,0,.015) for i in range(2)]; [box('Bench_Leg',(.07,.55,.5),(x+s*.8,Y+2.62,.25),ir,0,.01) for s in(-1,1)]
for x,c in((-12.6,(36,120,88)),(12.3,(36,92,190))): box('Bin',(.9,.8,1.15),(x,Y+2.7,.62),mat('bin'+str(c),c,.45),0,.06); box('Bin_Lid',(1.0,.9,.12),(x,Y+2.68,1.24),mat('bin2'+str(c),tuple(int(v*.7) for v in c),.45),0,.04,.10)
for x,y,n in((11.1,Y+1.7,3),(-11.3,Y+1.5,2)):
    for i in range(n): bpy.ops.mesh.primitive_torus_add(major_radius=.36,minor_radius=.14,location=(x+g.normal(0,.03),y,.17+i*.25)); o=bpy.context.object; o.name='Tyre'; o.data.materials.append(mat('tyre',(30,30,38),.8)); bpy.ops.object.shade_smooth()
# ---- neighbours who watch: on the pavement, in groups
src=open(D+'/arena.py').read(); WEB=False; exec(src[src.index('def capsule('):src.index('def person(pose):')]+src[src.index('def person(pose):'):src.index('def crowd(')]) # the people of the big stadium
T=[]
for _ in range(60):
    x=g.choice([-9.6,-7.,-4.4,-1.6,1.4,4.2,6.9,9.6])+g.normal(0,.62); y=Y+.95+abs(g.normal(0,.55)); T.append((x,y,.07,g.normal(0,.22),g.uniform(.95,1.12)))
T=np.array(T); kd=g.choice(4,len(T),p=[.34,.28,.22,.16])
for i,p in enumerate(('clap','cheer','one','scarf')):
    t=T[kd==i]; V,F,K=PEOPLE[p]; m=len(t); c=lambda O:np.array([lin(q) for q in O]); pal=np.zeros((m,6,3)); pal[:,0]=c(SK)[g.integers(0,5,m)]; pal[:,1]=c(HR)[g.integers(0,5,m)]; pal[:,2]=c([(40,104,230),(240,244,250),(228,60,54),(250,186,40),(60,170,130),(150,90,210)])[g.integers(0,6,m)]; pal[:,3]=c(TR)[g.integers(0,4,m)]; pal[:,4]=c([(236,238,242),(30,30,34)])[g.integers(0,2,m)]; pal[:,5]=c([(245,247,252),(255,205,50)])[g.integers(0,2,m)]
    o=many('Fans_'+p,V,F,t,mat('fanskin',attr=True,r=.62),None,True); a_=o.data.attributes.new('Col','FLOAT_COLOR','POINT'); a_.data.foreach_set('color',np.concatenate([pal[:,K].reshape(-1,3),np.ones((m*len(K),1))],1).astype('f4').ravel())
# ---- light: cool moon, warm street, soft fill so the heroes read on a phone
l=light(0,0,30,1.1,(.62,.72,1.),.05,'SUN'); l.rotation_euler=(.55,.35,0); area((0,-10,11),(0,0,0),9,1150,(1,.97,.95)); area((-9,2,8),(0,0,0),7,360,(1,.82,.6)); area((9,2,8),(0,0,0),7,360,(1,.82,.6))
# ---- heroes of the game: light bodies in one frame of a real move
def hero(k,x,y,a,mv,t,red=False,HS=.27):
    z=np.load(f'{S}/hb/{k}_web.npz',allow_pickle=True); me=json.loads(str(z['meta'])); par=me['par']; J=z['J'].astype(float); n=len(J); q=z['q_'+mv]; f=int(t*(len(q)-1)); q=q[f]/32767.; p=z['p_'+mv][f]
    def R(q): x_,y_,z_,w=q/np.linalg.norm(q); return np.array([[1-2*(y_*y_+z_*z_),2*(x_*y_-z_*w),2*(x_*z_+y_*w)],[2*(x_*y_+z_*w),1-2*(x_*x_+z_*z_),2*(y_*z_-x_*w)],[2*(x_*z_-y_*w),2*(y_*z_+x_*w),1-2*(x_*x_+y_*y_)]])
    G=[None]*n; P=[None]*n
    for j in range(n):
        u=par[j] if not isinstance(par,dict) else par[me['names'][j]]; u=me['names'].index(u) if isinstance(u,str) else u
        if u is None or u<0: G[j]=R(q[j]); P[j]=J[j]+(p if j==0 else 0)
        else: G[j]=G[u]@R(q[j]); P[j]=P[u]+G[u]@(J[j]-J[u])
    G,P=np.array(G),np.array(P); V=z['V'].astype(float); I,Wt=z['I'].astype(int),z['W']/255.; Wt=Wt/Wt.sum(1,keepdims=True); Q=sum(Wt[:,i,None]*(np.einsum('nij,nj->ni',G[I[:,i]],V-J[I[:,i]])+P[I[:,i]]) for i in range(4))*HS; c,s=math.cos(a),math.sin(a); Q=np.c_[Q[:,0]*c-Q[:,1]*s+x,Q[:,0]*s+Q[:,1]*c+y,Q[:,2]+.03]
    from PIL import Image
    f0=f'{S}/hb/{k}_t0p.png'; im=Image.open(f0).convert('RGB'); F_=z['F']; o=mesh('Hero_'+k,Q,F_.astype('i4'),mat('hero_'+k+str(red),r=.42,coat=.25),True); u=o.data.uv_layers.new(name='UVMap'); uv=z['UV'][F_.ravel()].astype('f4'); u.data.foreach_set('uv',uv.ravel()); ka=o.data.attributes.new('Kit','FLOAT','POINT'); ka.data.foreach_set('value',(z['K']/255.).astype('f4'))
    pn=me['parts']; PT=z['PT']; lim=np.array([p_.startswith(('Arm','Palm','Finger','Thumb','Leg','Rock','Bolt','In_Arm')) for p_ in pn]); plain=(z['UV'][:,0]<1e-6)&(z['UV'][:,1]<1e-6)
    for nm,v in(('Limb',lim[PT]),('Plain',plain)): q_=o.data.attributes.new(nm,'FLOAT','POINT'); q_.data.foreach_set('value',np.asarray(v,'f4'))
    q_=o.data.attributes.new('Col','FLOAT_COLOR','POINT'); cc=z['C'].astype('f4'); cc=np.where((z['K']>128)[:,None],cc[:,[2,1,0]]*np.array([1.05,.35,.25]),cc) if red else cc; q_.data.foreach_set('color',np.c_[cc,np.ones(len(cc))].astype('f4').ravel())
    M_=MATS['hero_'+k+str(red)]; N,Kk=M_.node_tree.nodes,M_.node_tree.links; B=next(q_ for q_ in N if q_.type=='BSDF_PRINCIPLED').inputs
    def im_(f): t_=N.new('ShaderNodeTexImage'); t_.image=bpy.data.images.load(f); return t_.outputs[0]
    def mix_(a_,b_,f): at=N.new('ShaderNodeAttribute'); at.attribute_name=f; x_=N.new('ShaderNodeMix'); x_.data_type='RGBA'; Kk.new(at.outputs['Fac'],x_.inputs[0]); Kk.new(a_,x_.inputs[6]); Kk.new(b_,x_.inputs[7]); return x_.outputs[2]
    vc=N.new('ShaderNodeAttribute'); vc.attribute_name='Col'; col=mix_(mix_(im_(f0),im_(f0.replace('_t0p','_t1p')),'Limb'),vc.outputs['Color'],'Plain')
    Kk.new(col,B['Base Color']); gl_={'fire':.55,'ice':.22,'shadow':.35,'lightning':.15}.get(k,.05); Kk.new(col,B['Emission Color']); B['Emission Strength'].default_value=gl_
    c_=mat('ring'+str(red),(255,60,70) if red else (70,150,255),.5,e=1.6); an=np.linspace(0,2*PI,49); r0=.52; mesh('Ring',[(x+r*math.cos(t),y+r*math.sin(t),.045) for t in an for r in(r0,r0+.06)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(48)],c_)
if VIEW=='web': # for the phone: the light is baked into the colours, OUT = one small binary
    exec(open(D+'/street_bake.py').read()); sys.exit()
V0=np.array
hero('ice',-4.4,-1.6,PI/2+(-.55 if VIEW=='low' else .25),'Run',.30); hero('sand',-1.4,3.4,PI/2-.5,'Run',.75); hero('shadow',3.6,2.3,-PI/2-.2,'Run',.15,True); hero('tree',4.4,-2.7,-PI/2+.15,'Run',.55,True)
me_=mesh('Ball',*ball(.18,(-3.6,-1.95,.20),32,20),mat('ballw',(246,247,250),.3,coat=.6),True); me_2=many('Ball_Spots',*ball(.062,(0,0,0),10,8),[(-3.6+.145*a,-1.95+.145*b,.20+.145*c,0,1) for a,b,c in((0,-1,.1),(.85,-.45,.3),(-.8,-.5,.35),(.1,-.35,.95),(.45,-.75,-.5),(-.5,-.7,-.5))],mat('balld',(28,60,150),.3,coat=.6),None,True)
EX=.45; views=dict(game=((0,-19.6,12.4),(0,.9,.1),35,.35),wide=((-8.5,-13.5,7.4),(.9,1.6,1.0),23,.4),low=((-1.8,-4.5,1.0),(-4.6,2.2,1.5),25,.45))
loc,to,lens,ex=views[VIEW]; shoot(OUT,loc,to,lens,w_,h_,spp,ex-EX,'None','Standard'); print('faces',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith(('Hero','Ring'))),'objects',len(bpy.data.objects))
if len(sys.argv)>7: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[7])
