#!/usr/bin/env python3
"""Full 3D body (TripoSG mesh made from the front view) + turnaround sheet -> coloured mesh.
usage: turn3d.py <scratch> <id> mesh|tex   (mesh first, then rigfit.py for the body parts, then tex)   reads <scratch>/tsg/out/<id>.npz, turn/<id>.png|_mask.npy|.json
writes <scratch>/turn/<id>_mesh.npz (v,n,uv,f) and <id>_tex.png. Units: feet at y=0, 1 = one sheet pixel/100, +z = face, +x = his left."""
import sys,json,numpy as np,trimesh,xatlas,fast_simplification as fs
from PIL import Image
from scipy import ndimage as nd
SHORTS=dict(ice=(543,626),fire=(540,628),lightning=(549,636),water=(549,636),wind=(548,634),sand=(551,638),shadow=(558,640),tree=(540,622),iron=(526,622),stone=(503,590))   # waist and hem rows on the sheet
NECK=dict(water=398,wind=398,sand=400,shadow=396,iron=362,stone=325)
S,K=sys.argv[1:3]; PH=sys.argv[3]; NT=45000; TX=2048
img=np.asarray(Image.open(f'{S}/turn/{K}.png').convert('RGB')).astype('f4'); lab=np.load(f'{S}/turn/{K}_mask.npy'); V=json.load(open(f'{S}/turn/{K}.json'))[:4]
if PH=='mesh':
    d=np.load(f'{S}/tsg/out/{K}.npz'); m=trimesh.Trimesh(d['v'],d['t'],process=True)
    cs=m.split(only_watertight=False); A=max(c.area for c in cs); m=trimesh.util.concatenate([c for c in cs if c.area>.004*A]); v,f=np.asarray(m.vertices,'f4'),np.asarray(m.faces)
    if len(f)>NT: v,f=fs.simplify(v,f,1-NT/len(f))
    m=trimesh.Trimesh(v,f,process=True); trimesh.smoothing.filter_taubin(m,iterations=2);
    [m.invert() for _ in [0] if m.volume<0]; print("volume",round(float(m.volume),3))
    v,f=np.asarray(m.vertices,"f8"),np.asarray(m.faces)
    # scale: height from the front view, width from the front view, depth from the mean of both side views
    lo,hi=v.min(0),v.max(0); fr=V[0]; H=(fr[4]-fr[3])/100; W=(fr[2]-fr[1])/100; D=((V[1][2]-V[1][1])+(V[3][2]-V[3][1]))/200
    s=np.array([W,H,D])/(hi-lo); print('scale x y z',s.round(2),'dims',np.round([W,H,D],2)); v=(v-[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2])*s
    vm,ix,uv=xatlas.parametrize(v.astype('f4'),f.astype('u4')); v=v[vm]; f=ix.astype('i8'); nr=trimesh.Trimesh(m.vertices,m.faces,process=False)
    vn=np.zeros((vm.max()+1,3)); vn[:]=0; P0=np.zeros_like(vn); P0[vm]=v; fo=vm[f]; c=np.cross(P0[fo[:,1]]-P0[fo[:,0]],P0[fo[:,2]]-P0[fo[:,0]]); [np.add.at(vn,fo[:,i],c) for i in range(3)]; ln=np.linalg.norm(vn,axis=1,keepdims=True); vn=np.where(ln>1e-12,vn/np.maximum(ln,1e-12),[0,.6,.8]); n=vn[vm]
    np.savez(f'{S}/turn/{K}_mesh.npz',v=v.astype('f4'),n=n.astype('f4'),uv=uv.astype('f4'),f=f.astype('u4')); print(K,len(v),len(f)); sys.exit()
d=np.load(f'{S}/turn/{K}_mesh.npz'); v,n,uv,f=[d[x].astype('f8') if x!='f' else d[x].astype('i8') for x in('v','n','uv','f')]; LB=np.load(f'{S}/turn/{K}_lab.npy')
# texel -> position, normal
pos=np.zeros((TX,TX,3),'f4'); nor=np.zeros((TX,TX,3),'f4'); on=np.zeros((TX,TX),bool); prt=np.zeros((TX,TX),'u1'); vid=np.zeros((TX,TX),'i4'); T=uv[f]*TX-.5
for t,q in zip(f,T):
    a,b=np.floor(q.min(0)).astype(int),np.ceil(q.max(0)).astype(int); a=np.maximum(a,0); b=np.minimum(b,TX-1); X,Y=np.meshgrid(np.arange(a[0],b[0]+1),np.arange(a[1],b[1]+1)); e1,e2=q[1]-q[0],q[2]-q[0]; k=e1[0]*e2[1]-e1[1]*e2[0]
    if abs(k)<1e-9: continue
    x,y=X-q[0,0],Y-q[0,1]; w1=(x*e2[1]-y*e2[0])/k; w2=(e1[0]*y-e1[1]*x)/k; i=(w1>-.03)&(w2>-.03)&(w1+w2<1.03)
    B=np.stack([1-w1[i]-w2[i],w1[i],w2[i]],1); pos[Y[i],X[i]]=B@v[t]; nor[Y[i],X[i]]=B@n[t]; on[Y[i],X[i]]=1; prt[Y[i],X[i]]=LB[t[0]]; vid[Y[i],X[i]]=t[0]
