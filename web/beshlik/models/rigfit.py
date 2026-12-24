#!/usr/bin/env python3
"""Skeleton + skin weights for a turn3d mesh. usage: rigfit.py <scratch> <id> -> <id>_full.bin (gz), <id>_full.jpg, <id>_full.json
Joints are read off the front view of the sheet in pixels (his right side; the left mirrors it)."""
import sys,json,gzip,numpy as np
from PIL import Image
from scipy import sparse
from scipy.spatial import cKDTree
S,K=sys.argv[1:3]
slim=dict(neck=388,chest=505,hips=552,sho=(118,422),elb=(86,500),wri=(62,538),fist=(54,565),hip=(152,568),knee=(136,668),ank=(122,742),toe=(108,800),r=(.52,.24,.24,.3,.36,.3,.34))
J0={'ice':{},'fire':{},'lightning':{},'water':dict(neck=398,chest=510,hips=562,hip=(162,578),knee=(148,675),ank=(136,752),toe=(122,815)),'wind':dict(neck=398,hips=558,hip=(158,576),knee=(146,675),ank=(136,765),toe=(122,820)),
 'sand':dict(neck=400,chest=512,hips=564,hip=(150,582),knee=(134,680),ank=(122,752),toe=(106,818)),'shadow':dict(neck=396,chest=510,hips=562,hip=(150,582),knee=(134,680),ank=(122,752),toe=(106,808)),'tree':dict(neck=390,hips=552,hip=(152,572),knee=(136,672),ank=(124,752),toe=(108,810)),
 'iron':dict(neck=362,chest=480,hips=540,sho=(88,405),elb=(58,475),wri=(52,520),fist=(54,560),hip=(150,561),knee=(140,655),ank=(128,745),toe=(112,805),r=(.85,.34,.38,.4,.4,.34,.4)),
 'stone':dict(neck=325,chest=440,hips=517,sho=(82,375),elb=(56,470),wri=(50,520),fist=(50,560),hip=(146,546),knee=(134,625),ank=(118,690),toe=(108,755),r=(1.0,.42,.48,.5,.46,.42,.42))}[K]
j={**slim,**J0}; bx=json.load(open(f'{S}/turn/{K}.json'))[0]; cx,by=(bx[1]+bx[2])/2,bx[4]-1
d=np.load(f'{S}/turn/{K}_mesh.npz'); v,n,uv,f=d['v'],d['n'],d['uv'],d['f']
def P(q): return np.array([(q[0]-cx)/100,(by-q[1])/100,0.])
# depth of each joint = middle of the body there
def mid(p,r=.3):
    q=v[(np.abs(v[:,1]-p[1])<.12)&(np.abs(v[:,0]-p[0])<r)]; p=p.copy(); p[2]=(q[:,2].min()+q[:,2].max())/2 if len(q) else 0; return p
B={'hips':(None,mid(P((cx,j['hips'])))),'chest':('hips',mid(P((cx,j['chest'])))),'head':('chest',mid(P((cx,j['neck'])),.18))}
for s,sg in(('R',1),('L',-1)):
    m=lambda p:p*np.array([sg,1,1])
    for a,p,q in(('arm','chest','sho'),('fore','arm','elb'),('fist','fore','wri'),('leg','hips','hip'),('shin','leg','knee'),('boot','shin','ank')): B[a+s]=(p if p in('chest','hips') else p+s,m(mid(P(j[q]))))
end={}
for s,sg in(('R',1),('L',-1)): end['fist'+s]=P(j['fist'])*[sg,1,1]+[0,0,B['fist'+s][1][2]]; end['boot'+s]=P(j['toe'])*[sg,1,1]+[0,0,.35]
names=list(B); r=j['r']; R=dict(chest=r[0],hips=r[0]*.95,head=1.2); 
for s in'RL': R.update({'arm'+s:r[1],'fore'+s:r[2],'fist'+s:r[3],'leg'+s:r[4],'shin'+s:r[5],'boot'+s:r[6]})
top=v[:,1].max(); seg={'hips':(B['hips'][1]-[0,.15,0],B['chest'][1]),'chest':(B['chest'][1],B['head'][1]-[0,.25,0]),'head':(B['head'][1]+[0,.75,0],np.array([0,max(top-1.2,B['head'][1][1]+.9),B['head'][1][2]]))}
for s in'RL':
    for a,b in(('arm','fore'),('fore','fist'),('leg','shin'),('shin','boot')): seg[a+s]=(B[a+s][1],B[b+s][1])
    for a in('fist','boot'): seg[a+s]=(B[a+s][1],end[a+s])
