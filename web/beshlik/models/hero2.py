#!/usr/bin/env python3
"""Slim footballer from separate parts -> <id>.glb (named objects, skeleton, moves) + <id>_parts.json
usage: hero2.py <scratch> <id> [section]      raw shapes come from <scratch>/tsg/out/*.npz (TripoSG, one clean picture per part)"""
import sys,json,os,subprocess
from body2 import *; from glb import Glb
S,K=sys.argv[1:3]; RAW=lambda k:load(f'{S}/tsg/out/{k}.npz'); FONT='/workspace/shon-sharaf/ZAMIN_FK/web/city/assets/fonts/Montserrat_900Black.ttf'
if not os.path.exists(FONT): FONT=subprocess.run("find /workspace/shon-sharaf -name 'Montserrat_900Black.ttf' | head -1",shell=True,capture_output=True,text=True).stdout.strip()
import elements
SKIN={**elements.SKINS,'ice':dict(num='10',fn=ice,iris=[(0,168,232),(96,226,255)],brow=(.006,.026,.17),line=(.006,.060,.42),face=130,head=170,base=(.13,.42,1.),ears=1,pupil=(.006,.030,.19),glint=(.45,.80,1.),rim=(.42,.78,1.),shade=(150,196,248))}[K]
BLUE,WHITE=(.012,.075,.62),(.86,.88,.95); objs=[]
class Rec:
    """remembers what a section made, so every section can be built alone and the character is only put together at the end"""
    def __init__(s): s.ops=[]; s.n=0
    def _(s,*a): s.ops.append(a); s.n+=1; return s.n-1
    def image(s,im): return ('ref',s._('image',im))
    def material(s,*a,**k): return ('ref',s._('material',a,k))
    def add(s,*a): s._('add',a,{})
G=Rec()
def box(m,lo,hi,sym=True):
    """put a raw part into the box lo..hi (None = keep the proportion of the width)"""
    a,b=m.v.min(0),m.v.max(0); c=(a+b)/2; s=[(hi[i]-lo[i])/(b[i]-a[i]) if lo[i] is not None else None for i in range(3)]; k=[x for x in s if x is not None]; s=np.array([np.mean(k) if x is None else x for x in s]); m.v=(m.v-c)*s+[(lo[i]+hi[i])/2 if lo[i] is not None else 0 for i in range(3)]; return m
def add(name,m,mat,w,uv=None): objs.append((name,len(m.v),len(m.f))); G.add(name,m,mat,w,uv)
def pair(name,m,mat,wf,uv=None):
    """right part + its mirror"""
    for s in'RL':
        q=m if s=='R' else mirror(m); add(name+'_'+s,q,mat,wf(m,s),uv)
one=lambda m,b:W(m,**{b:1.})
def skin(m,nt,TX,seed,hide=None,**k):
    q,L=crystal(m,nt,seed=seed,**k)
    if hide is not None: b=hide(q.v)[q.f].all(1); fid=q.fid[~b]; q=M(q.v,q.f[~b]).tidy(); q.fid=fid     # nobody sees the part under the cloth
    u=unwrap(q); return u,G.image(paint(u,TX,lambda p,n,z:SKIN['fn'](p,z,L,seed)))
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
    h=box(simp(RAW('bald').tidy(),320000),(-.95,4.11,None),(.95,6.16,None)); zc=np.median(h.v[np.abs(h.v[:,1]-4.3)<.05][:,2]); h.v[:,2]-=zc+.02; h.smooth(2)
    def front(x,y,r=.05,q=.97):
        """how far forward the face is at x,y"""
        t=front.t; out=[]; 
        for a,b in zip(np.atleast_1d(x),np.atleast_1d(y)): i=t.query_ball_point([a,b],r); out.append(np.quantile(front.z[i],q) if i else np.nan)
        return np.array(out)
    ff=h.v[:,2]>.15; front.t=cKDTree(h.v[ff][:,:2]); front.z=h.v[ff][:,2]
    EY=(X(462),Y(384)); MO=(0,Y(505))