p=pos[on]; prt=prt[on]; vid=vid[on]; q=nor[on]; q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9
# views in sheet order: front, his left, back, his right. dir = towards the camera, u = axis to the right on the sheet
VW=[((0,0,1),(1,0,0)),((1,0,0),(0,0,-1)),((0,0,-1),(-1,0,0)),((-1,0,0),(0,0,1))]
if json.load(open(f'{S}/turn/{K}.json')) and '--flip' in sys.argv: VW[1],VW[3]=VW[3],VW[1]
C=np.zeros((4,len(p),3)); G=np.zeros((4,len(p)))
for i,(vw,(dr,ur)) in enumerate(zip(V,VW)):
    dr,ur=np.array(dr,'f8'),np.array(ur,'f8'); a=p@ur; a0,a1=(v@ur).min(),(v@ur).max(); X=vw[1]+(a-a0)/(a1-a0)*(vw[2]-vw[1]-1); Y=vw[4]-1-p[:,1]/v[:,1].max()*(vw[4]-vw[3]-1); z=p@dr
    if i%2:   # the hand hides the side of the shorts on the sheet: read the stripes just above the hem instead
        a,b=SHORTS[K]; up=(Y>a+3)&(Y<b-16)&np.isin(prt,(1,4)); Yo=Y; Y=np.where(up,b-16,Y)
    mk=lab==vw[0]; ins=nd.binary_erosion(mk,iterations=3); I=nd.distance_transform_edt(~ins,return_distances=False,return_indices=True); im=img[I[0],I[1]]     # colours bleed outwards: no grey rim
    zb=np.full((260*2,400*2),-1e9); yi,xi=((Y-vw[3])*.7).astype(int).clip(0,519),((X-vw[1])*.7).astype(int).clip(0,799); np.maximum.at(zb,(yi,xi),z); wide=nd.maximum_filter(zb,17); zb=nd.maximum_filter(zb,3); see=(z>zb[yi,xi]-.09)&(z>wide[yi,xi]-(.34 if i%2 else .6))   # stay clear of the edge of anything well in front
    for ch in range(3): C[i,:,ch]=nd.map_coordinates(im[...,ch],[Y,X],order=1,mode='nearest')
    if i%2: see|=up&(q@dr>.45)
    G[i]=np.where(see,np.clip(q@dr-.1,0,1)**5,0)*(1.6 if i in(0,2) else 1)
neck=(V[0][4]-NECK.get(K,390))/100; face=(p[:,1]>neck)&(q[:,2]>.28)&(np.abs(p[:,0])<.75)&(G[0]>0); G[0]=np.where(face,G[0]*30,G[0])   # the face comes from the front view only
for i in(0,2,1,3):   # boots: skip the dark gaps between and under the feet
    x=(prt==6)&(C[i].mean(1)<178)&(p[:,1]>.16); G[i][x]=0
# a limb may only take colours that its own front view shows (0 head 1 trunk 2 sleeve 3 forearm+fist 4 thigh+shorts 5 shin 6 boot)
for a in range(1,6):
    I=prt==a; g=I&(G[0]>.25)&(q[:,2]>.55)
    if g.sum()<50: continue
    from scipy.cluster.vq import kmeans2
    c=C[0][g][:: max(1,g.sum()//6000)]; pal,_=kmeans2(c,10,minit='++',seed=1); cnt=np.bincount(np.linalg.norm(c[:,None]-pal,axis=2).argmin(1),minlength=10); pal=pal[cnt>.02*len(c)]
    for i in(1,2,3): x=np.linalg.norm(C[i][I][:,None]-pal[None],axis=2).min(1); G[i][np.where(I)[0][x>42]]=0
w=G.sum(0); ok=w>.004; col=np.zeros((len(p),3)); col[ok]=(C*G[...,None]).sum(0)[ok]/w[ok,None]
# hidden places take the colour of the nearest seen place along the skin, not through the air
from scipy.spatial import cKDTree
from scipy import sparse
from scipy.sparse.csgraph import dijkstra
_,inv=np.unique(np.round(v,4),axis=0,return_inverse=True); inv=inv.ravel(); M=inv.max()+1; vw=np.zeros((M,3)); vw[inv]=v; fw=inv[f]; e=np.concatenate([fw[:,[0,1]],fw[:,[1,2]],fw[:,[2,0]]]); L=np.linalg.norm(vw[e[:,0]]-vw[e[:,1]],axis=1)+1e-5; A=sparse.coo_matrix((L,(e[:,0],e[:,1])),(M,M)).tocsr()
VP=np.zeros(M,'i4'); VP[inv]=LB; ti=inv[vid]; good=np.bincount(ti,weights=ok,minlength=M)>2
_,_,src=dijkstra(A,directed=False,indices=np.where(good)[0],min_only=True,return_predecessors=True); no=np.where(~ok)[0]
kt=cKDTree(p[ok]); sv=src[ti[no]]; bad=sv<0; tgt=np.where(bad[:,None],p[no],vw[np.maximum(sv,0)]+.35*(p[no]-vw[ti[no]])); dd,ii=kt.query(tgt,k=6,workers=2); ww=1/(dd+.01)**2; col[no]=(col[ok][ii]*ww[...,None]).sum(1)/ww.sum(1)[:,None]
for sg in(-1,1):   # the inner side of a boot copies its outer side
    b=(prt==6)&(p[:,0]*sg>0); g=b&ok; h=b&~ok&(p[:,1]>.1)
    if h.any(): c0=(p[b,0].min()+p[b,0].max())/2; dd,ii=cKDTree(p[g]).query(p[h]*[-1,1,1]+[2*c0,0,0],k=4); col[h]=np.median(col[g][ii],1)
tex=np.zeros((TX,TX,3),'f4'); tex[on]=col; I=nd.distance_transform_edt(~on,return_distances=False,return_indices=True); tex=tex[I[0],I[1]]
Image.fromarray(tex.clip(0,255).astype('u1')).save(f'{S}/turn/{K}_tex.png'); print(K,'seen',ok.mean().round(3))
