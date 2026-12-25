"""light body of a hero: clean quads that follow the original surface, extra loops at the joints. body.py <work dir/> <hero> <parts,...>"""
import pickle,sys,numpy as np,bpy,bmesh; from scipy.spatial import cKDTree; from scipy import ndimage as nd
S=sys.argv[1]; HULL=sys.argv[2]; P=pickle.load(open(S+'orig.pkl','rb'))['P']; unit=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import hero as HE
K=HULL; D_=pickle.load(open(S+'orig.pkl','rb')); J=D_['J']; HU,LM,ZL=HE.load(S,K); R=HE.regions(P,K); NQ=HE.quads(K); X=HE.EXTRA.get(K,{})
import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
bpy.ops.wm.read_factory_settings(use_empty=True)
def welded(k): # the closed solids the hero was cut from; tail, scarf and bolts are solids of their own
    V,N,T=HU['parts'][HE.HULL.get(k,k)]; V=np.asarray(V,float)*.01; T=np.asarray(T); u,i=np.unique(np.round(V,5),axis=0,return_inverse=True); T=i.ravel()[T]; return u,T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,2]!=T[:,0])]
def loops(g):
    if g=='arm': e=unit(unit(J['el']-J['sh'])+unit(J['wr']-J['el'])); u=unit(J['el']-J['sh']); w=np.array([0,0,1.]); return [(J['el']+e*d,e) for d in(-.13,0,.13)]+[(J['sh']+u*d,u) for d in(.14,.28)]+[(J['wr'],w)]
    if g=='leg': return [(J['kn']+np.array([0,0,d]),np.array([0,0,1.])) for d in(-.15,0,.15)]
    if g=='shorts': return [(np.array([0,0,z]),np.array([0,0,1.])) for z in J['hip'][2]+np.array([-.12,0,.12])]
    if g=='shirt': return [(np.array([0,0,z]),np.array([0,0,1.])) for z in ZL['hem']+np.array([.27,.54])]
    return []
