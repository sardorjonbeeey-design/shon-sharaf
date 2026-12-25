"""boot_show.py <scratch> : the shared boot alone from four sides"""
import bpy,sys,os,math,numpy as np
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import boot_master as BM
S=sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; lin=lambda c:tuple(((q/255+.055)/1.055)**2.4 for q in c)
for k,(V,N,T,ao) in BM.pieces().items():
    me=bpy.data.meshes.new(k); me.vertices.add(len(V)); me.vertices.foreach_set('co',(V*.01).astype('f4').ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index',T.astype('i4').ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,'i4')); me.update(calc_edges=True); me.shade_smooth(); me.attributes.new('ff','FLOAT','POINT').data.foreach_set('value',ao.astype('f4'))
    m=bpy.data.materials.new(k); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; B=next(q for q in n if q.type=='BSDF_PRINCIPLED').inputs; a=n.new('ShaderNodeAttribute'); a.attribute_name='ff'; x=n.new('ShaderNodeMix'); x.data_type='RGBA'; c=np.array(lin(BM.COL[k])); x.inputs[6].default_value=(*(c*[.36,.45,.72]),1); x.inputs[7].default_value=(*c,1); l.new(a.outputs['Fac'],x.inputs[0]); l.new(x.outputs[2],B['Base Color']); B['Roughness'].default_value=.5; me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(k,me))
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=next(q for q in w.node_tree.nodes if q.type=='BACKGROUND') if any(q.type=='BACKGROUND' for q in w.node_tree.nodes) else None
if bg: bg.inputs[0].default_value=(.55,.57,.62,1); bg.inputs[1].default_value=.8
for loc,e in(((-3,-3,4),130),((3,-2,2),40)): q=bpy.data.lights.new('L','AREA'); q.size=2; q.energy=e; o=bpy.data.objects.new('L',q); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,.6,.3))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',c); sc.collection.objects.link(co); sc.camera=co; c.lens=85; r.resolution_x,r.resolution_y=560,460; r.film_transparent=True
for i,(az,el) in enumerate(((20,18),(90,6),(180,15),(0,62))):
    a,e=math.radians(az),math.radians(el); at=Vector((0,.67,.40)); co.location=at+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*4.6; co.rotation_euler=(at-co.location).to_track_quat('-Z','Y').to_euler(); r.filepath=f'{S}/bm{i}.png'; bpy.ops.render.render(write_still=True)
from PIL import Image
o=Image.new('RGB',(1120,920),(205,206,208))
for i in range(4): q=Image.open(f'{S}/bm{i}.png'); o.paste(q,((i%2)*560,i//2*460),q)
o.save(S+'/z.png')
