#!/usr/bin/env python3
"""Head, hair, hood, turban, crown straight from the locked art: arthead.py <id> -> <id>_head.bin (gz) + <id>_head.jpg
The outline is cut from the picture, inflated into a closed solid (deep skull, thin tips that sweep back), with smaller hair layers behind it.
Paint: the art itself in front; the same art with the face replaced by hair behind. One unit = PXU art pixels, origin = the neck joint."""
import sys,json,gzip,struct,numpy as np,fast_simplification
from PIL import Image,ImageDraw
from skimage.measure import marching_cubes
from scipy import ndimage as nd
gf,edt=nd.gaussian_filter,nd.distance_transform_edt
PXU=189.
# thr brightness of the outline, cut line under the chin, neck joint, skull centre + radii (px), hairline, sweep of the tips, layers behind, yaw/roll of the drawn head
C=dict(
ice=dict(a='01_muz',thr=108,cut=[(0,470),(330,476),(440,492),(470,500),(500,520),(610,530),(660,520),(1086,520)],neck=(560,545),sk=(575,345,200,185),hl=285,sw=0.25,yaw=.27,roll=-.17),
fire=dict(a='02_olov',thr=165,ch=(1, 0, 0),cut=[(0,470),(380,474),(430,485),(480,492),(540,510),(620,530),(700,530),(1086,530)],neck=(600,540),sk=(620,360,185,170),hl=275,sw=0.32,yaw=.27,roll=-.17),
lightning=dict(a='04_chaqmoq',thr=52,ch=(0.5, 0, 0.5),cut=[(0,480),(300,500),(400,560),(480,572),(560,592),(700,602),(1086,640)],neck=(580,610),sk=(560,430,225,165),hl=300,sw=0.18,yaw=.2,roll=-.17,patch=(610,215,740,320)),
water=dict(a='05_suv',thr=88,ch=(0, 1, 0),cut=[(0,480),(450,490),(480,500),(530,522),(640,522),(1086,520)],neck=(560,540),sk=(565,360,190,165),hl=255,sw=0.27,yaw=.27,roll=-.17),
wind=dict(a='06_shamol',thr=118,cut=[(0,200),(110,215),(190,300),(240,345),(300,385),(370,430),(470,445),(540,460),(640,482),(1086,482)],neck=(560,500),sk=(560,335,175,155),hl=240,sw=0.32,yaw=.27,roll=-.17),
sand=dict(a='07_qum',thr=118,ch=(0.6, 0.4, 0),cut=[(0,460),(420,490),(470,500),(520,512),(640,522),(1086,520)],neck=(560,540),sk=(580,320,235,205),hl=225,sw=0.27,yaw=.27,roll=-.17),
shadow=dict(a='08_soya',thr=88,ch=(0.5, 0, 0.5),cut=[(0,250),(150,262),(240,400),(330,480),(440,462),(480,478),(520,496),(620,520),(720,506),(800,470),(1086,470)],neck=(560,540),sk=(585,370,215,190),hl=240,sw=0.32,yaw=.3,roll=-.2,fill=[(385,440),(390,340),(470,280),(610,270),(720,330),(760,400),(730,470),(690,503),(590,506),(490,466)]),
tree=dict(dome=.3,a='09_daraxt',thr=48,ch=(0.4, 0.6, 0),cut=[(0,470),(300,482),(440,492),(500,502),(600,522),(660,525),(700,552),(760,580),(1086,580)],neck=(545,540),sk=(545,300,330,235),hl=265,sw=0.11,yaw=.25,roll=-.1,fill=[(300,300),(400,200),(600,180),(760,260),(780,440),(700,500),(600,515),(480,480),(380,440)]),
iron=dict(a='10_temir',thr=88,cut=[(0,424),(425,428),(440,446),(560,474),(700,499),(735,440),(1086,436)],neck=(600,520),sk=(585,370,180,130),hl=300,sw=0,yaw=.3,roll=-.12,patch=(600,415,690,470),layers=0,fill=[(440,280),(560,240),(730,290),(700,490),(440,440)]))
def smax(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b*(1-h)+a*h+k*h*(1-h)
def rot(yaw,roll,pitch=0):
    c,s=np.cos,np.sin; Y=np.array([[c(yaw),0,s(yaw)],[0,1,0],[-s(yaw),0,c(yaw)]]); Z=np.array([[c(roll),-s(roll),0],[s(roll),c(roll),0],[0,0,1]]); X=np.array([[1,0,0],[0,c(pitch),-s(pitch)],[0,s(pitch),c(pitch)]]); return Z@Y@X
def outline(q,A):
    W,H=A.shape[1],A.shape[0]; mx=A@np.array(q.get('ch',(.333,.333,.333)),np.float32); m=mx>q['thr']; m=nd.binary_closing(m,iterations=2)
    if 'fill' in q: im=Image.new('L',(W,H)); ImageDraw.Draw(im).polygon(q['fill'],fill=1); m|=np.array(im)>0
    sx,sy,rx,ry=q['sk']; Y,X=np.mgrid[:H,:W]; m|=np.hypot((X-sx)/rx,(Y-sy)/ry)<q.get('full',.86)      # the face is solid, dark brows and mouth included
    cx,cy=zip(*q['cut']); m&=np.arange(H)[:,None]<np.interp(np.arange(W),cx,cy)[None]; m=nd.binary_opening(m,iterations=3)|(m&nd.binary_dilation(nd.binary_opening(m,iterations=3),iterations=4))
    lb,n=nd.label(m); lab=lb[q['sk'][1],q['sk'][0]]; m=lb==(lab or np.argmax(np.bincount(lb.flat)[1:])+1); f=nd.binary_fill_holes(m); h=f&~m; lb,n=nd.label(h); big=np.bincount(lb.flat); return m|(h&(big[lb]<1500)) if n else m
def solid(m,front,back,mid,s,nf):
    """closed mesh from an outline and depth maps (px); returns art x,y, depth towards the viewer"""
    ys,xs=np.where(m); lo=np.array([xs.min(),ys.min()])-14; hi=np.array([xs.max(),ys.max()])+14; P=30; M=np.pad(m,P); sd=gf((edt(~M)-edt(M)).astype(np.float32),1.1)
    X,Y=np.meshgrid(np.arange(lo[0],hi[0],s),np.arange(lo[1],hi[1],s)); at=lambda f,p=0:nd.map_coordinates(f,[Y+p,X+p],order=1,mode='nearest').astype(np.float32)
    F_,B_,M_,D_=at(mid+front),at(mid-back),at(mid),at(sd,P); d=np.arange(float((B_[D_<4]).min())-12,float((F_[D_<4]).max())+12,s,dtype=np.float32)[:,None,None]
    f=np.maximum(d-F_,B_-d); k=6.; V=np.maximum(f,D_)+np.maximum(k-np.abs(f-D_),0)**2/(4*k); V=np.clip(V,-24,24); v,t,_,_=marching_cubes(gf(V,.6),0,spacing=(s,)*3); t=t.astype('u4')
    if len(t)>nf: v,t=fast_simplification.simplify(v.astype('f4'),t,target_count=nf,agg=5)
    g=[nd.map_coordinates(x,(v/s).T,order=1) for x in np.gradient(gf(V,1.6))]; n=np.stack([g[2],-g[1],g[0]],1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    return v[:,2]+lo[0],v[:,1]+lo[1],v[:,0]+float(d.flat[0]),t,n
def make(k,s=3.):
    q=C[k]; A=np.array(Image.open(f"../art/element_{q['a']}.jpg").convert('RGB')).astype(np.float32); H,W=A.shape[:2]; m=outline(q,A); X,Y=np.meshgrid(np.arange(W),np.arange(H)); sx,sy,rx,ry=q['sk']
    e=np.sqrt(((X-sx)/rx)**2+((Y-sy)/ry)**2); D=edt(np.pad(m,1))[1:-1,1:-1]; D=gf(D,3); L=A.mean(-1)
    rnd=lambda R:np.sqrt(np.clip(1-(1-np.clip(D/R,0,1))**2,0,1)); skull=np.sqrt(np.clip(1-e**2,0,1))
    rel=np.clip(gf(L,2.5)-gf(L,16),-40,40)/40; face=np.clip((1.0-e)*6,0,1)*np.clip((Y-q['hl'])/30,0,1); rel=gf(rel,1.2)*(1-.8*face)*np.clip(D/14,0,1)
    if k=='iron': box=rnd(26); front=box*34+rel*3; back=box*20; magnet=np.clip((255-Y)/12+.5,0,1); front=front*(1-magnet)+rnd(24)*48*magnet; back=back*(1-magnet)+rnd(24)*48*magnet; ear=np.clip((np.abs(X-590-(Y-370)*.0)-150)/10,0,1)*(1-magnet); front=front*(1-ear)+rnd(30)*20*ear; back=back*(1-ear)+rnd(30)*30*ear; mid=np.zeros_like(front)
    else:
        hair=rnd(75 if k!='tree' else 110); T_=95 if k!='tree' else 190; front=smax(hair*T_*.62,skull*rx*.30*np.clip(D/26,0,1)**.5,22)+rel*(16 if k!='tree' else 26); back=smax(hair*T_*.5,skull*rx*.1,22); mid=rx*.36-rx*q.get('dome',.5)*np.minimum(e,1.9)**1.7
    parts=[(1.,0.,0.,front,back,46000)]; O=[]
    for i,(sc,dz,dy) in enumerate([(.93,-.30,-.04),(.84,-.62,.03),(.70,-.92,.12)][:q.get('layers',0)]): parts.append((sc,dz,dy,None,None,14000))
    for sc,dz,dy,f,b,nf in parts:
        if f is None: h=rnd(60); f=h*70+rel*14; b=h*70+rel*14
        x,y,z,t,n=solid(m,f,b,mid,s if sc==1 else 4.5,nf); tip=np.clip((np.sqrt(((x-sx)/rx)**2+((y-sy)/ry)**2)-.95)/.9,0,1)*np.clip((sy+ry*.5-y)/60,0,1) if k not in('iron','ice','sand') else 0*x
        px=np.stack([x,y],1); an={1.:0,.93:.09,.84:-.12,.70:.16}[sc]; x2=sx+((x-sx)*np.cos(an)-(y-sy)*np.sin(an))*sc; y2=sy+((x-sx)*np.sin(an)+(y-sy)*np.cos(an))*sc+dy*ry; z2=z*(.9 if sc<1 else 1)+dz*rx-(np.maximum(np.hypot((x-sx)/rx,(y-sy)/ry)-.6,0)*rx*.35 if sc<1 else 0)
        # paint: behind the middle the picture folds inwards, so nothing stretches on the sides
        fold=np.maximum(nd.map_coordinates(mid,[y,x],order=1)-z,0)*.55+np.maximum(0,.35-n[:,2])*18; gx=nd.map_coordinates(gf(D,8),[y,np.clip(x+3,0,W-1)],order=1)-nd.map_coordinates(gf(D,8),[y,np.clip(x-3,0,W-1)],order=1); gy=nd.map_coordinates(gf(D,8),[np.clip(y+3,0,H-1),x],order=1)-nd.map_coordinates(gf(D,8),[np.clip(y-3,0,H-1),x],order=1); gl=np.hypot(gx,gy)+1e-3; fold=np.minimum(fold,60)*np.clip(gl/3,0,1)
        off=.9*z+.5*(x-sx); lim=rx*1.15; off=np.abs((off+lim)%(4*lim)-2*lim)-lim; uv2=np.stack([sx+off,y],1); fr=np.clip((n[:,2]-.06)/.22,0,1)*(1 if sc==1 else 0); shade=1 if sc==1 else [.0,.86,.74,.62][[1,.93,.84,.70].index(sc)]
        pk=1+np.maximum(-z2,0)/PXU/7.7*(k!='iron'); cx0,cy0=sx,sy; x2=cx0+(x2-cx0)*pk; y2=cy0+(y2-cy0)*pk
        v=np.stack([(x2-q['neck'][0])/PXU,(q['neck'][1]-y2)/PXU,z2/PXU],1); R=rot(q['yaw'],q['roll']); O.append((v@R,n@R,t,px/[W,H],uv2/[W,H],fr,tip,np.full(len(v),shade)))
    # textures: colours of the edge glow pulled out of the outline, then the face painted over with hair for the back
    core=nd.binary_erosion(m,iterations=4); ix=edt(~core,return_indices=True)[1]; T1=A[ix[0],ix[1]]; w=np.clip(((1.06-e)*7),0,1)*np.clip((Y-q['hl']+10)/40,0,1)
    if 'patch' in q: x0,y0,x1,y1=q['patch']; P=np.array(Image.fromarray(A[y0:y1,x0:x1].astype('u1')).resize((2*rx+80,2*ry+80),3)).astype(np.float32); B=T1.copy(); a,b=sy-ry-40,sx-rx-40; B[a:a+P.shape[0],b:b+P.shape[1]]=P
    else: yy=np.clip(2*q['hl']-Y+10,30,H-1); r=ndimg(T1,yy,X); B=r
    w=gf(w,8)[...,None]; T2=T1*(1-w)+B*w
    im=np.concatenate([T1[:640],T2[:640]],0).clip(0,255).astype('u1'); Image.fromarray(im).save(k+'_head.jpg',quality=88,subsampling=0)
    n0=0; V,N,F,U,U2,E=[],[],[],[],[],[]
    for v,n,t,u,u2,fr,tip,sh in O:
        if np.einsum('ij,ij->i',np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),n[t[:,0]]).mean()<0: t=t[:,::-1]
        V.append(v); N.append(n); F.append(t+n0); n0+=len(v); U.append(u); U2.append(u2); E.append(np.stack([fr,tip,sh],1))
    V,N,F,U,U2,E=map(np.concatenate,(V,N,F,U,U2,E)); U=np.clip(U*[1,H/640],0,1); U2=np.clip(U2*[1,H/640],0,1)
    b=struct.pack('<II',len(V),len(F)*3)+V.astype('<f4').tobytes()+F.astype('<u4').tobytes()+(np.c_[U,U2]*65535).astype('<u2').tobytes()+np.c_[N*127,np.zeros(len(N))].astype('i1').tobytes()+np.c_[E*255,np.zeros(len(E))].astype('u1').tobytes()
    open(k+'_head.bin','wb').write(gzip.compress(b,9)); json.dump(dict(yaw=q['yaw'],roll=q['roll']),open(k+'_head.json','w')); print(k,len(V),len(F),len(gzip.compress(b,6))//1024,'KB',V.min(0).round(2),V.max(0).round(2))
def ndimg(T,yy,X): return np.stack([nd.map_coordinates(T[...,i],[yy,X],order=1) for i in range(3)],-1)
if __name__=='__main__':
    for k in sys.argv[1:]: make(k)
