"""hero_shot.py <hb/fire_web.npz> <out_prefix> [--w 540 --h 720 --spp 24 --az 12 --t 0 --save file.blend] : film-quality picture of the MATCH hero (videos, cards, store). Never writes the source file.
Same approved model; new are only materials, fire licks, embers, ball, light, pose. Saves linear EXR + mask, hero_grade.py finishes it."""
import time; T0=time.time()
import bpy,sys,os,json,math,argparse,numpy as np; from mathutils import Quaternion,Vector
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import moves as MV
p=argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('out')
for a,d in dict(w=540,h=720,spp=24).items(): p.add_argument('--'+a,type=int,default=d)
p.add_argument('--az',type=float,default=-30); p.add_argument('--t',type=float,default=0); p.add_argument('--crop',default=''); O=p.parse_args()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; KEY=os.path.basename(O.src).split('_')[0]; HB=os.path.dirname(O.src)+'/'
z=np.load(O.src); META=json.loads(str(z['meta'])); names=META['names']; par={n:(names[p] if p>=0 else None) for n,p in zip(names,META['par'])}; J={n:np.array(q) for n,q in zip(names,z['J'])}
GV,GI,GW=z['V'].astype('f8'),z['I'].astype(int),z['W']/255.
P=MV.outline(names,J,par,GV,GI,GW); s_=0. # still body: the flames, sparks and camera move, so no flame jumps to another place
POSE=dict(hips=[.02,-.04,.03],chest=[.12+.02*s_,-.10,-.04],head=[.06-.015*s_,.12,.09],armR=[.30,0,-.20],foreR=[-.62,0,.12],armL=[.34,0,.12],foreL=[-.70,0,-.10],legR=[-1.66,.36,-.20],shinR=[1.45,0,0],bootR=[.16,0,.10],legL=[.04,.22,.12],shinL=[.10,0,0],bootL=[-.10,0,-.12])
MV.moves=lambda k:{'P':(lambda t:POSE,1/30,True,{})}; m=MV.sample(KEY,J,P,names,par)['P']; Q,T=m['q'][0],m['p'][0]
G=MV.fk(J,names,par,Q,T); from scipy.spatial.transform import Rotation as Ro; Q=np.array(Q)
for n_,yaw in(('foot_R',-.42),): Q[names.index(n_)]=Ro.from_matrix(G[par[n_]][0].T@Ro.from_euler('zx',[yaw,-.10]).as_matrix()).as_quat() # the foot lies flat on the ball
G=MV.fk(J,names,par,Q,T); RR=np.stack([G[n][0] for n in names]); BB=np.stack([G[n][1] for n in names]); JJ=np.stack([J[n] for n in names]); w_=GW/GW.sum(1,keepdims=True); POS=np.zeros_like(GV)
for c in range(4): i_=GI[:,c]; POS+=w_[:,c:c+1]*(np.einsum('nij,nj->ni',RR[i_],GV-JJ[i_])+BB[i_])
def paintmat(n,file):
    m=bpy.data.materials.new(n); m.use_nodes=True; N,L,b=nt(m); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(file); t.interpolation='Cubic'; L.new(t.outputs[0],b.inputs['Base Color']); return m
