"""Glass Pitch: cinematic clip of the rigged Ice. python glass_pitch.py <ice_full.blend> <out dir> <first> <last> <step> [--h 1280] [--spp 10] [--save file.blend]"""
import bpy,sys,os,math,argparse,numpy as np
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from ice_rig import *
a_=argparse.ArgumentParser(); [a_.add_argument(k) for k in('blend','out')]; [a_.add_argument(k,type=int) for k in('f0','f1','step')]; a_.add_argument('--h',type=int,default=1280); a_.add_argument('--spp',type=int,default=10); a_.add_argument('--save'); a_.add_argument('--frames'); G=a_.parse_args()
bpy.ops.wm.open_mainfile(filepath=G.blend); sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type in('CAMERA','LIGHT','EMPTY')]; A=rig(); sc.render.fps=24; HIT=39; END=150
# ---------- acting
R0=dict(ik=(-1.05,-.35,2.55),foot=(-.62,.22,.64)); mir=lambda p:(-p[0],p[1],p[2])
def P_(hips,hr,spine,chest,head,ikR,ikL,fR,fL,hR=(0,0,0),hL=(0,0,0),rR=(0,0,0),rL=(0,0,0),paR=None,paL=None,plR=None,plL=None):
    d=dict(hips=(hips,hr),spine=(None,spine),chest=(None,chest),head=(None,head),ik_R=(ikR,None),ik_L=(ikL,None),foot_R=(fR,rR),foot_L=(fL,rL),hand_R=(None,hR),hand_L=(None,hL)); c=np.array(hips)
    d['pole_arm_R']=(paR or tuple(c+[-1.6,1.6,.7]),None); d['pole_arm_L']=(paL or tuple(c+[1.6,1.6,.7]),None); d['pole_leg_R']=(plR or (fR[0]-.4,fR[1]-3.,1.4),None); d['pole_leg_L']=(plL or (fL[0]+.4,fL[1]-3.,1.4),None); return d
ST=P_((0,.05,2.60),(6,0,-10),(4,0,-3),(4,0,-4),(-6,0,14),(-1.02,-.42,2.62),(.98,-.30,2.55),(-.78,.10,.64),(.74,.46,.64),rR=(0,0,-6),rL=(0,0,14))
CO=P_((.12,.22,2.12),(22,0,-30),(12,0,-10),(10,-6,-12),(-26,0,42),(-1.45,.55,2.55),(.72,-.98,2.55),(-.80,.30,.64),(.78,-.10,.64),hR=(-20,0,0),rL=(0,0,8),rR=(0,0,-20))
UP=P_((0,-.35,3.55),(-12,0,-22),(-8,0,-10),(-10,10,-14),(16,0,34),(-1.25,-.15,5.45),(1.05,-.75,3.55),(-.75,.62,1.75),(.62,.25,1.95),hR=(200,0,0),rR=(40,0,0),rL=(48,0,0),paR=(-2.8,.9,4.9),plR=(-1.,-3,2.4),plL=(.9,-3,2.7))
SL=P_((.18,.02,1.42),(38,0,10),(20,0,8),(16,0,10),(-52,0,-16),(-.42,-1.42,.62),(1.20,.30,2.10),(-.80,1.02,.80),(.80,-.62,.64),hR=(8,0,0),hL=(30,0,30),rR=(52,0,-8),rL=(0,0,10),paR=(-2.6,.2,2.6),plR=(-.9,-3.,.3),plL=(1.2,-3.5,1.8))
def mv(p,**k): q=dict(p); q.update(k); return q
key(A,1,ST); key(A,7,ST); key(A,21,CO); key(A,25,mv(CO,hips=((.13,.25,2.05),(24,0,-33)))); key(A,31,UP); key(A,34,mv(UP,hips=((0,-.42,3.66),(-14,0,-20))))
key(A,36,mv(UP,hips=((.05,-.32,3.25),(12,0,-10)),chest=(None,(4,0,0)),head=(None,(-14,0,8)),ik_R=((-1.15,-.75,4.75),None),foot_R=((-.8,.8,1.5),(50,0,0)),foot_L=((.7,-.2,1.6),(20,0,0)))); key(A,HIT,SL); S2=mv(SL,hips=((.18,.02,1.36),(41,0,10))); key(A,HIT+4,S2); key(A,72,mv(S2,hips=((.18,.02,1.44),(37,0,10)),head=(None,(-44,0,-14)))); key(A,80,mv(S2,head=(None,(-40,0,-10))))
WIN=P_((0,0,2.62),(-2,0,6),(-3,0,4),(-6,0,4),(4,0,-8),(-1.22,-.62,2.62),(1.18,-.56,2.58),(-.88,.18,.64),(.84,.20,.64),hR=(0,0,-20),hL=(0,0,20),rR=(0,0,-14),rL=(0,0,14))
key(A,97,WIN); key(A,103,mv(WIN,hips=((0,0,2.52),(2,0,6)),head=(None,(7,0,-8)))); key(A,124,mv(WIN,hips=((0,0,2.60),(-2,0,5)),chest=(None,(-9,0,3)),head=(None,(0,0,-4)))); key(A,END,mv(WIN,hips=((0,0,2.62),(-2,0,5)),chest=(None,(-10,0,3)),head=(None,(4,0,-3))))
# face: brows press down for the hit, one brow up at the end; a wink
def okey(n,f,l=(0,0,0),s=None): o=bpy.data.objects[n]; o.location=l; o.keyframe_insert('location',frame=f); (s is not None) and (setattr(o,'scale',s),o.keyframe_insert('scale',frame=f))
for N in 'RL':
    for f,z in((1,0),(18,-.035),(36,-.045),(74,-.045),(92,0),(118,0),(124,.10 if N=='L' else -.01),(END,.10 if N=='L' else -.01)): okey('Brow_'+N,f,(0,-.004*abs(z)*10,z))
