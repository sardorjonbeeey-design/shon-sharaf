# part of street.py (view 'web'): joins the court, bakes light and colour (Cycles) and writes {ground, wall: picture} + {static, fans: points with colours} into OUT (.bin.gz)
import gzip,io,time; from PIL import Image
t0=time.time(); sc.render.engine='CYCLES'; sc.cycles.use_denoising=False; sc.cycles.max_bounces=4; sc.cycles.sample_clamp_indirect=3; sc.view_settings.view_transform='Standard'; EXP=2**-.25
dg=bpy.context.evaluated_depsgraph_get(); new={'static':[],'fans':[]}
for o in [o for o in sc.objects if o.type=='MESH']:
    if o.name.startswith(('Court','Ground')) or o.name=='Wall': continue
    k='fans' if o.name.startswith('Fans_') else 'static'
    if o.name.startswith('Far_House') and o.location.y>33: pass
    if o.modifiers: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    new[k].append(o)
def joined(L,n):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name=n; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); return o
O={k:joined(v,k) for k,v in new.items()}; print('joined',{k:len(o.data.polygons) for k,o in O.items()},round(time.time()-t0))
def bake(o,n,**k):
    sc.cycles.samples=n; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='COMBINED',pass_filter={'DIRECT','INDIRECT','DIFFUSE','GLOSSY','TRANSMISSION','EMIT'},**k)
enc=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-6,None)**(1/2.4)-.055).clip(0,1)
B=[]; H={}; off=0
def put(a):
    global off
    a=a if isinstance(a,bytes) else np.ascontiguousarray(a).tobytes(); p=(-off)%4; B.append(b'\0'*p+a); off+=p; q=[off,len(a)]; off+=len(a); return q
for k,o in O.items():
    me=o.data; c=me.color_attributes.new('Bake','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=c; bake(o,72,target='VERTEX_COLORS'); me.calc_loop_triangles(); n=len(me.loops); C=np.empty(n*4,'f4'); me.color_attributes['Bake'].data.foreach_get('color',C); C=(enc(C.reshape(-1,4)[:,:3]*EXP)*255).round(); vi=np.empty(n,'i4'); me.loops.foreach_get('vertex_index',vi); V=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); F=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('loops',F)
    # one colour per corner: near equal corners of one point are shared
    lo=V.min(0); s=float((V.max(0)-lo).max()/65535); P=np.round((V-lo)/s).astype('u2')[vi]; key=np.c_[vi,(C/10).round()].astype('i4'); u,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); F=inv[F].reshape(-1,3); f0=P[first][F].astype('i8'); bad=(np.cross(f0[:,1]-f0[:,0],f0[:,2]-f0[:,0])==0).all(1); F=F[~bad]; H[k]=dict(p=put(P[first]),c=put(C[first].astype('u1')),i=put(F.astype('u4')),lo=lo.tolist(),s=s); print(k,'points',len(u),'triangles',len(F),round(time.time()-t0))
for n,(w,h,q,smp) in dict(Court=(2048,1344,84,40),Wall=(2048,256,80,40)).items():
    o=bpy.data.objects[n]; im=bpy.data.images.new('b'+n,w,h,float_buffer=True); M_=o.data.materials[0]; N=M_.node_tree.nodes; t=N.new('ShaderNodeTexImage'); t.image=im; N.active=t; bake(o,smp); a=np.empty(w*h*4,'f4'); im.pixels.foreach_get(a); a=(enc(a.reshape(h,w,4)[::-1,:,:3]*EXP)*255).round().astype('u1'); f=io.BytesIO(); Image.fromarray(a).save(f,'WEBP',quality=q,method=6); Image.fromarray(a).save(OUT+'_'+n+'.png'); V=np.array([v.co for v in o.data.vertices]); H[n.lower()]=dict(img=put(f.getvalue()),v=[[round(float(x),3) for x in v] for v in V]); print(n,len(f.getvalue())//1024,'KB',round(time.time()-t0))
j=json.dumps(H,separators=(',',':')).encode(); j+=b' '*((-len(j))%4); z=gzip.compress(np.array([len(j)],'<u4').tobytes()+j+b''.join(B),9); open(OUT,'wb').write(z); print('file MB',round(len(z)/1e6,2))
