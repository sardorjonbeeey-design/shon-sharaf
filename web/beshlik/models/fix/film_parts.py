"""film_parts.py <hb/<id>_web.npz> <out.npz> : better limbs for pictures and videos only. The match hero file is read, never written.
Arms and legs: his own shape, closed and without tears. Hands: a real fist, palm, four fingers and thumb as separate parts. All in the rest pose with bone weights."""
import sys,json,numpy as np; from scipy import ndimage as nd; from scipy.spatial import cKDTree; from skimage.measure import marching_cubes
z=np.load(sys.argv[1]); M=json.loads(str(z['meta'])); names=M['names']; J={n:np.array(q) for n,q in zip(names,z['J'])}; V=z['V'].astype('f8'); F=z['F']; PT=z['PT']; W=np.zeros((len(V),len(names)))
for c in range(4): np.add.at(W,(np.arange(len(V)),z['I'][:,c]),z['W'][:,c]/255.)
W/=W.sum(1,keepdims=True); out={}; H=.011
def faces(*n): i=[M['parts'].index(q) for q in n]; return F[np.isin(PT[F],i).all(1)]
def solid(name,parts,close,sm,cores=()):
    f=faces(*parts); T=V[f]; ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; r=np.random.default_rng(0); n=np.ceil(ar/(H*H)*3).astype(int)+3; i=np.repeat(np.arange(len(f)),n); a,b=r.random((2,len(i))); fl=a+b>1; a[fl],b[fl]=1-a[fl],1-b[fl]; P=T[i,0]+(T[i,1]-T[i,0])*a[:,None]+(T[i,2]-T[i,0])*b[:,None]
    lo=P.min(0)-.12; sh=np.ceil((P.max(0)+.12-lo)/H).astype(int); g=np.zeros(sh,bool); q=((P-lo)/H).astype(int); g[tuple(q.T)]=True; X=np.stack(np.meshgrid(*[np.arange(s) for s in sh],indexing='ij'),-1)*H+lo
    # solid inside: along the bone, a round core as wide as the limb itself at that place
    ln=[]
    for p0,p1,rad in cores:
        for t in np.linspace(0,1,7): c=p0+(p1-p0)*t; ax=(p1-p0)/np.linalg.norm(p1-p0); q=P-c; k=(np.abs(q@ax)<.05)&(np.linalg.norm(q,axis=1)<.45); c=c if k.sum()<200 else c+((lambda b:b-ax*(b@ax))((q[k].min(0)+q[k].max(0))/2)); rr=rad if k.sum()<200 else np.percentile(np.linalg.norm(np.cross(P[k]-c,ax),axis=1),38); ln.append((c,rr))
    for (p0,r0),(p1,r1) in zip(ln,ln[1:]): d=p1-p0; L=d@d+1e-9; t=np.clip(((X-p0)@d)/L,0,1); g|=np.linalg.norm(X-p0-t[...,None]*d,axis=-1)<(r0+(r1-r0)*t)*.97
    d=nd.distance_transform_edt(~g)*H; big=nd.binary_fill_holes(d<close); inn=nd.distance_transform_edt(big)*H; g=inn>close-H*.4; l,k=nd.label(g); g=l==(np.bincount(l.ravel())[1:].argmax()+1)
    sd=nd.gaussian_filter((nd.distance_transform_edt(g)-nd.distance_transform_edt(~g)).clip(-6,6),sm); v,fc,_,_=marching_cubes(sd,0.); add(name,v*H+lo,fc[:,::-1],np.unique(f))
def add(name,v,f,ids=None,bone=None):
    if bone: w=np.zeros((len(v),len(names))); w[:,names.index(bone)]=1; ids=np.flatnonzero(np.isin(PT,[M['parts'].index(q+bone[-2:]) for q in('Palm','Finger_1','Finger_2','Finger_3','Finger_4','Thumb')])); d,i=cKDTree(V[ids]).query(v,k=8)
    else: d,i=cKDTree(V[ids]).query(v,k=24); q=1/(d+.012)**2; q/=q.sum(1,keepdims=True); w=(W[ids][i]*q[...,None]).sum(1)
    q=1/(d+.01); q/=q.sum(1,keepdims=True); C=(z['C'][ids][i]*q[...,None]).sum(1); out[name+'|V'],out[name+'|F'],out[name+'|W'],out[name+'|C']=v.astype('f4'),f.astype('i4'),w.astype('f4'),C.astype('f4'); print(name,len(v),len(f),v.min(0).round(2),v.max(0).round(2))
def digit(name,pts,rad,bone,s,sq=1.):
    """one finger: round bones that meet softly at the joints, a little thicker at each joint"""
    p=np.array(pts,'f8')*[s,1,1]; h=.0065; lo=p.min(0)-.21; sh=np.ceil((p.max(0)+.21-lo)/h).astype(int); X=np.stack(np.meshgrid(*[np.arange(n) for n in sh],indexing='ij'),-1)*h+lo; sd=np.full(sh,9.)
    for a,b,r0,r1 in zip(p,p[1:],rad,rad[1:]): d=b-a; t=np.clip(((X-a)@d)/(d@d),0,1); q=np.linalg.norm((X-a-t[...,None]*d)*[1,sq,1],axis=-1)-(r0+(r1-r0)*t)*(1-.10*np.sin(np.pi*t)); k=.022; m=np.clip(.5+.5*(sd-q)/k,0,1); sd=sd*(1-m)+q*m-k*m*(1-m)
    v,f,_,_=marching_cubes(-nd.gaussian_filter(sd,1.),0.); add(name,v*h+lo,f[:,::-1] if 0 else f[:,::-1],bone=bone)
for N,s in(('R',-1),('L',1)):
    e,w_,u=J['fore_'+N],J['hand_'+N],J['upper_'+N]; solid('Arm_'+N,('Arm_'+N,'In_Arm_'+N),.055,1.6,((u+(e-u)*.35,e,.13),(e,w_,.12))); solid('Leg_'+N,('Leg_'+N,),.05,1.3,((J['thigh_'+N]+(J['shin_'+N]-J['thigh_'+N])*.6,J['shin_'+N],.17),(J['shin_'+N],J['foot_'+N],.12)))
    b='hand_'+N; digit('Palm_'+N,[(1.12,-.06,2.50),(1.26,-.03,2.40),(1.26,.17,2.40),(1.12,.19,2.50),(1.12,-.06,2.50),(1.10,-.10,2.42),(1.17,-.10,2.33)],[.135,.13,.125,.125,.135,.135,.125],b,s)
    for i,(y,r,k) in enumerate(((-.135,.079,0.),(-.005,.083,.022),(.125,.079,.010),(.240,.069,-.022))): digit(f'Finger_{i+1}_{N}',[(1.375,y,2.40-k*.3),(1.345,y,2.215-k),(1.13,y,2.165-k),(1.035,y,2.29-k*.5)],[r*1.04,r*1.06,r,r*.90],b,s)
    digit('Thumb_'+N,[(1.03,-.10,2.46),(1.01,-.235,2.34),(1.17,-.255,2.235),(1.255,-.235,2.235)],[.088,.085,.076,.062],b,s)
np.savez(sys.argv[2],names=np.array(sorted({k.split('|')[0] for k in out})),**out)
