#!/usr/bin/env python3
"""Any of the eight Blender-built heroes (pro/hull_parts.py) baked onto a light body for the match -> <id>_match.glb
hero_match.py <pro dir> <hull_<id>.pkl> <moves.json> <out.glb>.  See MATCH_MODELS.md."""
import sys,json,pickle,numpy as np,fast_simplification
from scipy import ndimage as nd; from scipy.sparse import coo_matrix; from scipy.spatial.transform import Rotation as Ro; from PIL import Image
PRO,HULL,MOVES,OUT=sys.argv[1:]; import os; sys.path[:0]=[PRO,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]; import paint as PT; from canon import W,H,CX,GR; import match_bake as mb; from match_bake import unit,ln
SIZE,SS=1024,2; d=PT.views(pickle.load(open(HULL,'rb'))); K=d['k']; L=d['lm']; BIG=K in('stone','iron'); KEEPER=K in('stone','tree')
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); tex2lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
# light part: triangles, texture share, reach (px)
TRI=dict(torso=900,shorts=850,arm=1500,leg=560,boot=1150,head=3500,bolt=260,scarf=420); SH=dict(torso=.75,shorts=.65,arm=1.,leg=.85,boot=.75,head=1.05,bolt=.7,scarf=.7)
if BIG: TRI.update(arm=2000,head=1500,leg=750); SH.update(head=1.5)
if K=='wind': TRI.update(head=3420)
if K=='iron': TRI.update(head=2300,arm=1700); SH.update(head=1.2)
# ---------- detailed solids, as pro/hero_full.py shows them
def lap(z,T,it):
    e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; M=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(z),)*2).tocsr(); M.data[:]=1; k=np.asarray(M.sum(1)).ravel()
    for _ in range(it): z=.5*z+.5*(M@z/k)
    return z
def paintn(N,T,z,it): return unit(np.stack([lap(N[:,a],T,it) for a in range(3)],1)*[1,1,z])
def faceonly(V,N,T):
    if not L.get('ff'): return np.zeros(len(V))
    ps,hw,lo=L['ff']; p=GR-V[:,2]; h=np.interp(p,ps,hw,left=0,right=0); f=sst(0,1,(h*1.02-np.abs(V[:,0]))/7)*(N[:,1]<.45)*sst(0,1,(ps[-1]+4-p)/6); return lap(f*(V[:,1]<np.interp(p,ps,lo)+62),T,6)
# shirt number: lifted off the drawing (becomes its own layer), blue cloth painted where it was
P,X=np.mgrid[0:H,0:W]; NUM={}
for i in((0,2) if K in('stone','shadow') else (0,)):
    v=d['v'][i]; wh=(v.min(-1)>150)&(np.ptp(v,-1)<60)&(np.abs(X-CX)<42)&(P>L['col']+(33 if BIG else 28))&(P<L['hem']-18); lab,n=nd.label(wh,np.ones((3,3))); s=nd.sum(wh,lab,range(1,n+1)); m=np.isin(lab,1+np.flatnonzero(s>60))
    if m.sum()<250: continue
    y,x=np.nonzero(m); b=(x.min()-5,x.max()+6,y.min()-5,y.max()+6); big=np.asarray(Image.fromarray(np.clip(v[b[2]:b[3],b[0]:b[1]],0,255).astype('u1')).resize((128,128),Image.LANCZOS)).astype(float); NUM[i]=(b,np.clip((big[...,0]-85)/110,0,1))
    g=nd.binary_dilation(m,iterations=5); ix=nd.distance_transform_edt(g,return_distances=False,return_indices=True); q=v[tuple(ix)]; w=nd.gaussian_filter(q,(7,7,0)); d['v'][i]=np.where(g[...,None],w,v)
KS=PT.keeps(d)
for i in range(4): # cloth takes colour from cloth only: no cuff white under the arm, no skin at the hem of the shorts
    v=nd.gaussian_filter(d['v'][i],(.5,.5,0)); bl=(v[...,2]-v[...,0]>60)&(v[...,2]-v[...,1]>45)&(v[...,1]<150); KS['torso'][i]=KS['torso'][i]&~((P>L['arm']-(0 if K=='stone' else 25))&nd.binary_dilation(~bl,iterations=2)); KS['shorts'][i]=KS['shorts'][i]&(P<L['sb']-3)&~((np.ptp(v,-1)>55)&~bl)
    if K not in('water','lightning','shadow'): KS['head'][i]=KS['head'][i]&~nd.binary_dilation(bl&(P>L['col']-26),iterations=2)
