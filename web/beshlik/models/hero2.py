#!/usr/bin/env python3
"""Slim footballer from separate parts -> <id>.glb (named objects, skeleton, moves) + <id>_parts.json
usage: hero2.py <scratch> <id>      raw shapes come from <scratch>/tsg/out/*.npz (TripoSG, one clean picture per part)"""
import sys,json,os,subprocess
from body2 import *; from glb import Glb
S,K=sys.argv[1:3]; RAW=lambda k:load(f'{S}/tsg/out/{k}.npz'); FONT='/workspace/shon-sharaf/ZAMIN_FK/web/city/assets/fonts/Montserrat_900Black.ttf'
if not os.path.exists(FONT): FONT=subprocess.run("find /workspace/shon-sharaf -name 'Montserrat_900Black.ttf' | head -1",shell=True,capture_output=True,text=True).stdout.strip()
SKIN=dict(ice=dict(num='10',fn=ice,iris=[(0,168,232),(96,226,255)],brow=(.012,.05,.27),head=170,base=(.13,.42,1.)))[K]
BLUE,WHITE=(.012,.075,.62),(.86,.88,.95); G=Glb(); G.bones(B); objs=[]
def box(m,lo,hi,sym=True):
    """put a raw part into the box lo..hi (None = keep the proportion of the width)"""
    a,b=m.v.min(0),m.v.max(0); c=(a+b)/2; s=[(hi[i]-lo[i])/(b[i]-a[i]) if lo[i] is not None else None for i in range(3)]; k=[x for x in s if x is not None]; s=np.array([np.mean(k) if x is None else x for x in s]); m.v=(m.v-c)*s+[(lo[i]+hi[i])/2 if lo[i] is not None else 0 for i in range(3)]; return m
def add(name,m,mat,w,uv=None): objs.append((name,len(m.v),len(m.f))); G.add(name,m,mat,w,uv)
def pair(name,m,mat,wf,uv=None):
    """right part + its mirror"""
    for s in'RL':
        q=m if s=='R' else mirror(m); add(name+'_'+s,q,mat,wf(m,s),uv)
one=lambda m,b:W(m,**{b:1.})
def skin(m,nt,TX,seed,**k): q,L=crystal(m,nt,seed=seed,**k); u=unwrap(q); return u,G.image(paint(u,TX,lambda p,n,z:SKIN['fn'](p,z,L,seed)))
# the outline of a closed 2D shape, filled with an even grid and given thickness: used for brows
def plate(P,z,h,edge,step=.012):
    """P = outline (x,y); z(x,y) = surface it sits on; h = thickness; rounded edge"""
    P=np.asarray(P); lo,hi=P.min(0)-.02,P.max(0)+.02; a=np.arange(lo[0],hi[0],step); b=np.arange(lo[1],hi[1],step); i=np.arange(len(a)*len(b)).reshape(len(a),len(b)); g=np.stack(np.meshgrid(a,b,indexing='ij'),-1).reshape(-1,2); f=np.concatenate([np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:]],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,3)]); m=cut(M(np.c_[g,np.zeros(len(g))],f),poly(g,P))[0]
    d=-poly(m.v[:,:2],P); t=np.sqrt(np.clip(1-(1-np.clip(d/edge,0,1))**2,0,1)); base=z(m.v[:,0],m.v[:,1]); n=len(m.v); e=np.concatenate([m.f[:,[0,1]],m.f[:,[1,2]],m.f[:,[2,0]]]); _,k,c=np.unique(np.sort(e,1),axis=0,return_index=True,return_counts=True); b=e[k[c==1]]; up=m.v.copy(); up[:,2]=base+h*(.35+.65*t); dn=m.v.copy(); dn[:,2]=base-h*.8
    return M(np.r_[up,dn],np.concatenate([m.f,m.f[:,::-1]+n,np.stack([b[:,1],b[:,0],b[:,0]+n],1),np.stack([b[:,1],b[:,0]+n,b[:,1]+n],1)]))
def curve(P,n=14):
    """smooth closed outline through points"""
    from scipy.interpolate import splprep,splev
    P=np.array(P); t,_=splprep([np.r_[P[:,0],P[0,0]],np.r_[P[:,1],P[0,1]]],s=0,per=1); return np.stack(splev(np.linspace(0,1,n*len(P),endpoint=False),t),1)