D=[]
for k in names:
    a,b=seg[k]; e=b-a; t=np.clip((v-a)@e/(e@e),0,1); D.append(np.linalg.norm(v-a-t[:,None]*e,axis=1)/R[k])
D=np.stack(D,1); ix={k:i for i,k in enumerate(names)}; y=v[:,1]; X=np.abs(v[:,0]); ny=B['head'][1][1]
D[y>ny+.12,:]+=9; D[y>ny+.12,ix['head']]-=9
if K in('stone',):   # shoulder boulders stand beside the head
    big=(y>ny+.1)&(X>.62); D[big,ix['chest']]-=20
low=y<ny-.06; D[low&(X<1.),ix['head']]+=9
for s,sg in(('R',-1),('L',1)):
    for a in('arm','fore','fist','leg','shin','boot'): D[v[:,0]*sg<-.02,ix[a+s]]+=9
    hy=B['leg'+s][1][1]
    for a in('leg','shin','boot'): D[y>hy+.32,ix[a+s]]+=9
    # torso column belongs to the trunk
    ax=abs(B['arm'+s][1][0]); D[(X<ax-.12)&(y>hy),ix['arm'+s]]+=.7
    D[(X<abs(B['fore'+s][1][0])-.3),ix['fore'+s]]+=9; D[(X<abs(B['fist'+s][1][0])-.45),ix['fist'+s]]+=9
    # cut the leg chain by height, the arm chain along its own axis
    ky,ay=B['shin'+s][1][1],B['boot'+s][1][1]; D[y<ky,ix['leg'+s]]+=5; D[y>ky,ix['shin'+s]]+=5; D[y<ay-.02,ix['shin'+s]]+=5; D[y>ay+.1,ix['boot'+s]]+=5
    for a,b in(('arm','fore'),('fore','fist')):
        q=B[b+s][1]; e=q-B[a+s][1]; e/=np.linalg.norm(e); t=(v-q)@e; D[t>0,ix[a+s]]+=2; D[t<0,ix[b+s]]+=2
D[y<B['hips'][1][1]-.45,ix['hips']]+=3
D[y<B['hips'][1][1]-.05,ix['chest']]+=9
lab=D.argmin(1); W=np.eye(len(names))[lab]; G7=np.array([{'hips':1,'chest':1,'head':0}.get(k) if k in('hips','chest','head') else dict(arm=2,fore=3,fist=3,leg=4,shin=5,boot=6)[k[:-1]] for k in names],'u1'); np.save(f'{S}/turn/{K}_lab.npy',G7[lab])
if sys.argv[-1]=='lab': sys.exit()
# spread softly along the surface (welded), stiff things stay stiff
_,inv=np.unique(np.round(v,4),axis=0,return_inverse=True); inv=inv.ravel(); M=inv.max()+1; w=np.zeros((M,len(names))); w[inv]=W; fw=inv[f]; e=np.concatenate([fw[:,[0,1]],fw[:,[1,2]],fw[:,[2,0]]]); A=sparse.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(M,M)).tocsr(); A.data[:]=1; A=sparse.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
# clean islands of wrong labels, then blur
for _ in range(6): q=A@w; w=np.eye(len(names))[q.argmax(1)]
L=np.linalg.norm(v[f[:,0]]-v[f[:,1]],axis=1).mean()
for _ in range(int((.16/L)**2*1.6)+4): w=.4*w+.6*(A@w)
W=w[inv]; top4=np.argsort(-W,1)[:,:4]; w4=np.take_along_axis(W,top4,1); w4/=w4.sum(1,keepdims=True)
json.dump({k:{'parent':p,'pos':[round(float(x),4) for x in q]} for k,(p,q) in B.items()}|{'_':{'top':float(top),'end':{k:[float(x) for x in q] for k,q in end.items()},'sole':float(v[:,1].min())}},open(f'{K}_full.json','w'))
Q=np.abs(v).max()*1.001; b=np.array([len(v),len(f)],'u4').tobytes()+np.float32([Q]).tobytes()+f.astype('u4').tobytes()+np.round(v/Q*32767).astype('i2').tobytes()+np.round(uv*65535).astype('u2').tobytes()+np.round(n*127).astype('i1').tobytes()+top4.astype('u1').tobytes()+np.round(w4*255).astype('u1').tobytes()
gzip.open(f'{K}_full.bin','wb',9).write(b); Image.open(f'{S}/turn/{K}_tex.png').save(f'{K}_full.jpg',quality=90); print(K,'rig',{k:int((lab==i).sum()) for i,k in enumerate(names)})
