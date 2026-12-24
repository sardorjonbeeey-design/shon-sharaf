#!/usr/bin/env python3
"""Stone for the match: hero.py's detailed Stone (480,000 triangles) baked onto a light body -> stone_match.glb
stone_match.py <master.pkl> <moves.json> <out.glb>.  See MATCH_MODELS.md."""
import sys,json,pickle,numpy as np
ARG=sys.argv[1:]; sys.argv=sys.argv[:1]     # hero.py reads argv itself
import hero,tosh,fast_simplification; from hero import *; import match_bake as mb
from match_bake import unit,ln
sys.argv+=ARG; master,moves,out=ARG; M=pickle.load(open(master,'rb')); PP={p[0]:p for p in hero.P}
SIZE,SS=1024,2
def U(*n): fs=[PP[k][2] for k in n]; return lambda p:np.min([f(p) for f in fs],0)
# light part: detailed parts printed on it, bone, triangles, grid step, texture share, reach
# (the three side bars on the old boots are left out on purpose: PARTS_RULES, no brand look-alikes)
L={'shirt':(('shirt','cuffs','collar'),'shirt',1680,.03,.8,.07),'shorts':(('shorts','stripes'),'shorts',900,.03,.75,.07),'skull':(('skull','eyeR','eyeL','pupilR','pupilL'),'head',1150,.02,1.45,.1)}
for k in'RL': L.update({'pad'+k:(('pad'+k,),'sho'+k,520,.026,1.,.1),'upper'+k:(('upper'+k,),'arm'+k,130,.03,.6,.1),'fore'+k:(('fore'+k,),'fore'+k,600,.026,1.,.1),'fist'+k:(('fist'+k,),'fist'+k,800,.026,1.,.1),'open'+k:(('open'+k,),'open'+k,760,.024,.75,.1),'thigh'+k:(('thigh'+k,),'leg'+k,170,.03,.7,.1),'shin'+k:(('shin'+k,),'shin'+k,460,.024,.95,.1),'boot'+k:(('boot'+k,),'boot'+k,960,.016,.95,.03)})
# ---------- the viewer's stone look (hero_viewer.js), worked out once per point instead of on every frame
def h3(p): q=(p*.3183+.1)%1*17; return (q[...,0]*q[...,1]*q[...,2]*q.sum(-1))%1
def n3(x):
    i=np.floor(x); f=x-i; f=f*f*(3-2*f); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+h3(i+[a,b,c])*(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
    return o
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def rocklook(c,a,p,cv):
    br=c.mean(1); ed=sst(7,26,cv)*sst(.05,.2,br); s1=1-sst(0,.022,np.abs(n3(p*[7,3,6]+4)-.5)); s2=1-sst(0,.02,np.abs(n3(p[:,[2,0,1]]*[5,8,4]+9)-.5)); sc=s1*(n3(p*3.3)>.56)+s2*(n3(p*2.9+7)>.58)
    o=c*(.74+.2*n3(p*24)+.12*n3(p*70))[:,None]; o=o*(1+.5*ed+.32*sc)[:,None]+np.array([.05,.07,.13])*.7*ed[:,None]
    fz=n3(p*[34,20,34])*.6+n3(p*70)*.4; ms=sst(.45,.52,a+.05+(fz-.5)*.3); bl=n3(p*[75,26,75]); b2=n3(p*130); k=sst(.15,.85,bl*.65+b2*.35)[:,None]
    mo=(np.array([.028,.055,.006])*(1-k)+np.array([.17,.29,.045])*k)*((.75+.5*n3(p*6))*np.clip(br*4,.35,1.15))[:,None]; return o*(1-ms)[:,None]+mo*ms[:,None]
# ---------- skeleton: hero_viewer's 24% longer shins become part of the body, soles on the ground
LEG=.24; DROP=.74*LEG; Jn={k:(p,np.array(x,float)) for k,(p,x) in J.items()}
def pose_v(v,bone):
    v=np.array(v,float)
    if bone[:-1]=='shin': y=Jn[bone][1][1]; v[:,1]=y+(v[:,1]-y)*(1+LEG)
    if bone[:-1]=='boot': v[:,1]-=DROP
    v[:,1]+=DROP; return v
for m in M.values():
    m['x']=dict(p0=m['v'].astype(float),a=m['c'][:,3],cv=mb.curvature(m['v'],m['n'],m['t'])); m['c']=m['c'][:,:3]
JB={k:(p,x+[0,DROP-(DROP if k[:-1]=='boot' else 0),0]) for k,(p,x) in Jn.items()}
# four helper joints on top of the shared 15: shoulders that follow 42% of the arm (his big shoulder stones), and the goalkeeper's open hands
for k in'RL': JB['sho'+k]=('chest',JB['arm'+k][1].copy()); JB['open'+k]=('fore'+k,JB['fist'+k][1].copy())
names=list(JB); jid={k:i for i,k in enumerate(names)}
for k,m in M.items():
    b=m['bone']; m['v']=pose_v(m['v'],b)
    if b[:-1]=='shin': m['n']=unit(m['n']/[1,1+LEG,1])
    m['x']['mask']=np.full(len(m['v']),float(k in('shirt','stripes'))); m['x']['rock']=np.full(len(m['v']),float(m['mat']=='rock')); m['x']['eye']=np.full(len(m['v']),float(m['mat'] in('eye','pupil')))
def weights(bone,v0):
    """v0: positions before the shin change. Same rules as rig.js"""
    W=np.zeros((len(v0),len(names))); x,y=v0[:,0],v0[:,1]; ax=np.abs(x); sd=np.where(x<0,jid['armR'],jid['armL']); r=np.arange(len(v0)); ss=lambda a,b,q:sst(a,b,q) if a<b else 1-sst(b,a,q); up=.4
    if bone=='shirt':
        u=np.clip((hero.core(v0.astype(F))-SLV[0])/SLV[1],0,1)*(ax>SLV[2]); q=u*u*(3-2*u); so=np.where(x<0,jid['shoR'],jid['shoL']); h=np.where(q<.004,ss(2.35+up,1.9+up,y)*.35,0); lo=q<.5; W[r,sd]+=np.where(lo,0,2*q-1); W[r,so]+=np.where(lo,2*q,2-2*q); W[:,jid['hips']]+=h; W[:,jid['chest']]+=np.where(lo,1-2*q-h,0)
    elif bone=='shorts': w=ss(2.3,1.8,y)*ss(0.,.22,ax); W[r,np.where(x<0,jid['legR'],jid['legL'])]+=w; W[:,jid['hips']]+=1-w
    else: W[:,jid[bone]]=1
    o=np.argsort(-W,1,kind='stable')[:,:4]; w=np.take_along_axis(W,o,1); return np.where(w>0,o,0),w/w.sum(1)[:,None]
# ---------- light body
def closed(f,lo,hi,h,rock):
    """surface of a part without the pockets and tunnels between stones: they only waste triangles"""
    from scipy.ndimage import binary_closing,binary_fill_holes,label; from skimage.measure import marching_cubes
    ax=[np.arange(l-3*h,u+3*h,h,dtype=F) for l,u in zip(lo,hi)]; g=np.stack(np.meshgrid(*ax,indexing='ij'),-1); d=np.concatenate([f(c) for c in np.array_split(g.reshape(-1,3),40)]).reshape(g.shape[:3]).astype(F); s=np.pad(d<0,4)
    if rock: r=int(round(.05/h)); q=np.mgrid[-r:r+1,-r:r+1,-r:r+1]; s=binary_closing(s,(q*q).sum(0)<=r*r+.5)
    s=binary_fill_holes(s); l,n=label(s); z=np.bincount(l.ravel()); z[0]=0; s=(l==z.argmax())[4:-4,4:-4,4:-4]; d=np.where(s,np.minimum(d,-.3*h),np.maximum(d,.3*h)) if rock else np.where(s,d,np.maximum(d,.1*h)); v,t,_,_=marching_cubes(d,0); return v.astype(F)*h+np.array([x[0] for x in ax]),t[:,::-1]
def low(item):
    k,(hi,bone,faces,h,_,_)=item; lo=np.min([PP[n][3] for n in hi],0); up=np.max([PP[n][4] for n in hi],0); v,t=closed(U(*hi),lo,up,h,M[hi[0]]['mat']=='rock'); v,t=fast_simplification.simplify(v.astype(F),np.ascontiguousarray(t,np.int32),target_count=faces); q=v[t]
    if (np.cross(q[:,0],q[:,1])*q[:,2]).sum()<0: t=t[:,::-1]
    return k,v.astype(float),t
def hidden(low):
    """triangles that sit deep inside a part of the same bone chain are never seen"""
    near=dict(thigh=[('shorts',.3)],upper=[('shirt',.2),('fore',.15)],skull=[('shirt',.2)],fist=[('fore',.14)],open=[('fore',.14)],shin=[('boot',.12),('thigh',.15)],shirt=[('shorts',.14),('padR',.2),('padL',.2)],shorts=[('shirt',.14)],pad=[('shirt',.25)])
    for k,p in low.items():
        for o,d in near.get(k.rstrip('RL') if k!='skull' else k,()):
            n=o if o in PP else o+k[-1]; p['t']=p['t'][PP[n][2](p['v0'][p['t']].mean(1).astype(F))>-d]
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as pool: low={k:dict(v0=v,t=np.ascontiguousarray(t)) for k,v,t in pool.imap(low,L.items(),chunksize=1)}
    hidden(low)
    for k in'RL': a,b=(np.array(Jn[n+k][1]) for n in('arm','fore')); d=(b-a)/ln(b-a); v=low['upper'+k]['v0']-a; ax=(v@d)[:,None]*d; low['upper'+k]['v0']=a+ax+(v-ax)*.84   # the old upper arm pokes through the sleeve when he runs
    for k,p in low.items():
        u,inv=np.unique(p['t'],return_inverse=True); p['v0']=p['v0'][u]; p['t']=inv.reshape(-1,3); p['v']=pose_v(p['v0'],L[k][1]); p['n']=mb.smooth_normals(p['v'],p['t']); p['i0']=None
    for k,p in low.items(): p['tree']=mb.cKDTree(p['v'])
    print('atlas used',mb.unwrap(low,SIZE,6,{k:L[k][4] for k in L}))
    N=SIZE*SS; img=np.zeros((N*N,8)); mask=np.zeros(N*N,bool); from concurrent.futures import ThreadPoolExecutor
    def one_(k):
        ix,nt,get,miss=mb.project(low[k],[M[n] for n in L[k][0]],N,L[k][5],k[:4] in('shir','shor','boot')); c=get('c'); rk=get('rock')>.5; c=np.where(rk[:,None],rocklook(c,get('a'),get('p0'),get('cv')),c); return k,ix,np.c_[c,nt,get('mask'),get('eye')],miss
    with ThreadPoolExecutor(4) as ex:
        for k,ix,d,miss in ex.map(one_,L): img[ix]=d; mask[ix]=True; print(f'  {k} {len(low[k]["t"])} tris, no match {miss:.1%}')
    a,m=mb.shrink(img.reshape(N,N,8),mask.reshape(N,N),SS); a=mb.fill(a,m); col=mb.im8(mb.srgb(a[...,:3])); nor=mb.im8(unit(a[...,3:6])*.5+.5)
    g=a.reshape(SIZE//2,2,SIZE//2,2,8).mean((1,3)); glow=mb.im8(np.dstack([mb.srgb(np.clip(g[...,:2]*g[...,7:8],0,1)),g[...,6]]))
    O=mb.Out(); O.bones(JB); tc=O.image(col,'colour',format='JPEG',quality=85); tn=O.image(nor,'bumps',format='JPEG',quality=76,subsampling=0); tg=O.image(glow,'glow_team',format='JPEG',quality=90,subsampling=0)
    O.j['materials'].append(dict(name='Stone',pbrMetallicRoughness=dict(baseColorTexture=tc,metallicFactor=0,roughnessFactor=.85),normalTexture=tn,emissiveTexture=tg,emissiveFactor=[1,1,0],extras=dict(team='blue channel of emissiveTexture = team colour area',team_base=.5)))
    V,Nn,UV,T,JI,JW=[],[],[],[],[],[]; o=0
    for k,p in low.items(): v0=p['v0'][p['tree'].query(p['v'])[1]]; ji,jw=weights(L[k][1],v0); V.append(p['v']);Nn.append(p['n']);UV.append(p['uv']);T.append(p['t']+o);JI.append(ji);JW.append(jw);o+=len(v0)
    V,Nn,UV,T,JI,JW=map(np.vstack,(V,Nn,UV,T,JI,JW)); O.mesh('Stone',V,Nn,UV,T,JI,JW,0)
    # shirt number: its own small layer, so each player can wear their own
    import trimesh; from PIL import Image,ImageDraw
    sh=trimesh.Trimesh(low['shirt']['v'],low['shirt']['t'],process=False); nv,nu,nt=[],[],[]
    for z in(1,-1):
        gx,gy=np.meshgrid(np.linspace(-.36,.36,6),np.linspace(2.75,3.65,8)); q=np.c_[gx.ravel(),gy.ravel()+DROP,np.full(gx.size,3.*z)]; loc,r,_=sh.ray.intersects_location(q,np.tile([0,0,-z],(len(q),1)),multiple_hits=False); assert len(r)==len(q); w=np.zeros_like(q); w[r]=loc; w[:,2]+=.03*z; b=len(nv)*48; nv.append(w); nu.append(np.c_[(gx.ravel()*z+.36)/.72,(3.65-gy.ravel())/.9])
        for i in range(7):
            for j in range(5): A,B_,C,D=i*6+j,i*6+j+1,i*6+j+7,i*6+j+6; nt+=[[b+x for x in(tr if z>0 else tr[::-1])] for tr in([A,B_,C],[A,C,D])]
    nv,nu,nt=np.vstack(nv),np.vstack(nu),np.array(nt); ji,jw=weights('shirt',nv-[0,DROP,0]); yy,xx=np.mgrid[0:1280,0:1024]; X=((xx+.5)/1024*.72-.36)/1.12; Y=(3.65-(yy+.5)/1280*.9-3.2)/1.12
    r_=lambda cx,cy,hx,hy:np.maximum(np.abs(X-cx)-hx,np.abs(Y-cy)-hy); fl=np.maximum(np.maximum(np.abs((X+.08)*.75+(Y-.22)*.66)-.13,np.abs((Y-.22)*.75-(X+.08)*.66)-.06),Y-.33); al=np.minimum(np.minimum(r_(.02,0,.075,.33),r_(.02,-.29,.19,.06)),fl)<0
    al=Image.fromarray((al*255).astype(np.uint8)).resize((128,128),Image.LANCZOS); im=Image.new('RGBA',(128,128),(225,229,247,255)); im.putalpha(al); t1=O.image(im,'number',format='PNG',optimize=True)
    O.j['materials'].append(dict(name='Number',pbrMetallicRoughness=dict(baseColorTexture=t1,metallicFactor=0,roughnessFactor=.85),alphaMode='BLEND')); O.mesh('Number',nv,mb.smooth_normals(nv,nt),nu,nt,ji,jw,1)
    # ---------- moves, with his feet (or body, in a dive) always resting on the ground
    from scipy.spatial.transform import Rotation as Ro
    pts=V[::3]; pi,pw=JI[::3],JW[::3]
    for n,c in json.load(open(moves)).items():
        K=len(c['t']); Q={k:Ro.from_euler('XYZ',np.array(c['b'][k],float)) for k in names if k in c['b']};
        for k in'RL': Q['open'+k]=Q['fist'+k]; Q['sho'+k]=Ro.from_rotvec(Q['arm'+k].as_rotvec()*.42)
        root=np.zeros((K,3)); rr=Ro.from_rotvec(np.outer(c['roll'],[0,0,1])); op=sst(.25,.75,np.array(c['open'],float)); sf=np.maximum(.001,1-op); so=np.maximum(.001,op)
        for i in range(K):
            G={}
            for k,(p,x) in JB.items():
                m=np.eye(4); m[:3,:3]=Q[k][i].as_matrix()*(sf[i] if k[:4]=='fist' else so[i] if k[:4]=='open' else 1); m[:3,3]=x-(JB[p][1] if p else 0); G[k]=G[p]@m if p else m
            A=np.stack([G[k] for k in names]); rel=pts[:,None]-np.stack([JB[k][1] for k in names])[pi]; w=((np.einsum('nkij,nkj->nki',A[pi][...,:3,:3],rel)+A[pi][...,:3,3])*pw[...,None]).sum(1); lo=rr[i].apply(w)[:,1].min(); root[i]=[c['x'][i],c['air'][i]-lo,c['z'][i]]
        ch=[]
        for k in names:
            q=Q[k].as_quat()
            for i in range(1,K):
                if q[i]@q[i-1]<0: q[i]*=-1
            if np.ptp(q,0).max()>1e-5 or ln(q[0]-[0,0,0,1])>1e-5: ch.append((jid[k],'rotation',q))
        for k in names:
            if k[:4] in('fist','open'): s=sf if k[:4]=='fist' else so; ch.append((jid[k],'scale',np.repeat(s[:,None],3,1)))
        ch.append((O.root,'translation',root))
        ch.append((O.root,'rotation',rr.as_quat()))
        O.clip(n,c['t'],ch)
    # hidden until a dive
    for k in'RL': O.j['nodes'][jid['open'+k]]['scale']=[.001]*3
    n=O.save(out); print('triangles',len(T)+len(nt),'corner points',len(V)+len(nv),'bytes',n); col.save(out[:-4]+'_colour.png'); nor.save(out[:-4]+'_bumps.png'); glow.save(out[:-4]+'_glow.png')