PZ=dict(torso=(.35,12),shorts=(.05,70),arm=(.3,12),leg=(.3,12),boot=(.3,12),head=(.5,16),bolt=(.3,8),scarf=(.4,12))
def paint(g,at,p,n,ff):
    """hero_full.material() without its camera: every point keeps the drawing its own surface faces"""
    h,w=at.shape[:2]; r=(GR-p[:,2]+.5)/H*h-.5; acc=tot=0
    for k,(a,sg,c,cs) in enumerate(((1,-1,0,1),(0,1,1,1),(1,1,0,-1),(0,-1,1,-1))):
        x=(k*W+CX+.5+cs*p[:,c])/(4*W)*w-.5; look=lambda t:tex2lin(np.stack([nd.map_coordinates(t[...,j],[r,x],order=1,mode='nearest') for j in range(3)],1)/255); col=look(at); s=np.maximum(n[:,a]*sg,0); f=ff
        if g=='head' and k in(1,3): f=ff*(1-sst(.62,.85,s))      # the side of the head comes from the side drawing (its eye and mouth are already cleaned off)
        q=((s+.04)**4*(s+.10)**3*(1 if k==0 else 1-f)*(np.where(p[:,0]*sg>45,.02,0) if g=='shorts' and k in(1,3) else 1))[:,None]; acc=acc+col*q; tot=tot+q
    c=acc/np.maximum(tot,1e-12); s=mb.srgb(c)*255; blue=np.clip((s[:,2]-s[:,0]-55)/45,0,1)*np.clip((s[:,2]-s[:,1]-40)/35,0,1)*np.clip((165-s[:,1])/25,0,1); row=GR-p[:,2]
    if K=='stone' and g=='arm': # the sleeve side that rests on the shirt: the drawings never show it, so plain cloth
        w=(1-sst(L['a0']+8,L['a0']+16,row))*sst(L['a0']-42,L['a0']-30,row)*(1-sst(14,20,np.abs(p[:,0])-np.interp(row,np.arange(H),L['tw']))); c=c*(1-w[:,None])+np.array([.004,.045,.42])*w[:,None]; blue=np.maximum(blue,w); return c**1.05*.88,np.clip(blue*1.5,0,1)*np.maximum(row<L['a0']+14,w>.5)
    blue=np.clip(blue*1.5,0,1); return c**1.05*.88,blue*(1. if g=='torso' else (row<L['sb']-1)*1. if g=='shorts' else (row<L['a0']+(4 if K in('water','shadow') else 14))*1. if g=='arm' else 0.)
HI={}
for g,(V,N,T) in d['parts'].items():
    Np=paintn(N,T,*PZ[g]); ff=faceonly(V,N,T) if g=='head' else np.zeros(len(V)); at=PT.atlas(d,g,KS)
    Ns=unit(np.stack([lap(N[:,a],T,5) for a in range(3)],1))
    for s in((1,-1) if g in('arm','leg','boot') else (0,)):
        m=np.array([s or 1,1,1]); HI[g+{0:'',1:'R',-1:'L'}[s]]=dict(g=g,v=V*m,n=Ns*m,t=(T if s>=0 else T[:,::-1]).astype(int),x=dict(np=Np*m,p0=V*m,ff=ff),at=at)
print(K,'detailed triangles',sum(len(h['t']) for h in HI.values()))
# ---------- the shared skeleton, set to this body. Canvas pixels -> metres-like units: right, up, forward
G=lambda p:np.asarray(p,float)@np.array([[1,0,0],[0,0,-1],[0,1,0]])*.01
def mid(g,row,h=3): v=HI[g]['v']; q=v[np.abs(GR-v[:,2]-row)<h]; return (q.min(0)+q.max(0))/2
wr=L['a1']-(58 if BIG else 44); sr=L['sh']+(L['arm']-L['sh'])*(.55 if K!='stone' else .62); tw=float(np.asarray(L['tw'])[L['arm']]); sh=np.array([-tw*(1.0 if not BIG else 1.12),mid('armR',int(sr))[1],GR-sr]); er=(sr+wr)/2+4; hr=L['hem']+34; kr=(hr+L['bt']+14)/2+2; ax=mid('torso',L['hem']-20)[1]
JP=dict(hips=(None,[0,ax,GR-L['hem']+4]),chest=('hips',[0,ax,GR-L['hem']+62]),head=('chest',[0,mid('head',L['col']-(12 if K!='stone' else 10))[1],GR-L['col']-(6 if K!='stone' else 0)]),shoR=('chest',sh),armR=('chest',sh),foreR=('armR',mid('armR',er)),fistR=('foreR',mid('armR',wr)),legR=('hips',[mid('legR',L['sb'])[0]*.9,mid('legR',L['sb'])[1],GR-hr]),shinR=('legR',mid('legR',kr)),bootR=('shinR',mid('legR',L['bt']+14)))
JB={k:(p,G(x)) for k,(p,x) in JP.items()}
for k in list(JB):
    if k[-1]=='R': p,x=JB[k]; JB[k[:-1]+'L']=(p[:-1]+'L' if p[-1]=='R' else p,x*[-1,1,1])
