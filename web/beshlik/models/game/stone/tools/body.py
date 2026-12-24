"""light body of Stone: clean quads that follow the original surface, extra loops at the joints. body.py -> body.pkl"""
import pickle,sys,numpy as np,bpy,bmesh; from scipy.spatial import cKDTree; from scipy import ndimage as nd
S=sys.argv[1]; HULL=sys.argv[2]; P=pickle.load(open(S+'orig.pkl','rb'))['P']; unit=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
SIDE=lambda *k:{s:[f'{q}_{s}' for q in k] for s in'RL'}
R=dict(shirt=['Shirt','Collar','Number','Number_Back'],shorts=['Shorts','Stripe_R','Stripe_L'],head=[k for k in P if k.split('_')[0] in('Head','Crown','Brow','BrowSkin','Eye','Iris','Lash','Lid','LidLine','LidLow','Lip','Mouth','Tongue')])
for g,q in(('arm',('Arm','Sleeve','Cuff','Palm')),('leg',('Leg',)),('boot',('Boot',))):
    for s in'RL': R[g+s]=SIDE(*q)[s]
NQ=dict(shirt=1650,shorts=1150,arm=2000,leg=700,boot=1500,head=2500)
J=dict(sh=(-.76,.29,3.78),el=(-1.39,.31,3.05),wr=(-1.48,.12,2.36),hip=(-.62,-.05,2.44),kn=(-.64,-.01,1.37),an=(-.72,.03,.71)); J={k:np.array(v) for k,v in J.items()}
import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
bpy.ops.wm.read_factory_settings(use_empty=True)
def welded(k):
    if k=='head': V,N,T=pickle.load(open(HULL,'rb'))['parts']['head']; return np.asarray(V,float)*.01,np.asarray(T)          # the same solid, before the face was cut into pieces
    V=np.concatenate([P[a]['v'] for a in R[k]]); o=np.cumsum([0]+[len(P[a]['v']) for a in R[k]]); T=np.concatenate([P[a]['t']+b for a,b in zip(R[k],o)]); u,i=np.unique(np.round(V,5),axis=0,return_inverse=True); T=i.ravel()[T]; return u,T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,2]!=T[:,0])]
def loops(g):
    if g=='arm': e=unit(unit(J['el']-J['sh'])+unit(J['wr']-J['el'])); u=unit(J['el']-J['sh']); w=np.array([0,0,1.]); return [(J['el']+e*d,e) for d in(-.13,0,.13)]+[(J['sh']+u*d,u) for d in(.12,.26)]+[(J['wr'],w)]
    if g=='leg': return [(J['kn']+np.array([0,0,d]),np.array([0,0,1.])) for d in(-.15,0,.15)]
    if g=='shorts': return [(np.array([0,0,z]),np.array([0,0,1.])) for z in(2.32,2.44,2.56)]
    if g=='shirt': return [(np.array([0,0,z]),np.array([0,0,1.])) for z in(3.0,3.28)]
    return []