def colmat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; N,L,b=nt(m); a=N.new('ShaderNodeAttribute'); a.attribute_name='Col'; L.new(a.outputs[0],b.inputs['Base Color']); return m
def nt(m): return m.node_tree.nodes,m.node_tree.links,next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
_=0; MT=dict(head=paintmat('Painted_head',HB+KEY+'_t0p.png'),arm=paintmat('Painted_arm',HB+KEY+'_t1p.png'),cloth=colmat('Kit_cloth'),boot=colmat('Kit_boot'),print=colmat('Kit_print')); MT['leg']=MT['arm'].copy(); MT['leg'].name='Painted_leg'
for i_,n in enumerate(META['parts']): # the approved game hero, part by part, welded and rounded
    f=z['F'][(z['PT'][z['F']]==i_).all(1)]
    if not len(f): continue
    ids,inv=np.unique(f,return_inverse=True); f=inv.reshape(-1,3); _,first,wd=np.unique(np.round(GV[ids],5),axis=0,return_index=True,return_inverse=True); wd=wd.ravel(); t=wd[f]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); t,f=t[ok],f[ok]; src=ids[first]
    me=bpy.data.meshes.new(n); me.from_pydata(POS[src].tolist(),[],t.tolist()); u=me.uv_layers.new(name='UV'); u.data.foreach_set('uv',z['UV'][ids][f].astype('f4').ravel()); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[z['C'][src]*(np.array([.7,.8,.80]) if n=='Shirt' else 1.12 if n.startswith(('Shorts','Boot')) else 1.),np.ones(len(src))].astype('f4').ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
    r0=me.attributes.new('rest','FLOAT_VECTOR','POINT'); r0.data.foreach_set('vector',GV[src].astype('f4').ravel())
    g='arm' if n.startswith(('Arm','Palm','Finger','Thumb','In_Arm')) else 'leg' if n[:3]=='Leg' else 'boot' if n[:4]=='Boot' else 'print' if n.startswith(('Number','Stripe')) else 'cloth' if n.startswith(('Shirt','Collar','Cuff','Shorts','In_Chest')) else 'head'; me.materials.append(MT[g]); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
    if g in('cloth','boot','print'): q=o.modifiers.new('Round','SUBSURF'); q.levels=q.render_levels=1 if g in('head','print') else 2; q.uv_smooth='NONE'
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
def world(o): # deformed points and normals
    e=o.evaluated_get(dg); me=e.data; v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); nn=np.empty(len(me.vertices)*3,'f4'); me.vertex_normals.foreach_get('vector',nn); M=np.array(o.matrix_world); return v.reshape(-1,3)@M[:3,:3].T+M[:3,3],nn.reshape(-1,3)
ob=bpy.data.objects; sole=np.concatenate([world(ob['Boot_Studs_R'])[0],world(ob['Boot_Sole_R'])[0]]); BR=max(.45,min(.72,sole[:,2].min()/2+.035)); bc=np.array([sole[:,0].mean(),sole[:,1].mean()-.10,BR]); print('sole',sole.min(0),'ball',bc,BR)
# ---------- materials
def nt(m): return m.node_tree.nodes,m.node_tree.links,next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def math_(N,L,op,a,b=None,clamp=False):
    n=N.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
    for i,x in enumerate((a,b)):
        if x is None: continue
        if hasattr(x,'default_value') or hasattr(x,'is_linked'): L.new(x,n.inputs[i])
        else: n.inputs[i].default_value=x
    return n.outputs[0]
def fire(m,body=1.,edge=1.):
    """hot yellow burns, red stays deep; the rim of every flame lights up like in the drawing"""
    N,L,b=nt(m); col=b.inputs['Base Color'].links[0].from_socket; s=N.new('ShaderNodeSeparateColor'); L.new(col,s.inputs[0]); M=lambda *a,**k:math_(N,L,*a,**k)
    cc=N.new('ShaderNodeCombineColor'); [L.new(s.outputs[i],cc.inputs[i]) for i in(0,2)]; L.new(M('MULTIPLY',M('POWER',s.outputs[1],1.22),.96),cc.inputs[1]); dm=N.new('ShaderNodeMix'); dm.data_type='RGBA'; L.new(col,dm.inputs[6]); L.new(cc.outputs[0],dm.inputs[7])
    hot=M('MULTIPLY',M('SUBTRACT',M('SUBTRACT',s.outputs[0],s.outputs[2]),.30),4.,clamp=True); L.new(hot,dm.inputs[0]); col=dm.outputs[2]; L.new(col,b.inputs['Base Color']); y=M('POWER',s.outputs[1],1.8); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; rim=M('POWER',lw.outputs['Facing'],2.4)
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(M('MULTIPLY',rim,.6),mx.inputs[0]); L.new(col,mx.inputs[6]); mx.inputs[7].default_value=(1.,.52,.06,1)
    for l in list(b.inputs['Emission Color'].links): L.remove(l)
    L.new(mx.outputs[2],b.inputs['Emission Color']); L.new(M('MULTIPLY',hot,M('ADD',M('MULTIPLY',M('ADD',M('MULTIPLY',y,1.05),.16),body),M('MULTIPLY',rim,1.15*edge))),b.inputs['Emission Strength'])
    b.inputs['Roughness'].default_value=.48; b.inputs['Specular IOR Level'].default_value=.45; b.inputs['Coat Weight'].default_value=.0; b.inputs['Subsurface Weight'].default_value=.0
