"""WIND, detail 1: the face. A normal 3D model: every piece is sculpted, has its own colour fixed on it, nothing is projected from a drawing.
pieces() -> {name: dict(V,N,T,C,mat)}. Units: 1 = 1 cm, x across, y back, z up (z = 812 - row of the sheet). The face looks to -y and its middle is x = 0."""
import numpy as np; from scipy import ndimage as nd; from scipy.interpolate import PchipInterpolator as PI, CubicSpline as CS; from skimage.measure import marching_cubes; from matplotlib.path import Path
R=.6; X=np.arange(-76,76.1,R); Y=np.arange(-70,72,R); Z=np.arange(446,616,R); G=812.
cv=lambda p:(lambda a:(lambda v:PI(a[:,0],a[:,1])(np.clip(v,a[0,0],a[-1,0]))))(np.array(p,'f8'))
st=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); hexc=lambda *c:np.array(c,'f8')/255
# outline of the bare head, by row of the sheet: half width, front, back
WI=cv([(203,1),(204,12),(206.5,22),(212,34),(222,46),(238,57),(260,64.5),(285,66),(305,64),(318,60),(330,53),(340,44),(348,33),(354,20),(357.5,6),(359,1)])
FR=cv([(203,2),(204,13),(206.5,23),(212,34),(222,45),(238,54),(260,60),(280,61),(295,59),(308,56.5),(320,56),(330,55),(340,52.5),(348,49),(354,43),(357.5,36),(359,31)])
BA=cv([(203,2),(204,-8),(206.5,-17),(212,-28),(222,-40),(238,-51),(260,-59),(285,-61),(305,-57),(320,-48),(335,-32),(347,-14),(354,4),(357.5,18),(359,28)])
def dense(pts,n=200,closed=False):
    a=np.array(pts,'f8'); a=np.r_[a,a[:1]] if closed else a; t=np.r_[0,np.cumsum(np.hypot(*np.diff(a,axis=0).T)**.5)]; return CS(t,a,bc_type='periodic' if closed else 'natural')(np.linspace(0,t[-1],n))
# drawn features, middle of the face = 0 (right eye on the left, as we look at him)
LID_UP=[(-47.5,290),(-46,284.5),(-41,281.3),(-34,280.6),(-26,282),(-18,286.5),(-12,292.5),(-8.5,299),(-7.5,304)]
LID_LO=[(-47.5,290),(-46.8,297),(-43,304),(-36.5,309.3),(-28,311.6),(-19,311.2),(-12,309.3),(-8.6,307),(-7.5,304)]
BU=[(-47,262),(-38.5,257.8),(-29,257.6),(-19.5,261.8),(-10.5,270)]; BL=[(-47,262),(-38.5,263.6),(-30,264.2),(-21,267.2),(-10.5,270)]
# what is hidden: both eyes open is his normal face, the wink is an expression
HIDE=dict(normal=('Lid_','Lash_Closed_','Brow_Wink_L'),wink=('Lid_R','Lash_Closed_R','Brow_L','Lash_L','Lash_Side_L','Eye_White_L','Iris_L','Pupil_L','Glint_1_L','Glint_2_L'))
def loop(up,lo,n=160): return np.r_[dense(up,n),dense(lo,n)[-2:0:-1]]
EYE=loop(LID_UP,LID_LO); MU=[(-31,323.5),(-22,327.4),(-11,330.2),(0,331.2),(11,330.2),(22,327.4),(31,323.5)]; ML=[(-31,323.5),(-27,330),(-19.5,336.8),(-10,341.3),(0,342.8),(10,341.3),(19.5,336.8),(27,330),(31,323.5)]; MOUTH=loop(MU,ML)
def sdist(poly,P):
    """signed distance to a closed outline, inside positive"""
    q=np.roll(poly,-1,0); b=np.full(len(P),1e9)
    for u,v in zip(poly,q): e=v-u; k=np.clip(((P-u)@e)/(e@e+1e-12),0,1); b=np.minimum(b,np.hypot(*(P-u-k[:,None]*e).T))
    return np.where(Path(poly).contains_points(P),b,-b)
