"""hero_paint.py <scratch> <id> [px] : the APPROVED hero (hb/<id>.blend) for the match, wearing his own paint as a picture instead of rough colour dots. Shapes are never redesigned, only thinned.
Reads hb/<id>_flat.npz (hero_web.py), adds his own one-piece hair, writes hb/<id>_web.npz (with UV) and two pictures: hb/<id>_t0.png (hair, face) and hb/<id>_t1.png (arms, legs, rocks). UV 0,0 = not painted: kit, boots, bolts, apples keep plain colours."""
import bpy,sys,os,json,shutil,numpy as np
S,k=sys.argv[1:3]; PX=int((sys.argv[3:] or [2048])[0]); HAIR=dict(ice='Crystals',fire='Flames',lightning='Cloud',shadow='Smoke',tree='Leaves',sand='Turban',water='Waves',wind='Hair').get(k); TR=18000
bpy.ops.wm.open_mainfile(filepath=f'{S}/hb/{k}.blend'); sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); O={o.name:o for o in bpy.data.objects if o.type=='MESH'}; grp={n:(0 if o.data.materials[0].name=='Painted_head' else 1) for n,o in O.items() if len(o.data.materials) and o.data.materials[0].name.startswith('Painted')}
f=f'{S}/hb/{k}_flat.npz'; os.path.exists(f) or shutil.copy(f'{S}/hb/{k}_web.npz',f); z=dict(np.load(f)); mt=json.loads(str(z['meta'])); P=mt['parts']; hd=mt['names'].index('head')
def new(name,V,F): me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,'i4')); me.update(calc_edges=True); me.shade_smooth(); q=bpy.data.objects.new(name,me); sc.collection.objects.link(q); return q
def high(n): me=bpy.data.meshes.new_from_object(O[n].evaluated_get(dg)); q=bpy.data.objects.new('H_'+n,me); q.matrix_world=O[n].matrix_world.copy(); sc.collection.objects.link(q); return q
def points(q): me=q.data; v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); M=np.array(q.matrix_world); me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',t); return v.reshape(-1,3)@M[:3,:3].T+M[:3,3],t.reshape(-1,3)
def only(*L): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in L]; bpy.context.view_layer.objects.active=L[-1]
if HAIR and HAIR not in P:
    q=high(HAIR); only(q); d=q.modifiers.new('d','DECIMATE'); d.ratio=TR/len(q.data.polygons); bpy.ops.object.modifier_apply(modifier='d'); V,F=points(q); bpy.data.objects.remove(q); n=len(z['V']); m=len(V); i=len(P); P.append(HAIR); w=np.zeros((m,4),'u1'); w[:,0]=255; j=np.zeros((m,4),'u1'); j[:,0]=hd
    for c,h in dict(PT=np.full(m,i,'u1'),K=np.zeros(m,'u1'),V=V,C=np.ones((m,3),'f4'),I=j,W=w).items(): z[c]=np.concatenate([z[c],h.astype(z[c].dtype)])
    z['F']=np.r_[z['F'],F.astype(z['F'].dtype)+n]
for o in O.values(): o.hide_render=True; o.hide_set(True)
# ---- same look, fewer triangles: flat or tiny parts carry their detail in the picture now, and what sits under the hair is never seen
from scipy.spatial import cKDTree; from mathutils.bvhtree import BVHTree; from mathutils import Vector
GOAL=dict(Turban=9000,Scarf=6000,Head=5000,Number=900,Eye=800,Brow=450,Mouth=1000,Shirt=6000,Collar=500,Cuff=400,Neck=400,In=300)
def swap(i,V,Fn): # part i gets a new mesh; bones, kit and colour come from the nearest old point
    o=np.unique(z['F'][z['PT'][z['F'][:,0]]==i]); j=o[cKDTree(z['V'][o]).query(V)[1]]; n=len(z['V']); z['F']=np.r_[z['F'][z['PT'][z['F'][:,0]]!=i],Fn.astype(z['F'].dtype)+n]
    for c in('PT','K','C','I','W'): z[c]=np.concatenate([z[c],z[c][j]])
    z['V']=np.concatenate([z['V'],V.astype(z['V'].dtype)])
