"""icons3d.py <cup|ball|bag|badge> <out.png> <width> <height> <samples> : the cup and the menu icons, made in Blender (see-through background)"""
import bpy,sys,math; import numpy as np; from mathutils import Vector
W,out,w,h,spp=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); PI=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(c): c=[int(c[i:i+2],16)/255 for i in(1,3,5)]; return [x/12.92 if x<.04 else ((x+.055)/1.055)**2.4 for x in c]+[1]
def mat(n,c,metal=0,rough=.3,coat=0,glow=0,trans=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value=lin(c); b['Metallic'].default_value=metal; b['Roughness'].default_value=rough; b['Coat Weight'].default_value=coat; b['Transmission Weight'].default_value=trans
    if glow: b['Emission Color'].default_value=lin(c); b['Emission Strength'].default_value=glow
    return m
GOLD=mat('gold','#FFC02E',.72,.24,.6); GOLD2=mat('gold2','#F59A12',.6,.30,.6); DARK=mat('dark','#101B4A',.2,.22,1); WHITE=mat('white','#F6F8FF',0,.25,1); BLUE=mat('blue','#1552F0',0,.25,1); INK=mat('ink','#0B1C66',0,.25,1); RED=mat('red','#F0301E',0,.3,1)
def mesh(n,v,f,m,smooth=True):
    d=bpy.data.meshes.new(n); d.from_pydata([tuple(p) for p in v],[],[tuple(q) for q in f]); o=bpy.data.objects.new(n,d); sc.collection.objects.link(o); [d.materials.append(x) for x in(m if isinstance(m,list) else [m])]; d.polygons.foreach_set('use_smooth',[smooth]*len(d.polygons)); d.update(); return o
def grid(P,close=True):
    a,b=P.shape[:2]; f=[(i*b+j,i*b+(j+1)%b,(i+1)*b+(j+1)%b,(i+1)*b+j) for i in range(a-1) for j in range(b if close else b-1)]; return P.reshape(-1,3),f
# a turned shape: (radius, height) points, smoothed. fl(z)= how deep the grooves are
def lathe(n,prof,m,groove=None,N=224,sub=9):
    p=np.array(prof,float); t=np.linspace(0,len(p)-1,(len(p)-1)*sub+1); r,z=np.interp(t,range(len(p)),p[:,0]),np.interp(t,range(len(p)),p[:,1]); k=np.array([1,2,3,2,1])/9
    for a in(r,z): a[2:-2]=np.convolve(a,k,'valid')
    th=np.linspace(0,2*PI,N,endpoint=False); R=np.repeat(r[:,None],N,1)
    if groove: q,dep=groove; R=R*(1+dep(z)[:,None]*(np.abs(np.cos(th*q/2))[None]-.62))
    return mesh(n,*grid(np.dstack([R*np.cos(th),R*np.sin(th),np.repeat(z[:,None],N,1)])),m)
def tube(n,pts,rad,m,N=24,flat=1):
    p=np.array(pts,float); t=np.linspace(0,1,len(p)); T=np.linspace(0,1,70)
    from scipy.interpolate import CubicSpline as C
    q=C(t,p)(T); r=np.interp(T,np.linspace(0,1,len(rad)),rad); g=np.gradient(q,axis=0); g/=np.linalg.norm(g,axis=1)[:,None]; y=np.array([0,1.,0]); s=np.cross(g,y); s/=np.linalg.norm(s,axis=1)[:,None]; th=np.linspace(0,2*PI,N,endpoint=False)
    return mesh(n,*grid(q[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*s[:,None]+flat*np.sin(th)[None,:,None]*y)),m)
def ball(at,R,a,b,seam,rot=.35):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=8,radius=1); o=bpy.context.object; n=len(o.data.vertices); v=np.empty(n*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); ph=(1+5**.5)/2
    P=np.array([p for s in(1,-1) for u in(ph,-ph) for p in((0,s,u),(s,u,0),(u,0,s))],float); P/=np.linalg.norm(P,axis=1)[:,None]
    H=np.array([P[i]+P[j]+P[k] for i in range(12) for j in range(i) for k in range(j) if min(P[i]@P[j],P[j]@P[k],P[i]@P[k])>.4]); H/=np.linalg.norm(H,axis=1)[:,None]
    D=np.concatenate([v@P.T*1.0186,v@H.T*1.0444*.9999],1) if 0 else np.concatenate([v@P.T/.9393,v@H.T/.9149],1); s=np.sort(D,1); e=s[:,-1]-s[:,-2]; f=D.argmax(1); d=np.clip(e/.05,0,1); v*=(R*(1-.055*(1-d)**2))[:,None]
    o.data.vertices.foreach_set('co',v.ravel()); [o.data.materials.append(x) for x in(a,b,seam)]; F=np.empty(len(o.data.polygons)*3,int); o.data.polygons.foreach_get('vertices',F); F=F.reshape(-1,3); fi=f[F[:,0]]; o.data.polygons.foreach_set('material_index',np.where(e[F].mean(1)<.010,2,np.where(fi<12,0,1)).astype(int)); o.data.polygons.foreach_set('use_smooth',[True]*len(F)); o.location=at; o.rotation_euler=(rot,.5,.3); return o
