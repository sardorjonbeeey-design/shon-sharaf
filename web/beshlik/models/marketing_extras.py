"""Things around the hero, all real geometry: football, drops, shards, embers, lightning, smoke wisps. Run inside marketing.py (uses its names)."""
rg=np.random.default_rng(dict(water=3,ice=4,fire=5,lightning=6,shadow=7).get(K,8))
Pt=lambda x,y,z:Vector((x,-z,y))   # viewer axes (y up, z to the front) -> Blender
def mesh(name,v,f,mat,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],[tuple(int(i) for i in q) for q in f]); me.update(); me.materials.append(mat); smooth and me.shade_smooth(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def tube(name,P,rad,mat,res=6):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=res; c.use_fill_caps=True; s=c.splines.new('POLY'); s.points.add(len(P)-1)
    for q,p,r_ in zip(s.points,P,rad): q.co=(*p,1); q.radius=max(float(r_),1e-4)
    s.use_smooth=True; c.materials.append(mat); o=bpy.data.objects.new(name,c); sc.collection.objects.link(o); return o
def smooth(P,n):
    from scipy.interpolate import CubicSpline; P=np.array(P,'f8'); t=np.linspace(0,1,len(P)); return CubicSpline(t,P)(np.linspace(0,1,n))
bone=lambda n:arm.matrix_world@arm.pose.bones[n].matrix
def principled(name,col,rough=.1,emit_=0,ecol=None,trans=0,ior=1.33,coat=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; I=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs; I['Base Color'].default_value=(*col,1); I['Roughness'].default_value=rough; I['Emission Color'].default_value=(*(ecol or col),1); I['Emission Strength'].default_value=emit_; I['Transmission Weight'].default_value=trans; I['IOR'].default_value=ior; I['Coat Weight'].default_value=coat; return m
def edge_glow(m,col,k,pw=2.2):
    n,l=m.node_tree.nodes,m.node_tree.links; I=next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs; f=n.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.35; w_=n.new('ShaderNodeMath'); w_.operation='POWER'; w_.inputs[1].default_value=pw; l.new(f.outputs['Facing'],w_.inputs[0]); s=n.new('ShaderNodeVectorMath'); s.operation='SCALE'; s.inputs[0].default_value=[c*k for c in col]; l.new(w_.outputs[0],s.inputs['Scale']); a=n.new('ShaderNodeVectorMath'); a.operation='ADD'; b=I['Emission Color'].default_value; e=I['Emission Strength'].default_value; a.inputs[1].default_value=[x*e for x in b[:3]]; l.new(s.outputs[0],a.inputs[0]); l.new(a.outputs[0],I['Emission Color']); I['Emission Strength'].default_value=1; return m
# ---------- football with sewn panels
BR=.597
def football(center,light,dark,seam,own):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=8,radius=1); o=bpy.context.object; o.name='Ball'; me=o.data; v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); v/=np.linalg.norm(v,axis=1)[:,None]
    f=(1+5**.5)/2; I5=np.array([p for a in(-1,1) for b in(-f,f) for p in((0,a,b),(a,b,0),(b,0,a))]); I5/=np.linalg.norm(I5,axis=1)[:,None]; D=I5@I5.T; H6=[I5[i]+I5[j]+I5[k] for i in range(12) for j in range(i+1,12) for k in range(j+1,12) if D[i,j]>.4 and D[j,k]>.4 and D[i,k]>.4]; H6=np.array(H6); H6/=np.linalg.norm(H6,axis=1)[:,None]
    N=np.r_[I5/2.3274,H6/2.2673]; q=v@N.T; s=np.sort(q,1); g=(s[:,-1]-s[:,-2])*2.3; five=q.argmax(1)<12; t=np.clip(g/.045,0,1); t=t*t*(3-2*t); r_=1-.030*(1-t); me.vertices.foreach_set('co',(v*r_[:,None]).ravel()); me.update()
    c=np.where(five[:,None],np.array(dark),np.array(light)); u=np.clip(1-g/.018,0,1)[:,None]; c=c*(1-u)+np.array(seam)*u; at=me.color_attributes.new('col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[c,five.astype(float)].ravel())
    m=principled('Ball_'+K,(1,1,1),.32,0,coat=.4); n,l=m.node_tree.nodes,m.node_tree.links; P=next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs; a=n.new('ShaderNodeVertexColor'); a.layer_name='col'; src=a.outputs[0]
    nz=noise(n,l,2.6,8); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=.62 if own else .92; mr.inputs[4].default_value=1.25 if own else 1.05; l.new(nz,mr.inputs[0]); sc_=n.new('ShaderNodeVectorMath'); sc_.operation='SCALE'; l.new(src,sc_.inputs[0]); l.new(mr.outputs[0],sc_.inputs['Scale']); l.new(sc_.outputs[0],P['Base Color'])
    if own: e=n.new('ShaderNodeVectorMath'); e.operation='SCALE'; e.inputs['Scale'].default_value=own; l.new(sc_.outputs[0],e.inputs[0]); l.new(e.outputs[0],P['Emission Color']); P['Emission Strength'].default_value=1
    b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.12; b.inputs['Distance'].default_value=.01; l.new(noise(n,l,45,3),b.inputs['Height']); l.new(b.outputs[0],P['Normal']); me.materials.append(m); me.shade_smooth(); o.scale=(BR,)*3; o.location=center; o.rotation_euler=(.55,.25,.35); return o
if K in('ice','fire','shadow','wind','sand','tree'):
    b=bone('bootR'); p=b.translation; d=(b.to_3x3()@Vector((0,0,1))); d=Vector((0,-1,0)); c=Vector((p.x-.06,p.y-.30,BR)); pal=dict(ice=((.36,.62,.93),(.02,.14,.66),(.78,.92,1.),.22),fire=((1.,.26,.010),(.20,.008,.001),(1.,.62,.06),.85),shadow=((.62,.70,.92),(.012,.07,.56),(.34,.40,.70),0),wind=((.42,.92,.76),(.01,.42,.26),(.80,1.,.94),.22),sand=((.74,.78,.90),(.012,.09,.62),(.40,.45,.70),0),tree=((.74,.78,.90),(.012,.09,.62),(.40,.45,.70),0))[K]; ball=football(c,*pal)
# ---------- drops, shards, embers floating around him
def around(n,lo=.5,hi=6.4,r0=1.55,r1=2.7):
    for i in range(n):
        a=2*np.pi*((i*.618)%1)
        if abs(math.sin(a-A.az))<.62: a=A.az+math.copysign(rg.uniform(.75,1.5),math.sin(a-A.az))+(0 if i%2 else math.pi)
        r_=rg.uniform(r0,r1); yield Vector((r_*math.sin(a),-r_*math.cos(a)*.55,rg.uniform(lo,hi))),i
if K=='water':
    wm=edge_glow(principled('Drop',(.02,.42,.86),.03,.30,(.02,.45,.95),.35,coat=1),(.45,.9,1.),1.1)
    for p,i in around(30):
        z=rg.uniform(.035,.11)
        if i%4==0: # little crescent splashes
            t=np.linspace(0,1,40); a0=rg.uniform(0,6.28); w_=rg.uniform(2.2,3.6); R0=z*2.2; P=[p+Vector((R0*math.cos(a0+w_*q),rg.uniform(-.0,.0),R0*math.sin(a0+w_*q))) for q in t]; tube('Drop',P,z*.85*np.sin(np.pi*np.clip(t*.93+.05,0,1))**.6*(1-.45*t),wm)
        else: bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=z,location=p); o=bpy.context.object; o.name='Drop'; o.scale=(rg.uniform(.75,1),rg.uniform(.75,1),rg.uniform(1,1.5)); o.rotation_euler=(rg.uniform(-.6,.6),rg.uniform(-.8,.8),0); o.data.materials.append(wm); o.data.shade_smooth()