def tooth(w,h,d,r=.3,n=14):
    """one rounded tooth, centred"""
    t=trimesh.creation.box((1,1,1)); 
    for _ in range(4): t=t.subdivide()
    v=t.vertices*2; p=6; v=v/((np.abs(v)**p).sum(1)**(1/p))[:,None]*1.; return M(v*[w/2,h/2,d/2],t.faces)
def join(L): o=np.cumsum([0]+[len(m.v) for m in L]); return M(np.concatenate([m.v for m in L]),np.concatenate([m.f+a for m,a in zip(L,o)]))
PX=.00341; X=lambda x:(x-350)*PX; Y=lambda y:4.11+(660-y)*PX
def headfit():
    global h,front,EY,MO
    # ---- head: skull, ears, eyes, brows, teeth, mouth
    h=box(RAW('bald'),(-.95,4.11,None),(.95,6.16,None)); zc=np.median(h.v[np.abs(h.v[:,1]-4.3)<.05][:,2]); h.v[:,2]-=zc+.02; h.smooth(2)
    def front(x,y,r=.05,q=.97):
        """how far forward the face is at x,y"""
        t=front.t; out=[]; 
        for a,b in zip(np.atleast_1d(x),np.atleast_1d(y)): i=t.query_ball_point([a,b],r); out.append(np.quantile(front.z[i],q) if i else np.nan)
        return np.array(out)
    ff=h.v[:,2]>.15; front.t=cKDTree(h.v[ff][:,:2]); front.z=h.v[ff][:,2]
    EY=(X(462),Y(384)); MO=(0,Y(505))