# ---------- materials for the world
def nt(name): m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; return m,n,m.node_tree.links,next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs
def Mt(n,l,op,*a):
    m=n.new('ShaderNodeMath'); m.operation=op
    for i,x in enumerate(a): 
        if isinstance(x,(int,float)): m.inputs[i].default_value=x
        else: l.new(x,m.inputs[i])
    return m.outputs[0]
def sm(n,l,x,a,b,c=0.,d=1.): m=n.new('ShaderNodeMapRange'); m.interpolation_type='SMOOTHSTEP'; [setattr(m.inputs[i+1],'default_value',v) for i,v in enumerate((a,b,c,d))]; l.new(x,m.inputs[0]); return m.outputs[0]
def mx(n,l,f,a,b):
    x=n.new('ShaderNodeMix'); x.data_type='RGBA'
    for s,v in((0,f),(6,a),(7,b)):
        if isinstance(v,(int,float)): x.inputs[s].default_value=v
        elif isinstance(v,tuple): x.inputs[s].default_value=(*v,1)
        else: l.new(v,x.inputs[s])
    return x.outputs[2]
def tex(n,l,kind,scale,vec,**k): t=n.new('ShaderNodeTex'+kind); t.inputs['Scale'].default_value=scale; [t.inputs[a].__setattr__('default_value',b) for a,b in k.items()]; l.new(vec,t.inputs['Vector']); return t
m,n,l,I=nt('Pitch'); g=n.new('ShaderNodeNewGeometry'); pos=g.outputs['Position']; xyz=n.new('ShaderNodeSeparateXYZ'); l.new(pos,xyz.inputs[0]); X,Y=xyz.outputs[0],xyz.outputs[1]; off=n.new('ShaderNodeVectorMath'); off.operation='SUBTRACT'; off.inputs[1].default_value=(-.42,-1.42,0); l.new(pos,off.inputs[0]); ln=n.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; l.new(off.outputs[0],ln.inputs[0]); D=ln.outputs['Value']
RV=n.new('ShaderNodeValue'); RV.name='IceRadius'; nz=tex(n,l,'Noise',.9,pos,Detail=5.).outputs[0]; d_=Mt(n,l,'ADD',D,Mt(n,l,'MULTIPLY',Mt(n,l,'SUBTRACT',nz,.5),1.6)); ice=sm(n,l,Mt(n,l,'SUBTRACT',RV.outputs[0],d_),0,.35); front=Mt(n,l,'MULTIPLY',sm(n,l,Mt(n,l,'ABSOLUTE',Mt(n,l,'SUBTRACT',RV.outputs[0],d_)),.0,.38,1,0),sm(n,l,RV.outputs[0],.05,.4))
gr=mx(n,l,sm(n,l,Mt(n,l,'SINE',Mt(n,l,'MULTIPLY',Y,1.05)),-.12,.12),(.008,.085,.030),(.014,.130,.046)); gr=mx(n,l,Mt(n,l,'MULTIPLY',tex(n,l,'Noise',55.,pos,Detail=3.).outputs[0],.7),gr,(.002,.018,.012)); r_=n.new('ShaderNodeVectorMath'); r_.operation='LENGTH'; l.new(pos,r_.inputs[0]); ring=sm(n,l,Mt(n,l,'ABSOLUTE',Mt(n,l,'SUBTRACT',r_.outputs['Value'],6.2)),.055,.075,1,0); line=Mt(n,l,'MAXIMUM',ring,sm(n,l,Mt(n,l,'ABSOLUTE',Mt(n,l,'SUBTRACT',Y,.9)),.055,.075,1,0)); gr=mx(n,l,Mt(n,l,'MULTIPLY',line,.85),gr,(.62,.72,.80))
wv=n.new('ShaderNodeVectorMath'); wv.operation='MULTIPLY_ADD'; l.new(tex(n,l,'Noise',1.3,pos).outputs['Color'],wv.inputs[0]); wv.inputs[1].default_value=(.55,.55,0); l.new(pos,wv.inputs[2])
def crack(s,w): t=tex(n,l,'Voronoi',s,wv.outputs[0]); t.feature='DISTANCE_TO_EDGE'; return sm(n,l,t.outputs['Distance'],0,w,1,0)
c1=Mt(n,l,'MULTIPLY',crack(.55,.016),1.); c2=Mt(n,l,'MULTIPLY',crack(1.9,.020),.38); rays=Mt(n,l,'MULTIPLY',Mt(n,l,'POWER',Mt(n,l,'ABSOLUTE',Mt(n,l,'SINE',Mt(n,l,'ADD',Mt(n,l,'MULTIPLY',Mt(n,l,'ARCTAN2',Mt(n,l,'ADD',Y,1.42),Mt(n,l,'ADD',X,.42)),5.5),Mt(n,l,'MULTIPLY',nz,5.)))),110.),sm(n,l,D,1.2,5.5,1,0)); ck=Mt(n,l,'MINIMUM',Mt(n,l,'ADD',Mt(n,l,'ADD',c1,c2),rays),1.)
cl=tex(n,l,'Noise',1.1,pos,Detail=7.,Distortion=1.2).outputs[0]; ic=mx(n,l,sm(n,l,cl,.38,.72),(.006,.055,.20),(.045,.26,.58)); ic=mx(n,l,Mt(n,l,'MULTIPLY',line,.35),ic,(.5,.8,1.)); ic=mx(n,l,ck,ic,(.60,.90,1.)); l.new(mx(n,l,ice,gr,ic),I['Base Color']); l.new(Mt(n,l,'ADD',Mt(n,l,'MULTIPLY',Mt(n,l,'SUBTRACT',1.,ice),.75),Mt(n,l,'ADD',.045,Mt(n,l,'MULTIPLY',Mt(n,l,'MULTIPLY',ck,ice),.25))),I['Roughness'])
em=mx(n,l,Mt(n,l,'MULTIPLY',ice,ck),(0.,0.,0.),(.22,.68,1.)); em=mx(n,l,Mt(n,l,'MULTIPLY',front,.4),em,(.45,.85,1.)); l.new(em,I['Emission Color']); GV=n.new('ShaderNodeValue'); GV.name='CrackGlow'; l.new(Mt(n,l,'ADD',GV.outputs[0],Mt(n,l,'MULTIPLY',Mt(n,l,'MULTIPLY',front,sm(n,l,nz,.40,.62)),.4)),I['Emission Strength']); I['Specular IOR Level'].default_value=.32
bpy.ops.mesh.primitive_plane_add(size=160); bpy.context.object.data.materials.append(m)
def nkey(node,f,v): node.outputs[0].default_value=v; node.outputs[0].keyframe_insert('default_value',frame=f)
for f,v in((1,-2),(HIT-1,-2),(HIT,.2),(46,4.6),(58,9.5),(76,17),(END,19)): nkey(RV,f,v)
for f,v in((1,0),(HIT-1,0),(HIT,3.),(48,1.7),(66,1.1),(END,.75)): nkey(GV,f,v)
def emis(name,c,k): m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=k; o=n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0],o.inputs[0]); return m,e
# stadium: crowd bowl, floodlight towers
m,n,l,I=nt('Stands'); tc=n.new('ShaderNodeNewGeometry'); z=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Position'],z.inputs[0]); v=tex(n,l,'Voronoi',1.5,tc.outputs['Position']); sc_=n.new('ShaderNodeSeparateColor'); l.new(v.outputs['Color'],sc_.inputs[0]); dots=Mt(n,l,'MULTIPLY',sm(n,l,v.outputs['Distance'],.16,.30,1,0),sm(n,l,sc_.outputs[0],.55,1.)); dots=Mt(n,l,'MULTIPLY',dots,sm(n,l,z.outputs[2],1.5,3.)); dots=Mt(n,l,'MULTIPLY',dots,sm(n,l,Mt(n,l,'SINE',Mt(n,l,'MULTIPLY',z.outputs[2],1.7)),-.8,-.3)); I['Base Color'].default_value=(.003,.006,.020,1); I['Roughness'].default_value=1; l.new(mx(n,l,sc_.outputs[1],(.12,.38,1.),(.75,.88,1.)),I['Emission Color']); l.new(Mt(n,l,'ADD',Mt(n,l,'MULTIPLY',dots,1.5),0.),I['Emission Strength'])
bpy.ops.mesh.primitive_cone_add(vertices=96,radius1=34,radius2=48,depth=17,end_fill_type='NOTHING',location=(0,0,8.5)); bpy.context.object.data.materials.append(m)
bm,_=emis('Board',(.05,.32,1.),1.6); bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=30,depth=1.,end_fill_type='NOTHING',location=(0,0,.6)); bpy.context.object.data.materials.append(bm)
fm,_=emis('Flood',(.80,.92,1.),42); bpy.ops.mesh.primitive_circle_add(vertices=20,radius=.42,fill_type='NGON'); d0=bpy.context.object; d0.data.materials.append(fm); d0.location=(0,0,-50)
for az in(-62,-24,18,58,128,-128):
    a=math.radians(az); c=Vector((math.sin(a)*42,math.cos(a)*42,20)); rx=Vector((math.cos(a),-math.sin(a),0))
    for i in range(5):
        for j in range(3): o=d0.copy(); sc.collection.objects.link(o); o.location=c+rx*(i-2)*1.15+Vector((0,0,(j-1)*1.15)); o.rotation_euler=(Vector((0,0,2))-o.location).to_track_quat('Z','Y').to_euler()