if K in('ice','fire','shadow'):
    pm=dict(ice=edge_glow(principled('Spark',(.35,.68,1.),.05,.35,(.3,.65,1.),.4,1.31,1),(.7,.93,1.),1.),fire=emit('Spark',(1.,.24,.01),6),shadow=emit('Spark',(.42,.08,1.),3))[K]
    for p,i in around(dict(ice=30,fire=60,shadow=26)[K],.3,6.8,1.4,2.9):
        z=rg.uniform(.02,.07)*(1.25 if K=='ice' else .75); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=z,location=p); o=bpy.context.object; o.name='Spark'; o.scale=(.55,.4,1.35); o.rotation_euler=tuple(rg.uniform(-1,1,3)); o.data.materials.append(pm)
# ---------- lightning that leaves his body and comes back to it
if K=='lightning':
    lm=emit('Bolt_live',(1.,.60,.03),14)
    def bolt(a,b,amp,rad,depth=5,fork=True):
        P=[np.array(a),np.array(b)]
        for q in range(depth):
            Q=[P[0]]
            for s_,e_ in zip(P[:-1],P[1:]): L_=np.linalg.norm(e_-s_); Q+=[(s_+e_)/2+rg.normal(size=3)*[1,.6,1]*amp*L_,e_]
            P=Q
        t=np.linspace(0,1,len(P)); tube('Spark',[Vector(p) for p in P],rad*(.35+.65*np.sin(np.pi*t)),lm,3)
        if fork:
            for _ in range(2): i=rg.integers(4,len(P)-6); e_=P[i]+rg.normal(size=3)*.42; bolt(P[i],e_,amp*1.1,rad*.55,4,False)
    J_={k:np.array(bone(k).translation) for k in('fistR','fistL','foreR','foreL','shinR','shinL','bootR','bootL','head')}
    for f_ in('fistR','fistL'):
        c=J_[f_]+[0,-.15,-.15]
        for q in range(5): a0=rg.uniform(0,6.28); a1=a0+rg.uniform(1.2,2.6); r_=rg.uniform(.52,.72); bolt(c+[r_*math.cos(a0),-.25,r_*math.sin(a0)],c+[r_*math.cos(a1),-.25,r_*math.sin(a1)],.17,.017)
    for a,b in(('foreR','fistR'),('foreL','fistL'),('shinR','bootR'),('shinL','bootL')):
        for sg in(-1,1): bolt(J_[a]+[sg*.36,-.25,rg.uniform(-.1,.2)],J_[b]+[sg*.45,-.35,rg.uniform(-.1,.2)],.18,.016)
    for sg in(-1,1):
        for z0 in(-.1,.6,1.1): c=J_['head']+[sg*1.25,-.3,z0+.4]; bolt(c,c+[sg*rg.uniform(.35,.75),0,rg.uniform(-.5,.6)],.2,.018)