def head():
    global h
    headfit()
    zs=lambda x,y:np.nan_to_num(front(x,y,.16,.9),nan=.5)
    # ears come off as their own pieces along a clean line
    ex=np.abs(h.v[:,0])-(.735+.0*h.v[:,1]); reg=np.maximum(np.maximum(Y(480)-h.v[:,1],h.v[:,1]-Y(318)),.72-np.abs(h.v[:,0])); 
    hd,_e=cut(h,np.where(reg<.0,ex,-np.maximum(np.abs(reg),.002)))
    for sg,s in((-1,'R'),(1,'L')):
        q=M(_e.v,_e.f[(_e.v[_e.f][:,:,0].mean(1)*sg)>0]).tidy(); u,t=skin(q,60,512,7,jit=.004); add('Ear_'+s,u,G.material('Skin_Ear_'+s,tex=t,rough=.3,glow=.12),one(u,'head'),u.uv)
    u,t=soft_skin(hd,SKIN['head'],2048,9,'Skin_Face',tris=90000); add('Head',u,t,one(u,'head'),u.uv)
    # eyes: a real ball in each socket, iris and pupil are lenses on top
    from numpy.linalg import norm
    ball=trimesh.creation.icosphere(6); r=.43; wm=G.material('Eye_White',(.95,.97,1.),.18,glow=.18); pm=G.material('Pupil',(.004,.02,.10),.12); gm=G.material('Glint',(1,1,1),.1,glow=.9)
    Q=64; im=np.zeros((256,256,3)); yy,xx=np.mgrid[-1:1:256j,-1:1:256j]; rr=np.hypot(xx,yy); a,b=[np.array(c,'f8') for c in SKIN['iris']]; im=a+(b-a)*np.clip((yy*.6+.55)+.15*np.cos(np.arctan2(yy,xx)*22)*np.clip(rr,0,1),0,1)[...,None]; im*=np.where(rr>.86,.35+.65*np.clip((1.0-rr)/.14,0,1),1)[...,None]; im=np.where((rr>1)[...,None],im*.5,im); itx=G.image(Image.fromarray(im.clip(0,255).astype('u1'))); imt=G.material('Iris',tex=itx,rough=.15,glow=.35)
    for sg,s in((-1,'R'),(1,'L')):
        cx=sg*EY[0]; zf=np.nanmax(front(cx+sg*np.array([-.2,0,.2]),EY[1]+np.array([.0,-.2,.0]),.05,.99)); c=np.array([cx+sg*-.0,EY[1],zf-r+.005]); d=np.array([-sg*.13,-.02,1.]); d/=norm(d)
        v=ball.vertices*r; e=M(v,ball.faces); ang=np.degrees(np.arccos(np.clip(ball.vertices@d,-1,1)))
        w=e.copy(); w.v+=c; add('Eye_'+s,w,wm,one(w,'head'))
        t1=np.cross([0,1,0],d); t1/=norm(t1); t2=np.cross(d,t1); R3=np.stack([t1,t2,d]); 
        for nm,A,k,mt,off in(('Iris',22.,1.012,imt,(0,0)),('Pupil',11.5,1.022,pm,(0,0)),('Glint',4.2,1.034,gm,(.10,.12))):
            dd=d+off[0]*t1+off[1]*t2; dd/=norm(dd); p=ball.vertices; el=p@R3.T-dd@R3.T; el[:,1]*=.82 if nm!='Glint' else 1; q=cut(M(p*r*k,ball.faces),np.where(p@d>0,np.degrees(np.hypot(el[:,0],el[:,1])),90)-A)[0]; k0=q.v.copy(); loc=(q.v/(r*k))@R3.T; uv=np.stack([.5+.5*np.degrees(loc[:,0])/A,.5-.5*np.degrees(loc[:,1])*.82/A],1); q.v+=c; add(f'{nm}_{s}',q,mt,one(q,'head'),uv if nm=='Iris' else None)
    # brows, drawn like the close-up picture
    BP=[(262,340),(268,327),(240,306),(205,284),(166,264),(153,272),(149,293),(158,300),(182,303),(215,322),(250,341)]; f=lambda p,sg:(sg*(277-p[0])*.00526*1.0,5.05+(335-p[1])*.00526)
    for sg,s in((-1,'R'),(1,'L')): q=plate(curve([f(p,sg) for p in BP],10),zs,.075,.05); q.f=q.f if q.tm().volume>0 else q.f[:,::-1]; add('Brow_'+s,q,G.material('Brow',SKIN['brow'],.35),one(q,'head'))
    # teeth: single rounded teeth in two curved rows, a dark mouth behind them
    zm=np.nanmax(front(np.linspace(-.1,.1,5),np.full(5,Y(560)),.04,.99)); cur=lambda x:Y(512)+.30*x*x; zt=lambda x:zm-.07-.42*x*x; tm=G.material('Teeth',(.93,.95,1.),.2,glow=.1)
    for nm,sg,H,n in(('Teeth_Upper',1,.20,8),('Teeth_Lower',-1,.17,8)):
        L=[]; wd=np.array([.105,.105,.115,.125,.125,.115,.105,.105]) if sg>0 else np.full(8,.108); x=np.cumsum(wd)-wd/2-wd.sum()/2
        for xi,wi in zip(x,wd): q=tooth(wi*.985,H,.10); a=np.arctan(2*.42*xi); c,s_=np.cos(a),np.sin(a); q.v=q.v@np.array([[c,0,-s_],[0,1,0],[s_,0,c]]); q.v+=[xi,cur(xi)+sg*(H/2+.004),zt(xi)]; L.append(q)
        q=join(L); add(nm,q,tm,one(q,'head'))
    q=M(ball.vertices*[.50,.30,.12],ball.faces); q.v+=[0,Y(508)+.02,0]; q.v[:,2]+=zt(q.v[:,0])-.13; add('Mouth',q,G.material('Mouth',(.01,.035,.2),.6),one(q,'head'))
def soft_skin(m,nt,TX,seed,name,line=.55,deep=.08,tris=60000,r=.07):
    """for faces and fingers: the shape stays as sculpted, the crystal faces are only painted on; creases get darker"""
    _,L=crystal(m,nt,k=2,seed=seed,jit=.0); V,F,ang=L; T=cKDTree(V[F].mean(1)); m=simp(m,tris); ao=hollow(m,r); u=unwrap(m); u.ao=ao[u.src]; mt=G.image(paint(u,TX,lambda p,n,z:SKIN['fn'](p,np.concatenate([near(p[i:i+200000],V,F,T) for i in range(0,len(p),200000)]),(V,F,ang*line),seed,deep)))
    return u,G.material(name,tex=mt,rough=.32,glow=.12)
