"""Ice, complete, built in Blender from the measured turnaround sheet (art/turn/ice.jpg). All numbers are sheet pixels:
front view x (centre 187.5), side view x (body axis 476, bigger = further back), y down with the ground at 812. Every piece is its own object.
python ice_full.py <out> [--views] [--beauty] [--spp n] [--h pixels] [--blend file]"""
import bpy,math,sys,json,os,argparse,numpy as np
from mathutils import Vector
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial import Delaunay
from matplotlib.path import Path
P_=argparse.ArgumentParser(); P_.add_argument('out'); P_.add_argument('--views',action='store_true'); P_.add_argument('--beauty',action='store_true'); P_.add_argument('--spp',type=int,default=16); P_.add_argument('--h',type=int,default=1024); P_.add_argument('--blend'); P_.add_argument('--only'); P_.add_argument('--hero',default='ice'); A=P_.parse_args(); ICE=A.hero=='ice'; FIRE=A.hero=='fire'
HERE=os.path.dirname(os.path.abspath(__file__)); U=.01; CX,CY,GR=187.5,476.,812.
W=lambda X,Y,Z:(X*U,Y*U,Z*U)                                   # X right on screen, Y back, Z up, in pixels
lin=lambda c:tuple((x/255/12.92 if x<=10 else ((x/255+.055)/1.055)**2.4) for x in c)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=bpy.data.collections.new(A.hero.title()); sc.collection.children.link(col)
CAL=json.load(open(HERE+'/ice_cal.json')) if os.path.exists(HERE+'/ice_cal.json') else {}
# ---------- materials
def mat(name): m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; return m,n,m.node_tree.links,next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs
def M_(n,l,op,*a):
    m=n.new('ShaderNodeMath'); m.operation=op
    for i,x in enumerate(a): m.inputs.__getitem__(i).default_value=x if isinstance(x,(int,float)) else 0; (not isinstance(x,(int,float))) and l.new(x,m.inputs[i])
    return m.outputs[0]
def mixc(n,l,f,a,b,mode='MIX'):
    x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode
    for s,v in((0,f),(6,a),(7,b)):
        if isinstance(v,(int,float)): x.inputs[s].default_value=v
        elif isinstance(v,tuple): x.inputs[s].default_value=(*v,1)
        else: l.new(v,x.inputs[s])
    return x.outputs[2]
def ramp(n,l,src,st):
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position,e[0].color=st[0][0],(*st[0][1],1); e[1].position,e[1].color=st[-1][0],(*st[-1][1],1)
    for p,c in st[1:-1]: e.new(p).color=(*c,1)
    l.new(src,r.inputs[0]); return r.outputs[0]
def sm(n,l,x,a,b,c=0.,d=1.): m=n.new('ShaderNodeMapRange'); m.interpolation_type='SMOOTHSTEP'; [setattr(m.inputs[i+1],'default_value',v) for i,v in enumerate((a,b,c,d))]; l.new(x,m.inputs[0]); return m.outputs[0]
def rest(n): a=n.new('ShaderNodeAttribute'); a.attribute_name='rest'; return a.outputs['Vector']
def noise(n,l,s,d,vec=None): t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=s; t.inputs['Detail'].default_value=d; l.new(vec or rest(n),t.inputs['Vector']); return t.outputs[0]
def cloud(n,l): # soft frozen streaks
    t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=4.6; t.inputs['Detail'].default_value=9; t.inputs['Roughness'].default_value=.62; t.inputs['Distortion'].default_value=1.6; l.new(rest(n),t.inputs['Vector']); return t.outputs[0]
def cal(name,c): g=CAL.get(name,[1,1,1]); return tuple(float(np.clip(a*b,0,1)) for a,b in zip(lin(c),g))
SK=[(20,122,240),(66,166,250),(172,218,255)]
VEIN,RIM,DEEP=((206,240,255),(176,232,255),(22,118,236)) if ICE else ((255,206,62),(255,214,74),(226,58,6))
if FIRE: SK=[(224,48,4),(248,100,8),(255,170,26)]
def ice(name,scale,vein=.028,facet=.5,veink=.8,cells=.55,upk=.16,base=0.,lr=.25,tk=.75):
    m,n,l,I=mat(name); g=n.new('ShaderNodeNewGeometry'); pos=rest(n); wv=n.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value=1.6; l.new(pos,wv.inputs['Vector']); w1=n.new('ShaderNodeVectorMath'); w1.operation='MULTIPLY_ADD'; l.new(wv.outputs['Color'],w1.inputs[0]); w1.inputs[1].default_value=(.10,.10,.10); l.new(pos,w1.inputs[2]); vec=w1.outputs[0]
    mp=n.new('ShaderNodeVectorMath'); mp.operation='MULTIPLY'; mp.inputs[1].default_value=(1,1,.62); l.new(vec,mp.inputs[0]); vec=mp.outputs[0]
    tn=n.new('ShaderNodeAttribute'); tn.attribute_name='tone'
    vo=n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=scale; l.new(vec,vo.inputs['Vector']); ve=n.new('ShaderNodeTexVoronoi'); ve.feature='DISTANCE_TO_EDGE'; ve.inputs['Scale'].default_value=scale; l.new(vec,ve.inputs['Vector']); sp=n.new('ShaderNodeSeparateColor'); l.new(vo.outputs['Color'],sp.inputs[0])
    N=n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Normal'],N.inputs[0]); up=M_(n,l,'ADD',M_(n,l,'MULTIPLY',N.outputs[2],upk),M_(n,l,'MULTIPLY',M_(n,l,'MULTIPLY',N.outputs[0],N.outputs[1]),lr))                       # lighter on top faces, as painted
    t=M_(n,l,'ADD',M_(n,l,'ADD',M_(n,l,'MULTIPLY',sp.outputs[0],cells),M_(n,l,'MULTIPLY',noise(n,l,3.2,7),.40)),M_(n,l,'ADD',up,M_(n,l,'ADD',M_(n,l,'ADD',M_(n,l,'MULTIPLY',tn.outputs['Fac'],tk),M_(n,l,'MULTIPLY',M_(n,l,'SUBTRACT',cloud(n,l),.5),1.15)),base))); c=ramp(n,l,t,[(.12,cal(name,SK[0])),(.52,cal(name,SK[1])),(1.,cal(name,SK[2]))])
    v=M_(n,l,'MULTIPLY',sm(n,l,ve.outputs['Distance'],0,vein,1,0),veink); br=sm(n,l,noise(n,l,2.1,3),.36,.56); v=M_(n,l,'MULTIPLY',v,br); c=mixc(n,l,v,c,lin(VEIN))
    f=n.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.30; c=mixc(n,l,M_(n,l,'MULTIPLY',M_(n,l,'POWER',f.outputs['Facing'],3.0),.95),c,lin(RIM)); at_=n.new('ShaderNodeAttribute'); at_.attribute_name='deep'; c=mixc(n,l,M_(n,l,'MULTIPLY',at_.outputs['Fac'],.82),c,lin(DEEP)); l.new(c,I['Base Color']); l.new(c,I['Emission Color']); I['Emission Strength'].default_value=.30
    a1=n.new('ShaderNodeVectorMath'); a1.operation='SUBTRACT'; l.new(vo.outputs['Color'],a1.inputs[0]); a1.inputs[1].default_value=(.5,.5,.5); a2=n.new('ShaderNodeVectorMath'); a2.operation='SCALE'; a2.inputs['Scale'].default_value=facet; l.new(a1.outputs[0],a2.inputs[0]); a3=n.new('ShaderNodeVectorMath'); a3.operation='ADD'; l.new(a2.outputs[0],a3.inputs[0]); l.new(g.outputs['Normal'],a3.inputs[1]); a4=n.new('ShaderNodeVectorMath'); a4.operation='NORMALIZE'; l.new(a3.outputs[0],a4.inputs[0]); l.new(a4.outputs[0],I['Normal'])
    I['Roughness'].default_value=.24; I['Coat Weight'].default_value=.22; I['Coat Roughness'].default_value=.08; I['Subsurface Weight'].default_value=.15; I['Subsurface Radius'].default_value=(.1,.3,.6); I['Subsurface Scale'].default_value=.2; return m
