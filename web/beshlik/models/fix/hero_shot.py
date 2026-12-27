"""hero_shot.py <hb/fire_web.npz> <out_prefix> [--w 540 --h 720 --spp 24 --az 12 --t 0 --save file.blend] : film-quality picture of the MATCH hero (videos, cards, store). Never writes the source file.
Same approved model; new are only materials, fire licks, embers, ball, light, pose. Saves linear EXR + mask, hero_grade.py finishes it."""
import time; T0=time.time()
import bpy,sys,os,json,math,argparse,numpy as np; from mathutils import Quaternion,Vector
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import moves as MV
p=argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('out')
for a,d in dict(w=540,h=720,spp=24).items(): p.add_argument('--'+a,type=int,default=d)
p.add_argument('--az',type=float,default=-30); p.add_argument('--t',type=float,default=0); p.add_argument('--crop',default=''); p.add_argument('--film',default=''); p.add_argument('--shot',type=int,default=0); O=p.parse_args()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; KEY=os.path.basename(O.src).split('_')[0]; HB=os.path.dirname(O.src)+'/'
z=np.load(O.src); META=json.loads(str(z['meta'])); names=META['names']; par={n:(names[p] if p>=0 else None) for n,p in zip(names,META['par'])}; J={n:np.array(q) for n,q in zip(names,z['J'])}
GV,GI,GW=z['V'].astype('f8'),z['I'].astype(int),z['W']/255.
P=MV.outline(names,J,par,GV,GI,GW); s_=math.sin(O.t*2*math.pi/2.4)
# --shot 1 --t seconds: he looks up, the lava lights, the camera goes from his face to the whole hero
ez=lambda a,b,x:(lambda q:q*q*q*(q*(6*q-15)+10))(min(1,max(0,(x-a)/(b-a)))); tm=O.t if O.shot else 9.; UPK=ez(.35,1.05,tm); FL=math.exp(-((tm-1.22)/.20)**2) if O.shot else 0.; GL=.03+.97*ez(.75,1.30,tm)+.55*FL; PULL=ez(.95,2.55,tm)
if O.shot: O.az=-14-16*PULL-2.5*ez(2.2,3.6,tm)
POSE=dict(hips=[.02,-.04,.03],chest=[.12+.02*s_,-.10,-.04],head=[.06-.015*s_+.36*(1-UPK)-.05*FL,.12-.05*(1-UPK),.09],armR=[.30,0,-.20],foreR=[-.62,0,.12],armL=[.34,0,.12],foreL=[-.70,0,-.10],legR=[-1.66,.36,-.20],shinR=[1.45,0,0],bootR=[.16,0,.10],legL=[.04,.22,.12],shinL=[.10,0,0],bootL=[-.10,0,-.12])
MV.moves=lambda k:{'P':(lambda t:POSE,1/30,True,{})}; m=MV.sample(KEY,J,P,names,par)['P']; Q,T=m['q'][0],m['p'][0]
G=MV.fk(J,names,par,Q,T); from scipy.spatial.transform import Rotation as Ro; Q=np.array(Q)
for n_,yaw in(('foot_R',-.42),): Q[names.index(n_)]=Ro.from_matrix(G[par[n_]][0].T@Ro.from_euler('zx',[yaw,-.10]).as_matrix()).as_quat() # the foot lies flat on the ball
G=MV.fk(J,names,par,Q,T)
if O.t: # hair burns: the tips wave like in the match, only stronger
    h_=z['PT']==META['parts'].index('Flames'); c_=J['head']+np.array([0,.05,.25]); q_=(GV[h_]-c_)/.75; u_=np.clip((np.linalg.norm(q_,axis=1)-.95)/1.3,0,1); u_=u_*u_*(3-2*u_)*np.clip((q_[:,1]*.6+q_[:,2]+.7)/1.2,0,1); x_,y_,w3=q_.T; k_=O.t*5.2; GV=GV.copy(); GV[h_]+=np.stack([np.sin(y_*2+w3*2.5-k_)+.5*np.sin(w3*5-k_*1.9+x_*2),.6*np.sin(x_*2+w3*2-k_*1.37),.55*np.sin((x_+y_)*2.-k_)+.4*np.sin(x_*6+y_*4-k_*2.1)],1)*u_[:,None]*.085