names=list(JB); jid={k:i for i,k in enumerate(names)}
def weights(k,v):
    w=np.zeros((len(v),len(names))); s=k[-1]; j=lambda n:JB[n][1]
    def add(n,q): w[:,jid[n]]+=q
    def bend(a,b,c,r): n=unit(unit(j(b)-j(a))+unit(j(c)-j(b))); return sst(-r,r,(v-j(b))@n)
    if k=='torso': h=1-sst(j('hips')[1]+.05,j('chest')[1]+.35,v[:,1]); add('hips',h*.75); add('chest',1-h*.75)
    elif k=='shorts':
        l=1-sst(j('legR')[1]-.3,j('hips')[1]-.02,v[:,1]); l=l*(1-.5*np.exp(-np.abs(v[:,0])/.1)); r=1-sst(-.12,.12,v[:,0]); add('hips',1-l); add('legR',l*r); add('legL',l*(1-r))
    elif k[:-1]=='arm':
        d_=j('fore'+s)-j('arm'+s); t=(v-j('arm'+s))@d_/(d_@d_); up=sst(*((-.1,.45) if K!='stone' else (.12,.62)),t); f=bend('arm'+s,'fore'+s,'fist'+s,.13 if not BIG else .2); h=sst(-.06,.1,(v-j('fist'+s))@unit(j('fist'+s)-j('fore'+s))); add('sho'+s,(1-up)*(1-f)); add('arm'+s,up*(1-f)); add('fore'+s,f*(1-h)); add('fist'+s,f*h)
    elif k[:-1]=='leg': f=bend('leg'+s,'shin'+s,'boot'+s,.16); h=sst(-.02,.12,j('boot'+s)[1]-v[:,1]); add('leg'+s,1-f); add('shin'+s,f*(1-h)); add('boot'+s,f*h)
    elif k[:-1]=='boot': add('boot'+s,1)
    elif k=='scarf': add('chest',1)
    else: q=sst(j('head')[1]-.12,j('head')[1]+.1,v[:,1]) if K!='stone' else np.ones(len(v)); add('head',q); add('chest',1-q)
    o=np.argsort(-w,1,kind='stable')[:,:4]; q=np.take_along_axis(w,o,1); return np.where(q>0,o,0),q/q.sum(1)[:,None]