def plain(name,c,rough,em=0.,coat=0.,weave=0.):
    m,n,l,I=mat(name); b=cal(name,c); cl=mixc(n,l,M_(n,l,'MULTIPLY',noise(n,l,2.4,6),.35),b,tuple(x*.72 for x in b)); l.new(cl,I['Base Color']); I['Roughness'].default_value=rough; I['Specular IOR Level'].default_value=.25; I['Coat Weight'].default_value=coat; l.new(cl,I['Emission Color']); I['Emission Strength'].default_value=em
    if weave: b_=n.new('ShaderNodeBump'); b_.inputs['Strength'].default_value=weave; b_.inputs['Distance'].default_value=.006; l.new(noise(n,l,120,2),b_.inputs['Height']); b2=n.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.35; b2.inputs['Distance'].default_value=.05; l.new(noise(n,l,1.9,3),b2.inputs['Height']); l.new(b_.outputs[0],b2.inputs['Normal']); l.new(b2.outputs[0],I['Normal'])
    return m
MT=dict(finger=ice('Finger_Ice',5.4,.024,.18,.85,.34,.16,.12),skin=ice('Skin_Ice',4.2,.016,.10,.45,.16,.10,.02),head=ice('Head_Ice',3.2,.012,.08,.45,.14,.10,-.03),hair=ice('Hair_Ice',3.0,.010,.10,.42,.16,.12,-.05,.20),edge=plain('Hair_Edge',(176,226,255),.2,.42),blue=plain('Shirt_Blue',(12,76,220),.75,.05,0,.3),white=plain('Cloth_White',(246,246,252),.75,.10,0,.25),stripe=plain('Stripe_Blue',(12,68,205),.75,.05,0,.2),boot=plain('Boot_White',(243,244,253),.46,.09,.12),bar=plain('Boot_Bar',(218,224,242),.5,.05),lace=plain('Boot_Lace',(240,242,253),.45,.04),eye=plain('Eye_White',(250,250,255),.25,.22,.4),rim=plain('Eye_Rim',(10,66,190),.4,.12),pupil=plain('Pupil',(4,28,104),.3,.1),brow=plain('Brow',(10,48,146),.42,.10,.2),mouth=plain('Mouth_Dark',(8,62,176),.5,.12),teeth=plain('Teeth',(248,248,255),.22,.16,.4),seam=plain('Seam_Blue',(8,48,160),.8),seamw=plain('Seam_White',(196,204,226),.8),glint=plain('Glint',(170,225,255),.2,.7))
if FIRE:
    def hot(name,scale,vein,k,tk=.7,base=.0):
        m=ice(name,scale,vein,.10,k,.55,.10,base,.1,tk); q=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs; q['Emission Strength'].default_value=.42; q['Roughness'].default_value=.42; q['Coat Weight'].default_value=.05; return m
    MT.update(skin=hot('Skin_Lava',4.8,.034,.85,.55,-.10),finger=hot('Finger_Lava',4.8,.030,.85,.5,.02),head=hot('Head_Lava',2.9,.018,.6,.5,-.10),hair=hot('Hair_Mass',2.6,.026,.8,.5,-.22),edge=plain('Hot_Edge',(255,214,78),.4,.6),rim=plain('Eye_Rim',(128,30,6),.4,.12),pupil=plain('Pupil',(46,14,8),.3,.1),brow=plain('Brow',(66,32,27),.42,.10,.2),mouth=plain('Mouth_Dark',(138,34,6),.5,.12),glint=plain('Glint',(255,220,170),.2,.7))
    m,n,l,I=mat('Flame'); at=lambda k:(lambda a:(setattr(a,'attribute_name',k),a.outputs['Fac'])[1])(n.new('ShaderNodeAttribute')); t,e,q=at('ft'),at('fe'),at('tone'); u=M_(n,l,'ADD',M_(n,l,'ADD',M_(n,l,'MULTIPLY',t,.42),M_(n,l,'MULTIPLY',M_(n,l,'POWER',e,2.4),.46)),M_(n,l,'ADD',q,M_(n,l,'MULTIPLY',M_(n,l,'SUBTRACT',cloud(n,l),.5),.55)))
    c=ramp(n,l,u,[(0.,lin((236,66,6))),(.30,lin((252,112,10))),(.58,lin((255,158,22))),(.86,lin((255,200,46))),(1.,lin((255,216,72)))]); c=mixc(n,l,M_(n,l,'MULTIPLY',sm(n,l,e,.86,.97),.85),c,lin((255,232,118))); mid=M_(n,l,'MULTIPLY',sm(n,l,M_(n,l,'ABSOLUTE',M_(n,l,'SUBTRACT',at('fs'),.12)),.0,.06,1,0),M_(n,l,'MULTIPLY',sm(n,l,t,.15,.35),.22)); c=mixc(n,l,mid,c,lin((255,214,84))); l.new(c,I['Base Color']); l.new(c,I['Emission Color']); I['Emission Strength'].default_value=.46; I['Roughness'].default_value=.45; MT['flame']=m
m=bpy.data.materials.new('Contour'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; n.clear(); g=n.new('ShaderNodeNewGeometry'); lp=n.new('ShaderNodeLightPath'); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin((198,238,255) if ICE else (255,206,70)),1); e.inputs[1].default_value=.95; t=n.new('ShaderNodeBsdfTransparent'); x=n.new('ShaderNodeMixShader'); f=M_(n,l,'MULTIPLY',M_(n,l,'SUBTRACT',1.,g.outputs['Backfacing']),lp.outputs['Is Camera Ray']); l.new(f,x.inputs[0]); l.new(t.outputs[0],x.inputs[1]); l.new(e.outputs[0],x.inputs[2]); o=n.new('ShaderNodeOutputMaterial'); l.new(x.outputs[0],o.inputs[0]); MT['contour']=m
m,n,l,I=mat('Iris'); g=n.new('ShaderNodeNewGeometry'); s_=n.new('ShaderNodeSeparateXYZ'); l.new(rest(n),s_.inputs[0]); c=ramp(n,l,sm(n,l,s_.outputs[2],(GR-338)*U,(GR-304)*U),[(0,lin((0,232,255))),(.45,lin((0,196,244))),(1,lin((0,104,210)))] if ICE else [(0,lin((255,186,20))),(.45,lin((255,132,8))),(1,lin((168,28,4)))]); l.new(c,I['Base Color']); l.new(c,I['Emission Color']); I['Emission Strength'].default_value=.35; I['Roughness'].default_value=.2; MT['iris']=m
# ---------- geometry tools
def obj(name,v,f,mt,smooth=True,mod=None):
    me=bpy.data.meshes.new(name); me.from_pydata([W(*p) for p in v],[],[tuple(int(i) for i in q) for q in f]); me.update(); me.materials.append(MT[mt]); smooth and me.shade_smooth(); o=bpy.data.objects.new(name,me); col.objects.link(o); return o
def mirror(fn): return [fn(1,'R'),fn(-1,'L')]                  # numbers are read on the left half of the front view = his right
def loft(sec,m=72,k=64,n=2.2,cap=True,off=0.,ang=None):
    """sec: (A front-view point, B front-view point, y front, y back) -> tube with exactly those outlines"""
    a=np.array([[*p,*q,yf,yb] for p,q,yf,yb in sec],'f8'); t=np.r_[0,np.cumsum(np.hypot(*(np.diff((a[:,:2]+a[:,2:4])/2,axis=0).T))+.5)]; t/=t[-1]; T=np.linspace(0,1,k); a=PchipInterpolator(t,a)(T); th=np.linspace(0,2*np.pi,m,endpoint=False) if ang is None else np.linspace(*ang,m); c,s=np.cos(th),np.sin(th); e=2/n; c=np.sign(c)*abs(c)**e; s=np.sign(s)*abs(s)**e
    A_,B_,y0,y1=a[:,:2],a[:,2:4],a[:,4],a[:,5]; C=(A_+B_)/2; H=(A_-B_)/2; L=np.linalg.norm(H,axis=1); H=H*(1+off/L)[:,None]; P=C[:,None]+H[:,None]*c[None,:,None]; y=((y0+y1)/2)[:,None]+((y1-y0)/2+off)[:,None]*s[None]; v=np.stack([P[...,0]-CX,y-CY,GR-P[...,1]],-1); i=np.arange(k*m).reshape(k,m)
    if ang is None: j=np.roll(i,-1,1); f=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4).tolist()
    else: f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4).tolist()
    if cap and ang is None: f+=[tuple(i[0][::-1]),tuple(i[-1])]
    return v.reshape(-1,3),f