base=bpy.data.materials
def split(obs,name):
    m=None
    for o in obs:
        for sl in o.material_slots: m=m or sl.material.copy(); sl.material=m
    m.name=name; return m
g=lambda *n:[o for o in ob if o.type=='MESH' and o.name.startswith(n)]
eye=split(g('Eye'),'Eye_Glass'); brow=split(g('Brow'),'Brow_Coal'); mouth=split(g('Mouth'),'Teeth'); flame=split(g('Flames'),'Hair_Fire')
for m,ro,co,em in((eye,.16,.8,.42),(brow,.45,.1,0.),(mouth,.28,.4,.40)): N,L,b=nt(m); L.new(b.inputs['Base Color'].links[0].from_socket,b.inputs['Emission Color']); b.inputs['Roughness'].default_value=ro; b.inputs['Coat Weight'].default_value=co; b.inputs['Coat Roughness'].default_value=.04; b.inputs['Emission Strength'].default_value=em; b.inputs['Specular IOR Level'].default_value=.5
fire(flame,1.1,1.2); fire(base['Painted_head'],.62,.7); fire(base['Painted_arm'],.85,1.); fire(base['Painted_leg'],.85,1.)
def bump(m,strength,scale,kind,ro,**k):
    N,L,b=nt(m); tc=N.new('ShaderNodeTexCoord'); ra=N.new('ShaderNodeAttribute'); ra.attribute_name='rest'; sock=ra.outputs['Vector']
    if kind=='weave':
        hs=[]
        for ax,rot in(('X',0),('Z',0)):
            w=N.new('ShaderNodeTexWave'); w.bands_direction=ax; w.inputs['Scale'].default_value=scale; L.new(sock,w.inputs[0]); hs.append(w.outputs[1])
        h=math_(N,L,'MULTIPLY',*hs)
    else: n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=8; L.new(sock,n.inputs[0]); h=n.outputs[0]
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=.006; L.new(h,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=ro
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
bump(base['Kit_cloth'],.45,38,'weave',.68,Sheen_Weight=.10,Sheen_Roughness=.4,Specular_IOR_Level=.25)
bump(base['Kit_boot'],.25,45,'noise',.30,Coat_Weight=.35,Coat_Roughness=.12,Specular_IOR_Level=.5)
# ---------- ball: football of coal plates with fire seams
def icos():
    f=(1+5**.5)/2; q=np.array([[0,a,b*f] for a in(-1,1) for b in(-1,1)]); q=np.concatenate([q,q[:,[1,2,0]],q[:,[2,0,1]]]); return q/np.linalg.norm(q[0])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=1); B=bpy.context.object; B.name='Ball'; me=B.data; v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); c5=icos(); D=[(a+b+c) for i,a in enumerate(c5) for j,b in enumerate(c5) for k,c in enumerate(c5) if i<j<k and a@b>.4 and b@c>.4 and a@c>.4]; c6=np.array([d/np.linalg.norm(d) for d in D])