def part(i): f=z['F'][z['PT'][z['F'][:,0]]==i]; u,inv=np.unique(f,return_inverse=True); return z['V'][u],inv.reshape(-1,3)
n0=len(z['F']); HP=[i for i,n in enumerate(P) if n==HAIR or n.split('_')[0] in('Head','Neck','Eye','Brow','Mouth','Crown')]; tv=[];tf=[];b_=0
for i in HP: v,f_=part(i); tv.append(v); tf.append(f_+b_); b_+=len(v)
T_=BVHTree.FromPolygons(np.concatenate(tv).tolist(),np.concatenate(tf).tolist()); a_=np.arange(56)+.5; ph=np.arccos(1-2*a_/56); th=np.pi*(1+5**.5)*a_; DR=np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]
for i in [q for q in HP if P[q]==HAIR or P[q].split('_')[0]=='Head']:
    v,f_=part(i); ce=v[f_].mean(1); nn=np.cross(v[f_[:,1]]-v[f_[:,0]],v[f_[:,2]]-v[f_[:,0]]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12; see=np.zeros(len(f_),bool)
    for t in range(len(f_)): 
        o_=Vector(ce[t]+nn[t]*.004)
        for d_ in DR[DR@nn[t]>.02]:
            if T_.ray_cast(o_,Vector(d_))[0] is None: see[t]=True; break
    for _ in range(2): pv=np.zeros(len(v),bool); pv[f_[see].ravel()]=True; see|=pv[f_].any(1) # two rings more, for moving hair
    f2=f_[see]; u,inv=np.unique(f2,return_inverse=True); print(P[i],len(f_),'seen',len(f2)); swap(i,v[u],inv.reshape(-1,3))
for i,nm in enumerate(P):
    g=GOAL.get(nm.split('_')[0]); v,f_=part(i)
    if not g or len(f_)<=g or nm==HAIR: continue
    q=new('d',v,f_); only(q); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT'); d=q.modifiers.new('d','DECIMATE'); d.ratio=g/len(q.data.polygons); bpy.ops.object.modifier_apply(modifier='d'); v,f_=points(q); bpy.data.objects.remove(q); swap(i,v,f_)
print(k,'triangles',n0,'->',len(z['F']),flush=True)
F=z['F']; pt=z['PT'][F[:,0]]; LU=np.zeros((len(F),3,2),'f4'); sc.render.engine='CYCLES'; sc.cycles.samples=2; b=sc.render.bake; b.margin=5; b.target='IMAGE_TEXTURES'; size=next(o for o in bpy.data.objects if o.type=='ARMATURE').scale[0]
for g in(0,1):
    fi=np.flatnonzero(np.isin(pt,[P.index(n) for n in P if grp.get(n,9)==g])); u,inv=np.unique(F[fi],return_inverse=True); q=new('Low%d'%g,z['V'][u],inv.reshape(-1,3)); only(q)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.002); bpy.ops.object.mode_set(mode='OBJECT'); a=np.empty(len(fi)*6,'f4'); q.data.uv_layers[0].data.foreach_get('uv',a); a=a.reshape(-1,3,2)
    if g==0: a[np.isin(pt[fi],[i for i,n in enumerate(P) if n.split('_')[0] in('Eye','Brow','Mouth','Head','Face')])]*=1.7 # more picture for the face
    q.data.uv_layers[0].data.foreach_set('uv',a.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.002,rotate=True); bpy.ops.object.mode_set(mode='OBJECT'); a=np.empty(len(fi)*6,'f4'); q.data.uv_layers[0].data.foreach_get('uv',a); a=a.reshape(-1,3,2)*.985+.012; LU[fi]=a; bpy.data.objects.remove(q)
    im=bpy.data.images.new('T%d'%g,PX,PX,alpha=False); m=bpy.data.materials.new('B%d'%g); m.use_nodes=True; T=m.node_tree.nodes.new('ShaderNodeTexImage'); T.image=im; m.node_tree.nodes.active=T
    for i in np.unique(pt[fi]): # part by part, so an eye never takes the colour of a brow
        s=fi[pt[fi]==i]; u,inv=np.unique(F[s],return_inverse=True); q=new('L',z['V'][u],inv.reshape(-1,3)); q.data.materials.append(m); q.data.uv_layers.new().data.foreach_set('uv',LU[s].ravel()); h=high(P[i]); only(h,q)
        bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},use_selected_to_active=True,cage_extrusion=.05*size,max_ray_distance=.16*size,use_clear=False,margin=5); bpy.data.objects.remove(q); bpy.data.objects.remove(h)
    px=np.empty(PX*PX*4,'f4'); im.pixels.foreach_get(px); px=px.reshape(PX,PX,4); w=(px[...,:3].sum(2)>.004).astype('f4')[...,None]; L=[(px*w,w)] # the gaps between the pieces are filled softly: no dark seams, small file
    while L[-1][0].shape[0]>1: a,c=L[-1]; q=lambda x:x.reshape(x.shape[0]//2,2,x.shape[1]//2,2,-1).sum((1,3)); a,c=q(a),q(c); m_=np.maximum(c,1e-6); L.append((a/m_*np.minimum(c,1),np.minimum(c,1)))
    f_=L[-1][0]
    for a,c in L[-2::-1]: f_=f_.repeat(2,0).repeat(2,1); f_=a+f_*(1-c)
    f_[...,3]=1; im.pixels.foreach_set(f_.astype('f4').ravel())
    im.filepath_raw=f'{S}/hb/{k}_t{g}.png'; im.file_format='PNG'; im.save(); px=np.empty(PX*PX*4,'f4'); im.pixels.foreach_get(px); px=px.reshape(PX,PX,4)[...,:3]; uv=LU[fi].reshape(-1,2); c=px[np.clip((uv[:,1]*PX).astype(int),0,PX-1),np.clip((uv[:,0]*PX).astype(int),0,PX-1)]; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); z['C'][F[fi].ravel()]=c; print(k,'picture',g,len(fi),flush=True)
key=np.c_[F.ravel(),np.round(LU.reshape(-1,2)*65535)].astype('i8'); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); src=F.ravel()[ix]
fn=np.cross(z['V'][F[:,1]]-z['V'][F[:,0]],z['V'][F[:,2]]-z['V'][F[:,0]]); N=np.zeros((len(z['V']),3)); [np.add.at(N,F[:,i],fn) for i in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
for c in('PT','K','V','C','I','W'): z[c]=z[c][src]
z['UV']=LU.reshape(-1,2)[ix].astype('f4'); z['NR']=N[src].astype('f4'); z['F']=inv.reshape(-1,3).astype('i4'); z['meta']=np.array(json.dumps(mt)); np.savez(f'{S}/hb/{k}_web.npz',**z); print(k,'triangles',len(F),'points',len(src))