def fit(m,sel,a,b,c):
    """smooth surface through the selected points: returns c as a quadratic function of a,b (robust against bumps)"""
    P=m.v[sel]; F=lambda x,y:np.stack([np.ones_like(x),x,y,x*x,x*y,y*y],-1); A=F(P[:,a],P[:,b]); t=np.abs(P[:,c]) if a!=0 else P[:,c]; w=np.ones(len(P))
    for _ in range(12): k=np.linalg.lstsq(A*w[:,None],t*w,rcond=None)[0]; e=np.abs(A@k-t); w=1/np.sqrt(np.maximum(e,.004))
    return lambda x,y:F(np.asarray(x,'f8'),np.asarray(y,'f8'))@k
def head():
    global h
    headfit(); zs=lambda x,y:np.nan_to_num(front(x,y,.16,.9),nan=.5)
    v=h.v; ax=np.abs(v[:,0]); fr=(v[:,2]>.1)
    # back of the skull: polish away small bumps, face and ears stay
    er=np.hypot((v[:,1]-4.985)/.34,(v[:,2]+.495)/.30); h.smooth(60,.5,-.51,keep=(v[:,2]>.12)|((er<1.25)&(ax>.6))); v=h.v
    nd_=np.linalg.norm(v-[0,4.80,front(0,4.80)[0]-.03],axis=1); h.smooth(140,.5,-.40,keep=nd_>.105); v=h.v
    # ears: everything that stands out of the side of the skull
    fx=fit(h,(er>1.08)&(er<1.6)&(ax>.6),1,2,0) if 0 else None
    sel=(er>1.05)&(er<1.6)&(ax>.55); P=v[sel]; A=lambda y,z:np.stack([np.ones_like(y),y,z,y*y,y*z,z*z],-1); k=np.linalg.lstsq(A(P[:,1],P[:,2]),np.abs(P[:,0]),rcond=None)[0]; sk=A(v[:,1],v[:,2])@k
    ear,hd=cut(h,np.maximum((er-1.03)*.3,sk+.014-ax))
    for sg,s in((-1,'R'),(1,'L')):
        q=M(ear.v,ear.f[(ear.v[ear.f][:,:,0].mean(1)*sg)>0]).tidy(); u,t=soft_skin(q,70,512,7,'Skin_Ear_'+s,.5,.02,12000,.05); add('Ear_'+s,u,t,one(u,'head'),u.uv)
    u,t=soft_skin(hd,SKIN['head'],2048,9,'Skin_Face',tris=90000); add('Head',u,t,one(u,'head'),u.uv)
    wm=G.material('Eye_White',(.90,.94,1.),.12,glow=.05); pm=G.material('Pupil',(.004,.02,.10),.08); gm=G.material('Glint',(1,1,1),.1,glow=.9)
    im=np.zeros((256,256,3)); yy,xx=np.mgrid[-1:1:256j,-1:1:256j]; rr=np.hypot(xx,yy); a,b=[np.array(c,'f8') for c in SKIN['iris']]; an=np.arctan2(yy,xx)
    im=a+(b-a)*np.clip(yy*.65+.55+.22*np.cos(an*26+3*np.sin(an*5))*np.clip(rr-.35,0,1),0,1)[...,None]; im*=np.where(rr>.84,.25+.75*np.clip((1.-rr)/.16,0,1),1)[...,None]; im+=(np.array([200,250,255])-im)*(.55*np.exp(-((rr-.60)/.10)**2)*(yy>.1)*np.clip(yy*2,0,1))[...,None]; imt=G.material('Iris',tex=G.image(Image.fromarray(im.clip(0,255).astype('u1'))),rough=.1,glow=.35)
    ell=lambda cx,cy,rx,ry,n=72:np.stack([cx+rx*np.cos(np.linspace(0,2*np.pi,n,endpoint=False)),cy+ry*np.sin(np.linspace(0,2*np.pi,n,endpoint=False))],1)
    for sg,s in((-1,'R'),(1,'L')):
        # the eyeball front follows the face, a little behind the rim: the socket itself draws the outline of the eye
        cx,cy=.37,5.05; r=np.hypot((v[:,0]*sg-cx)/.27,(v[:,1]-cy)/.27); f=fit(h,fr&(r>1.12)&(r<1.7)&(v[:,1]<5.2)&(v[:,2]>.2),0,1,2); ez=lambda x,y,f=f,sg=sg:f(x,y)-.055+.035*np.clip(1-((np.asarray(x)*sg-cx)/.36)**2-((np.asarray(y)-cy)/.36)**2,0,1)
        def put(nm,P,z0,h_,e,mt,uvf=None): q=plate(P,lambda x,y:ez(x,y)+z0,h_,e,.012 if len(P)>30 else .02); q.f=q.f if q.tm().volume>0 else q.f[:,::-1]; add(nm+'_'+s,q,mt,one(q,'head'),uvf(q.v) if uvf else None)
        put('Eye',ell(sg*cx,cy,.32,.31),0,.02,.05,wm); ix,iy=sg*.315,5.035
        put('Iris',ell(ix,iy,.142,.162),.016,.012,.03,imt,lambda p:np.stack([.5+.5*(p[:,0]-ix)/.142,.5-.5*(p[:,1]-iy)/.162],1)); put('Pupil',ell(ix,iy,.070,.082),.027,.010,.02,pm); put('Glint',ell(ix+.050,iy+.062,.032,.034),.036,.008,.015,gm); put('Glint2',ell(ix-.045,iy-.07,.014,.014,24),.036,.006,.01,gm)
    BP=[(262,340),(268,327),(240,306),(205,284),(166,264),(153,272),(149,293),(158,300),(182,303),(215,322),(250,341)]; g=lambda p,sg:(sg*(277-p[0])*.00526,5.05+(335-p[1])*.00526)
    for sg,s in((-1,'R'),(1,'L')): bp=curve([g(p,sg) for p in BP],10); bs=fr&(v[:,1]>5)&(v[:,1]<5.7)&(v[:,0]*sg>0); bi=np.where(bs)[0]; bi=bi[(poly(v[bi][:,:2],bp)<.0)&(h.n[bi][:,2]>.15)]; bf=fit(h,bi,0,1,2); q=plate(bp,lambda x,y:np.where(np.isnan(front(x,y,.075,.92)),zs(x,y)-.05,front(x,y,.075,.92))+.0,.042,.05); q.f=q.f if q.tm().volume>0 else q.f[:,::-1]; q.smooth(14); add('Brow_'+s,q,G.material('Brow',SKIN['brow'],.35),one(q,'head'))
    # teeth: single rounded teeth in two curved rows that follow the lips from behind, a dark mouth behind them
    r=np.hypot(v[:,0]/.50,(v[:,1]-4.60)/.24); f=fit(h,fr&(r>1.08)&(r<1.7)&(v[:,1]<4.95)&(ax<.75)&(v[:,2]>.05)&(np.hypot(v[:,0],v[:,1]-4.79)>.12),0,1,2); cur=lambda x:4.555+.72*x*x; tm=G.material('Teeth',(.90,.93,1.),.18,glow=.06)
    for nm,sg,H,wd in(('Teeth_Upper',1,.20,[.105,.115,.125,.135,.135,.125,.115,.105]),('Teeth_Lower',-1,.17,[.11]*8)):
        wd=np.array(wd); L=[]; x=np.cumsum(wd)-wd/2-wd.sum()/2
        for xi,wi in zip(x,wd):
            q=tooth(wi*.985,H,.09); sl=(f(xi+.03,cur(xi))-f(xi-.03,cur(xi)))/.06; a=-np.arctan(sl); c,s_=np.cos(a),np.sin(a); b=.72*xi; q.v[:,1]+=b*q.v[:,0]*1.4; q.v=q.v@np.array([[c,0,s_],[0,1,0],[-s_,0,c]]).T; yc=cur(xi)+sg*(H/2+.003); q.v+=[xi,yc,f(xi,yc)-.095]; L.append(simp(q,900))
        q=join(L); add(nm,q,tm,one(q,'head'))
    q=plate(ell(0,4.58,.47,.21),lambda x,y:f(x,y)-.125,.02,.03); q.f=q.f if q.tm().volume>0 else q.f[:,::-1]; add('Mouth',q,G.material('Mouth',(.004,.012,.09),.6),one(q,'head'))
