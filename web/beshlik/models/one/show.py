"""show.py <pieces.pkl[,more.pkl]> <out prefix> az,az.. --hide a,b --z 505 --scale 170 --size 600 --spp 20 : renders pieces with their own colours"""
import bpy,sys,pickle,argparse,math,numpy as np; from mathutils import Vector
P=argparse.ArgumentParser(); P.add_argument('pk'); P.add_argument('out'); P.add_argument('az'); P.add_argument('--hide',default=''); P.add_argument('--z',type=float,default=517); P.add_argument('--scale',type=float,default=180); P.add_argument('--size',type=int,default=600); P.add_argument('--spp',type=int,default=20); P.add_argument('--el',type=float,default=0); P.add_argument('--clay',type=int,default=0); P.add_argument('--face',default='normal'); A=P.parse_args()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; lin=lambda c:np.where(np.asarray(c)<=.04045,np.asarray(c)/12.92,((np.asarray(c)+.055)/1.055)**2.4)
M={}
def mat(k):
    if k in M: return M[k]
    m=bpy.data.materials.new(k); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=next((q for q in n if q.type=='BSDF_PRINCIPLED')); a=n.new('ShaderNodeAttribute'); a.attribute_name='Col'; i=b.inputs
    if A.clay: i['Base Color'].default_value=(.6,.6,.62,1)
    else: l.new(a.outputs['Color'],i['Base Color'])
    ro,co,em=dict(skin=(.42,.15,.16),eye=(.2,1.,.10),glint=(.3,0,1.),ink=(.35,.3,0),brow=(.45,.1,.12),teeth=(.18,.7,.08),soft=(.6,0,0),lip=(.4,.2,0),hair=(.4,.15,.2)).get(k,(.5,0,0)); i['Roughness'].default_value=ro; i['Coat Weight'].default_value=co; i['Coat Roughness'].default_value=.08
    if not A.clay and em: l.new(a.outputs['Color'],i['Emission Color']); i['Emission Strength'].default_value=em
    if k in('skin','hair','brow'): i['Subsurface Weight'].default_value=.25; i['Subsurface Radius'].default_value=(.02,.05,.06); i['Subsurface Scale'].default_value=1.
    M[k]=m; return m
sys.path.insert(0,__file__.rsplit('/',1)[0] if '/' in __file__ else '.'); from wind_face import HIDE; hide=[q for q in A.hide.split(',') if q]+list(HIDE[A.face])
for f in A.pk.split(','):
    for nm,e in pickle.load(open(f,'rb')).items():
        if any(nm.startswith(q) for q in hide): continue
        me=bpy.data.meshes.new(nm); V=e['V']*.01; T=e['T']; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(len(T)*3); me.loops.foreach_set('vertex_index',T.astype('i4').ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,len(T)*3,3,dtype='i4')); me.update(); me.validate(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); c=me.attributes.new('Col','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.c_[lin(e['C']),np.ones(len(V))].astype('f4').ravel()); me.normals_split_custom_set_from_vertices(e['N'].astype('f4').tolist()); me.materials.append(mat(e['mat'])); sc.collection.objects.link(bpy.data.objects.new(nm,me))
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=A.spp; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; r.resolution_x=r.resolution_y=A.size; w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(*lin((.72,.76,.86)),1); bg.inputs[1].default_value=.75
cam=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=85; key=bpy.data.objects.new('K',None); sc.collection.objects.link(key); d=A.scale*.01*85/36*1.
for loc,sz,en in(((-4,-6,10),4,330),((5,-6,5),5,90),((3,6,9),3,220)): q=bpy.data.lights.new('L','AREA'); q.size=sz; q.energy=en; o=bpy.data.objects.new('L',q); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,A.z*.01))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.parent=key
for i,a in enumerate(A.az.split(',')):
    q=math.radians(float(a)); el=math.radians(A.el); co.location=(math.sin(q)*d*math.cos(el),-math.cos(q)*d*math.cos(el),A.z*.01+d*math.sin(el)); co.rotation_euler=(math.pi/2-el,0,q); key.rotation_euler=(0,0,q); r.filepath=f'{A.out}{i:03d}.png'; bpy.ops.render.render(write_still=True)
