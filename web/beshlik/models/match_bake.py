"""Bakes a detailed character onto a light one for the match. Generic: any hero gives named high parts + low parts, this makes the atlas and the .glb.
High part: dict(v,n,t,c=colour, x={name: per-vertex extra}). Low part: dict(v,t). All positions in the bind pose."""
import io,json,struct,numpy as np,xatlas
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
ln=lambda a:np.sqrt((a*a).sum(-1)); unit=lambda a:a/np.maximum(ln(a),1e-12)[...,None]
def smooth_normals(v,t):
    """angle-weighted, joined over equal positions"""
    k=np.unique(np.round(v,5),axis=0,return_inverse=True)[1].ravel(); n=np.zeros((k.max()+1,3)); p=v[t]
    for i in range(3):
        a=p[:,(i+1)%3]-p[:,i]; b=p[:,(i+2)%3]-p[:,i]; f=np.cross(a,b); w=np.arctan2(ln(f),(a*b).sum(-1)); np.add.at(n,k[t[:,i]],unit(f)*w[:,None])
    n=unit(n); n[ln(n)<.5]=[0,1,0]; return n[k]
def curvature(v,n,t):
    """how fast the surface turns at each corner point (1/size)"""
    e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); k=ln(n[e[:,0]]-n[e[:,1]])/np.maximum(ln(v[e[:,0]]-v[e[:,1]]),1e-4); o=np.zeros(len(v)); np.maximum.at(o,e[:,0],k); np.maximum.at(o,e[:,1],k); return o
def unwrap(low,size,pad,scale):
    A=xatlas.Atlas()
    for k,p in low.items(): A.add_mesh((p['v']*scale.get(k,1.)).astype('f4'),p['t'].astype('u4'),p['n'].astype('f4'))
    c=xatlas.ChartOptions(); c.max_cost=16.; c.normal_deviation_weight=.7; c.max_iterations=3; o=xatlas.PackOptions(); o.resolution=size; o.padding=pad; o.bruteForce=True; o.create_image=False; A.generate(c,o); assert A.atlas_count==1,A.atlas_count
    for i,p in enumerate(low.values()): m,ix,uv=A[i]; p.update(v=p['v'][m],n=p['n'][m],t=ix.astype(int),uv=uv*np.array([A.width,A.height])/max(A.width,A.height))
    return A.utilization
def raster(p,N):
    """every pixel of the atlas that this part covers -> triangle and corner weights"""
    I,T,W=[],[],[]
    for j,q in enumerate(p['uv'][p['t']]*N-.5):
        lo=np.maximum(np.floor(q.min(0)).astype(int),0); hi=np.minimum(np.ceil(q.max(0)).astype(int),N-1); y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]; x,y=x.ravel(),y.ravel()
        d=(q[1]-q[0])[0]*(q[2]-q[0])[1]-(q[1]-q[0])[1]*(q[2]-q[0])[0]
        if abs(d)<1e-9: continue
        a=((q[1,0]-x)*(q[2,1]-y)-(q[1,1]-y)*(q[2,0]-x))/d; b=((q[2,0]-x)*(q[0,1]-y)-(q[2,1]-y)*(q[0,0]-x))/d; w=np.stack([a,b,1-a-b],-1); k=w.min(1)>-1e-6
        I.append(y[k]*N+x[k]); T.append(np.full(k.sum(),j)); W.append(w[k])
    return np.concatenate(I),np.concatenate(T),np.concatenate(W)
def frame(p):
    """per triangle: the same tangent directions the renderer derives from positions and uv"""
    a,b,c=np.moveaxis(p['v'][p['t']],1,0); ua,ub,uc=np.moveaxis(p['uv'][p['t']],1,0); q0,q1,s0,s1=b-a,c-a,ub-ua,uc-ua; det=s0[:,0]*s1[:,1]-s1[:,0]*s0[:,1]; det=np.where(np.abs(det)<1e-14,1e-14,det)
    return ((q0*s1[:,1:]-q1*s0[:,1:])/det[:,None],(q1*s0[:,:1]-q0*s1[:,:1])/det[:,None])
