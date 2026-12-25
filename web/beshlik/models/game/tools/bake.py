"""bakes an original hero onto his light body: colour, normal map, team mask. bake.py <work dir/> <hero> <repo models dir> [size]"""
import sys,pickle,time,numpy as np; from scipy import ndimage as nd; from scipy.spatial import cKDTree; from PIL import Image
import os,glob; S,K,MD=sys.argv[1:4]; SIZE=int(sys.argv[4]) if len(sys.argv)>4 else 2048; SS=2; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),MD]; import hero as HE, match_bake as mb, atlas_edit as AE, hemline; from match_bake import unit,ln
import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RM; from skimage.measure import marching_cubes
t0=time.time(); D=pickle.load(open(S+'orig.pkl','rb')); P,M,I=D['P'],D['M'],D['I']; J=D['J']; HU,LM,ZL=HE.load(S,K); REL=hemline.make(P,J); R=HE.regions(P,K); EX=list(HE.EXTRA.get(K,{})); B={}
[B.update(pickle.load(open(a,'rb'))) for a in glob.glob(S+'body_*.pkl')]
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); lin=lambda c:np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4); mir=np.array([-1.,1,1])
A,NUM=AE.edit(I,K,LM,P); A={g:np.clip(a,0,255).astype('f4') if g=='row' or np.ndim(a)<3 else np.clip(a+.5,0,255).astype('u1') for g,a in A.items()}
for g in list(I):
    if g[:6]=='Atlas_': del I[g]
del D
ONE=['shirt','shorts','head']+EX; low={k:dict(v=B[k]['v'],t=B[k]['t']) for k in ONE}
for g in('arm','leg','boot'): q=B[g+'R']; low[g+'R']=dict(v=q['v'],t=q['t']); low[g+'L']=dict(v=q['v']*mir,t=q['t'][:,::-1])
q=low['shorts']['v']; w=sst(ZL['hem']-.16,ZL['hem']-.02,q[:,2])[:,None]; q[:,:2]+=(np.array([0,.0])-q[:,:2])*w*.05      # the waist stays under the shirt
solid={k:trimesh.Trimesh(B[k]['hv'],B[k]['ht'],process=False) for k in ONE+['armR','legR','bootR']}
for g in('arm','leg','boot'): solid[g+'L']=trimesh.Trimesh(solid[g+'R'].vertices*mir,solid[g+'R'].faces[:,::-1],process=False)
near=dict(shirt=[('shorts',.10)],shorts=[('shirt',.10)],arm=[],leg=[('shorts',.20),('boot',.10)],boot=[('leg',.12)],head=[('shirt',.10)],**{e:[] for e in EX}); GN=lambda k:k if k in near else k[:-1]
TR={k:cKDTree(q.vertices) for k,q in solid.items()}; IN={k:RM(q) for k,q in solid.items()}
for k,p in low.items(): # triangles deep inside a neighbour are never seen, whatever he does
    for o,dp in near[GN(k)]:
        n=o if o in solid else o+k[-1]; c=p['v'][p['t']]; q=np.concatenate([c,c.mean(1,keepdims=True)],1).reshape(-1,3); deep=(TR[n].query(q,workers=-1)[0]>dp)&IN[n].contains_points(q); p['t']=p['t'][~deep.reshape(-1,4).all(1)]
    u,i=np.unique(p['t'],return_inverse=True); p['v']=p['v'][u]; p['t']=i.reshape(-1,3)