flip=lambda v,sd:v*[sd,1,1]
def fixn(o): # consistent outward normals
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); return o
def add(o,kind,**k): m=o.modifiers.new(kind,kind); [setattr(m,a,b) for a,b in k.items()]; return m
def apply(o):
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def tube(name,P,r,mt,res=10,closed=False):
    P=np.array(P,'f8'); r=np.broadcast_to(r,len(P)); c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=U; c.bevel_resolution=res; c.use_fill_caps=True; s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=closed; s.use_smooth=True
    for q,p,q_ in zip(s.points,P,r): q.co=(*W(*p),1); q.radius=max(q_,.01)
    c.materials.append(MT[mt]); o=bpy.data.objects.new(name,c); col.objects.link(o); return o
def spl(P,n,closed=False): P=np.array(P,'f8'); P=np.r_[P,P[:1]] if closed else P; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return CubicSpline(t,P,bc_type='periodic' if closed else 'natural')(np.linspace(0,t[-1],n,endpoint=not closed))
import bmesh
from scipy.spatial import ConvexHull,cKDTree
def cutfaces(o,seed,tone,edge=.0066,minang=9.,keep=1.,merge=5.,deep=None):
    """flat cut faces: merge coplanar triangles, one tone per face, a thin pale chamfer along the sharp cuts"""
    rg=np.random.default_rng(seed); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); merge and bmesh.ops.dissolve_limit(b,angle_limit=math.radians(merge),verts=b.verts,edges=b.edges); b.normal_update()
    tl=b.faces.layers.float.new('tone'); bw=b.edges.layers.float.new('bevel_weight_edge'); dl=b.verts.layers.float.new('deep')
    for f in b.faces: f.smooth=False; f.material_index=0; f[tl]=float(tone(np.array(f.calc_center_median()),np.array(f.normal),rg))
    for v in b.verts: v[dl]=float(deep(np.array(v.co))) if deep else 0.
    for e in b.edges:
        a=math.degrees(e.calc_face_angle(0)) if len(e.link_faces)==2 else 0; e[bw]=0. if a<minang or rg.random()>keep else min(1.,.35+a/80)
    b.to_mesh(o.data); b.free(); o.data.materials.append(MT['edge']); add(o,'BEVEL',width=edge,segments=1,limit_method='WEIGHT',material=1); return o
skintone=lambda c,n,rg:.30+rg.uniform(-.26,.26)+.16*n[2]-.10*n[0]
def scatter(V,d,rg,first=()): # points of V at least d apart
    out=[np.asarray(p,'f8') for p in first]
    for q in V[rg.permutation(len(V))]:
        if not out or np.min(np.linalg.norm(np.array(out)-q,axis=1))>=d: out.append(q)
    return np.array(out)
def facets(name,P,T,lines,mt,seed,tone,near=None,blend=.5,n=5,edge=.006,deep=None):
    """P,T coarse triangles; lines = set of (i,j) coarse edges that are real cuts; near = mesh whose roundness is mixed in"""
    rg=np.random.default_rng(seed); P=np.asarray(P,'f8'); T=[tuple(int(i) for i in t) for t in T]; own={}
    for q,t in enumerate(T):
        for a in range(3): own.setdefault(tuple(sorted((t[a],t[(a+1)%3]))),[]).append(q)
    g=list(range(len(T)))
    def root(a):
        while g[a]!=a: a=g[a]
        return a
    for e,q in own.items():
        if len(q)==2 and e not in lines: g[root(q[0])]=root(q[1])
    gr={}; [gr.setdefault(root(q),[]).append(q) for q in range(len(T))]; tn=np.zeros(len(T))
    for q,m_ in gr.items():
        X=P[np.array([T[i] for i in m_])]; nn=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); ar=nn.sum(0); c=X.mean((0,1)); tn[m_]=tone(c*U,ar/max(np.linalg.norm(ar),1e-9),rg)
    ix={}; V=[]; F=[]; FT=[]; E={}
    def vid(p):
        k=tuple(np.round(p,3)); 
        if k not in ix: ix[k]=len(V); V.append(p)
        return ix[k]
    for q,(a,b,c) in enumerate(T):
        G={(i,j):vid((P[a]*(n-i-j)+P[b]*i+P[c]*j)/n) for i in range(n+1) for j in range(n+1-i)}
        for i in range(n):
            for j in range(n-i):
                F.append((G[i,j],G[i+1,j],G[i,j+1])); FT.append(tn[q])
                if i+j<n-1: F.append((G[i+1,j],G[i+1,j+1],G[i,j+1])); FT.append(tn[q])
        for (u,v),W0 in (((a,b),[G[i,0] for i in range(n+1)]),((b,c),[G[n-i,i] for i in range(n+1)]),((c,a),[G[0,n-i] for i in range(n+1)])):
            if tuple(sorted((u,v))) in lines:
                for x,y in zip(W0[:-1],W0[1:]): E[tuple(sorted((x,y)))]=1.
    V=np.array(V)
    if near is not None:
        from mathutils.bvhtree import BVHTree as BT_; t_=BT_.FromPolygons([tuple(p) for p in near[0]],near[1]); V=np.array([np.array(t_.find_nearest(Vector(p))[0])*blend+p*(1-blend) for p in V])
    o=obj(name,V,F,mt); fixn(o); me=o.data; dd=deep(V) if deep else np.zeros(len(V)); me.attributes.new('deep','FLOAT','POINT').data.foreach_set('value',np.asarray(dd,'f4')); FT=np.array(FT,'f4'); me.attributes.new('tone','FLOAT','FACE').data.foreach_set('value',FT)
    ks=[tuple(sorted(e.vertices)) for e in me.edges]; me.attributes.new('bevel_weight_edge','FLOAT','EDGE').data.foreach_set('value',[E.get(k,0.) for k in ks]); me.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',[k in E for k in ks]); me.materials.append(MT['edge']); add(o,'BEVEL',width=edge,segments=1,limit_method='WEIGHT',material=1); return o