def light(k):
    g=k if k in NQ else k[:-1]; big=g in('head','scarf','bolt','tail','knot'); u,T=welded(k);
    if g=='bolt': # flat sharp shapes: keep every corner instead of new quads
        import fast_simplification as fs; v,t=fs.simplify(u.astype('f4'),np.ascontiguousarray(T,np.int32),target_count=NQ[g]*2); v,t=v.astype(float),t.astype(int); s_=trimesh.sample.sample_surface(trimesh.Trimesh(v,t,process=False),200000,seed=2)[0]; print(k,'quads 0 triangles',len(t),'open edges 0 lost tips',np.round(cKDTree(s_).query(u)[0].max(),3)); return dict(v=v,t=t,hv=u,ht=T)
    me=bpy.data.meshes.new(k); me.from_pydata(u.tolist(),[],T.tolist()); ob=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; [o.select_set(o==ob) for o in bpy.data.objects]
    raw=ob.data.copy(); good=False
    for vox,den in((None if g in('leg','boot') else .009 if big else .012,70000),(.014,50000),(.010,40000),(.017,60000),(.012,25000)): # the remesher sometimes gives up on a solid: try again a little coarser or finer
        ob.data=raw.copy()
        if vox: ob.data.remesh_voxel_size=vox; bpy.ops.object.voxel_remesh()
        b=bmesh.new(); b.from_mesh(ob.data); seen_=set(); best=[]   # only the main body, no loose crumbs
        for v0 in b.verts:
            if v0.index in seen_: continue
            st_=[v0]; seen_.add(v0.index); c_=[]
            while st_:
                q=st_.pop(); c_.append(q)
                for e in q.link_edges:
                    o=e.other_vert(q)
                    if o.index not in seen_: seen_.add(o.index); st_.append(o)
            best.append(c_)
        big_=max(map(len,best)); bmesh.ops.delete(b,geom=[v for c_ in best if len(c_)<big_*(.004 if big else .03) for v in c_],context='VERTS'); b.to_mesh(ob.data); b.free()
        m=ob.modifiers.new('d','DECIMATE'); n=sum(len(f.vertices)-2 for f in ob.data.polygons); m.ratio=min(1,den/n); bpy.ops.object.modifier_apply(modifier='d'); src=ob.data.copy(); want=NQ[g]
        for _ in range(4):
            ob.data=src.copy(); bpy.ops.object.quadriflow_remesh(target_faces=int(want),use_mesh_symmetry=False,use_preserve_sharp=False,seed=1); c=len(ob.data.polygons)
            if c>NQ[g]*3: break
            good=True
            if .95<c/NQ[g]<1.03: break
            want*=NQ[g]/c
        if good and c<=NQ[g]*1.3: break
        print('retry',k,vox,den,c,flush=True)
    me=ob.data; assert len(me.polygons)<NQ[g]*1.3,(k,len(me.polygons))
    hi=trimesh.Trimesh(u,T,process=False); prox=RM(hi); pts,fi=trimesh.sample.sample_surface(hi,400000,seed=1); tr=cKDTree(pts); fn=hi.face_normals[fi]
    v=np.array([q.co for q in me.vertices]); E=np.array([e.vertices for e in me.edges]); F=[list(f.vertices) for f in me.polygons]; deg=np.bincount(E.ravel(),minlength=len(v))[:,None]
    def norm(v): f=np.array([(q+q[:1])[:4] for q in F]); n=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,3]]-v[f[:,1]]); o=np.zeros_like(v); [np.add.at(o,f[:,i],n) for i in range(4)]; return unit(o)
    def snap(v,n): # nearest original point that faces the same way
        d,i=tr.query(v,k=24,workers=-1); ok=(fn[i]*n[:,None]).sum(-1)>.25; j=np.where(ok.any(1),ok.argmax(1),0); return pts[i[np.arange(len(v)),j]]
    for it in range(6):
        a=np.zeros_like(v); np.add.at(a,E[:,0],v[E[:,1]]); np.add.at(a,E[:,1],v[E[:,0]]); a/=deg; n=norm(v); dv=a-v; dv-=n*(dv*n).sum(1)[:,None]*(.75 if g!='boot' else 1.); v=v+dv*.4; v=snap(v,n)*.92+v*.08 if it<5 else snap(v,n)
    if g=='head': # out to the brows, lids and lips that lie on the face
        H=R['head']; o=np.cumsum([0]+[len(P[a]['v']) for a in H]); r=RM(trimesh.Trimesh(np.concatenate([P[a]['v'] for a in H]),np.concatenate([P[a]['t']+b for a,b in zip(H,o)]),process=False)); n=norm(v); f=(v[:,1]<np.mean([P[e]['v'][:,1].mean() for e in('Eye_R','Eye_L')])+.22); l,ri,_=r.intersects_location(v+n*.06,-n,multiple_hits=False); d=((l-v[ri])*n[ri]).sum(1); ok=f[ri]&(d>-.01)&(d<.055); off=np.zeros(len(v)); off[ri[ok]]=d[ok]; v=v+n*off[:,None]
    b=bmesh.new(); vs=[b.verts.new(q) for q in v]; [b.faces.new([vs[i] for i in f]) for f in F]; bmesh.ops.recalc_face_normals(b,faces=b.faces); sx=1
    for c,nn in loops(g):
        c,nn=c*[sx,1,1],nn*[sx,1,1]; ge=list(b.verts)+list(b.edges)+list(b.faces); bmesh.ops.bisect_plane(b,geom=ge,dist=.012,plane_co=c,plane_no=nn)
    bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary],sides=0); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4]); bmesh.ops.remove_doubles(b,verts=b.verts,dist=.006); b.verts.index_update(); v=np.array([q.co for q in b.verts]); F=[[q.index for q in f.verts] for f in b.faces]
    # quads -> triangles along the shorter diagonal
    t=[]
    for f in F:
        if len(f)==3: t.append(f)
        else: a,b_,c,d=f; t+=[[a,b_,c],[a,c,d]] if np.linalg.norm(v[a]-v[c])<np.linalg.norm(v[b_]-v[d]) else [[a,b_,d],[b_,c,d]]
    t=np.array(t); vol=(np.cross(v[t[:,0]],v[t[:,1]])*v[t[:,2]]).sum(); t=t if vol>0 else t[:,::-1]; bnd=sum(e.is_boundary for e in b.edges); b.free(); lost=np.sort(cKDTree(trimesh.sample.sample_surface(trimesh.Trimesh(v,t,process=False),200000,seed=2)[0]).query(pts[::20])[0]); print(k,'quads',sum(len(f)==4 for f in F),'triangles',len(t),'open edges',bnd,'max distance',np.round(tr.query(v)[0].max(),3),'lost tips',np.round(lost[[int(len(lost)*.99),-1]],3),flush=True); return dict(v=v,t=t,hv=u,ht=T)
part=sys.argv[3]; pickle.dump({k:light(k) for k in part.split(',')},open(S+f'body_{part.split(",")[0]}.pkl','wb')); pickle.dump(R,open(S+'regions.pkl','wb'))