# ---------- open goalkeeper hand (right), made of the same kind of stones: he only has fists in the original
def openhand():
    r=np.random.default_rng(11); lo=np.array([-2.35,-.95,.75]); h=.017; n=np.ceil((np.array([-.85,1.05,2.75])-lo)/h).astype(int); G=np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1).astype('f4'); D1=np.full(G.shape[:3],9.,'f4'); D2=D1.copy()
    def stone(c,q,ax=None):
        nonlocal D1,D2; c,q=np.array(c,float),np.array(q,float); m=(np.abs(G-c)<q.max()*1.5+.06).all(-1); g=G[m]-c
        E=np.eye(3)
        if ax is not None: z=unit(np.array(ax,float)); x=unit(np.cross([0,1,0] if abs(z[1])<.9 else [1,0,0],z)); E=np.stack([x,np.cross(z,x),z])
        g=g@E.T/q; ph=np.arange(22)*2.39996; zz=1-2*(np.arange(22)+.5)/22; K_=unit(np.stack([np.sqrt(1-zz**2)*np.cos(ph),np.sqrt(1-zz**2)*np.sin(ph),zz],1)+r.normal(0,.16,(22,3))); d=(g@K_.T-r.uniform(.84,1.,22)); f=np.log(np.exp(np.clip(d*26,-60,60)).sum(1))/26*q.min(); a=D1[m]; b=D2[m]; D2[m]=np.minimum(np.maximum(a,f),b); D1[m]=np.minimum(a,f)
    # the palm looks at his body (+x for the right hand), fingers down, thumb forward
    for c,q in (((-1.50,.02,2.18),(.30,.40,.24)),((-1.52,-.17,1.98),(.25,.25,.24)),((-1.52,.20,1.97),(.25,.25,.24)),((-1.55,.03,1.90),(.24,.24,.20)),((-1.44,.42,2.12),(.2,.18,.2))): stone(c,q)
    for y,a,l in((-.30,-.24,1.),(-.02,0.,1.1),(.27,.24,.98)):
        p=np.array([-1.53,y,1.83]); d=unit(np.array([.05,a,-1.])) 
        for L,w in((.27,.155),(.24,.145),(.21,.130)): L*=l; c=p+d*L*.5; stone(c,(w*.98,w,L*.66),d); p=p+d*L*.98; d=unit(d+[.10,0,0])
    p=np.array([-1.36,-.36,2.12]); d=unit(np.array([.35,-.85,-.45]))
    for L,w in((.27,.16),(.24,.14)): c=p+d*L*.5; stone(c,(w,w,L*.66),d); p=p+d*L*.95; d=unit(d+[.05,.1,-.35])
    k=.018; F=-k*np.log(np.exp(-np.clip(D1/k,-40,40))+np.exp(-np.clip(D2/k,-40,40))); v,t,_,_=marching_cubes(F,0.); q=v[t]; t=t if (np.cross(q[:,0],q[:,1])*q[:,2]).sum()>0 else t[:,::-1]; crack=nd.map_coordinates(D2-D1,v.T,order=1); v=v*h+lo; m=trimesh.Trimesh(v,t,process=False); return v,t,crack,np.asarray(m.vertex_normals)
if K in HE.KEEPER:
    hv,ht,crack,hn=openhand(); hv=(hv-np.array([-1.48,.12,2.36]))*.74+J['wr']+np.array([0,0,-.02]); import fast_simplification as fs; lv,lt=fs.simplify(hv.astype('f4'),np.ascontiguousarray(ht,np.int32),target_count=1150); lv=lv.astype(float); lt=lt.astype(int); low['openR']=dict(v=lv,t=lt); low['openL']=dict(v=lv*mir,t=lt[:,::-1])
print({k:len(p['t']) for k,p in low.items()},'total',sum(len(p['t']) for p in low.values()),f'{time.time()-t0:.0f}s',flush=True)
for p in low.values(): p['n']=mb.smooth_normals(p['v'],p['t'])
SC=dict(shirt=.85,shorts=.72,head=1.75,arm=1.1,leg=1.,boot=1.,open=.72,scarf=1.,bolt=1.,tail=1.,knot=1.); util=mb.unwrap(low,SIZE,10,{k:SC[k if k in SC else k[:-1]] for k in low}); print('picture used',round(util,3),f'{time.time()-t0:.0f}s',flush=True)
# ---------- tangents exactly as Blender and glTF programs rebuild them
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
def tangents(p):
    me=bpy.data.meshes.new('t'); me.from_pydata(p['v'].tolist(),[],p['t'].tolist()); uv=me.uv_layers.new(name='UV'); q=p['uv'][p['t'].ravel()].copy(); q[:,1]=1-q[:,1]; uv.data.foreach_set('uv',q.astype('f4').ravel()); me.shade_smooth(); me.normals_split_custom_set_from_vertices(p['n'].astype('f4')); me.calc_tangents(uvmap='UV'); n=len(me.loops); a=np.empty(n*3,'f4'); me.loops.foreach_get('tangent',a); b=np.empty(n,'f4'); me.loops.foreach_get('bitangent_sign',b); c=np.empty(n*3,'f4'); me.loops.foreach_get('normal',c); return a.reshape(-1,3,3).astype(float),b.reshape(-1,3).astype(float),c.reshape(-1,3,3).astype(float)