# ---------- smoke wisps
if K=='shadow':
    sm=edge_glow(principled('Wisp',(.05,.01,.22),.7,.5,(.10,.02,.55)),(.50,.16,1.),1.4,1.5)
    for k_,n_ in(('foreR',5),('fistR',5),('foreL',4),('fistL',4),('shinR',3),('shinL',4),('bootL',2)):
        c=np.array(bone(k_).translation)
        for q in range(n_): a=rg.uniform(0,6.28); d=np.array([math.cos(a),.35*math.sin(a),0]); s_=c+d*.18+[0,0,rg.uniform(-.35,.25)]; L_=rg.uniform(.45,.95); P=smooth([s_,s_+d*.22*L_+[0,0,.28*L_],s_+d*.10*L_+[0,0,.62*L_],s_+d*.42*L_+[0,0,.95*L_],s_+d*.30*L_+[0,0,1.12*L_]],60); t=np.linspace(0,1,60); tube('Wisp',[Vector(p) for p in P],.095*(1-t)**.8*np.clip(t*14+.35,0,1)+.004,sm)
# ---------- flat ribbons of wind and sand that circle him, leaves, vines, grains
def ribbon(name,P,w0,mat,tilt=0.,n=160,th=.012,taper=.5,up=(0,0,1)):
    C=smooth(P,n); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; u=np.array(up,'f8'); X=u-(T@u)[:,None]*T; X/=np.linalg.norm(X,axis=1)[:,None]; N=np.cross(T,X); t=np.linspace(0,1,n); an=tilt+.5*np.sin(t*7); W2=X*np.cos(an)[:,None]+N*np.sin(an)[:,None]; w=w0*np.sin(np.pi*np.clip(t,.0,1))**taper; m=9; v=[]
    for j in range(m): q=j/(m-1)*2-1; v.append(C+W2*(q*w)[:,None]+np.cross(T,W2)*((1-q*q)*w*.22)[:,None])
    v=np.stack(v,1).reshape(-1,3); i=np.arange(n*m).reshape(n,m); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); o=mesh(name,v,f,mat); s_=o.modifiers.new('s','SOLIDIFY'); s_.thickness=th; s_.offset=0; return o