def soft_skin(m,nt,TX,seed,name,line=.55,deep=.08,tris=60000,r=.07):
    """for faces and fingers: the shape stays as sculpted, the crystal faces are only painted on; creases get darker"""
    _,L=crystal(m,nt,k=2,seed=seed,jit=.0); V,F,ang=L; T=cKDTree(V[F].mean(1)); m=simp(m,tris); ao=hollow(m,r); u=unwrap(m); u.ao=ao[u.src]; mt=G.image(paint(u,TX,lambda p,n,z:SKIN['fn'](p,np.concatenate([near(p[i:i+200000],V,F,T) for i in range(0,len(p),200000)]),(V,F,ang*line),seed,deep)))
    return u,G.material(name,tex=mt,rough=SKIN.get('rough',.32),glow=SKIN.get('glow',.12))
def near(p,V,F,T,k=6):
    """closest triangle, among the k with the nearest centres"""
    _,j=T.query(p,k=k,workers=2); A,Bq,C=V[F[j,0]],V[F[j,1]],V[F[j,2]]; q=p[:,None]; e0,e1,w=Bq-A,C-A,q-A; d00,d01,d11=(e0*e0).sum(-1),(e0*e1).sum(-1),(e1*e1).sum(-1); d20,d21=(w*e0).sum(-1),(w*e1).sum(-1); D=d00*d11-d01*d01+1e-15; b=(d11*d20-d01*d21)/D; c=(d00*d21-d01*d20)/D; a=1-b-c; B3=np.clip(np.stack([a,b,c],-1),0,1); B3/=B3.sum(-1,keepdims=True); Q=B3[...,:1]*A+B3[...,1:2]*Bq+B3[...,2:]*C; return j[np.arange(len(p)),np.linalg.norm(Q-q,axis=-1).argmin(1)]