# ---------- crystals bursting out of the pitch
rg=np.random.default_rng(4); hair=bpy.data.materials['Hair_Ice']; edge=bpy.data.materials['Hair_Edge']
def crystal(seed):
    r=np.random.default_rng(seed); th=np.arange(6)*math.pi/3+r.uniform(-.2,.2,6); tip=(r.uniform(-.12,.12),r.uniform(-.12,.12),1.); V=[(.13*math.cos(t),.13*math.sin(t),-.12) for t in th]+[(.20*math.cos(t)*q,.20*math.sin(t)*q,h) for t,q,h in zip(th,r.uniform(.85,1.12,6),r.uniform(.56,.76,6))]+[tip]; F=[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[(6+i,6+(i+1)%6,12) for i in range(6)]
    me=bpy.data.meshes.new(f'Spike{seed}'); me.from_pydata(V,[],F); me.materials.append(hair); me.materials.append(edge); me.update(); q=np.array(V)*2.2+r.uniform(0,9,3); me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',q.astype('f4').ravel()); me.attributes.new('tone','FLOAT','FACE').data.foreach_set('value',np.r_[r.uniform(.05,.5,6),r.uniform(.3,.85,6)].astype('f4')); me.attributes.new('deep','FLOAT','POINT').data.foreach_set('value',np.array([1.]*6+[.15]*6+[0],'f4')); return me
ms=[crystal(i) for i in range(9)]; n_=0; sp=[]
for t in range(2600):
    r=1.7+rg.random()**.8*9.5; a=rg.uniform(0,2*math.pi); x,y=-.2+r*math.sin(a),-.6+r*math.cos(a); 
    if y<-.4 and abs(x)<.95+.30*(-y): continue        # open lane towards the camera
    if y<-1.2 and -4.<x<2.6: continue
    if any((x-p)**2+(y-q)**2<(.42*(w+s_))**2 for p,q,w,s_ in [(a_[0],a_[1],a_[2],0) for a_ in sp]+[]) or math.hypot(x,y-.3)<1.65: continue
    H=(.7+.26*r)*rg.uniform(.55,1.25)*(1.25 if y>0 else .8); H=min(H,3.6); sp.append((x,y,H*.5+.35,H,a)); 
    if len(sp)>=74: break
for x,y,_,H,a in sp:
    for k in range(1+int(rg.random()<.75)+int(rg.random()<.5)):
        o=bpy.data.objects.new('Spike',ms[int(rg.integers(9))]); sc.collection.objects.link(o); s=H*(1 if k==0 else rg.uniform(.35,.6)); w=s*rg.uniform(.75,1.1)*(1. if H<2 else .85); o.location=(x+(k>0)*rg.uniform(-.28,.28)*H*.6,y+(k>0)*rg.uniform(-.28,.28)*H*.6,0); u=Vector((x,y+.6,0)).normalized()*(.35 if k==0 else .6); o.rotation_euler=(u+Vector((rg.uniform(-.15,.15),rg.uniform(-.15,.15),1))).to_track_quat('Z','Y').to_euler(); o.rotation_euler.rotate_axis('Z',rg.uniform(0,6)); m=o.modifiers.new('b','BEVEL'); m.width=.012/max(s,.3)*1.; m.segments=1; m.material=1; m.limit_method='ANGLE'
        f=HIT+2+2.6*math.hypot(x+.4,y+1.4)*.95+k*1.5+rg.uniform(0,1.5)
        for q,v in((1,.001),(f,.001),(f+3,1.16),(f+6,.95),(f+9,1.)): o.scale=(w*min(1,v*1.1),w*min(1,v*1.1),s*v); o.keyframe_insert('scale',frame=q)
        for fc in(0,): o.hide_render=False
# shards thrown up by the hit, dust, shock ring
sm_=[ms[i] for i in(0,3,5)]
for i in range(120):
    o=bpy.data.objects.new('Shard',sm_[i%3]); sc.collection.objects.link(o); a=rg.uniform(0,2*math.pi); v=np.array([math.sin(a),math.cos(a),0])*rg.uniform(1.2,5.5)+[0,0,rg.uniform(3.5,8.5)]; s=rg.uniform(.06,.24)*(1 if i%7 else 1.7); r0=rg.uniform(0,6,3); w=rg.uniform(-9,9,3); o.scale=(0,0,0); o.keyframe_insert('scale',frame=HIT-1); o.scale=(s*.9,s*.9,s); o.keyframe_insert('scale',frame=HIT)
    for f in range(HIT,HIT+46,3):
        t=(f-HIT)/24*(.55 if f<HIT+99 else 1); p=np.array([-.42,-1.42,.15])+v*t+[0,0,-4.6*t*t]; p[2]=max(p[2],.03); o.location=p; o.rotation_euler=r0+w*t; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    o.scale=(s*.9,s*.9,s); o.keyframe_insert('scale',frame=HIT+34); o.scale=(0,0,0); o.keyframe_insert('scale',frame=HIT+45)
dm,_=emis('Dust',(.55,.85,1.),2.2); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.012); q0=bpy.context.object; q0.data.materials.append(dm); q0.location=(0,0,-9)
for i in range(190):
    o=q0.copy(); sc.collection.objects.link(o); a=rg.uniform(0,6.28); r=rg.uniform(.9,5.5); z0=rg.uniform(.1,5.2); o.scale=[rg.uniform(.5,1.8)]*3; sp_=rg.uniform(.25,.8)
    for f in(1,38,75,112,END): b=a+sp_*(f/24)*.35; o.location=(r*math.sin(b),r*math.cos(b),(z0+f/24*.22)%5.4 if False else z0+f/24*.12); o.keyframe_insert('location',frame=f)