def project(p,H,N,reach,outer=False):
    """for each covered pixel: the matching point on the detailed parts H (same body part only, so nothing prints on a neighbour).
    outer: take the outermost surface, for thin layers lying on cloth (stripes, cuffs, straps)"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
    off=np.cumsum([0]+[len(h['v']) for h in H]); hv=np.vstack([h['v'] for h in H]); hn=np.vstack([h['n'] for h in H]); ht=np.vstack([h['t']+o for h,o in zip(H,off)]); R=RM(trimesh.Trimesh(hv,ht,process=False))
    ix,tr,w=raster(p,N); tv=p['t'][tr]; P=(p['v'][tv]*w[...,None]).sum(1); n=unit((p['n'][tv]*w[...,None]).sum(1)); best=np.full(len(P),9.); hit=np.full(len(P),-1); at=np.zeros_like(P)
    for s in((-1,1) if outer else (1,-1)):
        loc,r,f=R.intersects_location(P+n*(reach if outer and s<0 else -s*1e-4),n*s,multiple_hits=False); d=ln(loc-P[r])
        if outer and s>0: q=hit[r]<0; loc,r,f,d=loc[q],r[q],f[q],d[q]
        ok=(d<reach)&(d<best[r])&((unit(np.cross(hv[ht[f,1]]-hv[ht[f,0]],hv[ht[f,2]]-hv[ht[f,0]]))*n[r]).sum(1)>.05); best[r[ok]]=d[ok]; hit[r[ok]]=f[ok]; at[r[ok]]=loc[ok]
    tri=ht[np.maximum(hit,0)]; a,b,c=hv[tri[:,0]],hv[tri[:,1]],hv[tri[:,2]]; f=np.cross(b-a,c-a); g=np.maximum((f*f).sum(1),1e-20); B=np.stack([(np.cross(c-b,at-b)*f).sum(1)/g,(np.cross(a-c,at-c)*f).sum(1)/g],-1); B=np.clip(np.c_[B,1-B.sum(1)],0,1); B/=B.sum(1)[:,None]
    miss=hit<0
    if miss.any(): j=cKDTree(hv).query(P[miss],workers=-1)[1]; tri[miss]=j[:,None]; B[miss]=1/3
    get=lambda k:(np.concatenate([h[k] if k in h else h['x'][k] for h in H])[tri]*(B if np.ndim((H[0].get(k) if k in H[0] else H[0]['x'][k]))==1 else B[...,None])).sum(1)
    hN=unit(get('n')); T,Bt=frame(p); T,Bt=T[tr],Bt[tr]; T=T-n*(T*n).sum(1)[:,None]; Bt=Bt-n*(Bt*n).sum(1)[:,None]; m=np.maximum(np.maximum(ln(T),ln(Bt)),1e-12)[:,None]; T/=m; Bt/=m
    # solve hN = x*T + y*B + z*n, exactly as the shader will add it up
    M=np.stack([T,Bt,n],-1); bad=np.abs(np.linalg.det(M))<.05; M[bad]=np.stack([unit(T[bad]+1e-9),unit(np.cross(n[bad],T[bad]+1e-9)),n[bad]],-1); nt=unit(np.linalg.solve(M,hN[...,None])[...,0]); nt[:,2]=np.maximum(nt[:,2],.12); return ix,unit(nt),get,miss.mean()
def fill(img,mask):
    """spread colours past the edges of every island so they never leak"""
    i=distance_transform_edt(~mask,return_distances=False,return_indices=True); return img[tuple(i)]
def shrink(img,mask,k):
    N=img.shape[0]//k; w=mask.reshape(N,k,N,k).sum((1,3)); s=(img*mask[...,None]).reshape(N,k,N,k,-1).sum((1,3)); return s/np.maximum(w,1)[...,None],w>0
srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
im8=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
class Out:
    """small standard .glb writer"""
    def __init__(s): s.b=bytearray(); s.j=dict(asset=dict(version='2.0',generator='shon-sharaf match_bake'),extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],skins=[],animations=[],images=[],textures=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)])
    def view(s,d,**k):
        while len(s.b)%4: s.b.append(0)
        s.j['bufferViews'].append(dict(buffer=0,byteOffset=len(s.b),byteLength=len(d),**k)); s.b+=d; return len(s.j['bufferViews'])-1
    def acc(s,a,ty,norm=False,mm=False,**k):
        a=np.ascontiguousarray(a); q=dict(bufferView=s.view(a.tobytes(),**k),componentType={'f':5126,'B':5121,'H':5123,'b':5120}[a.dtype.char],count=len(a),type=ty)
        if norm: q['normalized']=True
        if mm: q['min'],q['max']=[np.atleast_1d(f(0)).astype(float).tolist() for f in(a.min,a.max)]
        s.j['accessors'].append(q); return len(s.j['accessors'])-1
    def image(s,im,name,**k):
        f=io.BytesIO(); im.save(f,**k); print(' ',name,im.size,len(f.getvalue())//1024,'KB'); s.j['images'].append(dict(name=name,bufferView=s.view(f.getvalue()),mimeType='image/'+k['format'].lower())); s.j['textures'].append(dict(source=len(s.j['images'])-1,sampler=0)); return dict(index=len(s.j['textures'])-1)
    def bones(s,J):
        s.id={k:i for i,k in enumerate(J)}
        for k,(p,x) in J.items(): s.j['nodes'].append(dict(name=k,translation=(np.array(x,float)-(J[p][1] if p else 0)).tolist()))
        for k,(p,x) in J.items():
            if p: s.j['nodes'][s.id[p]].setdefault('children',[]).append(s.id[k])
        s.root=len(J); s.j['nodes'].append(dict(name='Armature',children=[s.id[k] for k,(p,_) in J.items() if not p])); s.j['scenes'][0]['nodes'].append(s.root); I=np.tile(np.eye(4,dtype='f4'),(len(J),1,1)); I[:,3,:3]=-np.array([x for _,x in J.values()]); s.j['skins'].append(dict(name='Skeleton',joints=list(range(len(J))),skeleton=s.root,inverseBindMatrices=s.acc(I.reshape(-1,16),'MAT4')))
    def mesh(s,name,v,n,uv,t,ji,jw,mat):
        o=np.unique(t.ravel(),return_index=True); o=o[0][np.argsort(o[1])]; inv=np.zeros(len(v),int); inv[o]=np.arange(len(o)); t=inv[t]; v,n,uv,ji,jw=(a[o] for a in(v,n,uv,ji,jw)); assert len(v)<65536
        w=np.round(jw*255).astype(int); w[np.arange(len(w)),w.argmax(1)]+=255-w.sum(1); ji=np.where(w>0,ji,0); A=dict(target=34962)
        at=dict(POSITION=s.acc(v.astype('f4'),'VEC3',mm=True,**A),NORMAL=s.acc(np.c_[np.round(n*127),np.zeros(len(n))].astype('i1'),'VEC3',norm=True,byteStride=4,**A),TEXCOORD_0=s.acc(np.round(np.clip(uv,0,1)*65535).astype('u2'),'VEC2',norm=True,**A),JOINTS_0=s.acc(ji.astype('u1'),'VEC4',**A),WEIGHTS_0=s.acc(w.astype('u1'),'VEC4',norm=True,**A)); s.j['accessors'][at['NORMAL']]['count']=len(n)
        s.j['meshes'].append(dict(name=name,primitives=[dict(attributes=at,indices=s.acc(t.astype('u2').ravel(),'SCALAR',target=34963),material=mat)])); s.j['nodes'].append(dict(name=name,mesh=len(s.j['meshes'])-1,skin=0)); s.j['scenes'][0]['nodes'].append(len(s.j['nodes'])-1)
    def clip(s,name,t,ch):
        """ch: list of (node, path, values); a channel that never changes from rest is left out"""
        ti=s.acc(np.asarray(t,'f4'),'SCALAR',mm=True); a=dict(name=name,channels=[],samplers=[])
        for nd,path,x in ch: a['samplers'].append(dict(input=ti,output=s.acc(np.asarray(x,'f4'),'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers'])-1,target=dict(node=nd,path=path)))
        s.j['animations'].append(a)
    def save(s,path):
        while len(s.b)%4: s.b.append(0)
        s.j['buffers']=[dict(byteLength=len(s.b))]; J=json.dumps(s.j,separators=(',',':')).encode(); J+=b' '*(-len(J)%4); open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(s.b))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(s.b),0x004E4942)+s.b); return 28+len(J)+len(s.b)
