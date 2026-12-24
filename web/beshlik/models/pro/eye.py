"""Pro detail 1: the EYE. Every piece is its own object, all of it driven from one control object ("EYES") with sliders:
look_x look_y (-1..1)  blink_R blink_L (0..1)  squint (0..1)  brow (-1 angry .. 1 surprised)  pupil (.5 small .. 1.5 wide)
python eye.py <out.blend|out.png> [--frame n] [--size w h] [--spp n] [--colors ice]   (bpy, Blender 5.3)
Trick: ball, lids and iris live on a round sphere inside a squashed space, so lids and gaze slide exactly along the oval eye."""
import bpy,math,sys,argparse,numpy as np
from mathutils import Vector,Matrix
P=argparse.ArgumentParser(); P.add_argument('out'); P.add_argument('--frame',type=int,default=1); P.add_argument('--frames',type=int,nargs=2); P.add_argument('--size',type=int,nargs=2,default=(960,600)); P.add_argument('--spp',type=int,default=32); P.add_argument('--colors',default='ice'); P.add_argument('--cam',default='front'); A=P.parse_args()
lin=lambda *c:tuple((x/255/12.92 if x<=10 else ((x/255+.055)/1.055)**2.4) for x in c)
PAL=dict(ice=dict(iris=[(0,44,150),(0,104,224),(0,172,250),(96,226,255)],pupil=(3,24,98),line=(6,38,140),brow=(10,28,104),skin=[(30,104,226),(74,156,244),(176,218,255)],edge=(190,232,255)))[A.colors]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=bpy.data.collections.new('Eye_Rig'); sc.collection.children.link(col)
def link(o,par=None): col.objects.link(o); o.parent=par; return o
def new(name,v,f,mat,par=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(map(int,q)) for q in f]); me.update(); me.materials.append(mat); smooth and me.shade_smooth(); return link(bpy.data.objects.new(name,me),par)
def empty(name,par=None): o=bpy.data.objects.new(name,None); o.empty_display_size=.2; return link(o,par)
def grid(U,V,fn,wrap=False):
    v=[fn(u,w) for u in U for w in V]; n,m=len(U),len(V); i=np.arange(n*m).reshape(n,m); j=np.roll(i,-1,1) if wrap else i[:,1:]; a=i if wrap else i[:,:-1]; return v,np.stack([a[:-1],j[:-1],j[1:],a[1:]],-1).reshape(-1,4)
# ---------- controls
ctl=empty('EYES'); [ctl.__setitem__(k,v) for k,v in dict(look_x=0.,look_y=0.,blink_R=0.,blink_L=0.,squint=0.,brow=-.55,pupil=1.).items()]
def drive(o,path,i,expr,**var):
    d=o.driver_add(path,i).driver if i is not None else o.driver_add(path).driver; d.type='SCRIPTED'
    for n,k in var.items(): q=d.variables.new(); q.name=n; q.targets[0].id=ctl; q.targets[0].data_path=f'["{k}"]'
    d.expression=expr
# ---------- materials
def mat(name): m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; return m,n,m.node_tree.links,next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs
def ramp(n,l,src,stops): r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position,e[0].color=stops[0][0],(*stops[0][1],1); e[1].position,e[1].color=stops[-1][0],(*stops[-1][1],1); [setattr(e.new(p),'color',(*c,1)) for p,c in stops[1:-1]]; l.new(src,r.inputs[0]); return r.outputs[0]
def math_(n,l,op,a,b=None):
    m=n.new('ShaderNodeMath'); m.operation=op
    for i,x in enumerate((a,b)):
        if x is None: continue
        if isinstance(x,(int,float)): m.inputs[i].default_value=x
        else: l.new(x,m.inputs[i])
    return m.outputs[0]
