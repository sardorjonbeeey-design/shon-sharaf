"""Marketing render of a hero in Blender Cycles: real light, refraction, cloth and glow. File size and time do not matter here.
python marketing.py <id> <out.png> [width height samples] [--action Pose --frame 7 --az -0.3 --lens 60 --crop head]   (needs the bpy package, Blender 5.3)"""
import bpy,sys,json,math,os,argparse,numpy as np
from mathutils import Vector
A=argparse.ArgumentParser(); A.add_argument('id'); A.add_argument('out'); A.add_argument('w',type=int,nargs='?',default=540); A.add_argument('h',type=int,nargs='?',default=720); A.add_argument('spp',type=int,nargs='?',default=48)
A.add_argument('--action',default='Pose'); A.add_argument('--frame',type=float,default=7); A.add_argument('--az',type=float,default=-.30); A.add_argument('--crop',default='full'); A.add_argument('--mhead',default=''); A.add_argument('--pose',default='.'); A.add_argument('--zoom',type=float,default=1); A=A.parse_args()
HERE=os.path.dirname(os.path.abspath(__file__)); K=A.id; lin=lambda c:tuple(((np.asarray(c,'f8')+.055)/1.055)**2.4*(np.asarray(c)>.04045)+np.asarray(c)/12.92*(np.asarray(c)<=.04045))
LOOK=dict( # light: colour of the rim lights, ring and glow; the rest is the material
 water=dict(light=(.02,.42,1.),ring=(.10,.62,1.),rough=.06,trans=.10,ior=1.33,emit=.34,edge=(.30,.86,1.),edgek=.62,bump=.05,bscale=2.2),
 ice=dict(light=(.06,.34,1.),ring=(.14,.55,1.),rough=.10,trans=.14,ior=1.31,emit=.28,edge=(.60,.86,1.),edgek=.55,bump=.03,bscale=5.),
 fire=dict(light=(1.,.20,.01),ring=(1.,.30,.02),rough=.65,trans=0.,ior=1.3,emit=.62,edge=(1.,.62,.08),edgek=1.3,bump=.05,bscale=4.),
 lightning=dict(light=(.95,.55,.03),ring=(1.,.66,.02),rough=.85,trans=0.,ior=1.3,emit=.14,edge=(.40,.26,.95),edgek=.35,bump=.10,bscale=6.),
 shadow=dict(light=(.36,.05,1.),ring=(.50,.12,1.),rough=.55,trans=0.,ior=1.3,emit=.20,edge=(.55,.18,1.),edgek=1.0,bump=.05,bscale=3.),
 wind=dict(light=(.05,.75,.62),ring=(.08,.80,.58),rough=.35,trans=0.,ior=1.3,emit=.30,edge=(.45,1.,.90),edgek=.6,bump=.02,bscale=2.),
 sand=dict(light=(1.,.52,.08),ring=(1.,.52,.06),rough=.95,trans=0.,ior=1.3,emit=.10,edge=(1.,.66,.22),edgek=.45,bump=.16,bscale=26.),
 tree=dict(light=(.18,.85,.12),ring=(.22,.90,.10),rough=.60,trans=0.,ior=1.3,emit=.06,edge=(.45,.95,.25),edgek=.25,bump=.05,bscale=9.),
 stone=dict(light=(.10,.30,1.),ring=(1.,.50,.06),rough=.8,trans=0.,ior=1.3,emit=.0,edge=(.25,.45,1.),edgek=.22,bump=.06,bscale=9.),
 iron=dict(light=(.10,.30,1.),ring=(1.,.05,.04),rough=.3,trans=0.,ior=1.3,emit=.0,edge=(.25,.45,1.),edgek=.12,bump=.01,bscale=5.))[K]