x,y,z=np.meshgrid(X,Y,Z,indexing='ij',sparse=True); row=G-Z
def plane(poly,mir=1): A,B=np.meshgrid(X,row,indexing='ij'); return sdist(poly*[mir,1],np.c_[A.ravel(),B.ravel()]).reshape(len(X),len(Z))
def bare():
    W,F,B=WI(row),FR(row),BA(row); c=(F+B)/2-0.; D=np.maximum((F-B)/2,.6); W=np.maximum(W,.6); f=-y; q=(np.abs(x/W)**2.12+np.abs((f-c)/D)**2.12)**(1/2.12); g=(1-q)*np.minimum(W,D); edge=np.minimum(Z-(G-359),(G-203)-Z); return np.minimum(g,np.minimum(Z-(G-358.6),(G-202.6)-Z))
def front(g):
    """forward surface y(x,z) of a volume"""
    i=np.argmax(g>0,1); ok=(g>0).any(1); a=np.take_along_axis(g,np.maximum(i-1,0)[:,None],1)[:,0]; b=np.take_along_axis(g,i[:,None],1)[:,0]; return np.where(ok,Y[np.maximum(i-1,0)]+R*(-a)/(b-a+1e-9),np.nan)
A_,B_=np.meshgrid(X,row,indexing='ij')
def bumps():
    """how far the skin comes forward (+) or goes back (-) on the front plane"""
    e=lambda cx,cr,sx,sr:np.exp(-((A_-cx)/sx)**2-((B_-cr)/sr)**2); h=0*A_
    for s in(1,-1): h+=-4.2*e(s*27,296,17,13)+1.7*e(s*37,321,13,9)+1.5*e(s*24,274,20,6)-1.*e(s*33,333,6,8)
    h+=4.2*e(0,320.5,4.6,4.2)+1.5*e(0,313,3.4,8)+.8*e(0,349,11,5)-.8*e(0,345.5,14,2.2); return h
def grid_mesh(P):
    n,m=P.shape[:2]; i=np.arange(n*m).reshape(n,m); a,b,c,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel(); return P.reshape(-1,3),np.r_[np.c_[a,b,c],np.c_[a,c,d]]
