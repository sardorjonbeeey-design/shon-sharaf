"""hero_web.py <scratch> <id> [tris] : light copy of a finished hero for the web stadium, colours fixed to the points -> <scratch>/hb/<id>_web.npz"""
import bpy,sys,numpy as np
S,k=sys.argv[1:3]; TR=int((sys.argv[3:] or [42000])[0]); bpy.ops.wm.open_mainfile(filepath=f'{S}/hb/{k}.blend'); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=1; dg=bpy.context.evaluated_depsgraph_get()
O=[o for o in sc.objects if o.type=='MESH' and not o.hide_render]; print(len(O)); P=[]
for o in O:
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); 
    if not len(me.polygons): continue
    q=bpy.data.objects.new(o.name+'_w',me); q.matrix_world=o.matrix_world; sc.collection.objects.link(q); P.append(q)
for o in O: o.hide_render=True; o.hide_set(True)
bpy.ops.object.select_all(action='DESELECT'); n=sum(len(q.data.polygons) for q in P); print('polys',n)
mats={tuple(np.round(np.array(q.matrix_world).ravel(),3)) for q in P}; print('matrices',len(mats))
for q in P: # lighten first
    t=len(q.data.polygons)
    if t>600: d=q.modifiers.new('d','DECIMATE'); d.ratio=min(1,max(TR/n,300/t))
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
for q in P:
    if q.modifiers: me=bpy.data.meshes.new_from_object(q.evaluated_get(dg)); q.modifiers.clear(); q.data=me
    q.select_set(True)
bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join(); q=P[0]; me=q.data; print('joined',len(me.polygons),flush=True)
a=me.color_attributes.new('Web','FLOAT_COLOR','POINT'); me.color_attributes.active_color=a; me.color_attributes.render_color_index=list(me.color_attributes).index(me.color_attributes['Web'])
sc.render.bake.target='VERTEX_COLORS'; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},target='VERTEX_COLORS')
me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(q.matrix_world); V=v@M[:3,:3].T+M[:3,3]; f=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',f); F=f.reshape(-1,3); c=np.empty(len(me.vertices)*4,'f4'); me.attributes['Web'].data.foreach_get('color',c); C=c.reshape(-1,4)[:,:3]
print(k,len(V),len(F),V.min(0),V.max(0),C.mean(0)); np.savez(f'{S}/hb/{k}_web.npz',V=V,F=F,C=C)