def pick(T,keep,rg,P,minang=4.): # which coarse edges become cuts
    own={}; P=np.asarray(P); N=np.cross(P[T][:,1]-P[T][:,0],P[T][:,2]-P[T][:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    for q,t in enumerate(T):
        for a in range(3): own.setdefault(tuple(sorted((int(t[a]),int(t[(a+1)%3])))),[]).append(q)
    return {e for e,q in own.items() if len(q)==2 and rg.random()<keep and abs(N[q[0]]@N[q[1]])<math.cos(math.radians(minang))}
def cutloft(name,sec,mt,d,seed,sd=1,n=2.15,keep=.72,rows=70,m=72,blend=.55,edge=.0046):
    """a loft re-cut into irregular faces, outline kept"""
    rg=np.random.default_rng(seed); v,qf=loft(sec,m=m,k=rows,n=n,cap=False); G=v.reshape(rows,m,3); ids=[(i,j) for i in(0,rows-1) for j in range(0,m,m//9)]; P=[G[i] for i in ids]
    for q in rg.permutation(rows*m):
        i,j=divmod(int(q),m)
        if 4<i<rows-5 and np.min(np.linalg.norm(np.array(P)-G[i,j],axis=1))>=d: ids.append((i,j)); P.append(G[i,j])
    P=np.array(P); ids=np.array(ids); per=np.linalg.norm(G[rows//2]-np.roll(G[rows//2],1,0),axis=1).sum(); ln=np.linalg.norm(G[0].mean(0)-G[-1].mean(0)); uv=np.stack([ids[:,1]/m*per,ids[:,0]/rows*ln],1); N=len(P); UV=np.concatenate([uv+[k*per,0] for k in(-1,0,1)]); T=Delaunay(UV).simplices; c=UV[T].mean(1); T=T[(c[:,0]>=0)&(c[:,0]<per)]%N; T=np.array([t for t in T.tolist() if len(set(t))==3 and not(all(ids[t][:,0]==0) or all(ids[t][:,0]==rows-1))])
    L=pick(T,keep,rg,P); ce=[]; 
    for r0 in(0,rows-1): # closed ends
        e=[int(q) for q in sorted(np.flatnonzero(ids[:,0]==r0),key=lambda q:ids[q,1])]; ce+=[(e[0],e[k],e[k+1]) for k in range(1,len(e)-1)]
    return facets(name,flip(P,sd),T.tolist()+ce,L,mt,seed,skintone,(flip(v,sd),qf),blend,edge=edge)
def smoothloft(name,sec,mt,d,seed,sd=1,n=2.15,**k): v,f=loft(sec,n=n,m=160,k=150); return paint(soft(name,flip(v,sd),f,mt),dy=-9)
def hull(name,P,mt,seed,**k): # convex block from points
    P=np.asarray(P,'f8'); h=ConvexHull(P); u=np.unique(h.simplices); mp={a:b for b,a in enumerate(u)}; return cutfaces(obj(name,P[u],[[mp[a] for a in t] for t in h.simplices],mt,False),seed,k.pop('tone',skintone),**k)
# ---------- head: widths from the front view, depth from the side view
HR=np.array([(385,8,430),(383,26,424),(380,40,418),(374,53,412),(366,62,408),(355,69,405),(345,73,402),(335,75.5,402),(320,77,402),(300,77.5,398),(280,76,400),(260,66,417),(240,56,430),(220,44,436),(204,30,452),(196,16,466),(192,4,480)],'f8')[::-1]
hw,yf=[PchipInterpolator(HR[:,0],HR[:,i]) for i in(1,2)]; YC=516.
def face_y(x,py,off=0.):  # depth of the face under a front-view point
    x=np.asarray(x,'f8')-CX; w=hw(py); f=np.clip(1-(np.abs(x)/w)**2.0,0,1)**.5; return YC-(YC-yf(py))*f-CY-off-2.6*np.exp(-(x/4.5)**2-((np.asarray(py)-336)/4)**2)
py=np.linspace(192.2,384.9,150); th=np.linspace(0,2*np.pi,160,endpoint=False); v=[]
for q in py:
    w=float(hw(q)); d=YC-float(yf(q)); back=26*math.sin(math.pi*min(1,max(0,(q-192)/192)))**.6
    for a in th:
        x=w*math.cos(a)
        if math.sin(a)<0: v.append((x,float(face_y(x+CX,q)),GR-q))
        else: v.append((x,YC-CY+back*math.sin(a),GR-q))
rg=np.random.default_rng(5); v=np.array(v); half=v[v[:,0]>=0]
key=[(188,284),(188,304),(188,322),(188,333),(188,344),(188,379),(166,297),(150,286),(138,279),(162,266),(171,284),(120,345),(134,342),(118,336),(114.5,312),(115,290),(119,274),(126,356),(136,367),(152,375),(170,379.5),(176,340),(160,345),(150,344),(172,330),(120,322),(138,366)]
K=[(abs(x-CX),float(face_y(x,q)),GR-q) for x,q in key]; K=[(0 if a<1 else a,b,c_) for a,b,c_ in K]; H_=scatter(half,17,rg,K); H_=np.concatenate([H_,(H_*[-1,1,1])[H_[:,0]>0]]); h_=ConvexHull(H_); T_=h_.simplices; i=np.arange(150*160).reshape(150,160); j=np.roll(i,-1,1); L_=pick(T_,.5,rg,H_,3.); ns_=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4).tolist(); head=facets('Head',H_,T_,L_,'head',5,near=(v,np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4).tolist()),blend=.6,edge=.0048,tone=lambda c,n,rg:.36+rg.uniform(-.24,.24)+.15*n[2]-.10*n[0])
if FIRE:
    sys.path.insert(0,HERE); import sheet_paint; SHEET=sheet_paint.Sheet(HERE+'/../../art/turn/fire.jpg',sheet_paint.fire)
    m,n,l,I=mat('Painted'); a_=n.new('ShaderNodeAttribute'); a_.attribute_name='paint'; q_=n.new('ShaderNodeAttribute'); q_.attribute_name='warm'; c=mixc(n,l,q_.outputs['Fac'],a_.outputs['Color'],lin((255,206,60))); c=mixc(n,l,M_(n,l,'MULTIPLY',sm(n,l,cloud(n,l),.42,.62),.0),c,lin((255,150,20))); l.new(c,I['Base Color']); l.new(c,I['Emission Color']); I['Emission Strength'].default_value=.40; I['Roughness'].default_value=.55; I['Specular IOR Level'].default_value=.3
    for k_ in('skin','finger','head','hair','flame'): MT[k_]=m
def paint(o,N=None,warm=0.,dy=0.,pw=4.):
    me=o.data; q=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',q); q=q.reshape(-1,3)/U
    if N is None: nn=np.empty(len(q)*3); me.vertices.foreach_get('normal',nn); nn=nn.reshape(-1,3)
    else: nn=np.asarray(N,'f8')
    c=SHEET(q[:,0],q[:,1]+CY,GR-q[:,2],nn,dy,pw)**1.10*.84; c[:,0]=np.maximum(c[:,0],.70); c[:,1]=np.minimum(c[:,1],.74*c[:,0]); c[:,2]=np.minimum(c[:,2],.10); me.attributes.new('paint','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f4').ravel()); me.attributes.new('warm','FLOAT','POINT').data.foreach_set('value',np.full(len(q),warm,'f4')); return o
def soft(name,v,f,mt,tone=.3): o=fixn(obj(name,v,f,mt)); o.data.attributes.new('tone','FLOAT','FACE').data.foreach_set('value',np.full(len(o.data.polygons),tone,'f4')); return o
if FIRE: bpy.data.objects.remove(head); exec(compile(open(HERE+'/fire_head.py').read(),'fire_head.py','exec'))
# ---------- face pieces: the traced outlines laid on the face, each with its own thickness
def patch(name,poly,mt,lift,bulge=0.,holes=(),smoothn=0,step=1.,yfn=face_y,sd=1,rim=1.6):
    B=[np.array(poly,'f8')]+[np.array(h,'f8') for h in holes]; Q=[]
    for b in B: b=spl(b,smoothn,True) if smoothn else np.concatenate([np.linspace(b[i],b[(i+1)%len(b)],max(2,int(np.linalg.norm(b[(i+1)%len(b)]-b[i])/step)),endpoint=False) for i in range(len(b))]); Q.append(b)
    pa=[Path(b) for b in Q]; lo,hi=Q[0].min(0),Q[0].max(0); G=np.stack(np.meshgrid(np.arange(lo[0],hi[0],step),np.arange(lo[1],hi[1],step)),-1).reshape(-1,2); ins=lambda p:pa[0].contains_points(p)&~np.any([h.contains_points(p) for h in pa[1:]] or [np.zeros(len(p),bool)],0); allb=np.concatenate(Q)
    from scipy.spatial import cKDTree; tr=cKDTree(np.concatenate([np.linspace(b,np.roll(b,-1,0),4,endpoint=False).reshape(-1,2) for b in Q])); G=G[ins(G)]; G=G[tr.query(G)[0]>step*.55]; V=np.r_[allb,G]; F=Delaunay(V).simplices; F=F[ins(V[F].mean(1))]; dist=tr.query(V)[0]; dist[:len(allb)]=0; mx=max(dist.max(),1e-6)
    y=yfn(V[:,0],V[:,1])-lift-bulge*np.sqrt(np.clip(1-(1-np.clip(dist/mx,0,1))**2,0,1)); v=np.stack([(V[:,0]-CX)*sd,y,GR-V[:,1]],1); nb=0; F=F.tolist(); n0=len(v); ex=[]
    for b in Q: k=len(b); idx=np.arange(nb,nb+k); base=n0+len(ex); ex+=[(p[0],p[1]+lift+rim,p[2]) for p in v[idx]]; F+=[(idx[i],idx[(i+1)%k],base+(i+1)%k,base+i) for i in range(k)]; nb+=k
    return fixn(obj(name,np.r_[v,np.array(ex)],F,mt))
el=lambda cx,cy,rx,ry,n=90:[(cx+rx*math.cos(a),cy+ry*math.sin(a)) for a in np.linspace(0,2*np.pi,n,endpoint=False)]
def eye(sd,N):
    patch(f'Eye_Rim_{N}',[(133,295),(130.2,303),(129,314),(130.5,325),(134.4,334),(140,339.4),(152,340.6),(163,338.8),(169.8,333.4),(172,325),(170.5,316),(150,302)],'rim',.5,.3,smoothn=110,sd=sd); patch(f'Eye_White_{N}',[(135.5,297),(131.9,305),(130.6,315),(132,325),(136,333),(143,338.6),(153,340.2),(162.6,338.4),(169,333.2),(171.4,325),(170,316),(150,302)],'eye',1.1,1.2,smoothn=110,sd=sd)
    patch(f'Iris_{N}',el(155.3,319.5,12.2,17.2),'iris',2.4,.5,sd=sd); patch(f'Pupil_{N}',el(156,317.5,6.6,12.4),'pupil',3.1,.3,sd=sd,step=.7); patch(f'Glint_{N}',el(CX+sd*(162.5 if sd>0 else 144)-sd*CX if sd<0 else 162.,312.5,2.2,3.2,30) if sd>0 else el(145.,312.5,2.4,3.4,30),'glint',3.7,.2,sd=sd,step=.6)
    patch(f'Brow_{N}',[(121,296),(126.5,290.5),(133,286.8),(140,290.8),(160,304.5),(178.3,317),(175.5,322.3),(170,320.8),(150,309.5),(131,299.8)],'brow',4.6,2.0,sd=sd,rim=5)
SF=lambda P:[(x+4.25,y) for x,y in P]
def eye_fire(sd,N):
    patch(f'Eye_Rim_{N}',SF([(122,295),(119.3,305),(119.6,318),(123,329),(130,336.8),(140,340.4),(152,340.9),(162,338.4),(168.3,332),(169.9,323),(168,314),(145,300)]),'rim',.4,.1,smoothn=110,sd=sd,rim=.8); patch(f'Eye_White_{N}',SF([(125,297),(122,306),(122,317),(125,327),(131,334.5),(140,338.6),(152,339.1),(161,336.6),(166.6,331),(168,323),(166,315),(145,302)]),'eye',1.1,1.2,smoothn=110,sd=sd)
    patch(f'Iris_Ring_{N}',SF(el(149.5,317.5,13.2,18.6)),'rim',2.0,.3,sd=sd); patch(f'Iris_{N}',SF(el(149.5,317.5,12.1,17.5)),'iris',2.6,.4,sd=sd); patch(f'Pupil_{N}',SF(el(149.8,316.5,7.0,12.6)),'pupil',3.2,.3,sd=sd,step=.7)
    for k,(x,y,a,b) in enumerate(((141,312.5,2.4,1.9),(156.8,316.5,1.9,2.4))): patch(f'Glint_{k+1}_{N}',SF(el(x if sd>0 else 299-x,y if sd>0 else 629.5-y,a,b,26)),'glint',3.9,.2,sd=sd,step=.6)
    patch(f'Brow_{N}',SF([(114,291.5),(119.5,285.5),(126.5,281),(131,282.8),(145,293.2),(160,305.5),(169,312),(177,314.6),(175,319),(172,321.8),(165,319.8),(155,314),(140,306),(128,299.4),(120,296)]),'brow',2.4,1.5,sd=sd,rim=5)
def mouth_fire():
    lip=lambda up,lo:np.r_[spl(SF(up),70),spl(SF(lo),70)[1:-1]]
    patch('Mouth',lip([(135,344.2),(145,347.6),(160,350.6),(183.2,352),(206,350.6),(221,347.8),(231.4,344.6)],[(231.4,344.6),(227.5,353.5),(221,361.8),(212,367.8),(199,372),(183.2,373.2),(166.5,371.6),(154,366.4),(144.5,358.5),(135,344.2)]),'mouth',.4,.1,rim=.8)
    patch('Teeth_Upper',lip([(139.5,347.),(160,351.7),(183.2,353.1),(206,351.7),(226.6,347.2)],[(226.6,347.2),(220.5,358.4),(200,362.2),(183.2,363.1),(165,361.8),(146.4,357.2),(139.5,347.)]),'teeth',.9,1.2,rim=.8); patch('Teeth_Lower',lip([(147.4,358.4),(165,362.9),(183.2,364.2),(200,363.3),(219.4,359.5)],[(219.4,359.5),(210.5,366.7),(198,370.9),(183.2,372.1),(168,370.7),(156.5,366.4),(147.4,358.4)]),'teeth',.8,1.1,rim=.8)
if FIRE: mirror(eye_fire); mouth_fire()
else:
    mirror(eye)
    patch('Mouth',[(144.5,345.8),(154,348.5),(170,351),(188,352),(206,351),(222,348.8),(231,347),(229.5,354),(225,361.5),(216,368),(204,372.8),(188,374.6),(171,372.8),(159,368),(151.5,361),(147,353.5)],'mouth',.5,.2,smoothn=130)
    patch('Teeth_Upper',[(146.8,348.2),(158,350.8),(172,352.6),(188,353.2),(204,352.6),(218,351),(228.8,349.2),(226.5,355),(223.5,359.4),(206,362.4),(188,363.3),(170,362),(153.5,358),(149.5,353.5)],'teeth',1.2,1.6); patch('Teeth_Lower',[(153.2,358.8),(170,362.8),(188,364.1),(206,363.2),(222.8,360.3),(215.5,366.3),(203,370.8),(188,372.6),(172,371),(161,366.6)],'teeth',1.0,1.5)
if ICE: patch('Nose',[(188,333.2),(190.3,337.6),(197,340),(190.6,341.3),(188,343),(185.4,341.3),(179,340),(185.7,337.6)],'edge',.3,1.0,step=.6)
if ICE: ct=spl([(126,266),(118,276),(114,292),(115,312),(118,336),(122.5,352),(133,365),(150,374.5),(168,379.5),(187.5,381)],70); P=[(x-CX,float(face_y(x,p,.15)),GR-p) for x,p in ct]; tube('Face_Contour',P+[(-a,b,c_) for a,b,c_ in P[:-1][::-1]],.55,'edge')
# ---------- crystal hair: tip and root in space (front x, side x, y), half width, thickness
def gem(name,tip,root,w,th=.62,bend=0.,seed=0,roll=0.,rk=.5,pe=0):
    """a real cut crystal: long flat faces, a ridge that forks below the tip, bright cap faces, straight edges"""
    rg=np.random.default_rng(seed); j=lambda q:rg.uniform(-q,q); a=np.array([root[0],root[1]-CY,GR-root[2]],'f8'); b=np.array([tip[0],tip[1]-CY,GR-tip[2]],'f8'); T=b-a; L=np.linalg.norm(T); T/=L; mid=(a+b)/2; O=mid-np.array([0,38,505.]); O-=T*(O@T); O/=np.linalg.norm(O); X=np.cross(T,O); O,X=O*math.cos(roll)+X*math.sin(roll),X*math.cos(roll)-O*math.sin(roll); th=max(th,.62) if w!=17 or rk<.6 else .4; sym=abs(tip[0])<1; u=0 if sym else j(.22)
    J=[j(.05),j(.03),j(.03),j(.05)]; k0=rk if rk<.3 else max(rk*.76,.36)
    Q=[(1,0,0),(.60+J[0],u,1.),(.76+J[1],-.50,.22),(.75+J[2],.50,.20),(.10,-.40,.80*k0),(.08,.40,.80*k0),(.90,-.235,.05),(.90,.235,.05),(.61,-.80,.04),(.60,.80,.04),(.43,-.97,0),(.43,.97,0),(.25,-.94*max(k0,.6)-.06,0),(.25,.94*max(k0,.6)+.06,0),(.06,-.80*k0,0),(.06,.80*k0,0),(0,0,-.35),(.5,0,-.55),(.33,-.52,.66),(.32,.52,.64)]
    P=np.array([a+T*L*t+X*w*x+O*w*th*o for t,x,o in Q]); up=np.array([-.45,-.35,.83]); h=ConvexHull(P); E_={tuple(sorted((int(t[q]),int(t[(q+1)%3])))) for t in h.simplices for q in range(3)}; want=[(0,1),(1,2),(1,3),(1,18),(1,19),(18,4),(19,5),(1,4),(1,5),(2,6),(3,7),(18,10),(19,11)]; want=want[:9 if w>30 else 7]+[q for q in want[9 if w>30 else 7:] if rg.random()<.45]
    sil=[(0,6),(6,2),(2,8),(8,10),(10,12),(12,14),(0,7),(7,3),(3,9),(9,11),(11,13),(13,15),(6,8),(7,9)]; Ls={tuple(sorted(q)) for q in want+sil}&E_
    tone=lambda c,n,rg:(.20+rg.uniform(-.16,.16)+.40*max(0,float(n@up))**1.3+(.34 if ((np.asarray(c)/U-a)@T)/L>.66 and n@up>-.2 else 0))
    return facets(name,P,h.simplices,Ls,'hair',seed,tone,edge=.0066 if w>30 else .0052,n=4,deep=lambda V:np.clip(1-((V-a)@T)/L*1.75,0,1))
def pair(name,tip,root,w,seed,**k): mirror(lambda s,N:gem(f'{name}_{N}',(-s*tip[0],*tip[1:]),(-s*root[0],*root[1:]),w,seed=seed+(s<0)*50,**k))
if ICE:
    gem('Crystal_Center_Front',(0,472,161),(0,394,298),37,.70,.04,1,rk=.05); gem('Crystal_Center_Top',(-.5,541,137),(0,446,262),40,.8,.06,2); gem('Crystal_Center_Back',(0,583,182),(0,512,352),42,.66,.08,3,rk=.5)
    pair('Crystal_Front',(62,456,218),(17,396,291),23,10,th=.45,rk=.1,pe=1.6); pair('Crystal_Upper',(59.5,486,170),(34,410,276),31,11,th=.48,bend=.0,pe=1.6); pair('Crystal_Upper_Back',(60,585,170),(26,500,276),33,12,th=.5,bend=.02,pe=1.7); pair('Crystal_Upper_Small',(78,522,193),(48,476,262),19,13,th=.45,bend=0,pe=1.5)
    pair('Crystal_Side_Big',(109.5,546,203),(60,464,286),38,14,th=.42,bend=-.01,pe=1.6); pair('Crystal_Back_Big',(106,605,206),(44,520,292),38,15,th=.45,bend=0,pe=1.6); pair('Crystal_Side',(125,546,264),(66,466,310),29,16,th=.40,bend=-.02,pe=1.5); pair('Crystal_Back_Side',(122,608,263),(52,526,314),30,17,th=.42,bend=-.01,pe=1.55); pair('Crystal_Back_Mid',(94,594,281),(60,512,326),28,18,th=.5,bend=.02,pe=1.7)
    pair('Ear',(97,517,309),(76,484,352),16,40,th=.5); pair('Crystal_Ear',(112,540,318),(72,472,342),17,19,th=.42,bend=-.03,pe=1.5); pair('Crystal_Back_Ear',(110,598,318),(52,524,346),24,20,th=.42,bend=-.02,pe=1.5); pair('Crystal_Low_Side',(90,558,333),(58,494,350),21,21,th=.45,bend=-.02,pe=1.5); pair('Crystal_Low_Back',(51,592,289),(5,540,362),32,22,th=.6,bend=.06,pe=1.8,rk=.15)
    pair('Crystal_Neck',(83,564,357),(44,502,364),19,23,th=.42,bend=-.03,pe=1.5); pair('Crystal_Neck_Side',(57,527,373),(36,480,369),14,24,th=.42,bend=-.02,pe=1.5); pair('Crystal_Neck_Back',(47,574,361),(4,526,379),19,25,th=.5,rk=.2)
    pair('Crystal_Fill_Front',(38,470,178),(12,402,284),19,30); pair('Crystal_Fill_Back',(100,606,240),(40,540,310),22,33); pair('Crystal_Fill_Low',(102,566,298),(66,490,336),18,34)
if FIRE: exec(compile(open(HERE+'/fire_hair.py').read(),'fire_hair.py','exec'))
# ---------- neck, arms, legs
(cutloft if ICE else smoothloft)('Neck',[((161.5,374),(213.5,374),454,498),((161.5,408),(213.5,408),453,499)],'skin',14,3)
ARM=[((92,446),(120,474),463,506),((82,458),(116,482),464,507),((72,472),(109,492),462,507),((61.5,486),(106,502),459,508),((54,500),(102,515),460,508),((48,514),(92,525),461,505),((47,524),(82,534),463,500),((53,531),(77,538),468,494)]
LEG=[((114,596),(176,596),446,510),((115,625),(170,632),447,508),((114,640),(165,641),451,507),((116.5,650),(159,656),455,508),((110,661),(157.5,664),461,512),((103,677),(159,679),463,522),((101.5,690),(160,692),464,523.5),((102.5,706),(155.5,706),468,522),((103,721),(148.5,721),471,521),((104,736),(144.5,741),474,520),((106,758),(142,758),476,519)]
for nm,s_ in(('Arm',ARM),('Leg',LEG)): mirror(lambda sd,N:(cutloft if ICE else smoothloft)(f'{nm}_{N}',s_,'skin',17 if nm=='Arm' else 19,7 if nm=='Arm' else 11,sd))
# ---------- shirt
def dense(o,vox,it): add(o,'REMESH',mode='VOXEL',voxel_size=vox); q=add(o,'SMOOTH'); q.iterations=it; q.factor=.5; apply(o); o.data.shade_smooth(); return o
def join(os_,name): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active=os_[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=name; return o
TOR=[(391,30,456,496),(394,38,450,500),(398,50,445,505),(404,61.5,440,509),(416,64,435,513),(430,61.5,429,516),(450,57.5,424,516.5),(470,54.5,421,514),(490,53.5,419,511),(505,54.5,418,509),(516,57,418,508),(525,58,418,508.5),(532,60.5,417.4,510.6)]
tor=[((CX-w,p),(CX+w,p),a,b) for p,w,a,b in TOR]; body=fixn(obj('Shirt',*loft(tor,n=2.45,k=110),'blue'))
SLV=[((139,398),(142,462),452,508),((125,404),(135,468),451,512),((112,413.5),(133,472),451,515),((99,428.5),(129.5,476.5),451.5,516),((88,443.5),(126.5,480.5),454,515.5),((81,453.5),(121,484),456,514.5)]
sl=mirror(lambda sd,N:fixn(obj('sl'+N,flip(loft(SLV,n=2.2)[0],sd),loft(SLV,n=2.2)[1],'blue'))); shirt=dense(join([body]+sl,'Shirt'),.016,5)
def drape(o,amp,hem=0.):
    q=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',q); q=q.reshape(-1,3); nn=np.empty(len(q)*3); o.data.vertices.foreach_get('normal',nn); nn=nn.reshape(-1,3); x,y,z=q.T/U; p=GR-z; low=np.clip((p-455)/70,0,1); pit=np.exp(-((np.abs(x)-52)/16)**2-((p-478)/22)**2); f=low*np.sin(x*.19+np.sin(p*.05)*1.3+y*.1)*.9+pit*np.sin((np.abs(x)*.75+p)*.42)*1.3+.5*low*np.sin(p*.23+x*.07); f*=np.clip((np.abs(x)-24)/14,.12,1); q+=nn*(f*amp*U)[:,None]; q[:,2]-=hem*np.clip((p-500)/35,0,1)*(1-(x/66)**2)*U; o.data.vertices.foreach_set('co',q.ravel()); o.data.update()
drape(shirt,1.,3.2)
mirror(lambda sd,N:fixn(obj(f'Cuff_White_{N}',flip(loft([((90.2,440.7),(127.6,478.3),453.4,515.6),((83.2,450.2),(122.8,482.6),455.4,514.8)],k=8,n=2.2,off=1.9)[0],sd),loft([((90.2,440.7),(127.6,478.3),453.4,515.6),((83.2,450.2),(122.8,482.6),455.4,514.8)],k=8,n=2.2,off=1.9)[1],'white')))
fixn(obj('Shirt_Hem',*loft([((CX-61.8,531.5),(CX+61.8,531.5),416.8,511),((CX-65.2,538),(CX+65.2,538),416.6,513),((CX-65.8,543),(CX+65.8,543),416.8,513.4),((CX-64,543.6),(CX+64,543.6),418.5,512)],k=14,n=2.45,off=.8),'blue')); drape(bpy.data.objects['Shirt_Hem'],.6,3.2); tube('Shirt_Hem_Seam',[(p[0],p[1],p[2]-3.2*.9*(1-(p[0]/66)**2)) for p in loft([((CX-61.8,531),(CX+61.8,531),416.8,511),((CX-61.9,531.2),(CX+61.9,531.2),416.8,511)],k=2,n=2.45,off=.9,m=120)[0][:120]],.5,'seam',closed=True)
from mathutils.bvhtree import BVHTree
def ray(o,origin,d,ev=False): b=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get()); return b
bvh=ray(shirt,0,0)
def shirt_y(x,p):
    r=[]
    for a,b in zip(np.atleast_1d(x),np.atleast_1d(p)): h=bvh.ray_cast(Vector(((a-CX)*U,-5,(GR-b)*U)),Vector((0,1,0))); r.append(h[0].y/U if h[0] else -40)
    return np.array(r)
if ICE: patch('Number_1',[(163,437.5),(173.5,431),(180,431),(180,473.5),(184.3,473.5),(184.3,483),(165,483),(165,473.5),(169.3,473.5),(169.3,444),(163,446)],'white',.7,0,yfn=shirt_y); patch('Number_0',[(189,438.5),(197,431),(214,431),(222,438.5),(222,475.5),(214,483),(197.5,483),(189,475.5)],'white',.7,0,holes=[[(202,440.5),(209.5,440.5),(211.8,443),(211.8,470),(209.5,472.8),(202,472.8),(199.8,470),(199.8,443)]],yfn=shirt_y)
else: patch('Number_7',[(169.5,431),(211.5,431),(211.5,442),(196,484),(181.5,484),(195.5,444.5),(181,444.5),(181,452.5),(169.5,452.5)],'white',.7,0,yfn=shirt_y)
for sd,N in((1,'R'),(-1,'L')):
    for face,(oy,dy) in dict(Front=(-5,1),Back=(5,-1)).items():
        q=spl([(125,402),(129.5,418),(133,438),(134.4,454)],40); P=[]
        for x,p in q:
            h=bvh.ray_cast(Vector((sd*(x-CX)*U,oy,(GR-p)*U)),Vector((0,dy,0)))
            if h[0]: P.append((sd*(x-CX),h[0].y/U-dy*.05,GR-p))
        tube(f'Sleeve_Seam_{face}_{N}',P,.55,'seam')
# collar: a flat band, V in front, round at the back
def band(name,C,Wd,th,mt): # C(t) centre points, Wd(t) half-width vectors
    C,Wd=np.array(C),np.array(Wd); n=len(C); T=np.roll(C,-1,0)-np.roll(C,1,0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.cross(T,Wd); N/=np.linalg.norm(N,axis=1)[:,None]; v=[]; K=[(math.copysign(abs(math.cos(a))**.6,math.cos(a)),math.copysign(abs(math.sin(a))**.8,math.sin(a))) for a in np.linspace(0,2*np.pi,20,endpoint=False)]
    for c,w,q in zip(C,Wd,N): v+=[c+w*x+q*th*y for x,y in K]
    i=np.arange(n*20).reshape(n,20); return fixn(obj(name,v,np.stack([i,np.roll(i,-1,0),np.roll(np.roll(i,-1,0),-1,1),np.roll(i,-1,1)],-1).reshape(-1,4),mt))
half=[(188,410,437.5),(178,406,440),(166,400.5,445),(157,394,452),(154.6,389.8,462),(156.5,388.2,476),(163,389.5,490),(174,392.5,499),(187.5,394,502.5)]; c1=spl([(x-CX,y-CY,GR-p) for x,p,y in half],70); C=np.r_[c1,(c1*[-1,1,1])[1:-1][::-1]]; t=np.r_[np.linspace(0,1,70),np.linspace(1,0,70)[1:-1]]; Wd=np.stack([np.zeros(len(C)),-1.6-1.2*(1-t),5.4*np.ones(len(C))],1); r_=C*[1,1,0]; Wd[:,:2]+=-r_[:,:2]/np.maximum(np.linalg.norm(r_,axis=1),1)[:,None]*np.where(t<.25,.0,2.6)[:,None]; band('Collar',C,Wd,1.7,'white')
# ---------- shorts, stripes
SH=[((125,540.5),(191.5,540.5),426,507),((122.2,546),(191.5,546),423,510),((117,564),(191,564),424,515),((111,583),(190,581),427.5,518),((106.3,600),(185,602),429.5,520.5),((102.2,616),(182,622),431,522),((101.6,619.5),(181.5,631.5),432,522.3)]
legs=mirror(lambda sd,N:fixn(obj('sh'+N,flip(loft(SH,n=2.7,k=80)[0],sd),loft(SH,n=2.7,k=80)[1],'white'))); shorts=dense(join(legs,'Shorts'),.016,5)
for q,(a0,a1) in enumerate(((-.74,-.52),(-.30,-.06))): mirror(lambda sd,N:(lambda o:(add(o,'SOLIDIFY',thickness=.008,offset=0),o)[1])(fixn(obj(f'Stripe_{q+1}_{N}',flip(loft(SH[:-1]+[((101.7,619),(181.6,631),432,522.2)],n=2.7,k=80,m=14,off=.75,ang=(a0,a1),cap=False)[0],sd),loft(SH,n=2.7,k=80,m=14,off=.75,ang=(a0,a1),cap=False)[1],'stripe'))))
hem=loft([((103,611),(182.5,618.5),431,521.6),((102.9,611.3),(182.4,618.8),431,521.6)],k=2,m=120,n=2.7,off=.5)[0][:120]; mirror(lambda sd,N:tube(f'Shorts_Seam_{N}',flip(hem,sd),.42,'seamw',closed=True))
def hand(sd,N): # a closed fist: solid palm, four folded fingers side by side, thumb locked across them
    def sweep(nm,K,ra,rb,n=13,box=.62,end=.10,start=.10,seed=0,m=8):
        if FIRE: n,m=44,28 # K: (x, sheet y, side y); ra radius along the path plane, rb across the fingers
        c=spl([(x-CX,y-CY,GR-p) for x,p,y in K],n); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; t=np.linspace(0,1,n); f=np.sqrt(np.clip(1-np.clip((start-t)/start,0,1)**2,.30 if ICE else .004,1))*np.sqrt(np.clip(1-np.clip((t-1+end)/end,0,1)**2,.30 if ICE else .004,1)); a_=np.arange(m)*2*np.pi/m+np.pi/m; q1=np.sign(np.cos(a_))*abs(np.cos(a_))**box; q2=np.sign(np.sin(a_))*abs(np.sin(a_))**box; V=[]; ref=np.array(nm[1],'f8')
        A_=np.interp(t,np.linspace(0,1,len(ra)),ra); B_=np.interp(t,np.linspace(0,1,len(rb)),rb)
        for p,q,a,b,k in zip(c,T,A_,B_,f): e1=ref-q*(q@ref); e1/=np.linalg.norm(e1); e2=np.cross(q,e1); V+=list(p+k*(e1*(b*q1)[:,None]+e2*(a*q2)[:,None]))
        i=np.arange(n*m).reshape(n,m); j_=np.roll(i,-1,1); return (cutfaces if ICE else (lambda o,*a,**k:(fixn(o),o.data.shade_smooth(),paint(o,dy=-9),o)[3]))(obj(nm[0],flip(np.array(V),sd),np.stack([i[:-1],j_[:-1],j_[1:],i[1:]],-1).reshape(-1,4).tolist()+[tuple(i[0]),tuple(i[-1])],'finger',False),seed,lambda c,n,rg:.27+rg.uniform(-.2,.2)+.20*n[2]-.12*n[0],edge=.0042,minang=24,keep=.62,merge=9)
    (cutloft if ICE else smoothloft)(f'Palm_{N}',[((46,521),(84,534),460,502),((37,530),(86,545),452,505),((33,541),(85,556),449,506),((36,551),(82,565),449.5,505),((42,560),(77,571),451,503),((48,567),(70,575),453,500)],'skin',17,21,sd,n=2.9,keep=.7)
    for k,(y,g,dz) in enumerate(((455.2,1.,0),(469.4,1.05,2.4),(483.2,1.,1.4),(496.,.90,-2.6))): # knuckle, first joint, second joint, tip pressed into the palm
        K=[(43,540+dz,y),(37.5,549+dz,y),(35.5,562+dz,y),(38.5,575+dz,y),(49,581+dz,y),(62,580+dz,y),(71,573+dz,y),(72.5,562+dz,y),(66,556+dz,y)]
        sweep((f'Finger_{k+1}_{N}',(0,1.,0)),K,[9.5*g,10.8*g,9.3*g,10.2*g,9.4*g,9.8*g,9.*g,8.*g,7.*g],[6.5*g,7.5*g,7.0*g,7.4*g,7.0*g,7.3*g,7.0*g,6.6*g,6*g],seed=70+k)
    sweep((f'Thumb_{N}',(0,1.,.15)),[(76,532,464),(79.5,545,453),(77,556,446),(66,565,443),(51,566.5,443.5),(43,564,445)],[9.5,11.2,10,8.8,9.4,7.8],[8,8.8,7.8,6.8,7.0,5.8],box=.75,end=.14,n=9,seed=81)
    # the thumb nail and the crease lines that separate the joints
    for k,(x,p) in enumerate(((66,565),)): pass
mirror(hand)
# ---------- hands and boots: the sculpted parts, fitted to the measured boxes
def take(names,box,rot=0.,mt=None):
    with bpy.data.libraries.load('/dev/null') if False else open('/dev/null') as _: pass
    O=[bpy.data.objects[k] for k in names if k in bpy.data.objects]; V=[]
    for o in O: q=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',q); V.append(q.reshape(-1,3)@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation))
    c,s=math.cos(rot),math.sin(rot); V=[v@np.array([[c,s,0],[-s,c,0],[0,0,1]]) for v in V]; lo=np.min([v.min(0) for v in V],0); hi=np.max([v.max(0) for v in V],0); a,b=np.array(box,'f8').T*U
    for o,v in zip(O,V):
        v=(v-lo)/(hi-lo)*(b-a)+a; o.parent=None; o.matrix_world.identity(); [o.modifiers.remove(m) for m in list(o.modifiers)]; o.data.vertices.foreach_set('co',v.ravel()); o.data.update(); o.vertex_groups.clear(); o.animation_data_clear(); [c_.objects.unlink(o) for c_ in list(o.users_collection)]; col.objects.link(o)
        if mt: k=next(v_ for p,v_ in mt.items() if o.name.startswith(p)); o.data.materials.clear(); o.data.materials.append(MT[k]); o.data.shade_smooth()
keep=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=HERE+'/../ice.glb'); new=[o for o in bpy.data.objects if o not in keep]; arm=next(o for o in new if o.type=='ARMATURE'); [setattr(t,'mute',True) for t in arm.animation_data.nla_tracks]; act=bpy.data.actions['Neutral']; arm.animation_data.action=act; arm.animation_data.action_slot=act.slots[0]; sc.frame_set(1); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
want=[o for o in new if o.type=='MESH' and o.name.startswith('Boot')]
for o in want: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); o.modifiers.clear(); w_=o.matrix_world.copy(); o.data=me; o.parent=None; o.matrix_world=w_
[bpy.data.objects.remove(o) for o in new if o not in want]; bpy.context.view_layer.update()
BT={'Boot_Upper':'boot','Boot_Sole':'boot','Boot_Studs':'bar','Boot_Laces':'lace','Boot_Bars':'bar'}
for sd,N in((1,'R'),(-1,'L')):
    bx=lambda a,b:sorted((sd*(a-CX),sd*(b-CX))); take([f'{k}_{N}' for k in BT],[bx(58.5,152.5),(400.5-CY,539-CY),(0,86)],sd*math.radians(-13),BT)
bpy.context.view_layer.update()
for sd,N in((1,'R'),(-1,'L')):
    th_=np.linspace(0,2*np.pi,60,endpoint=False); tube(f'Boot_Collar_{N}',[(sd*(124-CX+1.5+16*math.cos(a)),508-CY+21*math.sin(a),GR-(752+4.5*math.cos(2*a)*1.+(-3 if math.sin(a)>0 else 0)*abs(math.sin(a)))) for a in th_],4.4,'boot',16,True)
    b_=BVHTree.FromObject(bpy.data.objects[f'Boot_Upper_{N}'],bpy.context.evaluated_depsgraph_get())
    for q,L_ in enumerate(([(527,764),(519,771),(511,783),(506,795)],[(446,776),(466,768),(486,762),(497,776),(503,794)],[(437,772),(446,780),(452,795)])):
        for side in(1,-1):
            O=[]
            for y,p in spl(L_,26):
                h=b_.ray_cast(Vector((sd*(105.5-CX)*U-side*sd*3,(y-CY)*U,(GR-p)*U)),Vector((side*sd,0,0)))
                if h[0]: O.append((h[0].x/U-side*sd*.05,y-CY,GR-p))
            if len(O)>3: tube(f'Boot_Seam_{q}_{"ab"[side<0]}_{N}',O,.42,'bar',4)
bpy.ops.object.select_all(action='DESELECT'); cv=[o for o in col.objects if o.type=='CURVE']; [o.select_set(True) for o in cv]; bpy.context.view_layer.objects.active=cv[0]; bpy.ops.object.convert(target='MESH')
for o in col.objects:
    q=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',q); M=np.array(o.matrix_world); o.data.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',(q.reshape(-1,3)@M[:3,:3].T+M[:3,3]).astype('f4').ravel())
def contour(o,t): 
    o.data.materials.append(MT['contour']); q=add(o,'SOLIDIFY',thickness=t,offset=1,use_flip_normals=True,use_rim=False,material_offset=len(o.data.materials)-1); return q
for o in list(col.objects):
    if FIRE and o.name in('Head','Hair_Mass'): pass
    elif FIRE and o.name.startswith(('Finger','Thumb')): contour(o,.007)
    elif o.name.startswith('Flame'): pass
    elif o.name.startswith(('Crystal','Ear')): contour(o,.0165)
    elif o.type=='MESH' and o.name.split('_')[0] in('Arm','Leg','Palm','Head','Finger','Thumb','Neck'): contour(o,.0095)
# ---------- studios
def area(loc,at,size,p,c): d=bpy.data.lights.new('L','AREA'); d.size=size; d.energy=p; d.color=c; o=bpy.data.objects.new('L',d); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=A.spp; c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.max_bounces=6; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False; r.use_persistent_data=True; sc.view_settings.view_transform='Standard'; cam=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',cam); sc.collection.objects.link(co); sc.camera=co
if A.blend: bpy.ops.wm.save_as_mainfile(filepath=A.blend,compress=True)
print('PIECES',len(col.objects))
if A.views: # the same flat light and scale as the sheet: 1 sheet pixel = h/700 pixels
    bg.inputs[0].default_value=(*lin((205,206,208)),1); bg.inputs[1].default_value=.62; cam.type='ORTHO'; cam.ortho_scale=7.; r.resolution_x,r.resolution_y=int(A.h*.52),A.h; key=bpy.data.objects.new('R',None); sc.collection.objects.link(key); L=[area((-4,-9,9),(0,0,3.6),5,620,(1,1,1)),area((5,-8,5),(0,0,3),6,200,(.9,.95,1))]; [setattr(q,'parent',key) for q in L]; r.film_transparent=True
    for nm,az in(('front',0),('side',90),('back',180),('side2',270),('top',None)):
        if A.only and nm not in A.only.split(','): continue
        if az is None: e=math.radians(80); co.location=(0,-20*math.cos(e),3.3+20*math.sin(e)); co.rotation_euler=(math.pi/2-e,0,0); key.rotation_euler=(0,0,0)
        else: q=math.radians(az); p=(math.sin(q)*20,-math.cos(q)*20,3.42); yo={0:0,90:.27,180:0,270:.27}[az]; co.location=(p[0],p[1]+(yo if az in(90,270) else 0),3.42); co.rotation_euler=(math.pi/2,0,q); key.rotation_euler=(0,0,q)
        r.filepath=f'{A.out}/v_{nm}.png'; bpy.ops.render.render(write_still=True)

if A.beauty:
    bg.inputs[0].default_value=(.0025,.009,.045,1); bg.inputs[1].default_value=1; r.film_transparent=False; cam.type='PERSP'; r.resolution_x,r.resolution_y=int(A.h*.8),A.h; cam.sensor_fit='VERTICAL'; cam.angle=.50; az=-.42; co.location=(math.sin(az)*15.2,-math.cos(az)*15.2,2.5); co.rotation_euler=(Vector((0,.1,3.35))-co.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=90); fl=bpy.context.object; fl.name='Floor'; m,n,l,I=mat('Floor'); I['Base Color'].default_value=(.004,.016,.075,1); I['Roughness'].default_value=.22; fl.data.materials.append(m); t=n.new('ShaderNodeTexCoord'); q=n.new('ShaderNodeVectorMath'); q.operation='LENGTH'; l.new(t.outputs['Object'],q.inputs[0]); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(.0025,.009,.045,1); x=n.new('ShaderNodeMixShader'); l.new(sm(n,l,q.outputs['Value'],3,10),x.inputs[0]); l.new(next(k for k in n if k.type=='BSDF_PRINCIPLED').outputs[0],x.inputs[1]); l.new(e.outputs[0],x.inputs[2]); l.new(x.outputs[0],next(k for k in n if k.type=='OUTPUT_MATERIAL').inputs[0])
    bpy.ops.mesh.primitive_torus_add(major_radius=2.3,minor_radius=.024,major_segments=256,location=(0,0,.02)); m,n,l,I=mat('Ring'); I['Emission Color'].default_value=(.12,.52,1,1); I['Emission Strength'].default_value=3; bpy.context.object.data.materials.append(m)
    area((-5,-9,8.5),(0,0,3.6),4.5,430,(1,.99,.97)); area((6,-8,4),(0,0,3),5,120,(.8,.9,1)); area((5,5,6.5),(0,0,4),2.5,420,(.45,.72,1)); area((-5.5,4.5,5),(0,0,3.6),2.5,420,(.45,.72,1)); area((0,2,10),(0,0,4),3,90,(.8,.92,1))
    for q in bpy.data.materials:
        if q.name=='Contour': next(k for k in q.node_tree.nodes if k.type=='EMISSION').inputs[1].default_value=.5
    r.filepath=A.out+'/ice_beauty_raw.png'; bpy.ops.render.render(write_still=True)