TX=dict(shirt='torso',shorts='shorts',head='head',arm='arm',leg='leg',boot='boot',scarf='scarf',bolt='bolt',tail='tail',knot='knot'); CX,GR,W,H=220,812,440,860
def tone(c): return c**1.05*.88
def painted(g,p,wn,ff):
    at=A[TX[g]]; h,w=at.shape[:2]; r=(GR-p[:,2]*100+.5)/H*h-.5; acc=tot=0; e,eb=dict(tree=(24,9)).get(K,(15,9)) if g in('head','arm','tail') else (11,9)
    hz=np.sqrt(np.maximum(1-wn[:,2]**2,.02)); wn=wn/np.maximum(hz,.35)[:,None]
    for k,(a,sg,c,cs) in enumerate(((1,-1,0,1),(0,1,1,1),(1,1,0,-1),(0,-1,1,-1))):
        s=np.maximum(wn[:,a]*sg,0); f=np.where(ff>1.5,1.,np.minimum(ff,1)*(1-sst(.50,.74,s))) if k else 0.; q=((s+.04)/1.04)**e*((s+.10)/1.1)**eb*(1-f)
        if g=='head' and k==0: q=np.where(ff>1.5,1.,q*(1-.97*sst(.60,.80,np.abs(wn[:,0]))))
        if g=='shorts' and k in(1,3): q=q*sst(.55,.9,s)
        if g=='shirt' and k in(1,3): q=q*(1-sst(ZL['col']-.24,ZL['col']-.18,p[:,2]))
        x=(k*W+CX+.5+cs*p[:,c]*100)/(4*W)*w-.5; u=q>1e-24; col=np.zeros((len(p),3)); x0,x1=k*W*3,(k+1)*W*3; sub=at[:,x0:x1].astype('f4') if u.any() else at[:1,:1]; col[u]=np.stack([nd.map_coordinates(sub[...,j],[r[u],x[u]-x0],order=1,mode='nearest') for j in range(3)],1); acc=acc+lin(col/255)*q[:,None]; tot=tot+q
    return acc/np.maximum(tot,1e-40)[:,None]