white,n,l,I=mat('Sclera'); I['Base Color'].default_value=(.86,.90,.97,1); I['Roughness'].default_value=.28; I['Subsurface Weight'].default_value=.35; I['Subsurface Radius'].default_value=(.5,.6,.9); I['Subsurface Scale'].default_value=.12; I['Coat Weight'].default_value=.5; I['Coat Roughness'].default_value=.08
def iris_mat():
    m,n,l,I=mat('Iris'); uv=n.new('ShaderNodeUVMap'); s=n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs[0],s.inputs[0]); r,a=s.outputs[0],s.outputs[1]     # u = distance from the pupil, v = angle
    cb=n.new('ShaderNodeCombineXYZ'); ang=math_(n,l,'MULTIPLY',a,2*math.pi); l.new(math_(n,l,'MULTIPLY',math_(n,l,'COSINE',ang),9.),cb.inputs[0]); l.new(math_(n,l,'MULTIPLY',math_(n,l,'SINE',ang),9.),cb.inputs[1]); l.new(math_(n,l,'MULTIPLY',r,1.6),cb.inputs[2]); fz=n.new('ShaderNodeTexNoise'); fz.inputs['Scale'].default_value=1.6; fz.inputs['Detail'].default_value=6; l.new(cb.outputs[0],fz.inputs['Vector'])
    up=math_(n,l,'MULTIPLY_ADD',math_(n,l,'SINE',ang),-.30); n[-1].inputs[2].default_value=.56                                  # light collects at the bottom of the iris
    t=math_(n,l,'ADD',up,math_(n,l,'MULTIPLY',math_(n,l,'SUBTRACT',fz.outputs[0],.5),.85)); c=ramp(n,l,t,[(0,lin(*PAL['iris'][0])),(.32,lin(*PAL['iris'][1])),(.70,lin(*PAL['iris'][2])),(1,lin(*PAL['iris'][3]))])
    ed=n.new('ShaderNodeMapRange'); ed.interpolation_type='SMOOTHSTEP'; ed.inputs[1].default_value=.74; ed.inputs[2].default_value=1.; l.new(r,ed.inputs[0]); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; l.new(math_(n,l,'MULTIPLY',ed.outputs[0],.85),x.inputs['Factor']); l.new(c,x.inputs[6]); x.inputs[7].default_value=(*lin(*PAL['iris'][0]),1)
    l.new(x.outputs[2],I['Base Color']); l.new(x.outputs[2],I['Emission Color']); I['Emission Strength'].default_value=.75; I['Roughness'].default_value=.4; b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.5; b.inputs['Distance'].default_value=.03; l.new(fz.outputs[0],b.inputs['Height']); l.new(b.outputs[0],I['Normal']); return m