RR=np.stack([G[n][0] for n in names]); BB=np.stack([G[n][1] for n in names]); JJ=np.stack([J[n] for n in names]); w_=GW/GW.sum(1,keepdims=True); POS=np.zeros_like(GV)
for c in range(4): i_=GI[:,c]; POS+=w_[:,c:c+1]*(np.einsum('nij,nj->ni',RR[i_],GV-JJ[i_])+BB[i_])
def paintmat(n,file):
    m=bpy.data.materials.new(n); m.use_nodes=True; N,L,b=nt(m); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(file); t.interpolation='Cubic'; L.new(t.outputs[0],b.inputs['Base Color']); return m
def colmat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; N,L,b=nt(m); a=N.new('ShaderNodeAttribute'); a.attribute_name='Col'; L.new(a.outputs[0],b.inputs['Base Color']); return m
def nt(m): return m.node_tree.nodes,m.node_tree.links,next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
_=0; MT=dict(head=paintmat('Painted_head',HB+KEY+'_t0p.png'),arm=colmat('Painted_arm'),cloth=colmat('Kit_cloth'),boot=colmat('Kit_boot'),print=colmat('Kit_print')); MT['leg']=MT['arm'].copy(); MT['leg'].name='Painted_leg'; MT['hand']=MT['arm'].copy(); MT['hand'].name='Painted_hand'
for i_,n in enumerate(META['parts']): # the approved game hero, part by part, welded and rounded
    if n.startswith(('Arm','In_Arm','Palm','Finger','Thumb','Leg')): continue # better ones below
    f=z['F'][(z['PT'][z['F']]==i_).all(1)]
    if n=='Shirt' or n in('Stripe_1_R','Stripe_2_R'): # the raised thigh goes in front of the shirt: no blue inside the shorts
        a_,b_=G['thigh_R'][1],G['shin_R'][1]; ax_=(b_-a_)/np.linalg.norm(b_-a_); q_=POS-a_; t_=q_@ax_; ds=np.linalg.norm(q_-t_[:,None]*ax_,axis=1); f=f[~((t_>.10)&(ds<(.42 if n=='Shirt' else .36)))[f].any(1)]
    if not len(f): continue
    ids,inv=np.unique(f,return_inverse=True); f=inv.reshape(-1,3); _,first,wd=np.unique(np.round(GV[ids],5),axis=0,return_index=True,return_inverse=True); wd=wd.ravel(); t=wd[f]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); t,f=t[ok],f[ok]; src=ids[first]
    PP=POS[src]
    me=bpy.data.meshes.new(n); me.from_pydata(PP.tolist(),[],t.tolist()); u=me.uv_layers.new(name='UV'); u.data.foreach_set('uv',z['UV'][ids][f].astype('f4').ravel()); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[z['C'][src]*(np.array([.7,.8,.80]) if n=='Shirt' else 1.12 if n.startswith(('Shorts','Boot')) else 1.),np.ones(len(src))].astype('f4').ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
    r0=me.attributes.new('rest','FLOAT_VECTOR','POINT'); r0.data.foreach_set('vector',GV[src].astype('f4').ravel())
    g='arm' if n.startswith(('Arm','Palm','Finger','Thumb','In_Arm')) else 'leg' if n[:3]=='Leg' else 'boot' if n[:4]=='Boot' else 'print' if n.startswith(('Number','Stripe')) else 'cloth' if n.startswith(('Shirt','Collar','Cuff','Shorts','In_Chest')) else 'head'; me.materials.append(MT[g]); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
    if g in('cloth','boot','print'): q=o.modifiers.new('Round','SUBSURF'); q.levels=q.render_levels=1 if g in('head','print') else 2; q.uv_smooth='NONE'