hm,he=emis('Shock',(.5,.88,1.),6); bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.018,major_segments=128,minor_segments=6,location=(-.42,-1.42,.12)); o=bpy.context.object; o.data.materials.append(hm)
for f,s in((1,0),(HIT-1,0),(HIT,.3),(HIT+6,4.5),(HIT+14,11)): o.scale=(s,s,s); o.keyframe_insert('scale',frame=f)
for f,s in((HIT,8),(HIT+14,0)): he.inputs[1].default_value=s; he.inputs[1].keyframe_insert('default_value',frame=f)
# frost gathering in the fist
for i in range(46):
    o=q0.copy(); sc.collection.objects.link(o); a=rg.uniform(0,6.28); b=rg.uniform(-1,1); d=Vector((math.cos(a)*math.sqrt(1-b*b),math.sin(a)*math.sqrt(1-b*b),b)); o.scale=(0,0,0); f=int(rg.integers(8,24)); o.scale=(0,0,0); o.keyframe_insert('scale',frame=f); o.location=Vector((-1.4,.5,2.5))+d*1.5; o.keyframe_insert('location',frame=f); o.scale=[rg.uniform(1.2,2.4)]*3; o.keyframe_insert('scale',frame=f+3); o.location=Vector((-1.5,.6,2.2)); o.keyframe_insert('location',frame=f+9); o.scale=(0,0,0); o.keyframe_insert('scale',frame=f+10)
