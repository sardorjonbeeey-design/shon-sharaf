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
if K in('ice','fire','shadow'):
    b=bone('bootR'); p=b.translation; d=(b.to_3x3()@Vector((0,0,1))); d=Vector((0,-1,0)); c=Vector((p.x-.06,p.y-.30,BR)); pal=dict(ice=((.36,.62,.93),(.02,.14,.66),(.78,.92,1.),.22),fire=((1.,.26,.010),(.20,.008,.001),(1.,.62,.06),.85),shadow=((.62,.70,.92),(.012,.07,.56),(.34,.40,.70),0))[K]; ball=football(c,*pal)
# ---------- drops, shards, embers floating around him
def around(n,lo=.5,hi=6.4,r0=1.55,r1=2.7):
    for i in range(n): a=2*np.pi*((i*.618)%1); r_=rg.uniform(r0,r1); yield Vector((r_*math.sin(a),-r_*math.cos(a)*.55,rg.uniform(lo,hi))),i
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