fp=np.load(O.film or HB+'../wow/'+KEY+'_film.npz') # closed limbs and real fists (film_parts.py)
for n in fp['names'].tolist():
    v,f,w,c=[fp[n+'|'+q] for q in 'VFWC']; q=np.zeros((len(v),3))
    for b_ in np.flatnonzero(w.max(0)>0): q+=w[:,b_:b_+1]*((v-JJ[b_])@RR[b_].T+BB[b_])
    me=bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co',q.astype('f4').ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype('i4').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(v))].astype('f4').ravel()); a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',v.astype('f4').ravel()); me.materials.append(MT['arm' if n[:3]=='Arm' else 'leg' if n[:3]=='Leg' else 'hand']); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
bpy.context.view_layer.update()
def folds(n,amp): # real cloth folds: they pull from the armpits, fall down the sides and bunch over the belt
    o=bpy.data.objects[n]; o.modifiers['Round'].levels=o.modifiers['Round'].render_levels=3; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; m=len(me.vertices); v,nn,rs=[np.empty(m*3,'f4') for _ in range(3)]; me.vertices.foreach_get('co',v); me.vertex_normals.foreach_get('vector',nn); me.attributes['rest'].data.foreach_get('vector',rs); v,nn,rs=[q.reshape(-1,3).astype('f8') for q in(v,nn,rs)]
    x,y,zz=rs.T; ax=np.abs(x); ss=lambda a,b,q:(lambda t:t*t*(3-2*t))(np.clip((q-a)/(b-a),0,1)); rid=lambda q:(1-np.abs(np.sin(q)))**1.7-.36
    from scipy.ndimage import map_coordinates; G3=np.random.default_rng(3).normal(size=(24,24,24)); G3=__import__('scipy').ndimage.gaussian_filter(G3,1.1,mode='wrap'); G3/=G3.std(); ns=lambda k,o_:map_coordinates(G3,[(x*k+o_)%24,(y*k+o_*2)%24,(zz*k+o_*3)%24],order=1,mode='grid-wrap')
    if n=='Shirt':
        w1=ns(2.2,1.); w2=ns(3.1,7.); pit=np.exp(-(((ax-.50)/.30)**2+((zz-3.12)/.30)**2)); waist=1-ss(2.60,2.98,zz); side=ss(.30,.62,ax)*(1-ss(3.05,3.3,zz)); quiet=1-.80*np.exp(-((x/.30)**4+((zz-3.16)/.36)**4))*(y<0)
        h=pit*rid((zz-ax*1.05)*11+w1*1.0)*1.15+waist*rid(zz*15+w1*1.7+x*2.2)*.75+side*rid((zz+ax*.5)*8.5+w2*1.3)*.60+w2*.10; h*=quiet*ss(2.50,2.56,zz)*(1-ss(3.62,3.78,zz))*(1-ss(.44,.54,ax)*(zz>2.98))
    else: w1=ns(2.4,4.); h=(rid((zz*.55+ax*1.2)*9+w1*1.5)*.7*ss(1.85,2.05,zz)+w1*.16)*(1-ss(2.45,2.58,zz))*ss(1.74,1.80,zz)
    me.vertices.foreach_set('co',(v+nn*(h*amp)[:,None]).astype('f4').ravel()); me.update()