def light(k):
    g=k if k in NQ else k[:-1]; u,T=welded(k); me=bpy.data.meshes.new(k); me.from_pydata(u.tolist(),[],T.tolist()); ob=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; [o.select_set(o==ob) for o in bpy.data.objects]
    if g in('head','shirt','shorts'): me.remesh_voxel_size=.009 if g=='head' else .014; bpy.ops.object.voxel_remesh()
    m=ob.modifiers.new('d','DECIMATE'); n=sum(len(f.vertices)-2 for f in ob.data.polygons); m.ratio=min(1,60000/n); bpy.ops.object.modifier_apply(modifier='d'); r=bpy.ops.object.quadriflow_remesh(target_faces=NQ[g],use_mesh_symmetry=False,use_preserve_sharp=False,seed=1); me=ob.data; assert len(me.polygons)<NQ[g]*2,(k,len(me.polygons))
    hi=trimesh.Trimesh(u,T,process=False); prox=RM(hi); pts,fi=trimesh.sample.sample_surface(hi,400000,seed=1); tr=cKDTree(pts); fn=hi.face_normals[fi]
    v=np.array([q.co for q in me.vertices]); E=np.array([e.vertices for e in me.edges]); F=[list(f.vertices) for f in me.polygons]; deg=np.bincount(E.ravel(),minlength=len(v))[:,None]
    def norm(v): f=np.array([(q+q[:1])[:4] for q in F]); n=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,3]]-v[f[:,1]]); o=np.zeros_like(v); [np.add.at(o,f[:,i],n) for i in range(4)]; return unit(o)
    def snap(v,n): # nearest original point that faces the same way
        d,i=tr.query(v,k=24,workers=-1); ok=(fn[i]*n[:,None]).sum(-1)>.25; j=np.where(ok.any(1),ok.argmax(1),0); return pts[i[np.arange(len(v)),j]]
    for it in range(6):
        a=np.zeros_like(v); np.add.at(a,E[:,0],v[E[:,1]]); np.add.at(a,E[:,1],v[E[:,0]]); a/=deg; n=norm(v); dv=a-v; dv-=n*(dv*n).sum(1)[:,None]*(.75 if g!='boot' else 1.); v=v+dv*.4; v=snap(v,n)*.92+v*.08 if it<5 else snap(v,n)
    if g=='head': # out to the brows, lids and lips that lie on the face
        H=R['head']; o=np.cumsum([0]+[len(P[a]['v']) for a in H]); r=RM(trimesh.Trimesh(np.concatenate([P[a]['v'] for a in H]),np.concatenate([P[a]['t']+b for a,b in zip(H,o)]),process=False)); n=norm(v); f=(v[:,1]<-.35); l,ri,_=r.intersects_location(v+n*.06,-n,multiple_hits=False); d=((l-v[ri])*n[ri]).sum(1); ok=f[ri]&(d>-.01)&(d<.055); off=np.zeros(len(v)); off[ri[ok]]=d[ok]; v=v+n*off[:,None]
    b=bmesh.new(); vs=[b.verts.new(q) for q in v]; [b.faces.new([vs[i] for i in f]) for f in F]; bmesh.ops.recalc_face_normals(b,faces=b.faces); sx=1 if k[-1]!='L' or g in('shirt','shorts') else -1
    for c,nn in loops(g):
        c,nn=c*[sx,1,1],nn*[sx,1,1]; ge=list(b.verts)+list(b.edges)+list(b.faces); bmesh.ops.bisect_plane(b,geom=ge,dist=.012,plane_co=c,plane_no=nn)
    bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4]); bmesh.ops.remove_doubles(b,verts=b.verts,dist=.006); b.verts.index_update(); v=np.array([q.co for q in b.verts]); F=[[q.index for q in f.verts] for f in b.faces]
    # quads -> triangles along the shorter diagonal
    t=[]
    for f in F:
        if len(f)==3: t.append(f)
        else: a,b_,c,d=f; t+=[[a,b_,c],[a,c,d]] if np.linalg.norm(v[a]-v[c])<np.linalg.norm(v[b_]-v[d]) else [[a,b_,d],[b_,c,d]]
    t=np.array(t); vol=(np.cross(v[t[:,0]],v[t[:,1]])*v[t[:,2]]).sum(); t=t if vol>0 else t[:,::-1]; bnd=sum(e.is_boundary for e in b.edges); b.free(); print(k,'quads',sum(len(f)==4 for f in F),'triangles',len(t),'open edges',bnd,'max distance',np.round(tr.query(v)[0].max(),3),flush=True); return dict(v=v,t=t,hv=u,ht=T)
part=sys.argv[3]; pickle.dump({k:light(k) for k in part.split(',')},open(S+f'body_{part.split(",")[0]}.pkl','wb')); pickle.dump(R,open(S+'regions.pkl','wb'))
