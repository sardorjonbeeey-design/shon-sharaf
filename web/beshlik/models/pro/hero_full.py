"""Any hero, complete, in Blender from hull_parts.py solids + paint.py atlases. Every named part is its own object.
hero_full.py <scratch> <id> [--views --only front,side --spp 6 --h 1000] [--blend file]   renders <scratch>/hv/<id>_<view>.png"""
import bpy,math,sys,os,argparse,pickle,numpy as np
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import paint as PT, canon as C, sheet_hull as SH; from canon import W,H,CX,GR
from scipy import ndimage as nd
P_=argparse.ArgumentParser(); P_.add_argument('S'); P_.add_argument('k'); P_.add_argument('--views',action='store_true'); P_.add_argument('--only'); P_.add_argument('--spp',type=int,default=6); P_.add_argument('--h',type=int,default=1000); P_.add_argument('--blend'); P_.add_argument('--rig',action='store_true'); A=P_.parse_args(); U=.01
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=bpy.data.collections.new(A.k.title()); sc.collection.children.link(col); os.makedirs(A.S+'/hv',exist_ok=True)
d=PT.views(pickle.load(open(f'{A.S}/hull_{A.k}.pkl','rb'))); KS=PT.keeps(d); L=d['lm']; CLS=[C.classes(nd.gaussian_filter(v,(.5,.5,0))) for v in d['v']]
def material(g):
    im=PT.atlas(d,g,KS); h,w=im.shape[:2]; I=bpy.data.images.new(f'Atlas_{g}',w,h); I.colorspace_settings.name='sRGB'; I.pixels.foreach_set(np.concatenate([im[::-1].astype('f4')/255,np.ones((h,w,1),'f4')],-1).ravel()); I.pack()
    m=bpy.data.materials.new(f'Painted_{g}'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; B=next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs
    def M(op,*a):
        q=n.new('ShaderNodeMath'); q.operation=op
        for i,x in enumerate(a):
            if isinstance(x,(int,float)): q.inputs[i].default_value=x
            else: l.new(x,q.inputs[i])
        return q.outputs[0]
    def at(k,o='Fac',t='GEOMETRY'): a=n.new('ShaderNodeAttribute'); a.attribute_type=t; a.attribute_name=k; return a.outputs[o]
    geo=n.new('ShaderNodeNewGeometry')
    def ax(k):
        t=None
        for j in(0,1,2): q=n.new('ShaderNodeVectorMath'); q.operation='DOT_PRODUCT'; l.new(geo.outputs['Incoming'],q.inputs[0]); l.new(at(f'{k}{j}','Vector','OBJECT'),q.inputs[1]); w_=M('MULTIPLY',q.outputs['Value'],at(f'bw{j}')); t=w_ if t is None else M('ADD',t,w_)
        return t
    def up():
        t=None
        for j in(0,1,2): c=n.new('ShaderNodeVectorMath'); c.operation='CROSS_PRODUCT'; l.new(at(f'ax{j}','Vector','OBJECT'),c.inputs[0]); l.new(at(f'ay{j}','Vector','OBJECT'),c.inputs[1]); q=n.new('ShaderNodeVectorMath'); q.operation='DOT_PRODUCT'; l.new(geo.outputs['Incoming'],q.inputs[0]); l.new(c.outputs[0],q.inputs[1]); w_=M('MULTIPLY',q.outputs['Value'],at(f'bw{j}')); t=w_ if t is None else M('ADD',t,w_)
        return t
    sv=[ax('ax'),ax('ay')]; sn=n.new('ShaderNodeSeparateXYZ'); l.new(at('wn','Vector'),sn.inputs[0]); r=n.new('ShaderNodeSeparateXYZ'); l.new(at('rest','Vector'),r.inputs[0]); v=M('ADD',M('MULTIPLY',r.outputs[2],100/H),1-GR/H-.5/H); acc=tot=None; mr=n.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; [setattr(mr.inputs[i_],'default_value',x_) for i_,x_ in((1,.94),(2,.985),(3,1.),(4,0.))]; l.new(M('ABSOLUTE',sv[0]),mr.inputs[0]); side_=mr.outputs[0]
    if g=='head': I2=bpy.data.images.new('Atlas_head_side',w,h); I2.pixels.foreach_set(np.concatenate([PT.atlas(d,g,KS,raw=True)[::-1].astype('f4')/255,np.ones((h,w,1),'f4')],-1).ravel()); I2.pack()
    if g=='shorts':
        q3=im.astype('f4'); bl3=nd.binary_dilation((q3[...,2]-q3[...,0]>38),iterations=5); ix3=nd.distance_transform_edt(~(~bl3),return_distances=False,return_indices=True) if bl3.any() else None; q4=q3[ix3[0],ix3[1]] if bl3.any() else q3; q4=np.where(bl3[...,None],nd.gaussian_filter(q4,(6,6,0)),q3); I3=bpy.data.images.new('Atlas_shorts_plain',w,h); I3.pixels.foreach_set(np.concatenate([q4[::-1]/255,np.ones((h,w,1),'f4')],-1).astype('f4').ravel()); I3.pack()
    for k,(a_,sg,c_,cs) in enumerate(((1,-1,0,1),(0,1,1,1),(1,1,0,-1),(0,-1,1,-1))):
        u=M('ADD',M('MULTIPLY',r.outputs[c_],cs*100/(4*W)),(k*W+CX+.5)/(4*W)); uv=n.new('ShaderNodeCombineXYZ'); l.new(u,uv.inputs[0]); l.new(v,uv.inputs[1]); t=n.new('ShaderNodeTexImage'); t.image=I; t.interpolation='Cubic'; l.new(uv.outputs[0],t.inputs[0]); col3=t.outputs[0]
        if g=='head' and k in(1,3): t2=n.new('ShaderNodeTexImage'); t2.image=I2; t2.interpolation='Cubic'; l.new(uv.outputs[0],t2.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(side_,mx.inputs[0]); l.new(t2.outputs[0],mx.inputs[6]); l.new(t.outputs[0],mx.inputs[7]); col3=mx.outputs[2]
        if g=='shorts' and k in(0,2): # stripes come from the side drawing as soon as he turns
            t2=n.new('ShaderNodeTexImage'); t2.image=I3; t2.interpolation='Cubic'; l.new(uv.outputs[0],t2.inputs[0]); mr2=n.new('ShaderNodeMapRange'); mr2.interpolation_type='SMOOTHSTEP'; [setattr(mr2.inputs[i_],'default_value',x_) for i_,x_ in((1,.93),(2,.985),(3,1.),(4,0.))]; l.new(M('ABSOLUTE',sv[1]),mr2.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(mr2.outputs[0],mx.inputs[0]); l.new(t.outputs[0],mx.inputs[6]); l.new(t2.outputs[0],mx.inputs[7]); col3=mx.outputs[2]
        if g=='shorts' and k in(1,3): # the inside of the legs has no stripes
            t2=n.new('ShaderNodeTexImage'); t2.image=I3; t2.interpolation='Cubic'; l.new(uv.outputs[0],t2.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(M('LESS_THAN',M('MULTIPLY',r.outputs[0],sg),0.),mx.inputs[0]); l.new(t.outputs[0],mx.inputs[6]); l.new(t2.outputs[0],mx.inputs[7]); col3=mx.outputs[2]
        a=M('ADD',M('MAXIMUM',M('MULTIPLY',sv[a_],sg),0.),.04); b=M('ADD',M('MAXIMUM',M('MULTIPLY',sn.outputs[a_],sg),0.),.10); w_=M('MULTIPLY',M('POWER',a,6. if g=='head' else 5.),M('POWER',b,12.)); w_=w_ if k==0 else M('MULTIPLY',w_,M('SUBTRACT',1.,M('MULTIPLY',at('ff'),side_))); q=n.new('ShaderNodeVectorMath'); q.operation='SCALE'; l.new(col3,q.inputs[0]); l.new(w_,q.inputs['Scale'])
        if acc is None: acc,tot=q.outputs[0],w_
        else: z=n.new('ShaderNodeVectorMath'); z.operation='ADD'; l.new(acc,z.inputs[0]); l.new(q.outputs[0],z.inputs[1]); acc=z.outputs[0]; tot=M('ADD',tot,w_)
    if g=='head': # seen from above: the fifth drawing
        z=PT.top(d); I5=bpy.data.images.new('Atlas_head_top',z.shape[1],z.shape[0]); I5.pixels.foreach_set(np.concatenate([z[::-1].astype('f4')/255,np.ones(z.shape[:2]+(1,),'f4')],-1).ravel()); I5.pack(); uv=n.new('ShaderNodeCombineXYZ'); l.new(M('ADD',M('MULTIPLY',r.outputs[0],100/440),.5),uv.inputs[0]); l.new(M('ADD',M('MULTIPLY',r.outputs[1],100/440),.5),uv.inputs[1]); t=n.new('ShaderNodeTexImage'); t.image=I5; t.interpolation='Cubic'; l.new(uv.outputs[0],t.inputs[0])
        a=M('ADD',M('MAXIMUM',up(),0.),.04); b=M('ADD',M('MAXIMUM',sn.outputs[2],0.),.10); w_=M('MULTIPLY',M('MULTIPLY',M('POWER',a,6.),M('POWER',b,12.)),M('SUBTRACT',1.,at('ff'))); q=n.new('ShaderNodeVectorMath'); q.operation='SCALE'; l.new(t.outputs[0],q.inputs[0]); l.new(w_,q.inputs['Scale']); z=n.new('ShaderNodeVectorMath'); z.operation='ADD'; l.new(acc,z.inputs[0]); l.new(q.outputs[0],z.inputs[1]); acc=z.outputs[0]; tot=M('ADD',tot,w_)
    q=n.new('ShaderNodeVectorMath'); q.operation='SCALE'; l.new(acc,q.inputs[0]); l.new(M('DIVIDE',1.,tot),q.inputs['Scale']); gm=n.new('ShaderNodeGamma'); gm.inputs[1].default_value=1.05; l.new(q.outputs[0],gm.inputs[0]); q=n.new('ShaderNodeVectorMath'); q.operation='SCALE'; q.inputs['Scale'].default_value=.88; l.new(gm.outputs[0],q.inputs[0])
    l.new(q.outputs[0],B['Base Color']); l.new(q.outputs[0],B['Emission Color']); B['Emission Strength'].default_value=.40; rf,sp=dict(torso=(.8,.12),shorts=(.8,.12),boot=(.5,.25)).get(g,(.55,.25)); B['Roughness'].default_value=rf; B['Specular IOR Level'].default_value=sp
    if A.k=='iron' and g in('head','arm','leg'): B['Roughness'].default_value=.36; B['Specular IOR Level'].default_value=.6
    return m
def part(name,m,V,N,T,Np,ff=None,rest=None,cn=True):
    if len(T)<8: return
    u,Q=np.unique(T,return_inverse=True); Q=Q.reshape(-1,3).astype('i4'); me=bpy.data.meshes.new(name); me.vertices.add(len(u)); me.vertices.foreach_set('co',(V[u]*U).astype('f4').ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index',Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start',np.arange(0,Q.size,3,'i4')); me.update(calc_edges=True); me.materials.append(m); me.shade_smooth()
    at=lambda n,t,z:me.attributes.new(n,t,'POINT').data.foreach_set('vector' if t=='FLOAT_VECTOR' else 'value',np.asarray(z,'f4').ravel())
    at('rest','FLOAT_VECTOR',(V if rest is None else rest)[u]*U); at('wn','FLOAT_VECTOR',Np[u]); (me.normals_split_custom_set_from_vertices(N[u].astype('f4')) if cn else None); at('ff','FLOAT',np.zeros(len(u)) if ff is None else ff[u]); [at(f'bw{j}','FLOAT',np.full(len(u),float(j==0))) for j in(0,1,2)]; o=bpy.data.objects.new(name,me); col.objects.link(o)
    for j in(0,1,2): o[f'ax{j}']=[1.,0.,0.]; o[f'ay{j}']=[0.,1.,0.]
def seen(V,Np,T): # colour class of every triangle in the drawing that shows it best
    c=V[T].mean(1); q=Np[T].mean(1); w=np.stack([-q[:,1],q[:,0],q[:,1],-q[:,0]],1); b=w.argmax(1); p=np.clip(np.round(GR-c[:,2]),0,H-1).astype(int); X=np.stack([CX+c[:,0],CX+c[:,1],CX-c[:,0],CX-c[:,1]],1); x=np.clip(np.round(X[np.arange(len(b)),b]),0,W-1).astype(int); bl=np.zeros(len(b),bool); wh=bl.copy()
    for k in range(4): m=b==k; bl[m]=CLS[k][0][p[m],x[m]]; wh[m]=CLS[k][1][p[m],x[m]]
    return bl,wh,b,p,x,c
def lap(z,T,it):
    from scipy.sparse import coo_matrix; e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; M=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(z),)*2).tocsr(); M.data[:]=1; k=np.asarray(M.sum(1)).ravel()
    for _ in range(it): z=.5*z+.5*(M@z/k)
    return z
def paintn(N,T,z=.35,it=12): q=np.stack([lap(N[:,a],T,it) for a in range(3)],1)*[1,1,z]; return q/(np.linalg.norm(q,axis=1,keepdims=True)+1e-9)
exec(compile(open(os.path.dirname(os.path.abspath(__file__))+'/hero_split.py').read(),'hero_split.py','exec'))
print('PIECES',len(col.objects),sorted(o.name for o in col.objects))
if A.rig: exec(compile(open(os.path.dirname(os.path.abspath(__file__))+'/face_rig.py').read(),'face_rig.py','exec')); import hero_rig as HR; ARM=HR.rig(col,L,A.k,d['parts'],SHAPES,FIST)
if A.blend: bpy.ops.wm.save_as_mainfile(filepath=A.blend)
if A.views:
    lin=lambda c:tuple(((x/255+.055)/1.055)**2.4 for x in c); r=sc.render; r.engine='CYCLES'; sc.cycles.samples=A.spp; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(*lin((205,206,208)),1); bg.inputs[1].default_value=.62
    cam=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',cam); sc.collection.objects.link(co); sc.camera=co; cam.type='ORTHO'; cam.ortho_scale=7.; r.resolution_x,r.resolution_y=int(A.h*.58),A.h; r.film_transparent=True; key=bpy.data.objects.new('R',None); sc.collection.objects.link(key)
    for loc,sz,e in(((-4,-9,9),5,620),((5,-8,5),6,200)): q=bpy.data.lights.new('L','AREA'); q.size=sz; q.energy=e; o=bpy.data.objects.new('L',q); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,3.3))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.parent=key
    for nm,az in(('front',0),('side',90),('back',180),('side2',270),('a35',-35),('a60',50),('a145',145)):
        if A.only and nm not in A.only.split(','): continue
        q=math.radians(az); co.location=(math.sin(q)*20,-math.cos(q)*20,3.42); co.rotation_euler=(math.pi/2,0,q); key.rotation_euler=(0,0,q); r.filepath=f'{A.S}/hv/{A.k}_{nm}.png'; bpy.ops.render.render(write_still=True)