def near(p,V,F,T,k=6):
    """closest triangle, among the k with the nearest centres"""
    _,j=T.query(p,k=k,workers=2); A,Bq,C=V[F[j,0]],V[F[j,1]],V[F[j,2]]; q=p[:,None]; e0,e1,w=Bq-A,C-A,q-A; d00,d01,d11=(e0*e0).sum(-1),(e0*e1).sum(-1),(e1*e1).sum(-1); d20,d21=(w*e0).sum(-1),(w*e1).sum(-1); D=d00*d11-d01*d01+1e-15; b=(d11*d20-d01*d21)/D; c=(d00*d21-d01*d20)/D; a=1-b-c; B3=np.clip(np.stack([a,b,c],-1),0,1); B3/=B3.sum(-1,keepdims=True); Q=B3[...,:1]*A+B3[...,1:2]*Bq+B3[...,2:]*C; return j[np.arange(len(p)),np.linalg.norm(Q-q,axis=-1).argmin(1)]
def simp(m,n):
    import fast_simplification as fs
    if len(m.f)<=n: return m
    v,f=fs.simplify(m.v.astype('f4'),m.f.astype('u4'),target_count=n); return M(v,f)
# ---- hands, arms, legs, trunk
def limbs():
    q=RAW('hand'); q.v-=[(q.v[:,0].min()+q.v[:,0].max())/2,q.v[:,1].max(),(q.v[:,2].min()+q.v[:,2].max())/2]; w=q.v[:,1]>-.35; q.v-=[q.v[w][:,0].mean(),0,q.v[w][:,2].mean()]      # the wrist is the origin
    a=np.radians(-58); c,s=np.cos(a),np.sin(a); q.v=q.v@np.array([[c,0,-s],[0,1,0],[s,0,c]]).T; q.v*=.66; q.v[:,1]+=.40; q=mirror(q); q.smooth(3); q=cut(q,q.v[:,1]-.16)[0]; t=st(-.05,.15,q.v[:,1])[:,None]; w=q.v[:,1]>.0; ctr=q.v[w].mean(0)*[1,0,1]; rad=np.linalg.norm((q.v-ctr)[:,[0,2]],axis=1)[:,None]; q.v[:,[0,2]]=(ctr+(q.v-ctr)*(1-t+t*.172/np.maximum(rad,.05)))[:,[0,2]]                       # his right hand; back of the hand outwards, thumb to the front
    d=R['wri']-R['elb']; d=d/np.linalg.norm(d); d=d*.6+np.array([0,-1,0])*.4; d/=np.linalg.norm(d); y=-d; x=np.cross(y,[0,0,1]); x/=np.linalg.norm(x); z=np.cross(x,y); q.v=q.v@np.stack([x,y,z])+R['wri']
    u,t=soft_skin(q,170,1024,2,'Skin_Hand',.6,.02,40000,.05); pair('Hand',u,t,lambda m,s:one(m,'fist'+s),u.uv)
    u,t=skin(arm(),150,1024,4); pair('Arm',u,G.material('Skin_Arm',tex=t,rough=.3,glow=.12),lambda m,s:(lambda k:W(m,**{'arm'+s:1-k,'fore'+s:k}))(chain(m,'arm'+s,'fore'+s,'fist'+s)),u.uv)
    u,t=skin(leg(),150,1024,6); pair('Leg',u,G.material('Skin_Leg',tex=t,rough=.3,glow=.12),lambda m,s:(lambda k,b:W(m,**{'leg'+s:1-k,'shin'+s:k*(1-b),'boot'+s:k*b}))(chain(m,'leg'+s,'shin'+s,'boot'+s),st(R['ank'][1]+.05,R['ank'][1]-.12,m.v[:,1])),u.uv)
def dump(): json.dump({k:{'parent':p,'pos':[round(float(x),4) for x in q]} for k,(p,q) in B.items()}|{'_':{'top':6.84,'end':{},'sole':0}},open(f'{K}_parts.json','w')); G.save(f'{K}.glb'); print(len(objs),'objects',sum(o[2] for o in objs),'triangles',round(os.path.getsize(f'{K}.glb')/1e6,1),'MB'); [print('  ',*o) for o in objs]
if __name__=='__main__':
    on=lambda k:os.path.exists(f'{S}/tsg/out/{k}.npz')
    limbs(); dump()
