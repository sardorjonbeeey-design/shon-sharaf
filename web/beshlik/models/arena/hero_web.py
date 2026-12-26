"""hero_web.py <scratch> <id> [tris] : light copy of a finished hero for the web stadium, every part keeps its own name and points, colours fixed to the points -> <scratch>/hb/<id>_web.npz"""
import bpy,sys,os,json,numpy as np; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../fix')); import moves as MV
S,k=sys.argv[1:3]; TR=int((sys.argv[3:] or [42000])[0]); bpy.ops.wm.open_mainfile(filepath=f'{S}/hb/{k}.blend'); sc=bpy.context.scene; A=next(o for o in bpy.data.objects if o.type=='ARMATURE'); names=[b.name for b in A.data.bones]; par={b.name:(b.parent.name if b.parent else None) for b in A.data.bones}; size=A.scale[0]; J={a:np.array(b) for a,b in json.loads(A['joints']).items()}; sc.render.engine='CYCLES'; sc.cycles.samples=1; dg=bpy.context.evaluated_depsgraph_get()
OLDHAIR=('Crystals','Flames','Cloud','Smoke','Leaves','Turban','Waves','Hair') # made of single pieces by hair_parts.py
O=[o for o in sc.objects if o.type=='MESH' and not o.hide_render and o.name not in OLDHAIR]; print(len(O)); P=[]
for o in O:
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); 
    if not len(me.polygons): continue
    q=bpy.data.objects.new(o.name+'_w',me); q.matrix_world=o.matrix_world; [q.vertex_groups.new(name=g.name) for g in o.vertex_groups if g.name not in q.vertex_groups]; sc.collection.objects.link(q); P.append(q)
for o in O: o.hide_render=True; o.hide_set(True)
bpy.ops.object.select_all(action='DESELECT'); n=sum(len(q.data.polygons) for q in P); print('polys',n)
mats={tuple(np.round(np.array(q.matrix_world).ravel(),3)) for q in P}; print('matrices',len(mats))
for q in P: # lighten first
    t=len(q.data.polygons)
    fine=q.name.split('_')[0] in('Number','Eye','Brow','Mouth','Teeth','Shirt','Pupil','Iris'); print(q.name,t) if fine else 0
    goal=dict(Head=11000,Neck=700,Arm=4200,Palm=1500,Finger=800,Thumb=800,Leg=4200,Eye=2600,Brow=1100,Mouth=3000,Number=3000,Shirt=9000,Shorts=5000,Collar=900,Cuff=700,Stripe=700,Crown=4000,Shoulder=1500,In=600,Bolt=600,Apple=260,Magnet=2600,Ear=700,Face=2600,Clamp=300).get(q.name.split('_')[0],None)
    if q.name.startswith('Boot'): goal=dict(Sole=900,Collar=600,Upper=2200,Tongue=400,Laces=1100,Panel=500,Studs=700).get(q.name.split('_')[1],600)
    if 'Moss' in q.name: goal=700
    if goal and t>goal: d=q.modifiers.new('d','DECIMATE'); d.ratio=goal/t
for q in P: # which points belong to the kit, so a rival team can wear another colour
    a=q.data.attributes.new('Kit','FLOAT','POINT'); a.data.foreach_set('value',np.full(len(q.data.vertices),float(q.name.split('_')[0] in('Shirt','Shorts','Stripe','Sleeve','Cuff','Collar')),'f4'))
NM=[q.name[:-2] for q in P]
for i,q in enumerate(P): a=q.data.attributes.new('Part','INT','POINT'); a.data.foreach_set('value',np.full(len(q.data.vertices),i,'i4'))
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
for q in P:
    if q.modifiers: me=bpy.data.meshes.new_from_object(q.evaluated_get(dg)); q.modifiers.clear(); q.data=me
    q.select_set(True)
bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join(); q=P[0]; me=q.data; print('joined',len(me.polygons),flush=True)
a=me.color_attributes.new('Web','FLOAT_COLOR','POINT'); me.color_attributes.active_color=a; me.color_attributes.render_color_index=list(me.color_attributes).index(me.color_attributes['Web'])
sc.render.bake.target='VERTEX_COLORS'; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},target='VERTEX_COLORS')
me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(q.matrix_world); V=v@M[:3,:3].T+M[:3,3]; f=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',f); F=f.reshape(-1,3); c=np.empty(len(me.vertices)*4,'f4'); me.attributes['Web'].data.foreach_get('color',c); C=c.reshape(-1,4)[:,:3]
print(k,len(V),len(F),V.min(0),V.max(0),C.mean(0)); 
gi=[names.index(g.name) for g in q.vertex_groups]; w=np.zeros((len(V),len(names)),'f4')
for i,vt in enumerate(me.vertices):
    for g in vt.groups: w[i,gi[g.group]]=g.weight
I=np.argsort(-w,1)[:,:4]; W=np.take_along_axis(w,I,1); print('no weight',int((W.sum(1)<.01).sum())); W/=W.sum(1,keepdims=True)+1e-9
X=MV.sample(k,J,MV.outline(names,J,par,V/size,I,W),names,par); ex={}
for n,m in X.items(): ex['q_'+n]=np.round(m['q']*32767).astype('i2'); ex['p_'+n]=(m['p']*size).astype('f4'); print(n,len(m['q']),{a:b for a,b in m.items() if a not in('q','p')})
kt=np.zeros(len(V),'f4'); me.attributes['Kit'].data.foreach_get('value',kt); print('kit',kt.mean()); pt=np.zeros(len(V),'i4'); me.attributes['Part'].data.foreach_get('value',pt); print('parts',len(NM)); np.savez(f'{S}/hb/{k}_web.npz',PT=pt.astype('u1'),K=np.round(kt*255).astype('u1'),V=V,F=F,C=C,I=I.astype('u1'),W=np.round(W*255).astype('u1'),J=np.array([J[n] for n in names])*size,meta=json.dumps(dict(parts=NM,names=names,par=[names.index(par[n]) if par[n] else -1 for n in names],moves={n:{a:(b if not isinstance(b,list) else [round(v*size,4) for v in b]) if a!='speed' else b*size for a,b in m.items() if a not in('q','p')} for n,m in X.items()})),**ex)