BULKY=K in('stone','iron'); arm=None
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; M=[]
if BULKY: # posed triangles from bake_pose.js
    import base64
    for i,x in enumerate(json.load(open(f'{A.pose}/{K}_pose.json'))):
        P,Cc,F=[np.frombuffer(base64.b64decode(x[k]),t) for k,t in(('P','<f4'),('C','<f4'),('I','<u4'))]; P=P.reshape(-1,3); Cc=Cc.reshape(-1,4); F=F.reshape(-1,3)
        kind=x['k'] if x['k'] in('cloth','rock','boot','steel') else 'eye'; _,u,inv=np.unique(P.round(4),axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); P,Cc,F=P[u],Cc[u],inv[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
        me=bpy.data.meshes.new(kind); me.vertices.add(len(P)); me.vertices.foreach_set('co',np.stack([P[:,0],-P[:,2],P[:,1]],1).astype('f4').ravel()); me.loops.add(len(F)*3); me.loops.foreach_set('vertex_index',F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F),dtype='i4')*3); me.update(calc_edges=True); me.validate(); at=me.color_attributes.new('col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',Cc.astype('f4').ravel())
        if kind in('cloth','boot'): # clean whites and the club blue
            c=Cc.copy(); y=c[:,:3].min(1)/np.maximum(c[:,:3].max(1),1e-4); q=np.clip((y-.45)/.2,0,1)[:,None]; g=c[:,:3].mean(1,keepdims=True); c[:,:3]=c[:,:3]*(1-q)+q*np.clip(g*1.45,0,1)**.8*np.array([.76,.80,.94]); at.data.foreach_set('color',c.astype('f4').ravel())
        o=bpy.data.objects.new({'rock':'Arm','steel':'Arm_steel','cloth':'Shirt','boot':'Boot','eye':'Eye_'}[kind]+str(i),me); m=bpy.data.materials.new(kind+str(i)); m.use_nodes=True; a=m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name='col'; m.node_tree.links.new(a.outputs[0],next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs['Base Color']); me.materials.append(m); sc.collection.objects.link(o); M.append(o)
else:
    bpy.ops.import_scene.gltf(filepath=f'{HERE}/{K}.glb'); sc=bpy.context.scene; arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); M=[o for o in bpy.data.objects if o.type=='MESH' and o.name!='Icosphere']
if BULKY:
    zz=min((v.co.z for o in M if o.name.startswith('Boot') for v in o.data.vertices),default=0); sg=dict(stone=1.13,iron=1.0)[K]
    for o in M: o.scale=(sg,)*3; o.location.z=-zz*sg
    bpy.context.view_layer.update()
if 'Icosphere' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['Icosphere'])
if not BULKY: act=bpy.data.actions[A.action]; arm.animation_data_create(); [setattr(t,'mute',True) for t in arm.animation_data.nla_tracks]; arm.animation_data.action=act
if not BULKY and hasattr(act,'slots') and act.slots: arm.animation_data.action_slot=act.slots[0]
sc.frame_set(int(A.frame),subframe=A.frame%1)
# ---------- materials
grade=json.load(open(f'{HERE}/grade.json')).get(K)
def tone(nt,img,out):
    """texture brightness -> the picture's own colours (dark, middle, light), white and yellow kept"""
    a=np.empty(len(img.pixels),'f4'); img.pixels.foreach_get(a); a=a.reshape(-1,4)[::7,:3]; a=a[a.sum(1)>.02]; l=np.clip(a,0,1)@[.3,.55,.15]; q=[2,12,28,45,62,78,90,98]; T=np.percentile(l,q)
    n=nt.nodes; gm=n.new('ShaderNodeGamma'); gm.inputs[1].default_value=1/2.2; nt.links.new(out,gm.inputs[0]); r=n.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='EASE'; e=r.color_ramp.elements; C=[lin(c) for c in grade['c']]
    for i,(t,c) in enumerate(zip(T,C)):
        t=float(np.clip(t,.0,1.)); el=e[i] if i<2 else e.new(t); el.position=t; el.color=(*c,1)
    d=n.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; d.inputs[1].default_value=(.3,.55,.15); nt.links.new(gm.outputs[0],d.inputs[0]); nt.links.new(d.outputs['Value'],r.inputs[0])
    hsv=n.new('ShaderNodeSeparateColor'); hsv.mode='HSV'; nt.links.new(out,hsv.inputs[0]); m=n.new('ShaderNodeMapRange'); m.inputs[1].default_value=.12; m.inputs[2].default_value=.35; nt.links.new(hsv.outputs[1],m.inputs[0]); fac=m.outputs[0]
    if K=='lightning':
        s=n.new('ShaderNodeSeparateColor'); nt.links.new(out,s.inputs[0]); g=n.new('ShaderNodeMath'); g.operation='GREATER_THAN'; nt.links.new(s.outputs[2],g.inputs[0]); nt.links.new(s.outputs[0],g.inputs[1]); k=n.new('ShaderNodeMath'); k.operation='MULTIPLY'; nt.links.new(fac,k.inputs[0]); nt.links.new(g.outputs[0],k.inputs[1]); fac=k.outputs[0]
    fm=n.new('ShaderNodeMath'); fm.operation='MULTIPLY'; fm.inputs[1].default_value=.8; nt.links.new(fac,fm.inputs[0]); fac=fm.outputs[0]; x=n.new('ShaderNodeMix'); x.data_type='RGBA'; nt.links.new(fac,x.inputs['Factor']); nt.links.new(out,x.inputs[6]); nt.links.new(r.outputs[0],x.inputs[7]); return x.outputs[2],hsv.outputs[1]