irism=iris_mat(); pup,n,l,I=mat('Pupil'); I['Base Color'].default_value=(*lin(*PAL['pupil']),1); I['Roughness'].default_value=.6; I['Specular IOR Level'].default_value=0; I['Emission Color'].default_value=(*lin(*PAL['pupil']),1); I['Emission Strength'].default_value=.25
corn,n,l,I=mat('Cornea'); I['Base Color'].default_value=(1,1,1,1); I['Roughness'].default_value=.0; I['Transmission Weight'].default_value=1; I['IOR'].default_value=1.12; I['Specular IOR Level'].default_value=.22
glint,n,l,I=mat('Glint'); I['Emission Color'].default_value=(.8,.95,1,1); I['Emission Strength'].default_value=1.6; I['Base Color'].default_value=(1,1,1,1)
line,n,l,I=mat('Lashline'); I['Base Color'].default_value=(*lin(*PAL['line']),1); I['Roughness'].default_value=.4; I['Emission Color'].default_value=(*lin(*PAL['line']),1); I['Emission Strength'].default_value=.12
browm,n,l,I=mat('Brow'); I['Base Color'].default_value=(*lin(*PAL['brow']),1); I['Roughness'].default_value=.38; I['Coat Weight'].default_value=.3; I['Coat Roughness'].default_value=.25; tc=n.new('ShaderNodeTexCoord'); q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=14; q.inputs['Detail'].default_value=6; l.new(tc.outputs['Object'],q.inputs['Vector']); b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.18; b.inputs['Distance'].default_value=.02; l.new(q.outputs[0],b.inputs['Height']); l.new(b.outputs[0],I['Normal'])
def ice_mat(name,sc_=1.15):
    m,n,l,I=mat(name); tc=n.new('ShaderNodeTexCoord'); g=n.new('ShaderNodeNewGeometry'); pos=g.outputs['Position'] if name=='Skin_Ice' else tc.outputs['Object']
    vo=n.new('ShaderNodeTexVoronoi'); vo.feature='F1'; vo.inputs['Scale'].default_value=sc_; l.new(pos,vo.inputs['Vector']); ve=n.new('ShaderNodeTexVoronoi'); ve.feature='DISTANCE_TO_EDGE'; ve.inputs['Scale'].default_value=sc_; l.new(pos,ve.inputs['Vector'])
    ns=n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=2.4; ns.inputs['Detail'].default_value=7; l.new(pos,ns.inputs['Vector']); sp=n.new('ShaderNodeSeparateColor'); l.new(vo.outputs['Color'],sp.inputs[0])
    t=math_(n,l,'ADD',math_(n,l,'MULTIPLY',sp.outputs[0],.55),math_(n,l,'MULTIPLY',ns.outputs[0],.5)); c=ramp(n,l,t,[(.12,lin(*PAL['skin'][0])),(.5,lin(*PAL['skin'][1])),(.92,lin(*PAL['skin'][2]))])
    e=n.new('ShaderNodeMapRange'); e.interpolation_type='SMOOTHSTEP'; e.inputs[1].default_value=.0; e.inputs[2].default_value=.022; e.inputs[3].default_value=1; e.inputs[4].default_value=0; l.new(ve.outputs['Distance'],e.inputs[0]); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; l.new(math_(n,l,'MULTIPLY',e.outputs[0],.75),x.inputs['Factor']); l.new(c,x.inputs[6]); x.inputs[7].default_value=(*lin(*PAL['edge']),1); l.new(x.outputs[2],I['Base Color']); l.new(x.outputs[2],I['Emission Color']); I['Emission Strength'].default_value=.22
    # every cell is a cut face with its own tilt
    v1=n.new('ShaderNodeVectorMath'); v1.operation='SUBTRACT'; l.new(vo.outputs['Color'],v1.inputs[0]); v1.inputs[1].default_value=(.5,.5,.5); v2=n.new('ShaderNodeVectorMath'); v2.operation='SCALE'; v2.inputs['Scale'].default_value=.55; l.new(v1.outputs[0],v2.inputs[0]); v3=n.new('ShaderNodeVectorMath'); v3.operation='ADD'; l.new(v2.outputs[0],v3.inputs[0]); l.new(g.outputs['Normal'],v3.inputs[1]); v4=n.new('ShaderNodeVectorMath'); v4.operation='NORMALIZE'; l.new(v3.outputs[0],v4.inputs[0]); l.new(v4.outputs[0],I['Normal'])
    I['Roughness'].default_value=.16; I['Transmission Weight'].default_value=.12; I['IOR'].default_value=1.31; I['Subsurface Weight'].default_value=.3; I['Subsurface Radius'].default_value=(.2,.5,.9); I['Subsurface Scale'].default_value=.4; I['Coat Weight'].default_value=.5; I['Coat Roughness'].default_value=.05; return m
