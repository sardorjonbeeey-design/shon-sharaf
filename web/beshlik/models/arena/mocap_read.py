import json,struct,numpy as np
def load(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); o=20+n; m=struct.unpack('<I',b[o:o+4])[0]; B=b[o+8:o+8+m]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t={5126:'f4',5122:'i2',5121:'u1',5123:'u2',5120:'i1',5125:'u4'}[a['componentType']]; c={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        x=np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c).astype('f8'); return x/32767 if t=='i2' and a.get('normalized') else x
    return J,acc
def qm(a,b): ax,ay,az,aw=np.moveaxis(a,-1,0); bx,by,bz,bw=np.moveaxis(b,-1,0); return np.stack([aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz],-1)
def rot(q,v): u=q[...,:3]; w=q[...,3:]; t=2*np.cross(u,v); return v+w*t+np.cross(u,t)
def inv(q): return q*np.array([-1,-1,-1,1])
def sample(p,fps=30):
    """world rotations and positions of every joint at fps"""
    J,acc=load(p); N=J['nodes']; par={c:i for i,n in enumerate(N) for c in n.get('children',[])}; an=J['animations'][0]; T=max(acc(s['input'])[-1,0] for s in an['samplers']); t=np.arange(0,T+1e-6,1/fps); L={}
    for c in an['channels']:
        s=an['samplers'][c['sampler']]; k=acc(s['input'])[:,0]; v=acc(s['output']); i=np.clip(np.searchsorted(k,t,side='right')-1,0,max(len(k)-2,0)); u=np.clip((t-k[i])/np.maximum(k[np.minimum(i+1,len(k)-1)]-k[i],1e-9),0,1)[:,None]; a,b=v[i],v[np.minimum(i+1,len(k)-1)]
        if c['target']['path']=='rotation': b=np.where((a*b).sum(1,keepdims=True)<0,-b,b)
        x=a*(1-u)+b*u; L[(c['target']['node'],c['target']['path'])]=x/np.linalg.norm(x,axis=1,keepdims=True) if c['target']['path']=='rotation' else x
    G={}; R={}
    def g(i,rest=False):
        D=R if rest else G
        if i in D: return D[i]
        n=N[i]; F=1 if rest else len(t); q=np.tile(np.array(n.get('rotation',[0,0,0,1.])),(F,1)) if rest or (i,'rotation') not in L else L[(i,'rotation')]; p=np.tile(np.array(n.get('translation',[0,0,0.])),(F,1)) if rest or (i,'translation') not in L else L[(i,'translation')]
        if i in par: pq,pp=g(par[i],rest); q2=qm(pq,q); p2=pp+rot(pq,p)
        else: q2,p2=q,p
        D[i]=(q2,p2); return D[i]
    nm=[n.get('name','') for n in N]; return {nm[i]:g(i) for i in range(len(N))},{nm[i]:g(i,True) for i in range(len(N))},t
