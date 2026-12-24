"""Marketing render of a hero in Blender Cycles: real light, refraction, cloth and glow. File size and time do not matter here.
python marketing.py <id> <out.png> [width height samples] [--action Pose --frame 7 --az -0.3 --lens 60 --crop head]   (needs the bpy package, Blender 5.3)"""
import bpy,sys,json,math,os,argparse,numpy as np
from mathutils import Vector
A=argparse.ArgumentParser(); A.add_argument('id'); A.add_argument('out'); A.add_argument('w',type=int,nargs='?',default=540); A.add_argument('h',type=int,nargs='?',default=720); A.add_argument('spp',type=int,nargs='?',default=48)
A.add_argument('--action',default='Pose'); A.add_argument('--frame',type=float,default=7); A.add_argument('--az',type=float,default=-.30); A.add_argument('--crop',default='full'); A=A.parse_args()
HERE=os.path.dirname(os.path.abspath(__file__)); K=A.id; lin=lambda c:tuple(((np.asarray(c,'f8')+.055)/1.055)**2.4*(np.asarray(c)>.04045)+np.asarray(c)/12.92*(np.asarray(c)<=.04045))
LOOK=dict( # light: colour of the rim lights, ring and glow; the rest is the material
 water=dict(light=(.02,.42,1.),ring=(.10,.62,1.),rough=.06,trans=.10,ior=1.33,emit=.34,edge=(.30,.86,1.),edgek=.62,bump=.05,bscale=2.2),
 ice=dict(light=(.06,.34,1.),ring=(.14,.55,1.),rough=.10,trans=.14,ior=1.31,emit=.28,edge=(.60,.86,1.),edgek=.55,bump=.03,bscale=5.),
 fire=dict(light=(1.,.20,.01),ring=(1.,.30,.02),rough=.65,trans=0.,ior=1.3,emit=.62,edge=(1.,.62,.08),edgek=1.3,bump=.05,bscale=4.),
 lightning=dict(light=(.95,.55,.03),ring=(1.,.66,.02),rough=.85,trans=0.,ior=1.3,emit=.14,edge=(.40,.26,.95),edgek=.35,bump=.10,bscale=6.),
 shadow=dict(light=(.36,.05,1.),ring=(.50,.12,1.),rough=.55,trans=0.,ior=1.3,emit=.20,edge=(.55,.18,1.),edgek=1.0,bump=.05,bscale=3.))[K]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{HERE}/{K}.glb'); sc=bpy.context.scene
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); M=[o for o in bpy.data.objects if o.type=='MESH' and o.name!='Icosphere']
if 'Icosphere' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['Icosphere'])
act=bpy.data.actions[A.action]; arm.animation_data_create(); [setattr(t,'mute',True) for t in arm.animation_data.nla_tracks]; arm.animation_data.action=act
if hasattr(act,'slots') and act.slots: arm.animation_data.action_slot=act.slots[0]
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
    else: col,sat=tone(nt,img,src)
    l.new(col,I['Base Color']); I['Roughness'].default_value=LOOK['rough']; I['IOR'].default_value=LOOK['ior']; I['Transmission Weight'].default_value=LOOK['trans']; [l.remove(q) for q in list(I['Roughness'].links)+list(I['Metallic'].links)]; I['Metallic'].default_value=0
    if sat is not None and LOOK['trans']: # foam and frost stay solid and matte
        t=n.new('ShaderNodeMapRange'); t.inputs[1].default_value=.22; t.inputs[2].default_value=.60; t.inputs[4].default_value=LOOK['trans']; l.new(sat,t.inputs[0]); l.new(t.outputs[0],I['Transmission Weight']); u=n.new('ShaderNodeMapRange'); u.inputs[1].default_value=.15; u.inputs[2].default_value=.45; u.inputs[3].default_value=.65; u.inputs[4].default_value=LOOK['rough']; l.new(sat,u.inputs[0]); l.new(u.outputs[0],I['Roughness'])
    if K in('water','ice'): I['Coat Weight'].default_value=.6; I['Coat Roughness'].default_value=.03; I['Subsurface Weight'].default_value=.25; I['Subsurface Radius'].default_value=(.10,.35,.6); I['Subsurface Scale'].default_value=.35
    b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=LOOK['bump']*4; b.inputs['Distance'].default_value=.05; l.new(noise(n,l,LOOK['bscale'],5),b.inputs['Height']); l.new(b.outputs[0],I['Normal'])
    f=n.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.35; w=n.new('ShaderNodeMath'); w.operation='POWER'; w.inputs[1].default_value=2.2; l.new(f.outputs['Facing'],w.inputs[0]); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='ADD'; x.inputs['Factor'].default_value=1; s=n.new('ShaderNodeVectorMath'); s.operation='SCALE'; s.inputs[0].default_value=[c*LOOK['edgek'] for c in LOOK['edge']]; l.new(w.outputs[0],s.inputs['Scale']); s2=n.new('ShaderNodeVectorMath'); s2.operation='SCALE'; s2.inputs['Scale'].default_value=LOOK['emit']; l.new(col,s2.inputs[0]); l.new(s2.outputs[0],x.inputs[6]); l.new(s.outputs[0],x.inputs[7]); l.new(x.outputs[2],I['Emission Color']); I['Emission Strength'].default_value=1