# ---------- light
def area(loc,at,size,p,c): d=bpy.data.lights.new('L','AREA'); d.size=size; d.energy=p; d.color=c; o=bpy.data.objects.new('L',d); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
K=area((-5.5,-8,7.5),(0,0,2.6),3.,900,(1.,.97,.93)); K.visible_glossy=False; F_=area((6,-6,3.5),(0,0,2.8),4.,110,(.55,.75,1.)); area((5.5,6,7),(0,0,3.2),2.,2700,(.35,.66,1.)); area((-6,5,5.5),(0,0,3.),2.,2300,(.45,.78,1.)); area((0,1,12),(0,0,3),3,260,(.75,.9,1.))
pl=bpy.data.lights.new('Hit','POINT'); pl.color=(.35,.78,1.); pl.shadow_soft_size=.35; o=bpy.data.objects.new('Hit',pl); sc.collection.objects.link(o); o.location=(-.42,-1.75,.55); o.visible_glossy=False
for f,v in((1,0),(HIT-1,0),(HIT,1500),(HIT+5,420),(66,130),(96,40),(END,40)): pl.energy=v; pl.keyframe_insert('energy',frame=f)
F_.visible_glossy=False; e_=area((-4.5,-5,8.5),(0,0,4.6),1.1,70,(.9,.97,1.)); [setattr(o,'visible_glossy',False) for o in sc.objects if o.type=='LIGHT' and o is not e_]; wd=sc.world; wd.node_tree.nodes['Background'].inputs[0].default_value=(.0016,.0055,.024,1); wd.node_tree.nodes['Background'].inputs[1].default_value=1.
for q in bpy.data.materials:
    if q.name in('Pupil','Brow'): i_=next(k for k in q.node_tree.nodes if k.type=='BSDF_PRINCIPLED').inputs; i_['Coat Weight'].default_value=0; i_['Specular IOR Level'].default_value=.08; i_['Roughness'].default_value=.6
    if q.name=='Contour': e_=next(k for k in q.node_tree.nodes if k.type=='EMISSION'); e_.inputs[0].default_value=(.20,.68,1.,1); e_.inputs[1].default_value=1.05