# ---------- light body
def remesh(V,T,h=1.6):
    """one clean skin around a solid that folds into itself (chin, hair): inside / outside is counted along parallel rays"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RM; from skimage.measure import marching_cubes
    m=trimesh.Trimesh(V,T,process=False); lo=V.min(0)-4*h; n=np.ceil((V.max(0)+4*h-lo)/h).astype(int); a,b=np.meshgrid(np.arange(n[0]),np.arange(n[2]),indexing='ij'); o=np.c_[lo[0]+a.ravel()*h+.013,np.full(a.size,lo[1]-1),lo[2]+b.ravel()*h+.017]; loc,ri,ti=RM(m).intersects_location(o,np.tile([0,1.,0],(len(o),1)),multiple_hits=True)
    D=np.zeros((a.size,n[1]+1)); j=np.clip(np.ceil((loc[:,1]-lo[1])/h).astype(int),0,n[1]); np.add.at(D,(ri,j),-np.sign(m.face_normals[ti][:,1])); g=(np.cumsum(D,1)[:,:n[1]]>.5).reshape(n[0],n[2],n[1]).transpose(0,2,1); g=nd.binary_fill_holes(nd.median_filter(g,3)|(nd.uniform_filter(g.astype('f4'),3)>.62)); l,c=nd.label(g); g=l==1+np.argmax(nd.sum(g,l,range(1,c+1)))
    v,t,_,_=marching_cubes(nd.gaussian_filter(g.astype('f4'),.8),.45); v=v*h+lo; q=v[t]
    if (np.cross(q[:,0]-lo,q[:,1]-lo)*(q[:,2]-lo)).sum()<0: t=t[:,::-1]
    return v,t
low={}
for k,h in HI.items():
    g=h['g']; u,i=np.unique(np.round(h['v'],2 if g=='torso' else 5),axis=0,return_inverse=True); t=i.ravel()[h['t']]
    if g=='head' and not BIG: u,t=remesh(h['v'],h['t'])
    if g=='shorts' and K=='sand': n=len(h['v']); u,t=remesh(np.r_[h['v'],h['v']*[-1,1,1]],np.r_[h['t'],h['t'][:,::-1]+n])      # his detailed shorts have a tear in one leg: closed with the other leg
    t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,2]!=t[:,0])]; 
    if g=='torso': _,a,c=np.unique(np.sort(t,1),axis=0,return_index=True,return_counts=True); t=t[a[c==1]]
    if g=='shorts': u=u.copy(); z=u[:,2]>GR-L['hem']-1; c0=(u[z].min(0)+u[z].max(0))/2; u[z,:2]=c0[:2]+(u[z,:2]-c0[:2])*.93      # the waist stays under the shirt
    if g=='torso': z=u[t][:,:,2]; t=t[z.min(1)>u[:,2].min()+.4]   # the flat lid under the shirt is never seen
    v,t=fast_simplification.simplify(u.astype('f4'),np.ascontiguousarray(t,np.int32),target_count=TRI[g]); low[k]=dict(v=v.astype(float),t=t.astype(int))
near=dict(torso=[('shorts',5)],shorts=[('torso',5)],arm=[('torso',14)],leg=[('shorts',14),('boot',7)],boot=[('leg',9)],head=[('torso',9),('scarf',8)],bolt=[('head',6)],scarf=[('torso',7)])
import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RM; trees={k:mb.cKDTree(h['v']) for k,h in HI.items()}; solid={k:RM(trimesh.Trimesh(h['v'],h['t'],process=False)) for k,h in HI.items()}
for k,p in low.items(): # what sits deep inside a neighbour is never seen
    for o,dp in near[HI[k]['g']]:
        for n in(o,o+k[-1]):
            if n in HI: c=p['v'][p['t']]; pts=np.concatenate([c,c.mean(1,keepdims=True)],1).reshape(-1,3); deep=(trees[n].query(pts,workers=-1)[0]>dp)&solid[n].contains_points(pts); p['t']=p['t'][~deep.reshape(-1,4).all(1)]
for k,p in low.items(): u,inv=np.unique(p['t'],return_inverse=True); p['v']=G(p['v'][u]); p['t']=inv.reshape(-1,3); p['n']=mb.smooth_normals(p['v'],p['t'])
for h in HI.values(): h['v'],h['n']=G(h['v']),unit(G(h['n']))
print('atlas used',round(mb.unwrap(low,SIZE,5,{k:SH[HI[k]['g']] for k in low}),3)); N=SIZE*SS; img=np.zeros((N*N,7)); mask=np.zeros(N*N,bool)
from concurrent.futures import ThreadPoolExecutor
def one(k): h=HI[k]; ix,nt,get,miss=mb.project(low[k],[h],N,.14); c,b=paint(h['g'],h['at'],get('p0'),unit(get('np')),get('ff')); return k,ix,np.c_[c,nt,b],miss
with ThreadPoolExecutor(4) as ex:
    for k,ix,q,miss in ex.map(one,low): img[ix]=q; mask[ix]=True; print(f'  {k} {len(low[k]["t"])} tris, no match {miss:.1%}')
a,m=mb.shrink(img.reshape(N,N,7),mask.reshape(N,N),SS); a=mb.fill(a,m); col=mb.im8(mb.srgb(a[...,:3])); half=a.reshape(SIZE//2,2,SIZE//2,2,7).mean((1,3)); nor=mb.im8(unit(half[...,3:6])*.5+.5); z=np.zeros(half.shape[:2]); team=mb.im8(np.dstack([z,z,half[...,6]]))
O=mb.Out(); O.bones(JB); 
import io
for q in range(90,60,-3):
    f=io.BytesIO(); col.save(f,format='JPEG',quality=q,subsampling=0)
    if f.tell()<450000: break
tc=O.image(col,'colour',format='JPEG',quality=q,subsampling=0); tn=O.image(nor,'bumps',format='JPEG',quality=82,subsampling=0); tg=O.image(team,'glow_team',format='JPEG',quality=85,subsampling=0); NAME=K.title(); RO=dict(iron=.5).get(K,.72)
O.j['materials'].append(dict(name=NAME,pbrMetallicRoughness=dict(baseColorTexture=tc,metallicFactor=0,roughnessFactor=RO),normalTexture=tn,emissiveTexture=tg,emissiveFactor=[1,1,0],extras=dict(team='blue channel of emissiveTexture = team colour area',team_base=.5)))
V,Nn,UV,T,JI,JW=[],[],[],[],[],[]; o=0
for k,p in low.items(): ji,jw=weights(k,p['v']); V.append(p['v']);Nn.append(p['n']);UV.append(p['uv']);T.append(p['t']+o);JI.append(ji);JW.append(jw);o+=len(p['v'])
V,Nn,UV,T,JI,JW=map(np.vstack,(V,Nn,UV,T,JI,JW)); O.mesh(NAME,V,Nn,UV,T,JI,JW,0)
# number: its own small layer from the hero's own drawing, so each player can wear their own
sh=trimesh.Trimesh(low['torso']['v'],low['torso']['t'],process=False); nv,nu,nt=[],[],[]
for i,(b,_) in NUM.items():
    z=1 if i==0 else -1; gx,gy=np.meshgrid(np.linspace(b[0],b[1],6)-CX,GR-np.linspace(b[3],b[2],8)); q=np.c_[gx.ravel()*z*.01,gy.ravel()*.01,np.full(48,3.*z)]; loc,r,_=sh.ray.intersects_location(q,np.tile([0,0,-z],(48,1)),multiple_hits=False); assert len(r)==48; w=np.zeros((48,3)); w[r]=loc; w[:,2]+=.022*z; s0=48*len(nv); nv.append(w); u=(np.arange(48)%6)/5; t=(np.arange(48)//6)/7; nu.append(np.c_[u,1-t])
    for r_ in range(7):
        for c in range(5): A=s0+r_*6+c; nt+=[[A,A+1,A+7],[A,A+7,A+6]]
if nv:
    nv,nu,nt=np.vstack(nv),np.vstack(nu),np.array(nt); ji,jw=weights('torso',nv); al=NUM[min(NUM)][1]; im=Image.new('RGBA',(128,128),(222,226,240,255)); im.putalpha(Image.fromarray((al*255).astype('u1'))); t1=O.image(im,'number',format='PNG',optimize=True)
    O.j['materials'].append(dict(name='Number',pbrMetallicRoughness=dict(baseColorTexture=t1,metallicFactor=0,roughnessFactor=.8),alphaMode='BLEND')); O.mesh('Number',nv,mb.smooth_normals(nv,nt),nu,nt,ji,jw,1)
# ---------- moves, with his feet (or body, in a dive) always resting on the ground
pts,pi,pw=V[::3],JI[::3],JW[::3]
for n,c in json.load(open(MOVES)).items():
    if n[:4]=='Dive' and not KEEPER: continue
    k_=len(c['t']); Q={k:Ro.from_euler('XYZ',np.array(c['b'][k],float)) for k in names if k in c['b']}
    for s in'RL': Q['sho'+s]=Ro.from_rotvec(Q['arm'+s].as_rotvec()*.42)
    root=np.zeros((k_,3)); rr=Ro.from_rotvec(np.outer(c['roll'],[0,0,1]))
    for i in range(k_):
        M={}
        for k,(p,x) in JB.items(): m=np.eye(4); m[:3,:3]=Q[k][i].as_matrix(); m[:3,3]=x-(JB[p][1] if p else 0); M[k]=M[p]@m if p else m
        A=np.stack([M[k] for k in names]); rel=pts[:,None]-np.stack([JB[k][1] for k in names])[pi]; w=((np.einsum('nkij,nkj->nki',A[pi][...,:3,:3],rel)+A[pi][...,:3,3])*pw[...,None]).sum(1); root[i]=[c['x'][i],c['air'][i]-rr[i].apply(w)[:,1].min(),c['z'][i]]
    ch=[]
    for k in names:
        q=Q[k].as_quat()
        for i in range(1,k_):
            if q[i]@q[i-1]<0: q[i]*=-1
        if np.ptp(q,0).max()>1e-5 or ln(q[0]-[0,0,0,1])>1e-5: ch.append((jid[k],'rotation',q))
    O.clip(n,c['t'],ch+[(O.root,'translation',root),(O.root,'rotation',rr.as_quat())])
n=O.save(OUT); print(K,'triangles',len(T)+len(nt),'corner points',len(V)+len(nv),'joints',len(names),'bytes',n); col.save(OUT[:-4]+'_colour.png')
