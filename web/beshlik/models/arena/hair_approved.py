"""hair_approved.py <scratch> <id> [triangles] [px] : the APPROVED one-piece hair of a finished hero, light enough for the phone but with its own picture, so the drawing on it stays sharp.
The shape is only thinned, never redesigned. Reads hb/<id>.blend and hb/<id>_flat.npz, writes hb/<id>_web.npz (with UV) + hb/<id>_hair.png (colour) + hb/<id>_hair_n.png (small ridges)."""
import bpy,sys,json,numpy as np
S,k=sys.argv[1:3]; TR=int((sys.argv[3:] or [16000])[0]); PX=int((sys.argv[4:] or [2048])[0]); HAIR=dict(ice='Crystals',fire='Flames',lightning='Cloud',shadow='Smoke',tree='Leaves')[k]
bpy.ops.wm.open_mainfile(filepath=f'{S}/hb/{k}.blend'); sc=bpy.context.scene; hi=bpy.data.objects[HAIR]; dg=bpy.context.evaluated_depsgraph_get()
def copy(name): me=bpy.data.meshes.new_from_object(hi.evaluated_get(dg)); q=bpy.data.objects.new(name,me); q.matrix_world=hi.matrix_world.copy(); sc.collection.objects.link(q); return q
H=copy('High'); L=copy('Low'); 
for o in sc.objects: o.hide_render=o not in(H,L); o.hide_set(o not in(H,L))
bpy.ops.object.select_all(action='DESELECT'); L.select_set(True); bpy.context.view_layer.objects.active=L
d=L.modifiers.new('d','DECIMATE'); d.ratio=TR/len(L.data.polygons); bpy.ops.object.modifier_apply(modifier='d'); bpy.ops.object.shade_smooth(); print('low',len(L.data.polygons),flush=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.003,area_weight=.2); bpy.ops.object.mode_set(mode='OBJECT')
m=bpy.data.materials.new('B'); m.use_nodes=True; L.data.materials.clear(); L.data.materials.append(m); T=m.node_tree.nodes.new('ShaderNodeTexImage'); m.node_tree.nodes.active=T
sc.render.engine='CYCLES'; sc.cycles.samples=4; size=hi.matrix_world.to_scale()[0]; H.select_set(True); bpy.context.view_layer.objects.active=L; b=sc.render.bake; b.use_selected_to_active=True; b.cage_extrusion=.05*size; b.max_ray_distance=.14*size; b.margin=6; b.target='IMAGE_TEXTURES'
for f,t,px in(('hair','DIFFUSE',PX),('hair_n','NORMAL',PX//2)):
    im=bpy.data.images.new(f,px,px,alpha=False); im.colorspace_settings.name='sRGB' if t=='DIFFUSE' else 'Non-Color'; T.image=im
    bpy.ops.object.bake(type=t,**(dict(pass_filter={'COLOR'}) if t=='DIFFUSE' else dict(normal_space='TANGENT'))); im.filepath_raw=f'{S}/hb/{k}_{f}.png'; im.file_format='PNG'; im.save(); print(f,flush=True)
me=L.data; me.calc_loop_triangles(); n=len(me.loop_triangles); f=np.empty(n*3,'i4'); me.loop_triangles.foreach_get('vertices',f); l=np.empty(n*3,'i4'); me.loop_triangles.foreach_get('loops',l); v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); M=np.array(L.matrix_world); V=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
uv=np.empty(len(me.loops)*2,'f4'); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); nr=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('normal',nr); nr=nr.reshape(-1,3)
key=np.c_[f,np.round(uv[l]*65535)].astype('i8'); u,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); HV=V[f[ix]]; HU=uv[l[ix]]; HN=nr[f[ix]]; HF=inv.reshape(-1,3); print('points',len(HV))
z=dict(np.load(f'{S}/hb/{k}_flat.npz')); mt=json.loads(str(z['meta'])); P=mt['parts']; HAIR in P or P.append(HAIR); z['meta']=np.array(json.dumps(mt)); i=P.index(HAIR); hd=mt['names'].index('head'); keep=z['PT'][z['F'][:,0]]!=i; print('hero',z['V'].min(0),z['V'].max(0),'hair',HV.min(0),HV.max(0),'old triangles',(~keep).sum())
a,q=np.unique(z['F'][keep],return_inverse=True); n0=len(a); nh=len(HV); F=np.r_[q.reshape(-1,3),HF+n0]; I=np.zeros((nh,4),'u1'); I[:,0]=hd; W=np.zeros((nh,4),'u1'); W[:,0]=255
for c,h in dict(PT=np.full(nh,i,'u1'),K=np.zeros(nh,'u1'),V=HV.astype('f4'),C=np.ones((nh,3),z['C'].dtype),I=I,W=W).items(): z[c]=np.concatenate([z[c][a],h])
z['UV']=np.r_[np.zeros((n0,2),'f4'),HU.astype('f4')]; z['NR']=np.r_[np.zeros((n0,3),'f4'),HN.astype('f4')]; z['F']=F; np.savez(f'{S}/hb/{k}_web.npz',**z); print(k,'hero triangles',len(F))