BLUE=lin(A['row']/255); q_=P['Shorts']['v']; q_=q_[np.abs(q_[:,2]-(ZL['hem']+ZL['sb'])/2)<.1]; YC=float((q_[:,1].min()+q_[:,1].max())/2)
def colour(k,g,pid,p,wn,ff,uv,names):
    if g=='head': own=np.array([n.split('_')[0] in('Brow','Eye','Mouth') and P[n]['mat']=='Painted_head' for n in names]); ff=np.where(own[pid]&((np.abs(wn[:,0])<.8) if K=='iron' else True),2.,ff)
    if g=='arm': # skin right below the sleeve edge and cloth right above the cuff come from a little further away, where all drawings agree
        rel=REL(p); u=(J['el']-J['sh'])/np.linalg.norm(J['el']-J['sh'])*np.where(p[:,:1]>0,[-1,1,1],[1,1,1]); dn=np.where(rel<0,np.clip(.12-(-rel)*.6,0,.12),0); up=np.where(rel>CW,np.clip(.10-(rel-CW)*.5,0,.10),0); q=p+u*(dn-up)[:,None]
    else: q=p
    c=painted(g,q,wn,ff)
    if g=='arm' and K in('wind','iron','fire','sand','tree'): # cloth drawn lower than the real sleeve edge: take the skin from further down
        for far in(.20,.28,.36,.44):
            z=mb.srgb(c)*255; b=(rel<0)&(rel>-.40)&((z[:,2]-z[:,0]>62)&(z[:,1]<(125 if K=='iron' else 150))|((z.max(1)<75) if K=='wind' else False))
            if not b.any(): break
            c[b]=painted(g,p[b]+u[b]*far,wn[b],ff[b])
    out=tone(c)
    if g=='head':
        for i,nm in enumerate(names):
            z=pid==i; m=P[nm]['mat']
            if not z.any() or m.startswith('Painted'): continue
            if m in I: im=I[m]; h,w=im.shape[:2]; q=[(1-uv[z,1])*h-.5,uv[z,0]*w-.5]; out[z]=tone(lin(np.stack([nd.map_coordinates(im[...,j],q,order=1,mode='nearest') for j in range(3)],1)/255))
            else: out[z]=np.array(M[m]['col'])*.75
            if nm.split('_')[0] not in('Eye','Brow','Mouth','Lash','Iris','Wink','Lip','Pupil','Teeth','Tongue'): bad=z&(out.max(1)<.12*tone(c).max(1)); out[bad]=tone(c)[bad]   # empty corner of a small picture
        face=np.array([n.split('_')[0] in('Eye','Brow','Mouth','Lash','Iris','Wink','Lip','Pupil','Teeth','Tongue') for n in names])[pid]; far_=face&(p[:,2]<min(P[n]['v'][:,2].min() for n in names if n.split('_')[0]=='Mouth')-.05) if any(n[:5]=='Mouth' for n in names) else face&False; out[far_]=tone(c)[far_]
    s=mb.srgb(c)*255; blue=np.clip((s[:,2]-s[:,0]-50)/40,0,1)*np.clip((s[:,2]-s[:,1]-38)/30,0,1)*np.clip((170-s[:,1])/20,0,1); z=p[:,2]
    if g=='arm': # only cloth above the sleeve edge takes the team colour (some heroes are blue themselves)
        cu=sst(-.004,.004,rel)*(1-sst(CW-.004,CW+.004,rel)); wc=tone(CWH)*(.80+.20*sst(0,.018,np.minimum(rel,CW-rel)))[:,None]; out=out*(1-cu[:,None])+wc*cu[:,None]; ab=sst(CW-.004,CW+.004,rel); ln_e=np.exp(-((rel-CW)/.010)**2)*.25*ab; out=out*(1-ln_e)[:,None]
        nb=ab*(1-np.clip(blue*1.5,0,1)); cl=tone(BLUE); out=out*(1-nb[:,None])+cl*nb[:,None]; blue=ab
    elif g=='shorts': # one plain band on each side
        w=.13; band=(1-sst(w-.006,w+.006,np.abs(p[:,1]-YC)))*sst(.45,.60,wn[:,0]*np.sign(p[:,0]))*sst(.25,.32,np.abs(p[:,0]))*sst(ZL['sb']+.085,ZL['sb']+.095,z); wr=tone(BLUE)*(.93+.07*np.clip(s.mean(1)/200,0,1.2))[:,None]; out=out*(1-band[:,None])+wr*band[:,None]; blue=band
    elif g=='shirt':
        if RING is not None: # the collar round the sides of the neck: one even band that joins the front and the back
            d,i=CT.query(p); q=CP[i]; sw=sst(.55*XF,.78*XF,np.abs(p[:,0]))*sst(ZL['col']-.34,ZL['col']-.26,z); c0=np.array([0,YN]); ins=(np.linalg.norm(p[:,:2]-c0,axis=1)<np.linalg.norm(q[:,:2]-c0,axis=1))&(d<.35); wt=np.where(ins,1.,1-sst(HWD-.005,HWD+.005,d)); edge=.82+.18*sst(0.,.014,np.abs(d-HWD+.008)); wc=tone(CWH)*np.where(ins&(d>HWD),.78,edge)[:,None]; sc_=wc*wt[:,None]+tone(BLUE)*(1-wt)[:,None]; out=out*(1-sw[:,None])+sc_*sw[:,None]; blue=blue*(1-sw)+(1-wt)*sw
    else: blue=np.zeros(len(p))
    return out,np.clip(blue*1.3,0,1)
wr_=812-int(J['wr'][2]*100); pt=A['arm'].astype('f4')[int((wr_-34)*3):int((wr_+4)*3),int((W+CX-12)*3):int((W+CX+12)*3)]; rk=np.median(pt.reshape(-1,3),0); hp=(pt-nd.gaussian_filter(pt,(10,10,0))).mean(-1); nh=len(hv) if K in HE.KEEPER else 0
def rock(p,n,cr): # open hand: colours and grain of his own stones
    q=lambda a,b:nd.map_coordinates(hp,[(a*300)%hp.shape[0],(b*300)%hp.shape[1]],order=1,mode='wrap'); w=np.abs(n)**3; w/=w.sum(1)[:,None]; gr=q(p[:,1],p[:,2])*w[:,0]+q(p[:,0],p[:,2])*w[:,1]+q(p[:,0],p[:,1])*w[:,2]; c=sst(.0,.026,cr); ed=np.exp(-((cr-.034)/.012)**2)*.10; f=np.floor(n*2.6+.5); hsh=np.modf(np.abs(np.sin(f@[12.9,78.2,37.7])*43758.5))[0]; L=(1.10+.08*n[:,2]+.12*(hsh-.5)+ed)*(.50+.50*c); return tone(lin(np.clip(rk*L[:,None]+gr[:,None]*.55,0,255)/255)),np.zeros(len(p))
