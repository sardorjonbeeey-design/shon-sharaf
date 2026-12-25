"""same camera, same light for any file: shot.py <file.blend|glb> <out prefix> <views> [h] [clip:frame]"""
import bpy,sys,math; from mathutils import Vector
f,out,views=sys.argv[1:4]; h=int(sys.argv[4]) if len(sys.argv)>4 else 900
if f.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=f)
else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=30; bpy.ops.import_scene.gltf(filepath=f)
sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type in('LIGHT','CAMERA') or o.name.startswith('Icosphere')]
A=next((o for o in sc.objects if o.type=='ARMATURE'),None)
def rest(on=True):
    if A: A.data.pose_position='REST' if on else 'POSE'
rest()
for o in sc.objects:
    if 'Open' in o.name: o.hide_render=True  # in the resting pose both hands are full size
lin=lambda c:tuple(((x/255+.055)/1.055)**2.4 for x in c); w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); ou=next((n for n in w.node_tree.nodes if n.type=='OUTPUT_WORLD'),None) or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0],ou.inputs[0]); bg.inputs[0].default_value=(*lin((205,206,208)),1); bg.inputs[1].default_value=.62
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; r.film_transparent=False; r.use_persistent_data=True; r.image_settings.file_format='PNG'
c=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',c); sc.collection.objects.link(co); sc.camera=co; c.type='ORTHO'; key=bpy.data.objects.new('R',None); sc.collection.objects.link(key)
for loc,sz,e in(((-4,-9,9),5,620),((5,-8,5),6,200)): q=bpy.data.lights.new('L','AREA'); q.size=sz; q.energy=e; o=bpy.data.objects.new('L',q); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,3.3))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.parent=key
V=dict(front=(0,0,3.42,7.2,.8),side=(90,0,3.42,7.2,.8),back=(180,0,3.42,7.2,.8),q=(-35,0,3.42,7.2,.8),q2=(35,0,3.42,7.2,.8),face=(-12,-.05,5.15,3.3,1.),upper=(35,0,3.7,2.4,1.),facef=(0,0,4.62,1.7,1.),faceq=(40,0,4.62,1.9,1.),hand=(-60,-1.4,1.9,2.2,1.),boot=(-90,-.6,.6,1.9,1.),shorts=(-75,0,2.3,2.4,1.),shoulder=(-120,-.6,3.8,2.6,1.))
if views=='moves': # <clip>:<picture number>, three quarter camera
    [o.__setattr__('hide_render',False) for o in sc.objects if 'Open' in o.name]; rest(False); q=math.radians(-38); c.ortho_scale=8.2; r.resolution_x,r.resolution_y=h,h; sc.cycles.samples=6; key.rotation_euler=(0,0,q)
    acts={a.name.split('_Skeleton')[0].split('.')[0]:a for a in bpy.data.actions}
    for it in sys.argv[5].split(','):
        n,f=it.split(':'); a=next(a for k,a in acts.items() if k==n); A.animation_data_create(); [t.__setattr__('mute',True) for t in A.animation_data.nla_tracks]; A.animation_data.action=a; 
        if hasattr(a,'slots') and a.slots: A.animation_data.action_slot=a.slots[0]
        fps=sc.render.fps; sc.frame_set(int(round(float(f)*fps/30))); x=-1.9 if n in('Dive_R','GetUp_R') else 1.9 if n in('Dive_L','GetUp_L') else 0; az=float(sys.argv[6]) if len(sys.argv)>6 else 0 if n[:4]=='Dive' else (-70 if n in('Run','Pass','Shot','Tackle') else -38); q=math.radians(az); key.rotation_euler=(0,0,q); co.rotation_euler=(math.pi/2-.12,0,q); co.location=Vector((x,0,3.15))+Vector((math.sin(q)*20,-math.cos(q)*20,2.4)); r.filepath=f'{out}_{n}_{f}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
for n in views.split(','):
    az,x,z,s,asp=V[n]; q=math.radians(az); p=Vector((math.cos(q)*x,math.sin(q)*x,z)); co.location=p+Vector((math.sin(q)*20,-math.cos(q)*20,0)); co.rotation_euler=(math.pi/2,0,q); c.ortho_scale=s if asp>=1 else s; r.resolution_x,r.resolution_y=int(h*asp),h; key.rotation_euler=(0,0,q); r.filepath=f'{out}_{n}.png'
    if A and f.endswith('.blend'):
        pass
    bpy.ops.render.render(write_still=True)