def simp(m,n):
    import fast_simplification as fs
    if len(m.f)<=n: return m
    v,f=fs.simplify(m.v.astype('f4'),m.f.astype('u4'),target_count=n); return M(v,f)
# ---- crystal hair: every spike is a cut crystal of its own, placed after the turnaround sheet (root, tip, width)
HAIR_C=[((0,5.17,.60),(0,6.88,-.30),.58),((0,5.92,.10),(0,6.82,-.95),.62),((0,5.82,-.62),(0,6.62,-1.45),.68),((0,5.34,-.98),(0,6.22,-1.72),.76),((0,4.90,-.93),(0,5.70,-1.80),.74),((0,4.56,-.70),(0,5.10,-1.60),.62),((0,4.62,-.58),(0,4.42,-1.20),.38)]
HAIR_P=[('Front',(.27,5.37,.53),(.58,6.55,-.12),.40),('Front',(.50,5.50,.34),(.98,6.30,-.18),.40),('Front',(.14,5.31,.57),(.27,6.36,.04),.28),('Side',(.60,5.46,.10),(1.24,5.92,-.28),.44),('Side',(.68,5.30,-.14),(1.40,5.50,-.52),.45),('Side',(.67,5.32,.13),(1.06,5.35,-.04),.22),
 ('Side',(.62,5.42,-.40),(1.44,5.72,-1.00),.56),('Side',(.60,5.20,-.60),(1.42,5.28,-1.14),.50),('Side',(.55,5.00,-.72),(1.30,4.98,-1.20),.42),('Side',(.48,4.80,-.66),(1.00,4.54,-1.08),.33),
 ('Top',(.32,5.94,.02),(.68,6.70,-.72),.52),('Top',(.52,5.68,-.14),(1.16,6.26,-.80),.56),('Top',(.18,5.92,-.25),(.36,6.70,-1.14),.46),('Top',(.44,5.70,-.48),(.96,6.42,-1.20),.58),
 ('Back',(.28,5.62,-.78),(.55,6.42,-1.50),.62),('Back',(.46,5.32,-.80),(.98,5.98,-1.54),.62),('Back',(.30,5.12,-.94),(.50,5.98,-1.76),.56),('Back',(.44,4.96,-.80),(1.02,5.42,-1.58),.58),('Back',(.28,4.72,-.78),(.54,5.26,-1.64),.54),('Back',(.38,4.72,-.60),(.92,4.88,-1.42),.48),('Back',(.22,4.62,-.58),(.50,4.46,-1.22),.38)]