def cloth(m,weave=True):
    nt=m.node_tree; n,l=nt.nodes,nt.links; I=next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs; I['Specular IOR Level'].default_value=.2; I['Sheen Weight'].default_value=.04; I['Sheen Roughness'].default_value=.4; I['Roughness'].default_value=.78
    t=n.new('ShaderNodeTexCoord'); g=[]
    for d in('X','Z'): q=n.new('ShaderNodeTexWave'); q.bands_direction=d; q.inputs['Scale'].default_value=26; l.new(t.outputs['Object'],q.inputs['Vector']); g.append(q.outputs[1])
    a=n.new('ShaderNodeMath'); a.operation='MULTIPLY'; [l.new(o,a.inputs[i]) for i,o in enumerate(g)]; b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.22; b.inputs['Distance'].default_value=.006; l.new(a.outputs[0],b.inputs['Height']); l.new(b.outputs[0],I['Normal'])
def leather(m):
    nt=m.node_tree; n,l=nt.nodes,nt.links; I=next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs; I['Roughness'].default_value=.36; I['Coat Weight'].default_value=.25; I['Coat Roughness'].default_value=.2; b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.10; b.inputs['Distance'].default_value=.004; l.new(noise(n,l,60,3),b.inputs['Height']); l.new(b.outputs[0],I['Normal'])
import re
EL=r'^(Arm|Leg|Hand|Head|Neck|Hair|Hood|Flame|Foam|Cloud|Ear_)'
done=set()
for o in M:
    for p in o.data.polygons: break
    o.data.shade_smooth()
    for m in o.data.materials:
        if m.name in done: continue
        done.add(m.name); I=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs
        if re.match(EL,o.name) and not(K=='shadow' and o.name=='Head'): element(m)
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
cam=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',cam); sc.collection.objects.link(co); sc.camera=co; d,z,tz,fov=dict(full=(11.8,1.75,3.02,.68),head=(9.,4.7,5.35,.42))[A.crop]; co.location=(math.sin(A.az)*d,-math.cos(A.az)*d,z); co.rotation_euler=(Vector((0,0,tz))-co.location).to_track_quat('-Z','Y').to_euler(); cam.sensor_fit='VERTICAL'; cam.angle=fov
exec(compile(open(f'{HERE}/marketing_extras.py').read(),'marketing_extras.py','exec'))
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.max_bounces=10; c.transmission_bounces=8; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=6; r.resolution_x,r.resolution_y=A.w,A.h; r.resolution_percentage=100; sc.view_settings.view_transform='Standard'; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.image_settings.color_depth='16'
base=A.out[:-4]; r.filepath=base+'_raw.png'; bpy.ops.render.render(write_still=True)
# ---------- mask for the glow: element 1, kit .3
w1,w2,bk=emit('m1',(1,1,1),1),emit('m2',(.3,.3,.3),1),emit('m0',(0,0,0),0)
for o in list(bpy.data.objects):
    if o.type=='LIGHT': o.hide_render=True
    elif o.type in('MESH','CURVE'): t=bk if o.name in(fl.name,) or o.name.startswith('Torus') else w1 if re.match(EL+'|^(Bolt|Curl|Drop|Spark|Wisp)',o.name) else w2; [o.data.materials.clear(),o.data.materials.append(t)]
w.node_tree.nodes['Background'].inputs[1].default_value=0; c.samples=4; c.use_denoising=False; r.filepath=base+'_mask.png'; bpy.ops.render.render(write_still=True)
json.dump(dict(light=LOOK['light'],k=K),open(base+'.json','w'))