skin=ice_mat('Skin_Ice'); lidm=ice_mat('Lid_Ice',1.3); next(x for x in lidm.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Transmission Weight'].default_value=0; next(x for x in lidm.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Subsurface Weight'].default_value=0
# ---------- one eye. sd=-1 his right (screen left), +1 his left
RX,RY,RZ=1.10,.52,1.18; sph=lambda th,ph,r=1.:(r*math.sin(th)*math.cos(ph),-r*math.cos(th),r*math.sin(th)*math.sin(ph))   # th from the front, ph around
HEAD=(4.5,3.0,3.7); HC=(0,2.92,-.2)
def surf(x,z): q=1-(x/HEAD[0])**2-((z-HC[2])/HEAD[2])**2; return HC[1]-HEAD[1]*math.sqrt(max(q,.02))
for sd,N in((-1,'R'),(1,'L')):
    cx,cz=sd*1.76,.10; base=empty(f'Eye_Base_{N}',ctl); base.location=(cx,surf(cx,cz)+.35,cz); base.rotation_euler=(0,0,sd*math.radians(15)); sp=empty(f'Eye_Space_{N}',base); sp.scale=(RX,RY,RZ)
    look=empty(f'Eye_Look_{N}',sp); look.rotation_mode='XYZ'; drive(look,'rotation_euler',2,f'x*.42+({-sd*.13:.3f})',x='look_x'); drive(look,'rotation_euler',0,'-y*.34-.02',y='look_y')
    # white of the eye, open where the iris bowl sits
    iw,ih=.56,.70; el=lambda ph,a,b:(a*b)/math.hypot(b*math.cos(ph),a*math.sin(ph)); PH=np.linspace(0,2*np.pi,96,endpoint=False)
    v,f=grid(np.linspace(0,1,48),PH,lambda u,ph:(lambda a:sph(a+(math.pi-a)*u,ph))(math.asin(el(ph,iw,ih))),True); new(f'Eyeball_{N}',v,f,white,look)
    # iris: a shallow bowl, so it has real depth; u,v for the fibres
    pw,ph_=.27,.40; U=np.linspace(0,1,40)
    def bowl(u,ph): a=math.asin(el(ph,pw*.92,ph_*.92)); b=math.asin(el(ph,iw,ih))+.030; r=1.004-.17*(1-u**2.4); return sph(a+(b-a)*u,ph,r)
    v,f=grid(U,PH,bowl,True); o=new(f'Iris_{N}',v,f,irism,look); uvl=o.data.uv_layers.new(name='uv'); nP=len(PH)
    for lp in o.data.loops: i=lp.vertex_index; u,k=divmod(i,nP); uvl.data[lp.index].uv=(U[u],k/nP)
    for pl in o.data.polygons: # close the seam in the angle
        L=[uvl.data[i] for i in pl.loop_indices]
        if max(q.uv[1] for q in L)-min(q.uv[1] for q in L)>.5: [setattr(q,'uv',(q.uv[0],q.uv[1]+1)) for q in L if q.uv[1]<.5]
    o.shape_key_add(name='Basis'); k=o.shape_key_add(name='wide'); k.slider_min=-1.8; k.slider_max=2
    def bowl2(u,ph,s=1.3): a=math.asin(el(ph,pw*.92*s,ph_*.92*s)); b=math.asin(el(ph,iw,ih))+.030; r=1.004-.17*(1-u**2.4); return sph(a+(b-a)*u,ph,r)
    for i,p in enumerate([bowl2(u,ph) for u in U for ph in PH]): k.data[i].co=p
    drive(k,'value',None,'(p-1)/.3',p='pupil')
    po=empty(f'Pupil_Size_{N}',look); [drive(po,'scale',i,'p',p='pupil') for i in(0,2)]; v,f=grid(np.linspace(.001,1,16),PH,lambda u,ph:(lambda q:(q[0],-.846+.03*u*u,q[2]))(sph(math.asin(el(ph,pw,ph_))*u,ph,1.)),True); new(f'Pupil_{N}',v,f,pup,po)
    v,f=grid(np.linspace(.001,1,30),PH,lambda u,ph:sph(math.asin(el(ph,iw,ih))*1.06*u,ph,1.006+.026*(1-u*u)),True); new(f'Cornea_{N}',v,f,corn,look)
    # glint belongs to the light, not to the gaze
    on=lambda x,z:(x,-math.sqrt(1.040**2-x*x-z*z),z); gl=empty(f'Glint_Place_{N}',look); v,f=grid(np.linspace(.001,1,10),PH[::3],lambda u,ph:on(.27+.055*u*math.cos(ph),.34+.070*u*math.sin(ph)),True); new(f'Glint_{N}',v,f,glint,gl); v,f=grid(np.linspace(.001,1,8),PH[::3],lambda u,ph:on(-.22+.024*u*math.cos(ph),-.36+.030*u*math.sin(ph)),True); new(f'Glint_Small_{N}',v,f,glint,gl)
    # lids: half shells that turn around the ball; thickness, soft rolled edge, lash line on the upper one
    TH=np.linspace(.0,math.pi/2,28); AZ=np.linspace(0,2*np.pi,96,endpoint=False)
    for up,nm in((1,'Upper'),(-1,'Lower')):
        sl=empty(f'Lid_Slant_{nm}_{N}',sp); lid=empty(f'Lid_{nm}_{N}',sl)
        if up>0: drive(sl,'rotation_euler',1,f'{-sd}*(.16-.42*b)*(1-k)',b='brow',k=f'blink_{N}'); drive(lid,'rotation_euler',0,'-(.60+.32*max(b,0)-.16*max(-b,0)-.18*q)*(1-k)+.42*k',b='brow',q='squint',k=f'blink_{N}')
        else: sl.rotation_euler=(0,sd*.10,0); drive(lid,'rotation_euler',0,'(.92-.42*q)*(1-k)+.47*k',q='squint',k=f'blink_{N}')
        r0=1.066 if up>0 else 1.056
        prof=[(t,r0) for t in TH]+[(math.pi/2+.045*math.sin(a),r0-.026+.026*math.cos(a)) for a in np.linspace(.3,math.pi-.3,9)]+[(t,r0-.05) for t in TH[::-1]]
        v,f=grid(range(len(prof)),AZ,lambda i,a:(lambda t,r:(r*math.sin(t)*math.cos(a),r*math.sin(t)*math.sin(a),up*r*math.cos(t)))(*prof[i]),True); o=new(f'Eyelid_{nm}_{N}',v,f,lidm,lid)
        w0=.055 if up>0 else .020; T=np.linspace(math.pi*.97,math.pi*2.03,80); R_=np.linspace(0,2*np.pi,14,endpoint=False)
        def lash(t,a): e=abs(math.cos(t)); w=w0*(.35+.65*(1 if up<0 else (.55+.45*math.copysign(e,math.cos(t))*sd))); q=1.046+w*.8*math.cos(a); return (q*math.cos(t),q*math.sin(t),-up*.030+w*math.sin(a))
        v,f=grid(T,R_,lash,True); new(f'Lashline_{nm}_{N}',v,f,line,lid)
    # dark outline of the socket, heavy on the outer side
    def rim(t,a): o_=max(0,math.cos(t)*sd); e=min(1,(t-T[0])/.5,(T[-1]-t)/.5); w=(.024+.075*o_**1.2)*max(.02,e)**.7; q=1.045+w*.5+w*math.cos(a)*.75; return (q*math.cos(t),-.12+.55*w*math.sin(a),q*math.sin(t))
    T=np.linspace(math.pi-.62,2*math.pi+.62,140); v,f=grid(T,np.linspace(0,2*np.pi,14,endpoint=False),rim,True); new(f'Socket_Line_{N}',v,f,line,sp)
    # ---------- brow: a cut blade that bends with the forehead; slider bends and lifts it
    br=empty(f'Brow_Ctrl_{N}',ctl); bx,bz=sd*1.72,1.02; br.location=(bx,0,bz); drive(br,'location',2,f'{bz-.10}+.42*b-.10*q',b='brow',q='squint'); drive(br,'rotation_euler',1,f'{-sd}*(.20-.50*b)',b='brow')
    tt=np.linspace(0,1,60); L=1.42
    def section(t,bend):  # t 0 outer .. 1 inner
        x=(t-.5)*2*L*-sd; h=(.10+.46*min(1,(t/.17))**.8*(1-.42*t)) if t>0 else .02; h*=1-.55*max(0,(t-.95)/.05)**2; z=.10*math.sin(math.pi*t)*(1+4*bend)+(.06 if t<.1 else 0)*(1-t/.1); return x,z,h
    def blade(bend):
        v=[]
        for t in tt:
            x,z,h=section(t,bend); y0=surf(bx+x*.92,bz+z)-.34; d=.19*(.55+.45*math.sin(math.pi*min(1,t*1.05+.05)))
            for a in np.linspace(0,2*np.pi,28,endpoint=False): c_,s_=math.cos(a),math.sin(a); e=.52; X=math.copysign(abs(c_)**e,c_); Z=math.copysign(abs(s_)**e,s_); v.append((x,y0+d*X-(.05*Z if X<0 else 0),z+h*.5*Z))
        return v
    v=blade(0); i=np.arange(60*28).reshape(60,28); f=np.stack([i[:-1],i[1:],np.roll(i,-1,1)[1:],np.roll(i,-1,1)[:-1]],-1).reshape(-1,4).tolist()+[tuple(i[0]),tuple(i[-1][::-1])]; o=new(f'Brow_{N}',v,f,browm,br); o.shape_key_add(name='Basis'); k=o.shape_key_add(name='arch'); [setattr(k.data[j],'co',p) for j,p in enumerate(blade(1))]; drive(k,'value',None,'max(b,0)*.9',b='brow')