def normals(V,T):
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.zeros_like(V); [np.add.at(N,T[:,k],n) for k in range(3)]
    if len(V)<60000: _,i=np.unique(np.round(V,4),axis=0,return_inverse=True); i=i.ravel(); M=np.zeros((i.max()+1,3)); np.add.at(M,i,N); N=M[i] # points on a seam share one normal
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
class Skin:
    """the smooth front of the face: puts drawn points (x,row) on it, lifted by h along its normal"""
    def __init__(s,ys): 
        i=nd.distance_transform_edt(np.isnan(ys),return_distances=False,return_indices=True); s.y=nd.gaussian_filter(ys[i[0],i[1]],1.6); gx,gz=np.gradient(s.y,R); n=np.stack([gx,-np.ones_like(gx),gz],-1); s.n=n/np.linalg.norm(n,axis=-1,keepdims=True)
    def at(s,q,h=0.):
        q=np.asarray(q,'f8'); c=[(q[...,0]-X[0])/R,(G-q[...,1]-Z[0])/R]; f=lambda a:nd.map_coordinates(a,c,order=1,mode='nearest'); n=np.stack([f(s.n[...,j]) for j in range(3)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return np.stack([q[...,0],f(s.y),G-q[...,1]],-1)+n*np.asarray(h)[...,None]
def stroke(sk,up,lo,th,base=0.,sink=1.6,nu=150,nv=20,end=.10,ends=(1,1)):
    """a sculpted, rounded, closed stroke between an upper and a lower edge"""
    a,b=dense(up,nu),dense(lo,nu); u=np.linspace(0,1,nu); t=np.linspace(0,2*np.pi,nv,endpoint=False); w=np.hypot(*(a-b).T); k=np.minimum(1,w/(th*2.2)); m=(a+b)/2; d=(a-b)/2; v=np.cos(t); s=np.sin(t); q=m[:,None]+d[:,None]*v[None,:,None]; h=np.where(s>0,th*k[:,None]*np.abs(s)**.8,-sink*np.abs(s)**.7)+base; P=sk.at(q,h); P=np.concatenate([P,P[:,:1]],1); return grid_mesh(P)
def orient(V,T,out):
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); return T if (n*out(V[T].mean(1))).sum()>0 else T[:,::-1]
toward=lambda c:np.tile([0,-1.,0],(len(c),1))
def sheet(sk,poly,h,grow,step=.45,bulge=0.):
    """a curved plate behind an opening; grow = how far it runs on under the skin"""
    lo,hi=poly.min(0)-grow,poly.max(0)+grow; a,b=np.arange(lo[0],hi[0]+step,step),np.arange(lo[1],hi[1]+step,step); q=np.stack(np.meshgrid(a,b,indexing='ij'),-1); d=sdist(poly,q.reshape(-1,2)).reshape(q.shape[:2]); P=sk.at(q,h+bulge*st(d,0,12)); V,T=grid_mesh(P); m=(d>-grow).ravel(); T=T[m[T].all(1)]; u,i=np.unique(T,return_inverse=True); return V[u],orient(V[u],i.reshape(-1,3),toward),q.reshape(-1,2)[u],d.ravel()[u]
def disc(sk,c,rx,ry,h,nr=36,na=96,dome=.0,r0=0.):
    r=np.linspace(r0,1,nr); t=np.linspace(0,2*np.pi,na+1); q=np.stack([c[0]+rx*r[:,None]*np.cos(t),c[1]+ry*r[:,None]*np.sin(t)],-1); P=sk.at(q,h+dome*(1-r[:,None]**2)*np.ones(na+1)); V,T=grid_mesh(P); return V,orient(V,T,toward),np.repeat(r,na+1),np.tile(t,nr)
mix=lambda a,b,t:a*(1-np.asarray(t)[:,None])+b*np.asarray(t)[:,None]
AQ,TE,DEEP,PALE=hexc(178,240,244),hexc(112,222,224),hexc(58,186,196),hexc(222,252,252); INK,INK2=hexc(12,40,54),hexc(26,84,102)
def pieces():
    D={}; g=bare(); ys0=front(g); h=bumps(); g=g+h[:,None,:]*st(-y,8,34); g=nd.gaussian_filter(np.maximum(g,-8),2.); ys=front(g); sk=Skin(ys)
    # openings: both eyes and the mouth are real holes with a soft rim
    yy=np.nan_to_num(ys,nan=60.)[:,None,:]; dep=y-yy; cut=np.full(g.shape,-9.)
    for d,de in((plane(EYE),7.),(plane(EYE,-1),7.),(plane(MOUTH),8.)):
        rim=.9; c=np.minimum(d[:,None,:]+rim*np.exp(-np.maximum(dep,0)/1.1),de-dep); cut=np.maximum(cut,np.where(dep<20,c,-9.))
    s=np.minimum(g,-cut); s=nd.gaussian_filter(s,.45); V,T,_,_=marching_cubes(s,0,spacing=(R,)*3); V=V+[X[0],Y[0],Z[0]]; T=orient(V,T,lambda c:c-[0,0,530]); N=normals(V,T)
    r=G-V[:,2]; f=-V[:,1]; t=np.clip(st(-f,-46,20)*.5+st(r,338,360)*.55,0,1); C=mix(AQ,TE,t); C=mix(C,PALE,.55*np.exp(-((r-320.5)/4)**2-(V[:,0]/5)**2)*(f>40)); ck=sum(np.exp(-((V[:,0]-q*39)/13)**2-((r-319)/8)**2) for q in(1,-1))*(f>15); C=mix(C,hexc(160,236,238),.5*ck)
    qe=np.c_[V[:,0],r]; inn=np.where(f>15,np.maximum(np.maximum(sdist(EYE,qe),sdist(EYE*[-1,1],qe)),sdist(MOUTH,qe)),-9); C=mix(C,DEEP,.75*st(inn,-.9,.8)); so=sum(np.exp(-((V[:,0]-q*27)/22)**2-((r-279)/7)**2) for q in(1,-1))*(f>15); C=mix(C,TE,.35*so); D['Head']=dict(V=V,N=N,T=T,C=C,mat='skin')
    flip=lambda q:np.asarray(q,'f8')*[-1,1]
    for nm,m in(('R',lambda q:np.asarray(q,'f8')),('L',flip)):
        V,T,q,d=sheet(sk,m(EYE),-3.3,4.,bulge=1.1); up=dense(m(LID_UP),300); o=np.argsort(up[:,0]); lid=np.interp(q[:,0],up[o,0],up[o,1]); C=mix(hexc(248,252,255),hexc(150,186,208),.85*(1-st(q[:,1]-lid,0,9))); C=mix(C,hexc(190,216,228),.5*(1-st(d,0,3.5))); D['Eye_White_'+nm]=dict(V=V,N=normals(V,T),T=T,C=C,mat='eye')
        c=m([(-28.,296.6)])[0]; V,T,a,t=disc(sk,c,12.4,14.1,-1.5,dome=.45); w=(np.sin(t)*a+1)/2; C=mix(hexc(8,128,100),hexc(140,255,206),st(w,.12,.92)); C=mix(C,hexc(30,196,142),.45*np.exp(-((a-.62)/.16)**2)); fi=.5+.5*np.cos(t*34+3*np.sin(t*5)); C=mix(C,hexc(160,255,220),.22*fi*st(a,.45,.75)*(1-st(a,.8,.95))*w); C=mix(C,hexc(4,62,60),st(a,.87,.97)); C=mix(C,hexc(4,70,70),.55*(1-st(w,.0,.26))); D['Iris_'+nm]=dict(V=V,N=normals(V,T),T=T,C=C,mat='eye')
        V,T,a,t=disc(sk,c+[0,-.4],5.5,7.5,-.85,nr=16,dome=.15); D['Pupil_'+nm]=dict(V=V,N=normals(V,T),T=T,C=mix(hexc(2,52,50),hexc(6,88,76),st(a,.7,1.)),mat='eye')
        for i,(dx,dy,rx,ry) in enumerate(((-6.6,-7.2,2.9,2.1),(6.2,-1.2,1.3,1.1))): V,T,a,t=disc(sk,c+[dx,dy],rx,ry,-.35,nr=8,na=40); D[f'Glint_{i+1}_{nm}']=dict(V=V,N=normals(V,T),T=T,C=np.tile(hexc(240,255,252),(len(V),1)),mat='glint')
        # upper lash: thick, winged at the outer corner; a thin line runs down the outer side
        LU=[(-57.5,271),(-52,274.8),(-46,274.3),(-39,272.4),(-31,273),(-23,277.4),(-15.5,284.5),(-9.5,293.5),(-6.2,304.5)]; LL=[(-57.5,271),(-54.6,277),(-51,281.5),(-45,282.2),(-37,281.4),(-28,282),(-19.5,286.7),(-12.5,293.4),(-6.2,304.5)]
        V,T=stroke(sk,m(LU),m(LL),2.6); D['Lash_'+nm]=dict(V=V,T=T,mat='ink'); V,T=stroke(sk,m([(-52.5,277.5),(-51.3,286),(-49.8,294),(-46.2,301.5),(-41,307.5)]),m([(-46,281),(-47.3,287),(-47.,293.5),(-44.4,300.5),(-41,307.5)]),1.5); D['Lash_Side_'+nm]=dict(V=V,T=T,mat='ink')
        # closed eye: a full lid that covers the hole, and its own lash
        V,T,q,d=sheet(sk,m(EYE),0,2.6,bulge=0.); o_=.35+2.6*np.sqrt(np.clip(1-(1-st(d,-2.6,11))**2,0,1))-1.6*(1-st(d,-2.6,-.6)); V=sk.at(q,o_); fold=np.exp(-((q[:,1]-289)/2.2)**2)*st(d,1,6); V=V+0; C=mix(AQ,TE,.30*(1-st(d,-1,7))+.25*fold); D['Lid_'+nm]=dict(V=V,T=T,C=C,mat='skin')
        KU=[(-47,293.5),(-41.5,298.3),(-36,298.2),(-30,297.6),(-23,299),(-15.5,303.6),(-8,312.5)]; KL=[(-47,293.5),(-44.5,302.5),(-39,306.6),(-32,305.6),(-24,305.4),(-16,308),(-8,312.5)]; KU=[(a-1.5,b) for a,b in KU]; KL=[(a-1.5,b) for a,b in KL]
        sl=Skin(np.where(True,sk.y,0)); V,T=stroke(sk,m(KU),m(KL),2.4,base=2.2,sink=3.2); D['Lash_Closed_'+nm]=dict(V=V,T=T,mat='ink')
    # brows: raised strokes in his own pale colour. The open eye frowns a little, the wink pulls the other one down
    V,T=stroke(sk,BU,BL,2.6); D['Brow_R']=dict(V=V,T=T,mat='brow'); V,T=stroke(sk,flip(BU),flip(BL),2.6); D['Brow_L']=dict(V=V,T=T,mat='brow')
    V,T=stroke(sk,[(49,276),(41,271.6),(32,270.4),(21.5,274),(11,284)],[(49,276),(42,277.6),(33,277.6),(22.5,280.6),(11,284)],2.6); D['Brow_Wink_L']=dict(V=V,T=T,mat='brow')
    # mouth: dark inside, two rows of teeth, thin lip lines
    V,T,q,d=sheet(sk,MOUTH,-6.,3.); D['Mouth_Inside']=dict(V=V,T=T,C=mix(hexc(24,120,138),hexc(10,70,92),st(d,0,6)),mat='soft'); um,lm=dense(MU,300),dense(ML,300); U=lambda v:np.interp(v,um[:,0],um[:,1]); L=lambda v:np.interp(v,lm[:,0],lm[:,1])
    def teeth(a,b,xa,xb,h,nm):
        xs=np.linspace(xa,xb,150); vs=np.linspace(0,1,24); e=np.minimum(1,np.minimum(xs-xa,xb-xs)/6)**.5; q=np.stack([np.repeat(xs[:,None],24,1),a(xs)[:,None]*(1-vs)+b(xs)[:,None]*vs],-1); hh=h-1.8*(np.abs(2*vs-1)**4)[None]-1.6*(1-e)[:,None]; P=sk.at(q,hh); V,T=grid_mesh(P); T=orient(V,T,toward); ed=np.tile(vs,150); sx=np.repeat(e,24); D[nm]=dict(V=V,T=T,C=mix(hexc(250,253,255),hexc(176,206,222),.9*np.maximum(1-sx,np.abs(2*ed-1)**6*.9)),mat='teeth')
    split=lambda v:U(v)+(L(v)-U(v))*.60; teeth(lambda v:U(v)-2.5,lambda v:split(v)-.15,-29.8,29.8,-1.5,'Teeth_Up'); teeth(lambda v:split(v)+.35,lambda v:L(v)+2.5,-26.6,26.6,-2.1,'Teeth_Low')
    of=lambda pts,a:(lambda q:np.stack([q[:,0],q[:,1]+a*np.sin(np.linspace(0,np.pi,len(q)))**.6],1))(dense(pts,40)); V,T=stroke(sk,of(MU,-.8),of(MU,.6),.9); D['Lip_Up']=dict(V=V,T=T,mat='lip'); V,T=stroke(sk,of(ML,-.4),of(ML,.5),.6); D['Lip_Low']=dict(V=V,T=T,mat='lip')
    # ears
    for nm,s in(('R',-1),('L',1)):
        r_=.6; a,b,c=np.arange(48,84,r_),np.arange(-4,50,r_),np.arange(470,530,r_); u,v,w=np.meshgrid(a,b,c,indexing='ij',sparse=True); yc,zc=20.,498.; t=(w-zc)/19.; tilt=v-yc-6.*t; wid=13.*np.sqrt(np.clip(1-np.abs(np.minimum(t,1.4)/np.where(t>0,1.35,1.))**2.2,0,1))*(1-.25*st(t,.3,1.3)); q=np.sqrt((tilt/np.maximum(wid,.4))**2); base=61.+tilt*.42-2.*t; thick=4.6*np.sqrt(np.clip(1-q**2.6,0,1)); e=thick-np.abs(u-base); dish=np.sqrt(((tilt-1.)/8.2)**2+((w-zc-1)/14.)**2); e=np.minimum(e,(u*0+base+thick-3.6*np.clip(1-dish**2,0,1)**.6)-u); inn=np.sqrt(((tilt+4)/4.2)**2+((w-zc+3)/5.)**2); e=np.maximum(e,2.3-np.sqrt((np.maximum(inn-1,0)*4)**2+(u-base-1.)**2)); e=np.where((q<1.15)&(t<1.34)&(t>-1.02),e,-4.); e=np.minimum(e,(w-zc+17.5)*.8+2.5*np.sqrt(np.clip(1-(tilt/13.)**2,0,1))-1); e=nd.gaussian_filter(np.where(np.isfinite(e),e,-5.),1.5); V,T,_,_=marching_cubes(np.pad(e,1,constant_values=-3.),0,spacing=(r_,)*3); V=V+[a[0]-r_,b[0]-r_,c[0]-r_]; dd=np.sqrt(((V[:,1]-yc-6*(V[:,2]-zc)/19-1)/8.2)**2+((V[:,2]-zc-1)/14)**2); C=mix(DEEP,AQ,st(dd,.35,1.05)); C=mix(C,PALE,.6*st(dd,1.0,1.4)); V=V*[s,1,1]; T=orient(V,T,lambda k:k-V.mean(0)); D['Ear_'+nm]=dict(V=V,T=T,C=C,mat='skin')
    t=np.linspace(0,2*np.pi,65); w=np.linspace(0,1,24); P=np.stack([(20+3*w[:,None]**3)*np.cos(t),6+(19+3*w[:,None]**3)*np.sin(t),np.repeat(470-w[:,None]*44,65,1)],-1); V,T=grid_mesh(P); T=orient(V,T,lambda k:k*[1,1,0]-[0,6,0]); D['Neck']=dict(V=V,T=T,C=mix(DEEP,TE,st(V[:,2],470,430)),mat='skin')
    for n,e in D.items():
        if 'N' not in e: e['T']=orient(e['V'],e['T'],(lambda c:c-e['V'].mean(0)) if e['mat'] in('ink','brow','lip') else toward) if not n.startswith(('Ear','Neck')) else e['T']; e['N']=normals(e['V'],e['T'])
        if 'C' not in e: up=np.clip(e['N'][:,2]*.5+.5,0,1); e['C']=mix(INK,INK2,up**1.4*.9) if e['mat']=='ink' else mix(hexc(150,232,236),hexc(236,255,254),up**.8) if e['mat']=='brow' else np.tile(hexc(30,140,160),(len(e['V']),1))
    return D
if __name__=='__main__':
    import sys,pickle,time; t=time.time(); D=pieces(); pickle.dump(D,open(sys.argv[1],'wb')); print(round(time.time()-t,1),'s',{k:len(v['T']) for k,v in D.items()})