def noise(n,l,scale,detail,obj=True):
    t=n.new('ShaderNodeTexCoord'); q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=scale; q.inputs['Detail'].default_value=detail; l.new(t.outputs['Object'],q.inputs['Vector']); return q.outputs[0]
def element(m,white=False):
    nt=m.node_tree; n,l=nt.nodes,nt.links; p=next(x for x in n if x.type=='BSDF_PRINCIPLED'); I=p.inputs; src=I['Base Color'].links[0].from_socket if I['Base Color'].links else None
    img=next((x.image for x in n if x.type=='TEX_IMAGE' and x.image),None)
    for k in('Emission Color','Normal'): [l.remove(q) for q in list(I[k].links)]
    if src is None: rgb=n.new('ShaderNodeRGB'); rgb.outputs[0].default_value=I['Base Color'].default_value; src=rgb.outputs[0]; col,sat=src,None
    elif m.name=='Sculpt': col,sat=src,None
    else: col,sat=tone(nt,img,src) if grade else (src,None)
    if m.name=='Sculpt':
        hs=n.new('ShaderNodeSeparateColor'); hs.mode='HSV'; l.new(src,hs.inputs[0]); sat=hs.outputs[1]
    l.new(col,I['Base Color']); I['Roughness'].default_value=LOOK['rough']; I['IOR'].default_value=LOOK['ior']; I['Transmission Weight'].default_value=LOOK['trans']; [l.remove(q) for q in list(I['Roughness'].links)+list(I['Metallic'].links)]; I['Metallic'].default_value=0
    if sat is not None and LOOK['trans']: # foam and frost stay solid and matte
        t=n.new('ShaderNodeMapRange'); t.inputs[1].default_value=.22; t.inputs[2].default_value=.60; t.inputs[4].default_value=LOOK['trans']; l.new(sat,t.inputs[0]); l.new(t.outputs[0],I['Transmission Weight']); u=n.new('ShaderNodeMapRange'); u.inputs[1].default_value=.15; u.inputs[2].default_value=.45; u.inputs[3].default_value=.65; u.inputs[4].default_value=LOOK['rough']; l.new(sat,u.inputs[0]); l.new(u.outputs[0],I['Roughness'])
    if K in('water','ice'): I['Coat Weight'].default_value=.6; I['Coat Roughness'].default_value=.03; I['Subsurface Weight'].default_value=.25; I['Subsurface Radius'].default_value=(.10,.35,.6); I['Subsurface Scale'].default_value=.35
    b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=LOOK['bump']*4; b.inputs['Distance'].default_value=.05; l.new(noise(n,l,LOOK['bscale'],5),b.inputs['Height']); l.new(b.outputs[0],I['Normal'])
    f=n.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.35; w=n.new('ShaderNodeMath'); w.operation='POWER'; w.inputs[1].default_value=2.2; l.new(f.outputs['Facing'],w.inputs[0]); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='ADD'; x.inputs['Factor'].default_value=1; s=n.new('ShaderNodeVectorMath'); s.operation='SCALE'; s.inputs[0].default_value=[c*LOOK['edgek'] for c in LOOK['edge']]; l.new(w.outputs[0],s.inputs['Scale']); s2=n.new('ShaderNodeVectorMath'); s2.operation='SCALE'; s2.inputs['Scale'].default_value=LOOK['emit']; l.new(col,s2.inputs[0]); l.new(s2.outputs[0],x.inputs[6]); l.new(s.outputs[0],x.inputs[7]); l.new(x.outputs[2],I['Emission Color']); I['Emission Strength'].default_value=1
