"""ortho.py <glb> <outdir> : flat front/left/back/right/top views of a hero in Neutral, same scale as the sheet; prints sizes. Quick solid look with texture colours."""
import bpy,sys,math
from mathutils import Vector
g,o=sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=g); sc=bpy.context.scene; arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
if 'Icosphere' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['Icosphere'])
[setattr(t,'mute',True) for t in arm.animation_data.nla_tracks]; a=bpy.data.actions['Neutral']; arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0]; sc.frame_set(1); bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); B={}
for x in bpy.data.objects:
    if x.type!='MESH': continue
    e=x.evaluated_get(dg); m=e.to_mesh(); import numpy as np; v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); v=v.reshape(-1,3)@np.array(e.matrix_world.to_3x3()).T+np.array(e.matrix_world.translation); print(f'{x.name:16s}',v.min(0).round(2),v.max(0).round(2))
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.65,.65,.65,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=7.6; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; r=sc.render; r.engine='CYCLES'; sc.cycles.samples=6; sc.cycles.use_denoising=True; sc.cycles.max_bounces=2; r.resolution_x,r.resolution_y=520,760; sc.view_settings.view_transform='Standard'
for n,p in dict(front=(0,-20,3.4),left=(20,0,3.4),back=(0,20,3.4),right=(-20,0,3.4)).items(): co.location=p; co.rotation_euler=(Vector((0,0,3.4))-Vector(p)).to_track_quat('-Z','Y').to_euler(); r.filepath=f'{o}/o_{n}.png'; bpy.ops.render.render(write_still=True)
