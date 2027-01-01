"""street_people.py <street.bin.gz>: gives every point of the joined fans the number of its person (0..255), so that each one can jump on his own. Persons = pieces that touch, joined by their place on the ground."""
import sys,gzip,json,numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc; from scipy.spatial import cKDTree
f=sys.argv[1]; b=gzip.open(f).read(); n=int(np.frombuffer(b[:4],'<u4')[0]); H=json.loads(b[4:4+n]); D=b[4+n:]; q=H['fans']; cut=lambda o,t:np.frombuffer(D[o[0]:o[0]+o[1]],t)
V=cut(q['p'],'<u2').reshape(-1,3)*q['s']+np.array(q['lo']); F=cut(q['i'],'<u4').reshape(-1,3); N=len(V)
u,inv=np.unique(np.round(V,3),axis=0,return_inverse=True); inv=inv.ravel(); G=inv[F]; m=len(u); k,l=cc(coo_matrix((np.ones(len(G)*2),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),shape=(m,m)),directed=False)
lo=np.full((k,3),9e9); hi=-lo; np.minimum.at(lo,l,u); np.maximum.at(hi,l,u); C=(lo+hi)/2; big=np.argsort(-(hi[:,2]-lo[:,2])*(1-.0)) # pieces; the trunk is the tallest
# pieces whose boxes touch belong together, but never pieces of two trunks
trunk=[i for i in big if hi[i,2]-lo[i,2]>.34 and np.ptp([lo[i,0],hi[i,0]])>.2]
P=[]; 
for i in trunk:
    if all(np.hypot(*(C[i,:2]-C[j,:2]))>.33 for j in P): P.append(i)
T=cKDTree(C[P][:,:2]); d,who=T.query(C[:,:2]); print('pieces',k,'persons',len(P),'farthest piece',d.max().round(2),'mean',d.mean().round(2)); assert 30<len(P)<255
A=C[P][:,:2]; off=(-len(D))%4; D+=b'\0'*off; q['w']=[len(D),N]; D+=who[l][inv].astype('u1').tobytes(); q['at']=[[round(float(x),2) for x in a] for a in A]
j=json.dumps(H,separators=(',',':')).encode(); j+=b' '*((-len(j))%4); open(f.replace('.bin.gz','_p.bin.gz'),'wb').write(gzip.compress(np.array([len(j)],'<u4').tobytes()+j+D,9)); print('y',A[:,1].min(),A[:,1].max(),'x',A[:,0].min(),A[:,0].max())