def rock(m,o):
    nt=m.node_tree; n,l=nt.nodes,nt.links; I=next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs; a=next(x for x in n if x.type=='VERTEX_COLOR'); src=a.outputs[0]
    geo=n.new('ShaderNodeNewGeometry'); pt=n.new('ShaderNodeMapRange'); pt.inputs[1].default_value=.51; pt.inputs[2].default_value=.60; l.new(geo.outputs['Pointiness'],pt.inputs[0])
    v=n.new('ShaderNodeMapRange'); v.inputs[1].default_value=.3; v.inputs[2].default_value=.7; v.inputs[3].default_value=.72; v.inputs[4].default_value=1.25; l.new(noise(n,l,7,8),v.inputs[0]); s=n.new('ShaderNodeVectorMath'); s.operation='SCALE'; l.new(src,s.inputs[0]); l.new(v.outputs[0],s.inputs['Scale'])
    e=n.new('ShaderNodeMix'); e.data_type='RGBA'; h=n.new('ShaderNodeMath'); h.operation='MULTIPLY'; h.inputs[1].default_value=.55; l.new(pt.outputs[0],h.inputs[0]); l.new(h.outputs[0],e.inputs['Factor']); l.new(s.outputs[0],e.inputs[6]); e.inputs[7].default_value=(.52,.60,.78,1) if K=='stone' else (.80,.88,1.,1); col=e.outputs[2]
    if K=='stone':
        mo=n.new('ShaderNodeValToRGB'); mo.color_ramp.elements[0].position=.3; mo.color_ramp.elements[0].color=(.030,.075,.006,1); mo.color_ramp.elements[1].position=.72; mo.color_ramp.elements[1].color=(.20,.36,.04,1); l.new(noise(n,l,38,6),mo.inputs[0]); ad=n.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.5; l.new(noise(n,l,16,6),ad.inputs[0]); l.new(a.outputs[1],ad.inputs[2]); ms=n.new('ShaderNodeMapRange'); ms.inputs[1].default_value=.72; ms.inputs[2].default_value=.80; l.new(ad.outputs[0],ms.inputs[0]); q=n.new('ShaderNodeMix'); q.data_type='RGBA'; l.new(ms.outputs[0],q.inputs['Factor']); l.new(col,q.inputs[6]); l.new(mo.outputs[0],q.inputs[7]); col=q.outputs[2]
        I['Roughness'].default_value=.72; b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.45; b.inputs['Distance'].default_value=.02; l.new(noise(n,l,22,8),b.inputs['Height']); b2=n.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=1; b2.inputs['Distance'].default_value=.05; mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; l.new(noise(n,l,60,3),mm.inputs[0]); l.new(ms.outputs[0],mm.inputs[1]); l.new(mm.outputs[0],b2.inputs['Height']); l.new(b.outputs[0],b2.inputs['Normal']); l.new(b2.outputs[0],I['Normal'])
    else:
        hv=n.new('ShaderNodeSeparateColor'); hv.mode='HSV'; l.new(src,hv.inputs[0]); mt=n.new('ShaderNodeMapRange'); mt.inputs[1].default_value=.45; mt.inputs[2].default_value=.7; mt.inputs[3].default_value=.72; mt.inputs[4].default_value=.1; l.new(hv.outputs[1],mt.inputs[0]); l.new(mt.outputs[0],I['Metallic']); ro=n.new('ShaderNodeMapRange'); ro.inputs[3].default_value=.40; ro.inputs[4].default_value=.62; l.new(noise(n,l,5,8),ro.inputs[0]); l.new(ro.outputs[0],I['Roughness'])
        for lk in list(s.inputs['Scale'].links): l.remove(lk)
        tn=n.new('ShaderNodeMix'); tn.data_type='RGBA'; tn.blend_type='MULTIPLY'; tn.inputs['Factor'].default_value=1; l.new(src,tn.inputs[6]); tn.inputs[7].default_value=(.80,.90,1.12,1); l.new(tn.outputs[2],s.inputs[0]); s.inputs['Scale'].default_value=1.25; b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.25; b.inputs['Distance'].default_value=.012; l.new(noise(n,l,9,8),b.inputs['Height']); l.new(b.outputs[0],I['Normal'])
    l.new(col,I['Base Color'])