rot=np.array(__import__('mathutils').Euler((.5,.3,.2)).to_matrix()); C5,C6=c5@rot,c6@rot; ed=lambda C,off:np.arccos(np.clip(v@C.T,-1,1))-off; allc=np.concatenate([ed(C5,-.0),ed(C6,.045)],1); srt=np.sort(allc,1); d=srt[:,1]-srt[:,0]; pent=allc.argmin(1)<12
seam=np.clip(1-d/.085,0,1); v2=v*(1-.030*(seam**2))[:,None]; me.vertices.foreach_set('co',v2.astype('f4').ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.stack([seam,pent.astype('f4'),d*0,d*0+1],1).astype('f4').ravel()); B.scale=(BR,)*3; B.location=bc
def ball_mat():
    m=bpy.data.materials.new('Ball_Fire'); m.use_nodes=True; N,L,b=nt(m); M=lambda *a,**k:math_(N,L,*a,**k); a=N.new('ShaderNodeAttribute'); a.attribute_name='Col'; s=N.new('ShaderNodeSeparateColor'); L.new(a.outputs[0],s.inputs[0]); tc=N.new('ShaderNodeTexCoord'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.6; no.inputs['Detail'].default_value=7; no.inputs['Distortion'].default_value=1.4; L.new(tc.outputs['Object'],no.inputs[0])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.30; e[0].color=(.42,.030,.003,1); e[1].position=.72; e[1].color=(1,.42,.03,1); x=e.new(.52); x.color=(.95,.15,.008,1); L.new(no.outputs[0],r.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(M('MULTIPLY',s.outputs[1],.86),mx.inputs[0]); L.new(r.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.16,.012,.004,1); my=N.new('ShaderNodeMix'); my.data_type='RGBA'; L.new(M('POWER',s.outputs[0],1.6),my.inputs[0]); L.new(mx.outputs[2],my.inputs[6]); my.inputs[7].default_value=(1,.58,.10,1)
    L.new(my.outputs[2],b.inputs['Base Color']); L.new(my.outputs[2],b.inputs['Emission Color']); L.new(M('ADD',M('MULTIPLY',M('POWER',s.outputs[0],1.6),3.2),M('MULTIPLY',M('SUBTRACT',1.,s.outputs[1]),.55)),b.inputs['Emission Strength']); b.inputs['Roughness'].default_value=.32; b.inputs['Coat Weight'].default_value=.4; return m
me.materials.append(ball_mat())
# ---------- flames that lick off arms, legs, boots and ball
rng=np.random.default_rng(7); LV,LT,LC=[],[],[]; nv=0
def tongue(p,dr,L,w,ph):
    global nv
    n,k=18,10; dr=dr/np.linalg.norm(dr); up=np.array([0,0,1.]); pts=[]; q=p.copy(); d=dr.copy(); side=np.cross(up,dr); side=side/(np.linalg.norm(side)+1e-6); sg=rng.choice([-1,1])
    for i in range(n):
        t=i/(n-1); pts.append(q.copy()); d=d*(1-.16)+up*.16+side*sg*.22*math.sin(t*7.5+ph+O.t*2*math.pi/1.2); d/=np.linalg.norm(d); q=q+d*L/n
    pts=np.array(pts); tg=np.gradient(pts,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; view=np.array([math.sin(math.radians(O.az)),-math.cos(math.radians(O.az)),0]); a=np.cross(tg,view); a/=np.linalg.norm(a,axis=1)[:,None]+1e-6; b=np.cross(tg,a); t=np.linspace(0,1,n); r=w*np.minimum(1,(.55+t*2.2))*np.clip(1-t,0,1)**.85*1.05; th=np.linspace(0,2*np.pi,k,endpoint=False)
    vv=pts[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*a[:,None]+.42*np.sin(th)[None,:,None]*b[:,None]); i0=np.arange(n-1)[:,None]*k; j=np.arange(k)[None]; q4=np.stack([i0+j,i0+(j+1)%k,i0+k+(j+1)%k,i0+k+j],-1).reshape(-1,4)+nv; LV.append(vv.reshape(-1,3)); LT.append(q4); LC.append(np.repeat(t,k)); nv+=n*k
def grow(o,count,L,w,test):
    v,n=world(o); ok=np.nonzero(test(v,n))[0]
    if not len(ok): print('no place on',o.name); return
    ch=[]
    for i in rng.permutation(ok)[:400]:
        if not ch or np.linalg.norm(v[ch]-v[i],axis=1).min()>w*1.5: ch.append(i)
        if len(ch)>=count: break
    for i in ch: s=rng.choice([.45,.75,1.1,1.45],p=[.35,.3,.23,.12]); tongue(v[i]-n[i]*w*.45,n[i]*.75+np.array([0,.25,.75]),L*s,w*rng.uniform(.75,1.15),rng.uniform(0,6.28))
out_=lambda v,n:n[:,1]>-.25
for N in 'RL': grow(ob['Arm_'+N],15,.60,.082,lambda v,n:out_(v,n)); grow(ob['Leg_'+N],14,.62,.085,lambda v,n:out_(v,n)&(v[:,2]<np.percentile(v[:,2],75))); grow(ob['Palm_'+N],4,.42,.07,lambda v,n:n[:,1]>0)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); grow(B,26,.66,.10,lambda v,n:(n[:,1]>-.15)&(n[:,2]>-.35)&(v[:,2]<bc[2]+BR*.75))
me=bpy.data.meshes.new('Licks'); me.from_pydata(np.concatenate(LV).tolist(),[],np.concatenate(LT).tolist()); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); t=np.concatenate(LC); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.stack([t]*3+[t*0+1],1).astype('f4').ravel()); K=bpy.data.objects.new('Licks',me); sc.collection.objects.link(K)
m=bpy.data.materials.new('Lick'); m.use_nodes=True; N,L,b=nt(m); N.remove(b); M=lambda *a,**k:math_(N,L,*a,**k); a=N.new('ShaderNodeAttribute'); a.attribute_name='Col'; r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(1,.10,.004,1); e[1].color=(1,.46,.045,1); x=e.new(.45); x.color=(1,.20,.010,1); L.new(a.outputs['Fac'],r.inputs[0]); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.4; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(lw.outputs['Facing'],mx.inputs[0]); L.new(r.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(1,.55,.09,1)
em=N.new('ShaderNodeEmission'); L.new(mx.outputs[2],em.inputs[0]); em.inputs[1].default_value=1.7; tr=N.new('ShaderNodeBsdfTransparent'); ms=N.new('ShaderNodeMixShader'); L.new(M('MULTIPLY',M('ADD',M('MULTIPLY',a.outputs['Fac'],1.6),M('MULTIPLY',lw.outputs['Facing'],.5)),1.,clamp=True),ms.inputs[0]); L.new(tr.outputs[0],ms.inputs[1]); L.new(em.outputs[0],ms.inputs[2]); L.new(ms.outputs[0],next(n for n in N if n.type=='OUTPUT_MATERIAL').inputs[0]); me.materials.append(m)
# embers
E,F=[],[]
for i in range(85):
    z_=rng.uniform(.2,6.4); a=math.radians(O.az)+rng.uniform(-.25,3.39); rr=rng.uniform(1.25,2.7); c=np.array([math.cos(a)*rr,math.sin(a)*rr*.8+.3,(z_+O.t*.9)%6.6]); s=rng.choice([.018,.028,.05],p=[.5,.36,.14]); ax=rng.normal(size=(3,3)); ax=np.linalg.qr(ax)[0]*[s*.55,s*1.4,s*.45]; k=len(E); E+=[c+ax[:,j]*g_ for j in range(3) for g_ in(1,-1)]; F+=[(k+x,k+y,k+z_) for x in(0,1) for y in(2,3) for z_ in(4,5)]
me=bpy.data.meshes.new('Embers'); me.from_pydata([list(map(float,q)) for q in E],[],F); o=bpy.data.objects.new('Embers',me); sc.collection.objects.link(o); m=bpy.data.materials.new('Ember'); m.use_nodes=True; _,_,b=nt(m); b.inputs['Base Color'].default_value=(1,.2,.02,1); b.inputs['Emission Color'].default_value=(1,.27,.03,1); b.inputs['Emission Strength'].default_value=3.5; me.materials.append(m)
# ---------- stage
bpy.ops.mesh.primitive_plane_add(size=60); o=bpy.context.object; o.name='Floor'; m=bpy.data.materials.new('Floor'); m.use_nodes=True; N,L,b=nt(m); b.inputs['Base Color'].default_value=(.002,.005,.022,1); b.inputs['Roughness'].default_value=.24; no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3; no.inputs['Detail'].default_value=6; mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.16; mr.inputs['To Max'].default_value=.42; L.new(no.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Roughness']); ge=N.new('ShaderNodeNewGeometry'); ln=N.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; L.new(ge.outputs['Position'],ln.inputs[0]); fd=N.new('ShaderNodeMapRange'); fd.interpolation_type='SMOOTHSTEP'; fd.inputs['From Min'].default_value=2.4; fd.inputs['From Max'].default_value=7.; L.new(ln.outputs['Value'],fd.inputs[0]); tr=N.new('ShaderNodeBsdfTransparent'); ms=N.new('ShaderNodeMixShader'); L.new(fd.outputs[0],ms.inputs[0]); L.new(b.outputs[0],ms.inputs[1]); L.new(tr.outputs[0],ms.inputs[2]); L.new(ms.outputs[0],next(n for n in N if n.type=='OUTPUT_MATERIAL').inputs[0]); o.data.materials.append(m)
bpy.ops.mesh.primitive_torus_add(major_radius=2.25,minor_radius=.022,major_segments=160,location=(0,0,.01)); o=bpy.context.object; o.name='Ring'; m=bpy.data.materials.new('Ring'); m.use_nodes=True; _,_,b=nt(m); b.inputs['Emission Color'].default_value=(1,.36,.03,1); b.inputs['Emission Strength'].default_value=5; o.data.materials.append(m)
w=sc.world or bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.002,.007,.050,1); bg.inputs[1].default_value=.7
for o in [o for o in ob if o.type=='LIGHT']: bpy.data.objects.remove(o)
ra_=math.radians(O.az); spin=lambda p:(p[0]*math.cos(ra_)-p[1]*math.sin(ra_),p[0]*math.sin(ra_)+p[1]*math.cos(ra_),p[2])
def area(loc,to,sz,e,c,gl=True):
    loc,to=spin(loc),spin(to)
    q=bpy.data.lights.new('L','AREA'); q.size=sz; q.energy=e; q.color=c; o=bpy.data.objects.new('L',q); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_glossy=gl; return o
area((-3.6,-5.6,6.6),(0,0,3.),3.0,640,(1,.95,.88),False); area((4.6,3.4,4.8),(0,0,3.1),2.0,480,(.25,.45,1),False); area((-4.4,3.6,4.2),(0,0,2.9),2.0,1000,(1,.40,.08),False); area((3.6,-5.,2.2),(0,0,2.6),5,190,(.80,.87,1),False); area((-2.1,-3.1,4.9),(0,-.5,4.4),.22,9,(1,1,1)); area((-1.6,-2.4,.35),(-.3,0,2.2),1.0,28,(1,.35,.06))
cam=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=62; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; a=math.radians(O.az); R=17.6; tgt=Vector((-.02,-.12,3.02)); co.location=(math.sin(a)*R,-math.cos(a)*R,2.35); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); cam.dof.use_dof=True; cam.dof.focus_distance=R-.6; cam.dof.aperture_fstop=1.4
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=O.spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=16; sc.cycles.sample_clamp_indirect=4; r.film_transparent=False; r.resolution_x,r.resolution_y,r.resolution_percentage=O.w,O.h,100; r.use_persistent_data=True
if O.crop: r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=map(float,O.crop.split(','))
r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.filepath=O.out+'.exr'; print('sole built',round(time.time()-T0,1)); bpy.ops.render.render(write_still=True)