def gem(at,r,c,out):
    m=mat('gem'+c,c,0,.05,1,.55); N=8; v=[(0,0,.55)]+[(.62*math.cos(i*2*PI/N),.62*math.sin(i*2*PI/N),.5) for i in range(N)]+[(math.cos((i+.5)*2*PI/N),math.sin((i+.5)*2*PI/N),.1) for i in range(N)]; f=[(0,i+1,(i+1)%N+1) for i in range(N)]
    for i in range(N): j=(i+1)%N; f+=[(i+1,N+1+i,j+1),(j+1,N+1+i,N+1+j)]
    v+=[(1.0*x,1.0*y,-.35) for x,y,_ in v[N+1:]]; f+=[(N+1+i,2*N+1+i,2*N+1+(i+1)%N,N+1+(i+1)%N) for i in range(N)]
    q=Vector(out).to_track_quat('Z','Y'); o=mesh('gem',[np.array(q@Vector(np.array(p)*r))+at for p in v],f,m,False); bpy.ops.mesh.primitive_torus_add(major_radius=r*1.08,minor_radius=r*.17,location=at,rotation=q.to_euler(),major_segments=40); bpy.context.object.data.materials.append(GOLD); bpy.ops.object.shade_smooth(); return o
def star(at,r,m,dep=.12,q=None,inner=.5):
    v=[(0,0,dep*1.7)]+[((r if i%2==0 else r*inner)*math.sin(i*PI/5),(r if i%2==0 else r*inner)*math.cos(i*PI/5),dep*.35) for i in range(10)]; v+=[(x,y,-dep) for x,y,_ in v[1:]]; f=[(0,(i+1)%10+1,i+1) for i in range(10)]+[(i+1,(i+1)%10+1,(i+1)%10+11,i+11) for i in range(10)]; q=q or Vector((0,-1,0)).to_track_quat('Z','Y'); return mesh('star',[np.array(q@Vector(p))+at for p in v],f,m,False)
def plate(n,pts,dep,m,y=0,bev=.06):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=dep; c.bevel_depth=bev; c.bevel_resolution=6; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.use_cyclic_u=True
    for b,(x,z,k) in zip(s.bezier_points,pts): b.co=(x,z,0); b.handle_left_type=b.handle_right_type='AUTO' if k else 'VECTOR'
    s.resolution_u=20; o=bpy.data.objects.new(n,c); sc.collection.objects.link(o); c.materials.append(m); o.rotation_euler=(PI/2,0,0); o.location=(0,y,0); return o
EL=['#58C6FF','#FF6A10','#FFD21E','#1E8BFF','#5FF0C8','#F0B840','#9A3CFF','#C7D6F2','#5FD03A','#D9A066']
if W=='cup':  # minimal, smooth and toy-like as the heroes are (user, 2026-12-27: "minimalist, but better than the old one, and fit our style")
    lathe('base',[(0,0),(.74,0),(.84,.06),(.84,.34),(.74,.42),(0,.42)],BLUE); lathe('foot',[(.60,.40),(.62,.46),(.50,.54),(.28,.70),(.20,.92),(.24,1.12),(.40,1.24)],GOLD)
    lathe('bowl',[(.10,1.16),(.44,1.20),(.78,1.40),(.98,1.74),(1.06,2.14),(1.09,2.56),(1.12,2.84),(1.20,2.92),(1.22,3.0),(1.16,3.07),(1.04,3.02),(.98,2.8),(.92,2.4),(.7,1.9)],GOLD)
    for s in(1,-1): tube('h',[(s*1.02,0,2.62),(s*1.40,0,2.74),(s*1.66,0,2.44),(s*1.50,0,1.96),(s*1.14,0,1.64),(s*.80,0,1.52)],[.12,.135,.14,.14,.135,.12],GOLD)
    star(np.array([0,-1.06,2.12]),.50,WHITE,.10,Vector((0,-1,-.10)).to_track_quat('Z','Y')); cen,dist,lens=(0,0,1.54),14.5,112