def cloth(m,weave=True):
    nt=m.node_tree; n,l=nt.nodes,nt.links; I=next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs; I['Specular IOR Level'].default_value=.2; I['Sheen Weight'].default_value=.04; I['Sheen Roughness'].default_value=.4; I['Roughness'].default_value=.78
    t=n.new('ShaderNodeTexCoord'); g=[]
    for d in('X','Z'): q=n.new('ShaderNodeTexWave'); q.bands_direction=d; q.inputs['Scale'].default_value=26; l.new(t.outputs['Object'],q.inputs['Vector']); g.append(q.outputs[1])
    a=n.new('ShaderNodeMath'); a.operation='MULTIPLY'; [l.new(o,a.inputs[i]) for i,o in enumerate(g)]; b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.22; b.inputs['Distance'].default_value=.006; l.new(a.outputs[0],b.inputs['Height']); l.new(b.outputs[0],I['Normal'])
def leather(m):
    nt=m.node_tree; n,l=nt.nodes,nt.links; I=next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs; I['Roughness'].default_value=.36; I['Coat Weight'].default_value=.25; I['Coat Roughness'].default_value=.2; b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.10; b.inputs['Distance'].default_value=.004; l.new(noise(n,l,60,3),b.inputs['Height']); l.new(b.outputs[0],I['Normal'])