def fade(m,a=.75):
    """thin and see-through in the middle, bright at the rim"""
    n,l=m.node_tree.nodes,m.node_tree.links; P=next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs; f=n.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.4; r_=n.new('ShaderNodeMapRange'); r_.inputs[3].default_value=a*.55; r_.inputs[4].default_value=1; l.new(f.outputs['Facing'],r_.inputs[0]); l.new(r_.outputs[0],P['Alpha']); return m
def ring_path(z0,z1,r0,r1,a0,turn,n=9): return [Vector(((r0+(r1-r0)*t)*math.sin(a0+turn*t),-(r0+(r1-r0)*t)*math.cos(a0+turn*t)*.8,z0+(z1-z0)*t)) for t in np.linspace(0,1,n)]
def leaf(p,size,mat,rot):
    t=np.linspace(0,1,15); w=.42*np.sin(np.pi*t**.8)**.9; v=[]; 
    for a,b in zip(t,w): v+=[(-b,a,.10*b+.12*a*a),(0,a,.12*a*a-.03),(b,a,.10*b+.12*a*a)]
    i=np.arange(45).reshape(15,3); f=np.concatenate([np.stack([i[:-1,k],i[:-1,k+1],i[1:,k+1],i[1:,k]],-1) for k in(0,1)]); o=mesh('Leaf',np.array(v)*size,f,mat); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=2; q=o.modifiers.new('t','SOLIDIFY'); q.thickness=.012; o.location=p; o.rotation_euler=rot; return o
if K=='wind':
    rm=fade(edge_glow(principled('Rib',(.16,.72,.60),.35,.35,(.10,.62,.50)),(.45,1.,.88),.7),.8); lf=edge_glow(principled('LeafM',(.05,.50,.16),.4,.15),(.3,1.,.5),.5)
    nk=np.array(bone('head').translation)+[0,-.02,-.02]; a0=np.linspace(0,2*np.pi,14); sf=edge_glow(principled('Scarf',(.18,.78,.62),.45,.22,(.08,.55,.44)),(.45,1.,.88),.45)
    for dz,rr in((-.10,.47),(.02,.42)): tube('Ribbon',[Vector(nk+[rr*math.sin(q),-rr*.92*math.cos(q),dz+.05*math.sin(2*q)]) for q in np.linspace(0,2*np.pi,60)],[.115]*60,sf)
    ribbon('Ribbon',[nk+[-.40,.05,0],nk+[-1.0,.35,.10],nk+[-1.7,.45,.25],nk+[-2.05,.40,.85],nk+[-2.25,.35,1.35]],.24,sf,.2)
    ribbon('Ribbon',[nk+[.35,.2,-.05],nk+[1.1,.45,-.15],nk+[1.9,.40,-.75],nk+[1.75,.35,-1.75],nk+[1.0,.55,-2.35],nk+[.1,.75,-2.2]],.30,sf,.3)
    for z0,z1,a,b in((2.3,1.5,2.2,5.6),(1.0,.45,-.6,4.8)): ribbon('Ribbon',ring_path(z0,z1,1.55,2.2,a,b),.20,rm,.2,taper=.8)
    for p,i in around(13,.7,6.,1.7,2.6): leaf(p,rg.uniform(.28,.42),lf,tuple(rg.uniform(-1.2,1.2,3)))
if K=='sand':
    sm=principled('SandR',(.80,.42,.08),.95,.18,(.9,.45,.06)); n,l=sm.node_tree.nodes,sm.node_tree.links; I=next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs; b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.6; b.inputs['Distance'].default_value=.03; l.new(noise(n,l,30,5),b.inputs['Height']); l.new(b.outputs[0],I['Normal'])
    for z0,z1,a,b in((3.1,2.5,.6,3.4),(2.0,.7,-2.4,6.6)): ribbon('Ribbon',ring_path(z0,z1,1.3,1.75,a,b),.15,sm,.25,th=.05,taper=.7)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); g0=bpy.context.object.data; g0.materials.append(sm); bpy.data.objects.remove(bpy.context.object)
    def grain(p,z): o=bpy.data.objects.new('Spark',g0); sc.collection.objects.link(o); o.location=p; o.scale=(z,z*rg.uniform(.6,1),z*rg.uniform(.6,1.2)); o.rotation_euler=tuple(rg.uniform(0,6,3))
    for p,i in around(420,.1,6.6,1.1,2.8): grain(p,rg.uniform(.008,.030) if i%12 else rg.uniform(.05,.10))
    h_=np.array(bone('fistR').translation)
    for i in range(260): t=rg.uniform(0,1); grain(Vector(h_+[rg.normal()*.28,-.35+rg.normal()*.15,-.25-1.4*t*t]),rg.uniform(.010,.030)*(1-.4*t))
    for i in range(500): a=rg.uniform(0,6.28); q=2.3*rg.uniform(0,1)**.5; grain(Vector((q*math.cos(a),q*math.sin(a)-.1,.01)),rg.uniform(.008,.022))
