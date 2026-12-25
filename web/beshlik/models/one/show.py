"""show.py <pieces.pkl[,more.pkl]> <out prefix> az,az.. --hide a,b --z 505 --scale 170 --size 600 --spp 20 : renders pieces with their own colours"""
import bpy,sys,pickle,argparse,math,numpy as np; from mathutils import Vector
P=argparse.ArgumentParser(); P.add_argument('pk'); P.add_argument('out'); P.add_argument('az'); P.add_argument('--hide',default=''); P.add_argument('--z',type=float,default=517); P.add_argument('--scale',type=float,default=180); P.add_argument('--size',type=int,default=600); P.add_argument('--spp',type=int,default=20); P.add_argument('--el',type=float,default=0); P.add_argument('--clay',type=int,default=0); P.add_argument('--w',type=int,default=0); P.add_argument('--beauty',type=int,default=0); P.add_argument('--rim',default='.25,1,.85;.3,.75,1;.25,1,.82'); P.add_argument('--lens',type=float,default=85); P.add_argument('--ringr',type=float,default=2.42); P.add_argument('--face',default='normal'); A=P.parse_args()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; lin=lambda c:np.where(np.asarray(c)<=.04045,np.asarray(c)/12.92,((np.asarray(c)+.055)/1.055)**2.4)
M={}
def mat(k):
    if k in M: return M[k]
    m=bpy.data.materials.new(k); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=next((q for q in n if q.type=='BSDF_PRINCIPLED')); a=n.new('ShaderNodeAttribute'); a.attribute_name='Col'; i=b.inputs
    if A.clay: i['Base Color'].default_value=(.6,.6,.62,1)
    else: l.new(a.outputs['Color'],i['Base Color'])
    ro,co,em=dict(skin=(.42,.15,.10),eye=(.38,.22,.10),glint=(.3,0,1.),ink=(.35,.3,0),brow=(.45,.1,.12),teeth=(.18,.7,.08),soft=(.6,0,0),lip=(.4,.2,0),cloth=(.62,0,0),print=(.5,.1,0),air=(.36,.25,.10),boot=(.45,.25,0),ice=(.16,.6,.10),lava=(.5,.1,.32),water=(.16,.35,.10),fuzz=(.8,0,.03),sand=(.85,0,.02),dark=(.35,.3,.12),wood=(.7,0,0),brow2=(.45,.2,0),glow=(.4,0,2.6),bolt=(.4,.2,1.),foam=(.6,.1,.10),leaf=(.55,.08,.02),apple=(.15,.9,0),metal=(.34,.1,0),rock=(.78,0,0),moss=(.95,0,0),smoke=(.4,.1,.28),ember=(.4,.3,1.),paint=(.3,.6,0),hair=(.42,.12,.10)).get(k,(.5,0,0)); i['Roughness'].default_value=ro; i['Coat Weight'].default_value=co; i['Coat Roughness'].default_value=.08
    if not A.clay and em: l.new(a.outputs['Color'],i['Emission Color']); i['Emission Strength'].default_value=em
    if k=='metal': i['Metallic'].default_value=.55
    if k in('skin','hair','brow','air','ice','foam','smoke'): i['Subsurface Weight'].default_value=.25; i['Subsurface Radius'].default_value=(.02,.05,.06); i['Subsurface Scale'].default_value=1.
    RIM=dict(water=((.30,.88,1.),1.5),ice=((.35,.80,1.),1.1),smoke=((.62,.36,1.),.8),rock=((.42,.62,1.),1.),foam=((.8,.95,1.),.35),leaf=((.62,1.,.35),.28),wood=((.9,.8,.4),.10))
    if k in RIM and not A.clay: # light caught in the edge
        c,g=RIM[k]; lw=n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.32; p=n.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=3.6 if k=='water' else 2.6 if k=='rock' else 2.2; l.new(lw.outputs['Facing'],p.inputs[0]); q=n.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=g; l.new(p.outputs[0],q.inputs[0]); e=n.new('ShaderNodeEmission'); e.inputs['Color'].default_value=(*c,1); l.new(q.outputs[0],e.inputs['Strength']); ad=n.new('ShaderNodeAddShader'); o=next(z for z in n if z.type=='OUTPUT_MATERIAL'); l.new(b.outputs[0],ad.inputs[0]); l.new(e.outputs[0],ad.inputs[1]); l.new(ad.outputs[0],o.inputs['Surface'])
    M[k]=m; return m