# ---------- preview only: a piece of face around the eyes, with real sockets cut in
bpy.ops.mesh.primitive_uv_sphere_add(segments=192,ring_count=96); hd=bpy.context.object; hd.name='Preview_Face'; hd.scale=HEAD; hd.location=HC; hd.data.materials.append(skin); hd.data.shade_smooth()
for N in'RL':
    bpy.context.view_layer.update(); bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=1.075); c=bpy.context.object; c.matrix_world=bpy.data.objects[f'Eye_Space_{N}'].matrix_world; c.name='Cut_'+N; c.hide_render=True; m=hd.modifiers.new('Socket_'+N,'BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; m.solver='EXACT'
# ---------- acting: one clip that shows every control
KEY=[(1,{}),(14,{}),(17,dict(blink_R=1,blink_L=1)),(21,{}),(32,dict(look_x=-.9)),(44,dict(look_x=-.9)),(52,dict(look_x=.9,look_y=.15)),(64,dict(look_x=.9,look_y=.15)),(67,dict(blink_R=1,blink_L=1)),(72,dict(brow=1,pupil=.62,look_y=.1)),(88,dict(brow=1,pupil=.62,look_y=.1)),(96,dict(brow=-1,squint=.8,pupil=1.1,look_y=-.05)),(112,dict(brow=-1,squint=.8,pupil=1.1,look_y=-.05)),(120,dict(brow=.2,blink_L=1)),(128,dict(brow=.2,blink_L=1)),(138,{}),(144,{})]
D={k:ctl[k] for k in('look_x','look_y','blink_R','blink_L','squint','brow','pupil')}
for f_,o in KEY:
    for k,v in{**D,**o}.items(): ctl[k]=float(v); ctl.keyframe_insert(f'["{k}"]',frame=f_)
sc.frame_start,sc.frame_end,sc.render.fps=1,144,24
# ---------- light and camera
def area(name,loc,size,power,c): d=bpy.data.lights.new(name,'AREA'); d.size=size; d.energy=power; d.color=c; o=bpy.data.objects.new(name,d); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_glossy=name!='Fill'
area('Key',(-5,-8,6),4,820,(1,.98,.95)); area('Fill',(7,-7,1),6,260,(.72,.85,1)); area('Rim_L',(-7,3,3),3,260,(.35,.65,1)); area('Rim_R',(7,3,3),3,260,(.35,.65,1)); area('Under',(0,-6,-6),5,120,(.4,.75,1))
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.003,.012,.06,1)
cam=bpy.data.cameras.new('Cam'); co=bpy.data.objects.new('Cam',cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=70; loc,at=dict(front=((0,-13.2,.3),(0,0,.12)),side=((-8.2,-9.2,1.),(-.3,0,.15)),macro=((-2.9,-6.2,.35),(-1.88,0,.12)))[A.cam]; co.location=loc; co.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=A.spp; c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.max_bounces=8; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=5; r.use_persistent_data=True; r.resolution_x,r.resolution_y=A.size; sc.view_settings.view_transform='Standard'
if __name__=='__main__':
    if A.out.endswith('.blend'): bpy.ops.wm.save_as_mainfile(filepath=A.out,compress=True); print('saved',len(col.objects),'pieces')
    elif A.frames:
        for f_ in range(A.frames[0],145,A.frames[1]): sc.frame_set(f_); r.filepath=A.out+f'/{f_:04d}.png'; bpy.ops.render.render(write_still=True)
    else: sc.frame_set(A.frame); r.filepath=A.out; bpy.ops.render.render(write_still=True)