elif W=='coin':
    o=lathe('coin',[(0,.10),(.70,.10),(.74,.20),(.93,.20),(1.0,.12),(1.0,-.12),(.93,-.20),(0,-.20)],GOLD); o.rotation_euler=(PI/2,0,0); star(np.array([0,-.12,0]),.62,WHITE,.10); cen,dist,lens=(0,0,0),9,136
elif W=='ball': ball((0,0,0),1,BLUE,WHITE,INK,.62); cen,dist,lens=(0,0,0),9,136
elif W=='bag':
    plate('bag',[(-.86,-1,0),(.86,-1,0),(1.0,.52,0),(-1.0,.52,0)],.34,mat('or','#FF7A12',0,.28,1),0,.13); plate('fold',[(-1.0,.36,0),(1.0,.36,0),(1.0,.56,0),(-1.0,.56,0)],.36,mat('or2','#FFC02A',0,.28,1),0,.12); tube('hd',[(-.46,0,.45),(-.44,0,1.0),(0,0,1.32),(.44,0,1.0),(.46,0,.45)],[.10,.10,.10],GOLD)
    o=lathe('coin',[(0,.13),(.38,.13),(.40,.19),(.50,.19),(.54,.13),(.54,-.05),(0,-.05)],GOLD); o.rotation_euler=(PI/2,0,0); o.location=(0,-.56,-.34); star(np.array([0,-.70,-.34]),.30,WHITE,.05); cen,dist,lens=(0,0,.12),9,118
elif W=='badge':
    sh=lambda k:[(0,-1.18*k,0),(-.62*k,-.80*k,1),(-.94*k,-.16*k,1),(-.96*k,.78*k,0),(-.46*k,.84*k,1),(0,1.08*k,0),(.46*k,.84*k,1),(.96*k,.78*k,0),(.94*k,-.16*k,1),(.62*k,-.80*k,1)]
    plate('s1',sh(1),.16,GOLD,0,.09); plate('s2',sh(.80),.10,BLUE,-.20,.06); star(np.array([0,-.44,.02]),.52,GOLD,.11); cen,dist,lens=(0,0,-.03),9,122
def area(at,size,power,col='#FFFFFF',to=cen):
    d=bpy.data.lights.new('l','AREA'); d.energy=power; d.size=size; d.color=lin(col)[:3]; o=bpy.data.objects.new('l',d); sc.collection.objects.link(o); o.location=at; o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler(); return o
k=1 if W=='cup' else .42; x,y,z=cen
area((x-4.5*k,y-6*k,z+5*k),3*k,(1250 if W=='cup' else 620)*k*k); area((x+6*k,y-3*k,z+1*k),2.2*k,620*k*k,'#FFD9A0'); area((x+4*k,y+5*k,z+4*k),3*k,1600*k*k,'#6FB0FF'); area((x-5*k,y+4*k,z+1*k),3*k,1100*k*k,'#FFC070'); area((x,y-6*k,z-4*k),4*k,260*k*k,'#5A7BFF')
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; bg=nt.nodes['Background']; g=nt.nodes.new('ShaderNodeTexGradient'); mp=nt.nodes.new('ShaderNodeMapping'); tc=nt.nodes.new('ShaderNodeTexCoord'); cr=nt.nodes.new('ShaderNodeValToRGB'); mp.inputs['Rotation'].default_value=(0,PI/2,0); mp.inputs['Location'].default_value=(.5,0,0); mp.inputs['Scale'].default_value=(.5,.5,.5)
nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs[0]); E=cr.color_ramp.elements; E[0].color=lin('#B06A14'); E[1].color=lin('#FFF3D6'); e=E.new(.46); e.color=lin('#D9983A'); e=E.new(.54); e.color=lin('#FFF0CC'); bg.inputs[1].default_value=.62
c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; az=.0 if W=='cup' else .30 if W in('bag','badge','coin') else 0; el=.10 if W=='cup' else .12; o.location=(x-dist*math.sin(az)*math.cos(el),y-dist*math.cos(az)*math.cos(el),z+dist*math.sin(el)); o.rotation_euler=(Vector(cen)-o.location).to_track_quat('-Z','Y').to_euler()
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; r.film_transparent=True; r.resolution_x,r.resolution_y=w,h; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; r.filepath=out; bpy.ops.render.render(write_still=True)