sys.path.insert(0,__file__.rsplit('/',1)[0] if '/' in __file__ else '.'); from wind_face import HIDE; hide=[q for q in A.hide.split(',') if q]+list(HIDE[A.face])
for f in A.pk.split(','):
    for nm,e in pickle.load(open(f,'rb')).items():
        if any(nm.startswith(q) for q in hide): continue
        me=bpy.data.meshes.new(nm); V=e['V']*.01; T=e['T']; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(len(T)*3); me.loops.foreach_set('vertex_index',T.astype('i4').ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,len(T)*3,3,dtype='i4')); me.update(); me.validate(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); c=me.attributes.new('Col','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.c_[lin(e['C']),np.ones(len(V))].astype('f4').ravel()); me.normals_split_custom_set_from_vertices(e['N'].astype('f4').tolist()); me.materials.append(mat(e['mat'])); sc.collection.objects.link(bpy.data.objects.new(nm,me))
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=A.spp; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; r.resolution_y=A.size; r.resolution_x=A.w or A.size; w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(*lin((.72,.76,.86)),1); bg.inputs[1].default_value=.75
cam=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=A.lens; key=bpy.data.objects.new('K',None); sc.collection.objects.link(key); d=A.scale*.01*A.lens/36
for loc,sz,en in(((-4,-6,10),4,330),((5,-6,5),5,90),((3,6,9),3,220)): q=bpy.data.lights.new('L','AREA'); q.size=sz; q.energy=en; o=bpy.data.objects.new('L',q); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,A.z*.01))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.parent=key
if A.beauty: # dark stage: warm key, wind-coloured rims, glowing ring
    bg.inputs[0].default_value=(.008,.016,.075,1); bg.inputs[1].default_value=1.
    for q in list(bpy.data.lights): q.energy*=1.12
    bpy.data.lights[0].color=(1,.95,.88)
    RC=[tuple(float(x) for x in q.split(',')) for q in A.rim.split(';')]
    for loc,sz,en,c in(((-5,5,5.5),2.5,520,RC[0]),((5,4.5,4),2.5,430,RC[1]),((0,-7,.6),3,45,(.4,.6,1))): q=bpy.data.lights.new('R','AREA'); q.size=sz; q.energy=en; q.color=c; o=bpy.data.objects.new('R',q); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,3.6))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.parent=key
    def disc(nm,ri,ro,z,mt): import bmesh; n=160; a=np.linspace(0,2*np.pi,n,endpoint=False); V=np.r_[np.c_[ri*np.cos(a),ri*np.sin(a),0*a+z],np.c_[ro*np.cos(a),ro*np.sin(a),0*a+z]]; me=bpy.data.meshes.new(nm); me.from_pydata(V.tolist(),[],[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]); me.materials.append(mt); sc.collection.objects.link(bpy.data.objects.new(nm,me))
    fl=bpy.data.materials.new('floor'); fl.use_nodes=True; b=next(q for q in fl.node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs; b['Base Color'].default_value=(.006,.02,.11,1); b['Roughness'].default_value=.28; r.film_transparent=True
    gl=bpy.data.materials.new('ring'); gl.use_nodes=True; b=next(q for q in gl.node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs; b['Emission Color'].default_value=(*RC[2],1); b['Base Color'].default_value=(0,0,0,1); b['Specular IOR Level'].default_value=0; b['Emission Strength'].default_value=1.5; RING=1
    for k,e in(('hair',.14),('skin',.15),('brow',.16),('air',.13),('eye',.22),('teeth',.16),('cloth',0),('ice',.10),('lava',.55),('water',.30),('dark',.3),('smoke',.4),('foam',.14),('bolt',.75),('glow',3.2),('leaf',.14)):
        if k in M and e: next(q for q in M[k].node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=e; k=='ice' and setattr(next(q for q in M[k].node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs['Subsurface Weight'],'default_value',.08)
    bg.inputs[0].default_value=(.16,.21,.34,1); bg.inputs[1].default_value=.6
for i,a in enumerate(A.az.split(',')):
    q=math.radians(float(a)); el=math.radians(A.el); co.location=(math.sin(q)*d*math.cos(el),-math.cos(q)*d*math.cos(el),A.z*.01+d*math.sin(el)); co.rotation_euler=(math.pi/2-el,0,q); key.rotation_euler=(0,0,q); r.filepath=f'{A.out}{i:03d}.png'
    if A.beauty:
        from bpy_extras.object_utils import world_to_camera_view as wc; import json; bpy.context.view_layer.update(); t=[[*wc(sc,co,Vector((A.ringr*math.cos(z*math.pi/90)+math.sin(q)*0,A.ringr*math.sin(z*math.pi/90),0)))][:2] for z in range(180)]; json.dump(t,open(r.filepath[:-4]+'.json','w'))
    bpy.ops.render.render(write_still=True)
