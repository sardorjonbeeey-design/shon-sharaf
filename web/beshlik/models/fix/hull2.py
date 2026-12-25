"""Repairs only the hair of the Dec 24 solids: a round core plus real tips growing in ten directions, so no flat shelves when he turns.
Front, side and back outlines stay those of the sheet. hull2.py <scratch> ids.. -> hull2_<id>.pkl"""
import sys,os,pickle,numpy as np; from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/../pro')
import hull_parts as HP, sheet_hull as SH; from canon import W,H,CX,GR
CAP=44; G=nd.gaussian_filter1d; old=HP.solid
sd=lambda m:(nd.distance_transform_edt(m)-nd.distance_transform_edt(~m)).astype('f4')
#        core opening, lens width of a tip, shifts of the diagonal tips, how far the core shrinks
STY=dict(ice=(15,.85,14,1.),fire=(13,.62,16,1.),water=(36,.75,14,13.),wind=(30,.70,16,12.),shadow=(13,.62,16,1.),lightning=(40,1.2,18,14.),tree=(16,1.3,12,1.),sand=(10,2.2,0,1.),stone=(8,1.6,0,1.))
def disk(r): y,x=np.mgrid[-r:r+1,-r:r+1]; return x*x+y*y<=r*r
def tuft(F,Sd,e,cap,it=12,blur=.7,also=None,lvl=0.):
    if cap!=70 or K not in STY: return old(F,Sd,e,cap,it=it,blur=blur,also=also,lvl=lvl)
    op,cw,sh,sg=STY[K]; ps=np.flatnonzero(np.any(F,1)|np.any(Sd,1)); p0,p1=ps[0],ps[-1]+1
    ho=lambda m:nd.gaussian_filter(np.pad(nd.binary_opening(m[p0:p1],disk(op)),0).astype('f4'),4)>.5
    Fo,So=ho(F),ho(Sd); neck=slice(p1-p0-30,None); Fo[neck]|=F[p0:p1][neck]; So[neck]|=Sd[p0:p1][neck]; F,Sd=F[p0:p1],Sd[p0:p1]; n=p1-p0; P=np.arange(n)
    row=lambda m:np.array([np.flatnonzero(r)[[0,-1]] if r.any() else (np.nan,np.nan) for r in m],'f8')
    def fillr(t): ok=np.isfinite(t[:,0]); q=np.stack([np.interp(P,P[ok],t[ok,j]) for j in(0,1)],1); top=P[ok][0]; q[:top]=q[top:top+4].mean(1).mean(); return np.stack([G(q[:,j],max(sg,4)) for j in(0,1)],1)
    rx,ry=fillr(row(Fo)),fillr(row(So)); cx=G(rx.mean(1),10); cy=G(ry.mean(1),8); t0=int(np.flatnonzero(np.isfinite(row(So)[:,0]))[0])
    # above the core the tips of the side drawing lead the way
    w=np.array([np.average(np.flatnonzero(r)) if r.any() else np.nan for r in Sd]); u=np.isfinite(w)&(P<t0+6); cy=np.where(u,np.nan_to_num(w),cy); cy=G(cy,6)
    x=np.arange(W); X=(x[None]-cx[:,None]).astype('f4'); Y=(x[None]-cy[:,None]).astype('f4')
    # the core is a dome: no flat rim on top
    dome=lambda q,c:(lambda h,t:np.stack([c+(q[:,0]-c)*h,c+(q[:,1]-c)*h],1))(np.sqrt(np.clip(1-np.clip((t0+DH-6-P)/DH,0,1)**2.2,0,1)),0)
    DH=86.; band=lambda q:(x[None]>=q[:,:1])&(x[None]<=q[:,1:])&(q[:,1:]-q[:,:1]>8)
    f0=eye0=(HP.HERO[K]['face'][0]-p0+18) if HP.HERO[K]['face'] else n
    Fc,Sc=band(dome(rx,cx)),band(dome(ry,G(ry.mean(1),10))); SH.MS=7.; f=SH.field(Fc,Sc,40,2.05).astype('f4'); SH.MS=9.; g=SH.field(F,Sd,70,HP.HERO[K]['hair']).astype('f4'); u=np.clip((P-eye0)/22,0,1)[:,None,None]; front=np.clip(-(Y[:,None,:]+6)/26,0,1)*u; f=f*(1-front)+g*front
    lens=lambda d,t:(cw*np.minimum(np.clip(d,-9,None),CAP) if K!='lightning' else np.where(d>0,np.sqrt(np.clip(d,0,CAP)*44),d))-np.abs(t)
    dF,dS=sd(F),sd(Sd); f=np.maximum(f,lens(dF[:,:,None],Y[:,None,:])); f=np.maximum(f,lens(dS[:,None,:],X[:,:,None]))
    rad={0:rx[:,1]-cx,180:cx-rx[:,0],90:ry[:,1]-cy,270:cy-ry[:,0]}; rad={a:np.maximum(G(v,5),3) for a,v in rad.items()}
    def half(a): # outline of one side as a function of the distance from the axis
        r=np.arange(W//2+40); m,c,s=dict([(0,(F,cx,1)),(180,(F,cx,-1)),(90,(Sd,cy,1)),(270,(Sd,cy,-1))])[a]; return nd.map_coordinates(m.astype('f4'),[np.repeat(P[:,None],len(r),1),c[:,None]+s*r[None]],order=1)
    if sh:
        eye=(HP.HERO[K]['face'][0]-p0+6) if HP.HERO[K]['face'] else 0
        for i,(th,src,s) in enumerate(((22,0,1),(45,90,-1),(67,90,1),(158,180,-1),(135,90,.4),(113,90,-1.4),(-35,0,.8),(-145,180,-.6),(-62,270,-.8),(-118,270,1))):
            a=np.radians(th); c_,s_=np.cos(a),np.sin(a); A=0 if c_>0 else 180; B=90 if s_>0 else 270; R=1/np.sqrt((c_/rad[A])**2+(s_/rad[B])**2); q=half(src); r=np.arange(q.shape[1]); k=rad[src]/R; m=nd.map_coordinates(q,[P[:,None]+s*sh+0*r[None],r[None]*k[:,None]*1.0],order=1)>.5
            if th<0: m[max(eye-8,0):]=False
            m[P>n-34]=False; d=sd(m); D=(X[:,:,None]*c_+Y[:,None,:]*s_); t=(-X[:,:,None]*s_+Y[:,None,:]*c_); pp=np.broadcast_to(P[:,None,None],D.shape); v=nd.map_coordinates(d,[pp,np.clip(D,0,len(r)-1)],order=1,output='f4'); g=lens(v,t); g[D<4]=-9; g=np.minimum(g,np.minimum(dF[:,:,None],dS[:,None,:])+1.); f=np.maximum(f,g)
    f=np.minimum(f,np.minimum(dF[:,:,None],dS[:,None,:])*.8+1.2) # never outside the sheet's front or side outline
    if also:
        for F2,S2,e2,c2 in also: SH.MS=4.; f=np.maximum(f,SH.field(F2[p0:p1],S2[p0:p1],c2,e2))
    k=np.flatnonzero(f.max((0,2))>-.5); l=np.flatnonzero(f.max((0,1))>-.5); x0,x1,y0,y1=max(k[0]-3,0),k[-1]+4,max(l[0]-3,0),l[-1]+4; f=f[:,x0:x1,y0:y1]
    f=nd.gaussian_filter(np.pad(np.clip(f,-6,6),3,constant_values=-6.),blur); lb,nn=nd.label(f>0); z=nd.sum(f>0,lb,range(1,nn+1)); f=np.where((f>0)&(lb!=1+int(np.argmax(z))),-1,f)
    V,T=SH.mesh(f,lvl); V=np.stack([V[:,1]-3+x0-CX,V[:,2]-3+y0-CX,GR-(V[:,0]-3+p0)],1); nn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
    if (V[T].mean(1)*nn).sum()<0: T=T[:,::-1]
    V=SH.smooth(V,T,14); return V,SH.normals(V,T),T
HP.solid=tuft
if __name__=='__main__':
    S=sys.argv[1]
    for K in sys.argv[2:]:
        s,o=HP.build(K); d=pickle.load(open(f'{S}/hull_{K}.pkl','rb')); d['parts']['head']=o['head']; d['lm']['ff']=s.ff; pickle.dump(d,open(f'{S}/hull2_{K}.pkl','wb')); print(K,'head',len(o['head'][2]))