# cuff: width and white of the drawing; collar: its middle line, read from the front and the back drawing, joined over the shoulders
cv=np.vstack([P['Cuff_R']['v'][np.abs(P['Cuff_R']['wn'][:,1])>.75]]); rl=REL(cv); CW=float(np.clip(np.percentile(rl,90)-max(0,np.percentile(rl,8)),.09,.17)); CWH=lin(np.array([228,232,244.])/255)
RING=None
if K!='wind':
    q=P['Collar']; v,n=q['v'],q['wn']; YN=float(J['neck'][1]); half=[]; W2=[]
    fr=v[n[:,1]<-.35]; bk=v[n[:,1]>.35]; XF=float(min(np.percentile(np.abs(fr[:,0]),96),np.percentile(np.abs(bk[:,0]),96)))
    for V_,xs in((fr,np.linspace(0,.92*XF,6)),(bk,np.linspace(.92*XF,0,6))):
        for x in xs: m=V_[np.abs(np.abs(V_[:,0])-x)<.05]; half.append([x,np.median(m[:,1]),(m[:,2].min()+m[:,2].max())/2]); W2.append(np.ptp(m[:,2])/2)
    h=np.array(half); mid=(h[5]+h[6])/2; mid[0]=XF*1.06; h=np.insert(h,6,mid,0); RING=np.r_[h,h[-2:0:-1]*[-1,1,1],h[:1]]; HWD=float(np.clip(np.median([W2[0],W2[1],W2[-1],W2[-2]]),.04,.075))
    from scipy.interpolate import PchipInterpolator as PCI
    tt=np.r_[0,np.cumsum(np.linalg.norm(np.diff(RING,axis=0),axis=1)+1e-4)]; CP=PCI(tt,RING)(np.linspace(0,tt[-1],1200)); CP=solid['shirt'].vertices[TR['shirt'].query(CP)[1]]; CP=nd.uniform_filter1d(np.asarray(CP),41,axis=0,mode='wrap'); CT=cKDTree(CP); print('collar half width',round(HWD,3),'reach',round(XF,2),end=' ')