if K=='tree':
    vm=principled('VineM',(.10,.36,.03),.5,.04); lm=edge_glow(principled('LeafM',(.13,.50,.035),.38,.05,coat=.3),(.45,1.,.2),.18); n,l=lm.node_tree.nodes,lm.node_tree.links
    for p,i in around(15,.6,6.,1.6,2.6): leaf(p,rg.uniform(.26,.40),lm,tuple(rg.uniform(-1.2,1.2,3)))
    for a,b,r_ in(('foreR','fistR',.34),('foreL','fistL',.32),('shinR','bootR',.37),('shinL','bootL',.37)):
        p0,p1=np.array(bone(a).translation),np.array(bone(b).translation); ax=(p1-p0)/np.linalg.norm(p1-p0); x_=np.cross(ax,[0,1,0]); x_/=np.linalg.norm(x_); y_=np.cross(ax,x_); t=np.linspace(0,1,90); lo,hi=(.22,.70) if 'fore' in a else (.18,.62); C=[p0+(p1-p0)*(lo+(hi-lo)*q)+r_*(math.cos(11*q)*x_+math.sin(11*q)*y_) for q in t]; tube('Vine',[Vector(c) for c in C],.058*np.sin(np.pi*np.clip(t*.96+.03,0,1))**.35,vm)
        for q in(12,50,82): c=C[q]; d=Vector(c-(p0+(p1-p0)*(lo+(hi-lo)*t[q]))).normalized(); o=leaf(Vector(c),.26,lm,(0,0,0)); o.rotation_euler=(d+Vector((0,-.3,.5))).to_track_quat('Y','Z').to_euler()