import re
# ---------- sculpted head (mhead.py) instead of the light game hair, painted from the sheet, bound to the head bone
if A.mhead and os.path.exists(f'{A.mhead}/{K}.npz'):
    z=np.load(f'{A.mhead}/{K}.npz'); v,f,c=z['v'],z['f'],z['c']
    for o in [o for o in M if re.match(r'^(Hair|Hood|Cloud|Bolt|Ear_)',o.name)]: M.remove(o); bpy.data.objects.remove(o)
    me=bpy.data.meshes.new('Hair_Sculpt'); me.vertices.add(len(v)); me.vertices.foreach_set('co',np.stack([v[:,0],-v[:,2],v[:,1]],1).ravel()); me.loops.add(len(f)*3); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(len(f))*3); me.update(calc_edges=True); me.validate()
    at=me.color_attributes.new('col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[np.stack([lin(q) for q in c.T],1).astype('f4'),np.ones(len(c),'f4')].ravel())
    m=bpy.data.materials.new('Sculpt'); m.use_nodes=True; a=m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name='col'; m.node_tree.links.new(a.outputs[0],next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'])
    me.materials.append(m); o=bpy.data.objects.new('Hair_Sculpt',me); sc.collection.objects.link(o); b=arm.pose.bones['head']; o.matrix_world=arm.matrix_world@b.matrix@arm.data.bones['head'].matrix_local.inverted(); M.append(o)
EL=r'^(Arm|Leg|Hand|Head|Neck|Hair|Hood|Flame|Foam|Cloud|Ear_)'
done=set()
for o in M:
    for p in o.data.polygons: break
    o.data.shade_smooth()
    for m in o.data.materials:
        if m.name in done: continue
        done.add(m.name); I=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs
        if BULKY and o.name.startswith('Arm'): rock(m,o)
        elif BULKY and o.name.startswith('Eye'): a=next(x for x in m.node_tree.nodes if x.type=='VERTEX_COLOR'); m.node_tree.links.new(a.outputs[0],I['Emission Color']); I['Emission Strength'].default_value=1.1
        elif re.match(EL,o.name) and not(K=='shadow' and o.name=='Head'): element(m)
        elif re.match(r'^(Shirt|Collar|Cuff|Number|Shorts|Stripe)',o.name): cloth(m)
        elif o.name.startswith('Boot'): leather(m)
        elif re.match(r'^(Eye_|Iris|Pupil|Teeth)',o.name): I['Roughness'].default_value=.25; I['Coat Weight'].default_value=.35; I['Coat Roughness'].default_value=.04
        elif o.name.startswith('Bolt'): I['Emission Color'].default_value=(1,.62,.01,1); I['Emission Strength'].default_value=1.3
# ---------- studio
def emit(name,col,k): m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=k; o=n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0],o.inputs[0]); return m
bpy.ops.mesh.primitive_plane_add(size=80); fl=bpy.context.object; fm=bpy.data.materials.new('Floor'); fm.use_nodes=True; I=next(x for x in fm.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs; I['Base Color'].default_value=(.003,.010,.050,1); I['Roughness'].default_value=.30; I['Specular IOR Level'].default_value=.35; fl.data.materials.append(fm)
_n,_l=fm.node_tree.nodes,fm.node_tree.links; _p=next(x for x in _n if x.type=='BSDF_PRINCIPLED'); _t=_n.new('ShaderNodeTexCoord'); _v=_n.new('ShaderNodeVectorMath'); _v.operation='LENGTH'; _l.new(_t.outputs['Object'],_v.inputs[0]); _r=_n.new('ShaderNodeMapRange'); _r.interpolation_type='SMOOTHSTEP'; _r.inputs[1].default_value=3.; _r.inputs[2].default_value=9.; _l.new(_v.outputs['Value'],_r.inputs[0]); _e=_n.new('ShaderNodeEmission'); _e.inputs[0].default_value=(.0016,.0055,.032,1); _m=_n.new('ShaderNodeMixShader'); _l.new(_r.outputs[0],_m.inputs[0]); _l.new(_p.outputs[0],_m.inputs[1]); _l.new(_e.outputs[0],_m.inputs[2]); _l.new(_m.outputs[0],next(x for x in _n if x.type=='OUTPUT_MATERIAL').inputs[0])
bpy.ops.mesh.primitive_torus_add(major_radius=2.35,minor_radius=.028,major_segments=256,minor_segments=12,location=(0,-.1,.02)); bpy.context.object.data.materials.append(emit('Ring',LOOK['ring'],7))
def area(loc,at,size,power,col,floor=False): d=bpy.data.lights.new('L','AREA'); d.size=size; d.energy=power; d.color=col; o=bpy.data.objects.new('L',d); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
W=LOOK['light']; mixw=lambda k:tuple(c*(1-k)+k for c in W)
area((-4.5,-8,8.5),(0,0,3.2),4.5,760,(1,.98,.95)); area((6,-7,4),(0,0,3),5,260,(.70,.82,1)); area((5,4,6.5),(0,0,3.6),2.2,620,mixw(.55)); area((-5.5,3.6,5),(0,0,3.2),2.2,620,mixw(.45)); area((0,2,10),(0,0,4),2.5,300,mixw(.7))
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.0016,.0055,.032,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
cam=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',cam); sc.collection.objects.link(co); sc.camera=co; d,z,tz,fov=dict(full=(11.8,1.75,3.02,.68),head=(9.,4.7,5.35,.42))[A.crop]; co.location=(math.sin(A.az)*d,-math.cos(A.az)*d,z); co.rotation_euler=(Vector((0,0,tz))-co.location).to_track_quat('-Z','Y').to_euler(); cam.sensor_fit='VERTICAL'; cam.angle=fov*A.zoom*dict(iron=1.10).get(K,1)
exec(compile(open(f'{HERE}/marketing_extras.py').read(),'marketing_extras.py','exec'))
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.max_bounces=10; c.transmission_bounces=8; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=6; r.resolution_x,r.resolution_y=A.w,A.h; r.resolution_percentage=100; sc.view_settings.view_transform='Standard'; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.image_settings.color_depth='16'
base=A.out[:-4]; r.filepath=base+'_raw.png'; bpy.ops.render.render(write_still=True)
# ---------- mask for the glow: element 1, kit .3
w1,w2,bk=emit('m1',(1,1,1),1),emit('m2',(.3,.3,.3),1),emit('m0',(0,0,0),0)
for o in list(bpy.data.objects):
    if o.type=='LIGHT': o.hide_render=True
    elif o.type in('MESH','CURVE'): t=bk if o.name in(fl.name,) or o.name.startswith('Torus') else w1 if re.match(EL+'|^(Bolt|Curl|Drop|Spark|Wisp|Ribbon|Vine|Leaf)',o.name) else w2; [o.data.materials.clear(),o.data.materials.append(t)]
w.node_tree.nodes['Background'].inputs[1].default_value=0; c.samples=4; c.use_denoising=False; r.filepath=base+'_mask.png'; bpy.ops.render.render(write_still=True)
json.dump(dict(light=LOOK['light'],k=K),open(base+'.json','w'))
