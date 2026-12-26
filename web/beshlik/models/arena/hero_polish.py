"""hero_polish.py <scratch> <id>[,id] : better surface for the MATCH hero only (user, 2026-12-26). Shape, points, bones, moves and approved paint stay. The presentation models are not opened.
1. paint: every pixel next to a painted piece gets the colour of that piece, so no light or dark dashes show where two pieces meet -> hb/<id>_t0p.png, _t1p.png (build.py takes them when they exist)
2. kit and boots: soft shade in folds, under the collar, between the laces (points looking around them), written into the point colours -> hb/<id>_web.npz (the old one is kept as <id>_before_polish.npz)
Run after acting.py, then mb.sh. To undo: delete the p pictures and copy <id>_before_polish.npz back."""
import bpy,sys,os,json,shutil,numpy as np
from PIL import Image
from scipy import ndimage
S=sys.argv[1]+'/hb/'; PX=2048; HAIR=('Crystals','Flames','Cloud','Smoke','Leaves','Turban','Waves','Hair')
def cover(F,U): # which pixels belong to a piece
    m=np.zeros((PX,PX),bool)
    for a,b,c in U[F]*PX-.5:
        x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int).clip(0); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int).clip(0,PX-1); d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); w=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; k=(w>=-1e-3)&(v>=-1e-3)&(w+v<=1.001); m[Y[k],X[k]]=True
    return m
def paint(k,z,P):
    pt=z['PT'][z['F'][:,0]]; hd=[i for i,n in enumerate(P) if not n.startswith(('Arm','Palm','Finger','Thumb','In_Arm','Scarf','Leg','Shoulder','In_Elbow'))]; on=z['UV'][z['F']].min((1,2))>0
    for g in(0,1):
        f=z['F'][on&(np.isin(pt,hd)==(g==0))]; m=cover(f,z['UV'])[::-1]; a=np.array(Image.open(f'{S}{k}_t{g}.png').convert('RGB')); i=ndimage.distance_transform_edt(~m,return_distances=False,return_indices=True); a=a[i[0],i[1]]; Image.fromarray(a).save(f'{S}{k}_t{g}p.png'); print(k,'paint',g,round(m.mean(),2),flush=True)
def crumbs(k,z,P): # splinter triangles own a piece of paint smaller than a few pixels, which turns into a pale dash. They take the paint of the big neighbour at the same point
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    F,U=z['F'].copy(),z['UV'].astype(float); on=np.flatnonzero(U[F].min((1,2))>0); f=F[on]; n=len(U); G=coo_matrix((np.ones(3*len(f)),(f.ravel(),np.roll(f,1,1).ravel())),(n,n)); isl=connected_components(G,False)[1]; a,b=U[f[:,1]]-U[f[:,0]],U[f[:,2]]-U[f[:,0]]; ar=np.bincount(isl[f[:,0]],abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])/2*PX*PX,minlength=n); big=ar[isl]>60; _,w=np.unique(np.c_[np.round(z['V']*2000),z['PT']],axis=0,return_inverse=True); w=w.ravel(); tw={}
    for v in np.unique(f): 
        if big[v]: tw.setdefault(w[v],[]).append(v)
    add={c:[] for c in('PT','K','V','C','I','W','UV','NR')}; done=left=0; todo=[t for t in on if not big[F[t][0]]]
    for _ in range(3):
        rest=[]
        for t in todo:
            c=[{isl2:v for v in tw.get(w[q],[]) for isl2 in [isl[v]]} for q in z['F'][t]]; al=[i for d in c for i in d]
            if not al: rest.append(t); continue
            i=max(set(al),key=lambda i:(al.count(i),ar[i])); one=next(d[i] for d in c if i in d); m=len(z['V'])+len(add['V'])
            for j,q in enumerate(z['F'][t]):
                src=c[j].get(i,None); [add[x].append(z[x][q]) for x in add if x!='UV']; add['UV'].append(z['UV'][one if src is None else src])
            F[t]=[m,m+1,m+2]; done+=1
        todo=rest
    for x in add: z[x]=np.concatenate([z[x],np.array(add[x],z[x].dtype)]) if add[x] else z[x]
    use,inv=np.unique(F,return_inverse=True); [z.__setitem__(x,z[x][use]) for x in add]; z['F']=inv.reshape(-1,3).astype('i4'); print(k,'crumbs repainted',done,'left',len(todo),'points',n,'->',len(use))