print('cuff',round(CW,3),flush=True)
N=SIZE*SS; img=np.zeros((N*N,7),'f4'); mask=np.zeros(N*N,bool)
def one(k):
    g=k if k in SC else k[:-1]; p=low[k]; m=1. if k[-1]!='L' or k in ONE else -1.; ix,tr,w=mb.raster(p,N); tv=p['t'][tr]; Q=(p['v'][tv]*w[...,None]).sum(1); n=unit((p['n'][tv]*w[...,None]).sum(1))
    if g=='open': HV,HT,HN=hv*[m,1,1],(ht if m>0 else ht[:,::-1]),hn*[m,1,1]; names=[]; X=dict(cr=crack)
    else:
        names=R[k]; o=np.cumsum([0]+[len(P[a]['v']) for a in names]); HV=np.vstack([P[a]['v'] for a in names]); HN=np.vstack([P[a]['n'] for a in names]); HT=np.vstack([P[a]['t']+b for a,b in zip(names,o)]); X=dict(wn=np.vstack([P[a]['wn'] for a in names]),rest=np.vstack([P[a]['rest'] for a in names]),ff=np.concatenate([P[a]['ff'] for a in names]),uv=np.vstack([P[a]['uv'] for a in names]),pid=np.concatenate([np.full(len(P[a]['v']),i) for i,a in enumerate(names)]))
    r=RM(trimesh.Trimesh(HV,HT,process=False)); reach=.07 if g=='head' else .05; best=np.full(len(Q),9.); hit=np.full(len(Q),-1); at=np.zeros_like(Q); fnn=unit(np.cross(HV[HT[:,1]]-HV[HT[:,0]],HV[HT[:,2]]-HV[HT[:,0]]))
    for s in((-1,) if g=='head' else (1,-1)): # head: the outermost layer (lids, brows, lips); elsewhere the nearest surface
        lo_,rr,f=r.intersects_location(Q+n*(reach if g=='head' else -s*1e-4),n*s,multiple_hits=False); d=ln(lo_-Q[rr]); ok=(d<reach)&(d<best[rr])&((fnn[f]*n[rr]).sum(1)>.05); best[rr[ok]]=d[ok]; hit[rr[ok]]=f[ok]; at[rr[ok]]=lo_[ok]
    miss=hit<0
    if miss.any(): j=cKDTree(HV[HT].mean(1)).query(Q[miss],workers=2)[1]; hit[miss]=j; at[miss]=HV[HT[j]].mean(1)
    T=HT[hit]; a,b,c=HV[T[:,0]],HV[T[:,1]],HV[T[:,2]]; f=np.cross(b-a,c-a); gg=np.maximum((f*f).sum(1),1e-22); W_=np.stack([(np.cross(c-b,at-b)*f).sum(1)/gg,(np.cross(a-c,at-c)*f).sum(1)/gg],-1); W_=np.clip(np.c_[W_,1-W_.sum(1)],0,1); W_/=W_.sum(1)[:,None]; get=lambda z:(z[T]*(W_ if z.ndim==1 else W_[...,None])).sum(1)
    hn_=unit(get(HN)); ta,bs,ln_=p['tan']; t_=(ta[tr]*w[...,None]).sum(1); n_=(ln_[tr]*w[...,None]).sum(1); b_=bs[tr,0][:,None]*np.cross(n_,t_); MM=np.stack([t_,b_,n_],-1); dt=np.linalg.det(MM); MM[np.abs(dt)<1e-3]=np.eye(3); nt=np.linalg.solve(MM,hn_[...,None])[...,0]; nt[np.abs(dt)<1e-3]=[0,0,1]; nt=unit(nt); nt[:,2]=np.maximum(nt[:,2],.15); nt=unit(nt)
    if g=='open': co,bl=rock(at*[m,1,1],hn_*[m,1,1],get(X['cr']))
    else: co,bl=colour(k,g,np.rint(X['pid'][T[:,0]]).astype(int),get(X['rest']),unit(get(X['wn'])),get(X['ff']),get(X['uv']),names)
    img[ix]=np.c_[co,nt,bl]; mask[ix]=True; return k,len(p['t']),miss.mean(),f'{time.time()-t0:.0f}s'
for p in low.values(): p['tan']=tangents(p)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(1) as ex:
    for q in ex.map(one,low): print(' ',*q[:2],f'no match {q[2]:.2%}',q[3],flush=True)
a,m=mb.shrink(img.reshape(N,N,7),mask.reshape(N,N),SS); a=mb.fill(a,m); im8=mb.im8; col=im8(mb.srgb(a[...,:3])); nor=im8(unit(a[...,3:6])*.5+.5); q=a.reshape(SIZE//2,2,SIZE//2,2,7).mean((1,3)); team=im8(q[...,6]); col.save(S+K+'_colour.png'); nor.save(S+K+'_normal.png'); team.save(S+K+'_team_mask.png')
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
lab=np.zeros((SIZE,SIZE),int); n0=0
for p in low.values():
    n=len(p['v']); e=np.r_[p['t'][:,:2],p['t'][:,1:]]; nc,cl=CC(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False); ix,tr,_=mb.raster(p,SIZE); lab.ravel()[ix]=n0+1+cl[p['t'][tr,0]]; n0+=nc
d0,ix=nd.distance_transform_edt(lab==0,return_indices=True); nl=lab[tuple(ix)]; e=[]
for ax in(0,1): a_,b_=(np.take(nl,range(o,SIZE-1+o),ax) for o in(0,1)); u,v_=(np.take(d0,range(o,SIZE-1+o),ax) for o in(0,1)); e.append((u+v_)[a_!=b_].min())
print('gap between pieces',round(float(min(e)),1),'px, pieces',n0)
if K=='wind': # the lower end of the neck goes inside the scarf
    v=low['head']['v']=low['head']['v'].copy(); z=v[:,2]<4.50; c=v[z].mean(0); w=np.clip((4.50-v[:,2])/.07,0,1)[:,None]*.35; print('neck',c.round(2),np.ptp(v[z],0).round(2)); v[:,:2]+=(c[:2]-v[:,:2])*w
pickle.dump(dict(low={k:{a:p[a] for a in('v','t','n','uv')} for k,p in low.items()},num=NUM,shirt=solid['shirt']),open(S+'baked.pkl','wb')); print(f'done {time.time()-t0:.0f}s')