folds('Shirt',.046); folds('Shorts',.022)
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
    L.new(mx.outputs[2],b.inputs['Emission Color']); L.new(M('MULTIPLY',M('MULTIPLY',hot,.10+.90*GL),M('ADD',M('MULTIPLY',M('ADD',M('MULTIPLY',y,1.05),.16),body),M('MULTIPLY',rim,1.15*edge))),b.inputs['Emission Strength'])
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
fire(flame,1.1,1.2); fire(base['Painted_head'],.62,.7); 
def lava(m,scale,calm=.36):
    """hands and legs (user, 2026-12-27): no flames, natural volcanic rock with some glowing lines. His own paint stays under it"""
    N,L,b=nt(m); M=lambda *a,**k:math_(N,L,*a,**k); col=b.inputs['Base Color'].links[0].from_socket; ra=N.new('ShaderNodeAttribute'); ra.attribute_name='rest'
    def noise(sc,d=4): n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=d; L.new(ra.outputs['Vector'],n.inputs[0]); return n
    wob=N.new('ShaderNodeVectorMath'); wob.operation='MULTIPLY_ADD'; L.new(noise(4.5).outputs[1],wob.inputs[0]); wob.inputs[1].default_value=(.16,)*3; L.new(ra.outputs['Vector'],wob.inputs[2])
    v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=scale; L.new(wob.outputs[0],v.inputs[0]); d=v.outputs['Distance']
    ln=M('POWER',M('SUBTRACT',1.,M('DIVIDE',d,.042),clamp=True),1.5); halo=M('POWER',M('SUBTRACT',1.,M('DIVIDE',d,.17),clamp=True),2.)
    live=M('MULTIPLY',M('SUBTRACT',noise(2.2,2).outputs[0],calm),4.,clamp=True); ln=M('MULTIPLY',ln,M('ADD',M('MULTIPLY',live,.8),.2)) # some lines burn, some sleep
    rp=N.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=.30; e[0].color=(.055,.005,.002,1); e[1].position=.72; e[1].color=(.72,.080,.006,1); L.new(noise(6.5,8).outputs[0],rp.inputs[0])
    def mix(f,a,b_): x=N.new('ShaderNodeMix'); x.data_type='RGBA'; [L.new(q,x.inputs[i]) if hasattr(q,'is_linked') else setattr(x.inputs[i],'default_value',q) for i,q in((0,f),(6,a),(7,b_))]; return x.outputs[2]
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.14; ao.samples=8; gap=M('POWER',ao.outputs['AO'],1.8); rock=mix(gap,(.035,.003,.001,1),mix(.07,rp.outputs[0],col)); warm=mix(M('MULTIPLY',M('MULTIPLY',halo,.7),live),rock,(1,.20,.012,1)); out=mix(ln,warm,(1,.56,.09,1)); L.new(out,b.inputs['Base Color']); L.new(out,b.inputs['Emission Color']); L.new(M('MULTIPLY',GL,M('ADD',M('ADD',.24,M('MULTIPLY',halo,.40)),M('MULTIPLY',ln,3.0))),b.inputs['Emission Strength'])
    b.inputs['Roughness'].default_value=.62; b.inputs['Specular IOR Level'].default_value=.35; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.035; L.new(M('ADD',M('MULTIPLY',M('MINIMUM',d,.16),5.),M('ADD',M('MULTIPLY',noise(11,8).outputs[0],1.1),M('MULTIPLY',noise(38,6).outputs[0],.35))),bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
lava(base['Painted_hand'],1.9,.52); lava(base['Painted_arm'],2.5); lava(base['Painted_leg'],2.1)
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
rng=np.random.default_rng(7)
# embers
E,F=[],[]
for i in range(85):
    z_=rng.uniform(.2,6.4); a=math.radians(O.az)+rng.uniform(-.25,3.39); rr=rng.uniform(1.25,2.7); c=np.array([math.cos(a)*rr,math.sin(a)*rr*.8+.3,(z_+O.t*.9)%6.6]); s=rng.choice([.018,.028,.05],p=[.5,.36,.14]); ax=rng.normal(size=(3,3)); ax=np.linalg.qr(ax)[0]*[s*.55,s*1.4,s*.45]; k=len(E); E+=[c+ax[:,j]*g_ for j in range(3) for g_ in(1,-1)]; F+=[(k+x,k+y,k+z_) for x in(0,1) for y in(2,3) for z_ in(4,5)]
me=bpy.data.meshes.new('Embers'); me.from_pydata([list(map(float,q)) for q in E],[],F); o=bpy.data.objects.new('Embers',me); sc.collection.objects.link(o); m=bpy.data.materials.new('Ember'); m.use_nodes=True; _,_,b=nt(m); b.inputs['Base Color'].default_value=(1,.2,.02,1); b.inputs['Emission Color'].default_value=(1,.27,.03,1); b.inputs['Emission Strength'].default_value=3.5*max(.35,GL); me.materials.append(m)
# ---------- stage
bpy.ops.mesh.primitive_plane_add(size=60); o=bpy.context.object; o.name='Floor'; m=bpy.data.materials.new('Floor'); m.use_nodes=True; N,L,b=nt(m); b.inputs['Base Color'].default_value=(.002,.005,.022,1); b.inputs['Roughness'].default_value=.24; no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3; no.inputs['Detail'].default_value=6; mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.16; mr.inputs['To Max'].default_value=.42; L.new(no.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Roughness']); ge=N.new('ShaderNodeNewGeometry'); ln=N.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; L.new(ge.outputs['Position'],ln.inputs[0]); fd=N.new('ShaderNodeMapRange'); fd.interpolation_type='SMOOTHSTEP'; fd.inputs['From Min'].default_value=2.4; fd.inputs['From Max'].default_value=7.; L.new(ln.outputs['Value'],fd.inputs[0]); tr=N.new('ShaderNodeBsdfTransparent'); ms=N.new('ShaderNodeMixShader'); L.new(fd.outputs[0],ms.inputs[0]); L.new(b.outputs[0],ms.inputs[1]); L.new(tr.outputs[0],ms.inputs[2]); L.new(ms.outputs[0],next(n for n in N if n.type=='OUTPUT_MATERIAL').inputs[0]); o.data.materials.append(m)
bpy.ops.mesh.primitive_torus_add(major_radius=2.25,minor_radius=.022,major_segments=160,location=(0,0,.01)); o=bpy.context.object; o.name='Ring'; m=bpy.data.materials.new('Ring'); m.use_nodes=True; _,_,b=nt(m); b.inputs['Emission Color'].default_value=(1,.36,.03,1); b.inputs['Emission Strength'].default_value=5*GL; o.data.materials.append(m)
w=sc.world or bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.002,.007,.050,1); bg.inputs[1].default_value=.7
for o in [o for o in ob if o.type=='LIGHT']: bpy.data.objects.remove(o)
ra_=math.radians(O.az); spin=lambda p:(p[0]*math.cos(ra_)-p[1]*math.sin(ra_),p[0]*math.sin(ra_)+p[1]*math.cos(ra_),p[2])
def area(loc,to,sz,e,c,gl=True):
    loc,to=spin(loc),spin(to)
    q=bpy.data.lights.new('L','AREA'); q.size=sz; q.energy=e; q.color=c; o=bpy.data.objects.new('L',q); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_glossy=gl; return o
area((-3.6,-5.6,6.6),(0,0,3.),3.0,640*(.05+.95*min(1,GL)),(1,.95,.88),False); area((4.6,3.4,4.8),(0,0,3.1),2.0,480,(.25,.45,1),False); area((-4.4,3.6,4.2),(0,0,2.9),2.0,1000*(.10+.90*GL),(1,.40,.08),False); area((3.6,-5.,2.2),(0,0,2.6),5,190*(.12+.88*min(1,GL)),(.80,.87,1),False); area((-2.1,-3.1,4.9),(0,-.5,4.4),.22,9,(1,1,1)); area((-1.6,-2.4,.35),(-.3,0,2.2),1.0,12*GL,(1,.35,.06))
cam=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=62; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; a=math.radians(O.az); R=17.6*max(1.,.75*O.h/O.w); tgt=Vector((-.02,-.12,3.02)); cz=2.35
if O.shot: q=PULL; R=(11.6-.5*UPK)*(1-q)+(R*.86-.6*ez(2.2,3.6,tm))*q; tgt=Vector((.02*(1-q),-.30,4.62))*(1-q)+Vector((-.02,-.12,3.02))*q; cz=4.15*(1-q)+2.25*q
co.location=(math.sin(a)*R,-math.cos(a)*R,cz); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); cam.dof.use_dof=True; cam.dof.focus_distance=R-.6; cam.dof.aperture_fstop=1.4
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=O.spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=16; sc.cycles.sample_clamp_indirect=4; r.film_transparent=False; r.resolution_x,r.resolution_y,r.resolution_percentage=O.w,O.h,100; r.use_persistent_data=True
if O.crop: r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=map(float,O.crop.split(','))
r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.filepath=O.out+'.exr'; print('sole built',round(time.time()-T0,1)); bpy.ops.render.render(write_still=True)