def smooth(k,z,P): # thin splinter triangles had a normal that points anywhere: they flashed white in dashes across fists and hair
    V,F=z['V'].astype(float),z['F']; pt=z['PT']; key=np.c_[np.round(V*2000),pt]; _,w=np.unique(key,axis=0,return_inverse=True); w=w.ravel(); n=w.max()+1; f=w[F]; e1,e2=V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]; c=np.cross(e1,e2); N=np.zeros((n,3)); [np.add.at(N,f[:,i],c) for i in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; E=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]; E=np.r_[E,E[:,::-1]]; E=E[E[:,0]!=E[:,1]]; tot=0
    for _ in range(4):
        M=np.zeros((n,3)); np.add.at(M,E[:,0],N[E[:,1]]); M/=np.linalg.norm(M,axis=1,keepdims=True)+1e-12; bad=(N*M).sum(1)<.55; tot=max(tot,bad.sum()); N[bad]=M[bad]
    hr=np.zeros(n,bool); hr[w]=np.isin(pt,[i for i,q in enumerate(P) if q in HAIR])
    for _ in range(30 if 'Crystals' in P else 5): M=np.zeros((n,3)); np.add.at(M,E[:,0],N[E[:,1]]); M/=np.linalg.norm(M,axis=1,keepdims=True)+1e-12; M=N*.4+M*.6; M/=np.linalg.norm(M,axis=1,keepdims=True)+1e-12; N[hr]=M[hr] # the hair is built of thin steps, the light should not show them
    # folded thin edges where finger parts and hair layers lie on each other: the light takes the main direction of the whole place, weighted by area
    from scipy.spatial import cKDTree
    p3=np.zeros((n,3)); p3[w]=V; ar=np.zeros(n); [np.add.at(ar,f[:,i],np.linalg.norm(c,axis=1)) for i in range(3)]; one=np.zeros(n,int); one[w]=pt; nm=[P[i].split('_')[0] for i in one]
    for g,r in((('Arm','Palm','Finger','Thumb'),.13),(HAIR,.30 if 'Crystals' in P else .16)):
        i=np.flatnonzero(np.isin(nm,g)); 
        if not len(i): continue
        L=cKDTree(p3[i]).query_ball_point(p3[i],r); m=np.array([(N[i[l]]*ar[i[l]][:,None]).sum(0) for l in L]); m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-12; d=(m*N[i]).sum(1); t=np.clip((.93-d)/.25,0,1)[:,None]; q=N[i]*(1-t)+m*t; N[i]=q/(np.linalg.norm(q,axis=1,keepdims=True)+1e-12)
    on=z['UV'].min(1)>0; o=(z['NR']*N[w]).sum(1); z['NR'][on]=N[w][on].astype('f4'); print(k,'normals: outliers',tot,'changed more than 40 degrees',int((o[on]<.77).sum()),'of',int(on.sum()))
def shade(k,z,P,n=40):
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    V,F=z['V'].astype(float),z['F']; T=BVHTree.FromPolygons(V.tolist(),F.tolist()); kit=[i for i,q in enumerate(P) if q.split('_')[0] in('Shirt','Shorts','Collar','Cuff','Number','Stripe','Boot')]; I=np.flatnonzero(np.isin(z['PT'],kit)); q=np.arange(n)+.5; ph=np.arccos(1-q/n); th=np.pi*(1+5**.5)*q; D=np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]; _,first,inv=np.unique(np.round(np.c_[V[I],z['NR'][I]],3),axis=0,return_index=True,return_inverse=True); ao=np.ones(len(first))
    for c,j in enumerate(I[first]):
        N=z['NR'][j].astype(float); a=np.array([1.,0,0]) if abs(N[0])<.8 else np.array([0,1.,0]); t=np.cross(N,a); t/=np.linalg.norm(t); M=np.c_[t,np.cross(N,t),N]; o=Vector(V[j]+N*.012); s=w=0.
        for d in D: e=M@d; r=T.ray_cast(o,Vector(e),.55); s+=d[2]*(1. if r[0] is None else min(1.,r[3]/.55)**.7); w+=d[2]
        ao[c]=s/w
    A=np.ones(len(V)); A[I]=ao[inv.ravel()]; E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]
    for _ in range(2): b=np.zeros(len(V)); c=np.zeros(len(V)); np.add.at(b,E[:,0],A[E[:,1]]); np.add.at(c,E[:,0],1); A[I]=(.5*A+.5*b/np.maximum(c,1))[I]
    f=(.34+.66*A[I]**1.3)[:,None]; z['C'][I]=z['C'][I]*f*np.array([1.,1.,1.])**f; print(k,'shade',np.percentile(A[I],[5,50,95]).round(2),flush=True)
for k in sys.argv[2].split(','):
    keep=f'{S}{k}_before_polish.npz'; os.path.exists(keep) or shutil.copy(f'{S}{k}_web.npz',keep); z=dict(np.load(keep)); P=json.loads(str(z['meta']))['parts']; crumbs(k,z,P); paint(k,z,P); smooth(k,z,P); shade(k,z,P); z['NX']=np.array(1); np.savez(f'{S}{k}_web.npz',**z)
