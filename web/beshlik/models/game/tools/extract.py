"""reads an original hero (never writes to it). extract.py <original.blend> <work dir/>"""
import bpy,sys,pickle,numpy as np
S=sys.argv[2]; bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); A=next(o for o in bpy.data.objects if o.type=='ARMATURE'); P={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    me=o.data; nv=len(me.vertices); g=lambda k,c:(lambda a:(me.attributes[k].data.foreach_get('vector' if c==3 else 'value',a),a.reshape(-1,3) if c==3 else a)[1])(np.empty(nv*c,'f4'))
    me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',t); v=np.empty(nv*3,'f4'); me.vertices.foreach_get('co',v); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li); n=np.empty(len(me.loops)*3,'f4'); me.corner_normals.foreach_get('vector',n); N=np.zeros((nv,3)); np.add.at(N,li,n.reshape(-1,3)); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    uv=np.zeros((nv,2)); 
    if me.uv_layers: u=np.empty(len(me.loops)*2,'f4'); me.uv_layers[0].data.foreach_get('uv',u); uv[li]=u.reshape(-1,2)
    w={}; names=[x.name for x in o.vertex_groups]; W=np.zeros((nv,len(names)))
    for x in me.vertices:
        for q in x.groups: W[x.index,q.group]=q.weight
    P[o.name]=dict(v=v.reshape(-1,3).astype(float),t=t.reshape(-1,3),n=N,rest=g('rest',3),wn=g('wn',3),ff=g('ff',1),uv=uv,W=W,bones=names,mat=me.materials[0].name)
M={}
for m in bpy.data.materials:
    B=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
    if B: M[m.name]=dict(col=tuple(B.inputs['Base Color'].default_value)[:3],em=B.inputs['Emission Strength'].default_value,ro=B.inputs['Roughness'].default_value)
I={}
for i in bpy.data.images: w,h=i.size; a=np.empty(w*h*4,'f4'); i.pixels.foreach_get(a); I[i.name]=(a.reshape(h,w,4)[::-1,:,:3]*255).astype('f4') # row 0 = top
pickle.dump(dict(P=P,M=M,I=I,J={k:np.array(v) for k,v in __import__("json").loads(A["joints"]).items()}),open(S+'orig.pkl','wb')); print(M)