for N in 'RL': bpy.data.objects['Boot_Collar_'+N].hide_render=True
# ---------- cameras: three shots
def cam(name,keys,lens,fst):
    c=bpy.data.cameras.new(name); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=lens; c.dof.use_dof=True; c.dof.aperture_fstop=fst; o=bpy.data.objects.new(name,c); sc.collection.objects.link(o); o.rotation_mode='QUATERNION'
    for f,loc,at,ln in keys: o.location=loc; o.rotation_quaternion=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y'); c.lens=ln; c.dof.focus_distance=(Vector((0,-.5,2.6))-Vector(loc)).length if name!='C2' else (Vector((-.2,-1.,1.5))-Vector(loc)).length; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f); c.keyframe_insert('lens',frame=f); c.dof.keyframe_insert('focus_distance',frame=f)
    return o
C1=cam('C1',[(1,(-3.6,-8.4,1.0),(0,0,3.0),40),(24,(-2.6,-8.2,.8),(0,0,2.75),42),(36,(-2.2,-8.0,.7),(0,-.1,3.75),36)],40,.9)
sh=[(HIT-4,(1.9,-9.4,1.25),(0,-.4,2.5),36),(HIT-1,(1.9,-9.3,1.2),(0,-.5,1.9),37)]; amp=[.30,-.24,.18,-.14,.10,-.07,.05,-.03]
for i,q in enumerate(amp): t=i/8; sh.append((HIT+i,(1.9-.3*t,-9.3-.4*t,1.2+.3*t+q*.4),(q*.35,-.5,1.9+q*.8),36-2*t))
sh.append((78,(.4,-12.4,2.5),(0,-.2,2.35),32)); C2=cam('C2',sh,36,1.1)
C3=cam('C3',[(79,(-2.7,-9.2,1.5),(-.1,-.6,1.95),42),(100,(-1.9,-7.2,1.7),(0,0,3.35),46),(END,(-.7,-6.1,3.3),(0,0,4.05),54)],46,.8)
for f,c in((1,C1),(HIT-4,C2),(79,C3)): k=sc.timeline_markers.new(c.name,frame=f); k.camera=c
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=G.spp; c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; c.max_bounces=4; c.glossy_bounces=3; c.diffuse_bounces=2; c.transmission_bounces=2; c.sample_clamp_indirect=3; c.caustics_reflective=c.caustics_refractive=False; r.use_persistent_data=True; r.resolution_x,r.resolution_y=int(G.h*9/16),G.h; r.film_transparent=False; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.42; r.image_settings.file_format='PNG'; sc.frame_start,sc.frame_end=1,END; r.use_motion_blur=False
if G.save: bpy.ops.wm.save_as_mainfile(filepath=G.save,compress=True)
import time
for f in ([int(q) for q in G.frames.split(',')] if G.frames else range(G.f0,G.f1+1,G.step)):
    p=f'{G.out}/f_{f:04d}.png'
    if os.path.exists(p): continue
    t=time.time(); sc.frame_set(f); sc.camera={0:C1,1:C2,2:C3}[(f>=HIT-4)+(f>=79)]; r.filepath=p; bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-t,1),flush=True)