def spike(a,b,w,g,c=np.array([0,5.2,-.3])):
    a,b=np.array(a,'f8'),np.array(b,'f8'); ax=b-a; L=np.linalg.norm(ax); ax/=L; up=a*.5+b*.5-c; up-=(up@ax)*ax; up/=np.linalg.norm(up); sd=np.cross(up,ax); V=[]; F=[]; rn=lambda k:g.uniform(-k,k)
    lv=[(-.10,.34),(.16+rn(.03),.86),(.42+rn(.04),1.),(.72+rn(.04),.60)]; sec=[(0,.40),(.30,.30),(.5,.02),(.26,-.20),(-.26,-.20),(-.5,.02),(-.30,.30)]; off=rn(.06)
    for t,f in lv:
        o=a+ax*L*t+up*(.10*L*np.sin(np.pi*np.clip(t,0,1))-.42*w*np.clip(1-(t+.10)/.30,0,1))
        for i,(x,y) in enumerate(sec): V.append(o+sd*w*f*(x+(off if i==0 else rn(.035)))+up*w*f*(y+rn(.03))+ax*L*rn(.025))
    n=len(sec); V.append(b); tip=len(V)-1; V.append(a-ax*L*.12-up*w*.5); bot=len(V)-1
    for l in range(len(lv)-1):
        for i in range(n): p,q,r_,s=l*n+i,l*n+(i+1)%n,(l+1)*n+i,(l+1)*n+(i+1)%n; F+=[(p,q,s),(p,s,r_)] if (i+l)%2 else [(p,q,r_),(q,s,r_)]
    l=(len(lv)-1)*n
    for i in range(n): F+=[(l+i,l+(i+1)%n,tip),((i+1)%n,i,bot)]
    m=M(V,F); 
    if m.tm().volume<0: m.f=m.f[:,::-1]
    return m
def hair():
    if K!='ice': return elements.HAIR[K](S,G,add)
    g=np.random.default_rng(11); P={}
    for a,b,w in HAIR_C: P.setdefault('Hair_Middle',[]).append(spike(a,b,w,g))
    for k,a,b,w in HAIR_P:
        m=spike(a,b,w,g); P.setdefault(f'Hair_{k}_L',[]).append(m); P.setdefault(f'Hair_{k}_R',[]).append(mirror(m))
    for i,(k,L) in enumerate(P.items()): m=join(L); q,Lw=refine(m.v,m.f,6,1); u=unwrap(q); add(k,u,G.material(k,tex=G.image(paint(u,1024,lambda p,n,z:SKIN['fn'](p,z,Lw,20+i,-.06))),rough=.2,glow=.12),one(u,'head'),u.uv)
# ---- hands, arms, legs, trunk
def limbs():
    q=RAW('hand'); q.v-=[(q.v[:,0].min()+q.v[:,0].max())/2,q.v[:,1].max(),(q.v[:,2].min()+q.v[:,2].max())/2]; w=q.v[:,1]>-.35; q.v-=[q.v[w][:,0].mean(),0,q.v[w][:,2].mean()]      # the wrist is the origin
    a=np.radians(-58); c,s=np.cos(a),np.sin(a); q.v=q.v@np.array([[c,0,-s],[0,1,0],[s,0,c]]).T; q.v*=.66; q.v[:,1]+=.40; q=mirror(q); q.smooth(3); q=cut(q,q.v[:,1]-.16)[0]; t=st(-.05,.15,q.v[:,1])[:,None]; w=q.v[:,1]>.0; ctr=q.v[w].mean(0)*[1,0,1]; rad=np.linalg.norm((q.v-ctr)[:,[0,2]],axis=1)[:,None]; q.v[:,[0,2]]=(ctr+(q.v-ctr)*(1-t+t*.172/np.maximum(rad,.05)))[:,[0,2]]                       # his right hand; back of the hand outwards, thumb to the front
    if SKIN.get('fist'): k=1+(SKIN['fist']-1)*st(.06,-.30,q.v[:,1])[:,None]; q.v=(q.v-ctr)*k+ctr      # bigger fist, same wrist
    d=R['wri']-R['elb']; d=d/np.linalg.norm(d); d=d*.6+np.array([0,-1,0])*.4; d/=np.linalg.norm(d); y=-d; x=np.cross(y,[0,0,1]); x/=np.linalg.norm(x); z=np.cross(x,y); q.v=q.v@np.stack([x,y,z])+R['wri']
    u,t=soft_skin(q,170,1024,2,'Skin_Hand',.6,.02,40000,.05); pair('Hand',u,t,lambda m,s:one(m,'fist'+s),u.uv)
    if K!='ice':
        ax=(R['elb']-R['sho'])/np.linalg.norm(R['elb']-R['sho']); a=arm(); a=cut(a,.48-(a.v-R['sho'])@ax)[0]; l=leg(); l=cut(l,l.v[:,1]-2.14)[0]
        for m in(a,l):
            if K in('tree','lightning'): m.v=m.v+m.n*((.05*(fbm(m.v*[1,.25,1],3.4)-.5) if K=='tree' else .10*(fbm(m.v,2.6)-.5))*(1-st(.35,0,0*m.v[:,0]+1)))[:,None]
        u,t=soft_skin(a,150,1024,4,'Skin_Arm',.6,.0,26000,.05); pair('Arm',u,t,lambda m,s:(lambda k:W(m,**{'arm'+s:1-k,'fore'+s:k}))(chain(m,'arm'+s,'fore'+s,'fist'+s)),u.uv)
        u,t=soft_skin(l,150,1024,6,'Skin_Leg',.6,.0,26000,.05); pair('Leg',u,t,lambda m,s:(lambda k,b:W(m,**{'leg'+s:1-k,'shin'+s:k*(1-b),'boot'+s:k*b}))(chain(m,'leg'+s,'shin'+s,'boot'+s),st(R['ank'][1]+.05,R['ank'][1]-.12,m.v[:,1])),u.uv); return
    u,t=skin(arm(),150,1024,4,hide=lambda v:(v-R['sho'])@((R['elb']-R['sho'])/np.linalg.norm(R['elb']-R['sho']))<.50); pair('Arm',u,G.material('Skin_Arm',tex=t,rough=.3,glow=.12),lambda m,s:(lambda k:W(m,**{'arm'+s:1-k,'fore'+s:k}))(chain(m,'arm'+s,'fore'+s,'fist'+s)),u.uv)
    u,t=skin(leg(),150,1024,6,hide=lambda v:v[:,1]>2.10); pair('Leg',u,G.material('Skin_Leg',tex=t,rough=.3,glow=.12),lambda m,s:(lambda k,b:W(m,**{'leg'+s:1-k,'shin'+s:k*(1-b),'boot'+s:k*b}))(chain(m,'leg'+s,'shin'+s,'boot'+s),st(R['ank'][1]+.05,R['ank'][1]-.12,m.v[:,1])),u.uv)