# ---------- open hand (Water) and claw (Shadow) in place of the right fist: fused capsules, laid out as in the pictures (screen x, screen y, towards camera)
if K in('water','shadow','wind','sand') and A.action=='Pose':
    hb=np.array(bone('fistR').translation); el_=np.array(bone('foreR').translation); ca=np.array([math.cos(A.az),math.sin(A.az),0]); up=np.array([0,0,1.]); fw=np.array([math.sin(A.az),-math.cos(A.az),0]); HS=dict(water=.86,shadow=.80,wind=.78,sand=.86)[K]
    G=lambda q:Vector(hb+HS*(q[0]*ca+q[1]*up+q[2]*fw))
    if K!='shadow': F=[[(.62,.62,-.30,.30),(.34,.20,-.05,.36),(.10,-.02,.08,.38)],[(.34,.06,.10,.34),(.38,-.20,.16,.30)],[(.02,.08,.18,.24),(-.32,.30,.32,.20),(-.60,.40,.40,.195)],[(-.02,-.10,.22,.20),(-.34,-.34,.42,.205),(-.64,-.46,.50,.20)],[(.10,-.16,.26,.21),(-.02,-.44,.52,.215),(-.10,-.60,.66,.205)],[(.32,-.18,.26,.20),(.34,-.42,.48,.195),(.30,-.55,.60,.18)]]
    else: F=[[(.62,.62,-.30,.30),(.34,.24,-.05,.36),(.06,.02,.05,.38)],[(.30,.10,.05,.34),(.30,-.08,.08,.28)],[(-.10,.06,.12,.22),(-.50,-.10,.24,.18),(-.62,-.42,.30,.12),(-.44,-.70,.34,.015)],[(-.04,-.04,.22,.22),(-.18,-.42,.42,.18),(-.16,-.74,.46,.13),(.06,-1.0,.44,.015)],[(.24,-.04,.20,.22),(.18,-.40,.40,.16),(.22,-.66,.44,.10),(.38,-.84,.44,.015)],[(.40,.04,.10,.22),(.72,-.18,.22,.17),(.82,-.48,.28,.11),(.64,-.72,.30,.015)]]
    dv=(el_-hb)/HS; dv=dv/np.linalg.norm(dv)*.62; W_=(float(dv@ca),float(dv@up),float(dv@fw)); F[0]=[(*W_,.27),(W_[0]*.45+.05,W_[1]*.45,W_[2]*.45,.33),F[0][2]]
    ob=[]
    for q in F:
        P=smooth([q_[:3] for q_ in q],24) if len(q)>2 else np.linspace(q[0][:3],q[1][:3],24); R_=np.interp(np.linspace(0,1,24),np.linspace(0,1,len(q)),[q_[3] for q_ in q])
        for p,r_ in zip(P,R_): bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=float(r_)*HS,location=G(p)); ob.append(bpy.context.object)
    hand_mat=next(m for o in M if o.name=='Hand_R' for m in o.data.materials)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ob]; bpy.context.view_layer.objects.active=ob[0]; bpy.ops.object.join(); h=bpy.context.object; h.name='Hand_Open'; md=h.modifiers.new('r','REMESH'); md.mode='VOXEL'; md.voxel_size=.014; sm_=h.modifiers.new('s','CORRECTIVE_SMOOTH'); sm_.iterations=14; sm_.factor=.5; sm_.use_only_smooth=True; bpy.ops.object.modifier_apply(modifier='r'); bpy.ops.object.modifier_apply(modifier='s'); h.data.shade_smooth()
    if K=='water': hm=edge_glow(principled('HandW',(.03,.42,.86),.05,.42,(.02,.40,.86),.18,1.33,.8),(.50,.93,1.),1.)
    elif K=='wind': hm=edge_glow(principled('HandV',(.30,.86,.80),.35,.32,(.16,.70,.62)),(.45,1.,.90),.6)
    elif K=='sand': hm=next(m for m in bpy.data.materials if m.name=='SandR')
    else: hm=edge_glow(principled('HandS',(.035,.008,.14),.5,.6,(.05,.008,.22)),(.55,.16,1.),1.8,1.6)
    h.data.materials.clear(); h.data.materials.append(hm)
    for o in [o for o in M if o.name=='Hand_R']: M.remove(o); bpy.data.objects.remove(o)


# ---------- stones and loose nuts and bolts in the air
if K=='stone':
    st=principled('Pebble',(.20,.25,.36),.7)
    for p,i in around(22,.8,6.2,2.1,3.0): z=rg.uniform(.05,.14); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=z,location=p); o=bpy.context.object; o.name='Pebble'; o.rotation_euler=tuple(rg.uniform(0,6,3)); o.scale=(1,rg.uniform(.7,1),rg.uniform(.8,1.3)); o.data.materials.append(st)
if K=='iron':
    st=principled('Steel',(.50,.58,.75),.45); next(x for x in st.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Metallic'].default_value=.75
    def cyl(r_,h_,z_,n_): bpy.ops.mesh.primitive_cylinder_add(vertices=n_,radius=r_,depth=h_,location=(0,0,z_)); return bpy.context.object
    for p,i in around(20,.8,6.2,2.0,2.9):
        k_=rg.uniform(.7,1.2)
        if i%2: a=[cyl(.12,.09,.22,6),cyl(.062,.36,0,24)]+[cyl(.070,.014,-.16+.045*q,24) for q in range(7)]
        else:
            a=[cyl(.13,.10,0,6)]; h=cyl(.068,.3,0,32); md=a[0].modifiers.new('b','BOOLEAN'); md.object=h; md.operation='DIFFERENCE'; bpy.context.view_layer.objects.active=a[0]; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(h)
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in a]; bpy.context.view_layer.objects.active=a[0]; len(a)>1 and bpy.ops.object.join(); o=bpy.context.object; o.name='Nut'; q=o.modifiers.new('v','BEVEL'); q.width=.008; q.segments=2; o.data.materials.clear(); o.data.materials.append(st); o.location=p; o.scale=(k_,)*3; o.rotation_euler=tuple(rg.uniform(0,6,3))