def replay(G,ops):
    got=[]; f=lambda x:got[x[1]] if isinstance(x,tuple) and len(x)==2 and isinstance(x[0],str) and x[0]=='ref' else x
    for o in ops:
        if o[0]=='image': got.append(G.image(o[1]))
        else: got.append(getattr(G,o[0])(*[f(x) for x in o[1]],**{k:f(x) for k,x in o[2].items()}))
SEC=dict(limbs=limbs,kit=lambda:__import__('kit').build(G,add,SKIN['num'],FONT),skin=lambda:__import__('face').build(G,add,SKIN,'skin'),face=lambda:__import__('face').build(G,add,SKIN,'face'),hair=hair,boot=lambda:__import__('boot').build(RAW('boot'),G,add))
def put_together():
    import pickle
    E=Glb(); E.bones(B); n=t=0
    for s in SEC: ops=pickle.load(open(f'{S}/sec/{K}_{s}.pkl','rb')); [setattr(o[1][1],'v',(o[1][1].v-[0,4.30,-.10])*SKIN['headk'][0]+[0,4.30+SKIN['headk'][1],-.10]) for o in ops if SKIN.get('headk') and o[0]=='add' and s in('skin','face','hair') and o[1][0]!='Neck']; replay(E,ops); L=[o[1] for o in ops if o[0]=='add']; n+=len(L); t+=sum(len(a[1].f) for a in L); print(f'  {s}: '+', '.join(a[0] for a in L))
    if os.path.exists(f'{K}_clips.json'): [E.clip(a,c['t'],c['rot'],c['pos'],c['ry']) for a,c in json.load(open(f'{K}_clips.json')).items()]
    json.dump({k:{'parent':p,'pos':[round(float(x),4) for x in q]} for k,(p,q) in B.items()}|{'_':{'top':6.84,'end':{},'sole':0}},open(f'{K}_parts.json','w')); E.save(f'{K}.glb'); print(n,'objects',t,'triangles',round(os.path.getsize(f'{K}.glb')/1e6,1),'MB')
if __name__=='__main__':
    # hero2.py <scratch> <id> <section>  builds one section;  without a section: puts all saved sections together
    import pickle; os.makedirs(S+'/sec',exist_ok=True)
    if len(sys.argv)>3: sys.modules['hero2']=sys.modules['__main__']; SEC[sys.argv[3]](); pickle.dump(G.ops,open(f'{S}/sec/{K}_{sys.argv[3]}.pkl','wb')); print(sys.argv[3],'done')
    else: put_together()
