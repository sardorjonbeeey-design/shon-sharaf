"""The team's kit and body for the slim heroes: shirt, V-collar, cuffs, number, shorts, stripes, arms, legs, fists, boots; each a separate sculpted piece. body(k) -> pieces. Units as in wind_face.py."""
import numpy as np,sys,pickle; from scipy import ndimage as nd; import wind_body as B, wind_face as F, styles as ST
G=812.; cv,st,mix,hexc=F.cv,F.st,F.mix,F.hexc; Vol,Surf,plate,tube,cone,chain,smin,smax,add,out=B.Vol,B.Surf,B.plate,B.tube,B.cone,B.chain,B.smin,B.smax,B.add,B.out
BLUE,BLUE_D,BLUE_L,WHITE,WHITE_D=B.BLUE,B.BLUE_D,B.BLUE_L,B.WHITE,B.WHITE_D
def digit(c,w,h):
    a,b,t=w/2,h/2,w*.36; k=t*.62; g=t*.55
    six=lambda m:[[(m*x,m*y) for x,y in l] for l in([(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,b-k-g),(-a+t,b-k-g),(-a+t,b-t),(a-t,b-t),(a-t,t*.62),(-a+k,t*.62),(-a,t*.62-k),(-a,-b+k)],[(-a+t,-b+t),(a-t,-b+t),(a-t,t*.62-t),(-a+t,t*.62-t)])]
    q=t*.45; box=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; sq=lambda x0,x1,y0,y1:[(x0+q*.5,y0),(x1-q*.5,y0),(x1,y0+q*.5),(x1,y1-q*.5),(x1-q*.5,y1),(x0+q*.5,y1),(x0,y1-q*.5),(x0,y0+q*.5)]
    return {'9':six(1),'6':six(-1),'0':[[(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k)],sq(-a+t,a-t,-b+t,b-t)],
     '8':[[(-a+k,-b),(a-k,-b),(a,-b+k),(a,-k*.9),(a-k*.7,0),(a,k*.9),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,k*.9),(-a+k*.7,0),(-a,-k*.9),(-a,-b+k)],sq(-a+t,a-t,-b+t*.95,-t*.42),sq(-a+t,a-t,t*.42,b-t*.95)],
     '1':[[(-t*.35,-b),(t*.55,-b),(t*.55,b-t*.8),(a*.85,b-t*.8),(a*.85,b),(-a*.75,b),(-a*.75,b-t*.8),(-t*.45,b-t*.8),(-t*.45,-b+t*1.15),(-a*.8,-b+t*1.15),(-a*.8,-b+t*.55)]],
     '3':[[(-a+k,-b),(a-k,-b),(a,-b+k),(a,-k*.9),(a-k*.7,0),(a,k*.9),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,b-k-g),(-a+t,b-k-g),(-a+t,b-t),(a-t,b-t),(a-t,t*.5),(-a*.3,t*.5),(-a*.3,-t*.5),(a-t,-t*.5),(a-t,-b+t),(-a+t,-b+t),(-a+t,-b+k+g),(-a,-b+k+g),(-a,-b+k)]],
     '4':[[(a*.0,-b),(a*.62,-b),(a*.62,b*.3),(a,b*.3),(a,b*.3+t*.85),(a*.62,b*.3+t*.85),(a*.62,b),(a*.62-t,b),(a*.62-t,b*.3+t*.85),(-a,b*.3+t*.85),(-a,b*.26)],[(a*.62-t,-b+t*1.7),(a*.62-t,b*.3),(-a+t*.95,b*.3)]],
     '5':[[(-a,-b),(a*.92,-b),(a*.92,-b+t),(-a+t,-b+t),(-a+t,-t*.75),(a-k,-t*.75),(a,-t*.75+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,b-k-g),(-a+t,b-k-g),(-a+t,b-t),(a-t,b-t),(a-t,t*.25),(-a,t*.25)]],
     '7':[[(-a,-b),(a,-b),(a,-b+t*1.1),(t*.4,b),(-t*.72,b),(a-t*1.25,-b+t),(-a+t*.75,-b+t),(-a+t*.75,-b+t*1.7),(-a,-b+t*1.7)]]}[c]
def number(D,sf,txt,cx,cy,w,h,nm,back=False,gap=4.):
    n=len(txt); X=[cx+(i-(n-1)/2)*(w+gap)*(-1 if back else 1) for i in range(n)]; m=-1 if back else 1
    for i,c in enumerate(txt): po=[[(X[i]+m*x,cy+y) for x,y in l][::m] for l in digit(c,w,h)]; V,T,_=plate(sf,po,.15); add(D,f'{nm}_{i+1}' if n>1 else nm,V,F.orient(V,T,(lambda q:-F.toward(q)) if back else F.toward),np.tile(WHITE,(len(V),1)),'print')
def seg(X,P,a,b): e=np.array(b,'f8')-a; t=np.clip(((X-a[0])*e[0]+(P-a[1])*e[1])/(e@e),0,1); return np.sqrt((X-a[0]-t*e[0])**2+(P-a[1]-t*e[1])**2)
SLIM=dict(HW=[(379,21),(384,33),(392,45),(404,52.5),(425,55.5),(460,54.5),(490,55.5),(512,58.5),(534,62.5)],FF=[(379,9),(384,17),(392,25),(404,33),(425,40),(455,43.5),(490,43.5),(515,44.5),(534,46.5)],BB=[(379,34),(384,41),(395,47),(420,51),(455,49),(490,47.5),(515,49),(534,51)],SA=(48,18,418),SB=(85,20,461),R0=24.,R1=27.,hem=533.5,neck=(29.5,35.,33.,8.5),sq=(2.6,1.04),num=(0,461,25,51),bnum=(0,470,30,60))
def shirt(p,txt,back='',skin=None,R=.9):
    """body and sleeves in one cloth, opened at neck, hem and sleeves; white V-collar and cuffs"""
    D={}; HW,FF,BB=cv(p['HW']),cv(p['FF']),cv(p['BB']); hem=p['hem']; top=p['HW'][0][0]; SA=np.array([p['SA'][0],p['SA'][1],G-p['SA'][2]],'f8'); SB=np.array([p['SB'][0],p['SB'][1],G-p['SB'][2]],'f8'); sd=SB-SA; L=np.linalg.norm(sd); sd/=L; r0,r1=p['R0'],p['R1']; pw,sy=p['sq']; k=r1/24.5; xm=SB[0]+r1+6; ym=max(max(b for _,b in p['BB']),SA[1]+r1*sy)+6; yn=max(max(b for _,b in p['FF']),r1*sy-SA[1])+6; v=Vol((-xm,-yn,G-hem-5),(xm,ym,G-top+max(4,r0-SA[2]+G-top+4)),R*max(1,k**.5)); x,y,z=v.P; r=G-v.ax[2][None,None]; ax=np.abs(x); w,f,b=HW(r),FF(r),BB(r); c=(b-f)/2; d_=(b+f)/2
    q=(np.abs(x/w)**pw+np.abs((y-c)/d_)**pw)**(1/pw); body=(q-1)*np.minimum(w,d_); hw=p['HW'][-1][1]; fo=lambda a,b_,s,h:h*k*np.exp(-(seg(ax,r,(a[0]*hw,hem-a[1]*k),(b_[0]*hw,hem-b_[1]*k))/s/k)**2); front=st(-y,-10,10)
    body=body-front*(fo((.80,70),(.32,50),3.6,1.4)+fo((.82,48),(.42,36),3.,1.1)-fo((.80,60),(.36,43),2.6,.9))-fo((.9,30),(.2,22),3.6,1.1)+fo((.9,21),(.3,17),2.6,.7)
    body=np.maximum(body,np.maximum(r-hem,top+1.5-r)); body=body-.8*np.exp(-((r-hem+6.5)/6.)**2); hs=.9*np.exp(-((r-hem+13)/.9)**2)
    t=(ax-SA[0])*sd[0]+(y-SA[1])*sd[1]+(z-SA[2])*sd[2]; qx,qy,qz=ax-SA[0]-t*sd[0],(y-SA[1]-t*sd[1])/sy,z-SA[2]-t*sd[2]; rad=np.sqrt(qx**2+qy**2+qz**2); R_=r0+(r1-r0)*np.clip(t/L,-.3,1.1); sl=np.maximum(np.where(t<6,np.sqrt(rad**2+np.minimum(t-6,0)**2)-R_,rad-R_),t-L); sl=sl-.9*k*np.exp(-(np.abs(t-L*.55-.35*qz)/3.4)**2)*(rad>R_*.5)
    arm=np.maximum(rad-(R_-3.),(L-14)-t); g=smin(body,sl,10.*k); tm=L*.12; g=g+.9*np.exp(-((t-(tm+.010/k*rad**2))/.9)**2)*(ax>SA[0]*.8)*(r<SB[2]*0+G-SB[2]+6)*(rad<R_*1.25); g=g+hs*(ax<hw*1.03); g=smax(g,-arm,1.2); und=np.maximum((q-1)*np.minimum(w,d_)+3.2,hem-8-r); g=smax(g,-und,1.); g=np.broadcast_to(g,[len(a) for a in v.ax]).copy()
    # neck line seen from above; a V at the front
    nx,nf,nb,nw=p['neck']; cy=p.get('cy',7.); a=np.linspace(0,2*np.pi,241)[:-1]; fr=np.clip(np.cos(a),0,1); line=lambda e:np.stack([(nx+e)*np.sign(np.sin(a))*np.abs(np.sin(a))**.92,cy-np.where(np.cos(a)>0,(nf+e)*np.clip(np.cos(a),0,1)**1.25,(nb+e)*np.cos(a))],1)
    Zt=v.ax[2]; i=(g<0)[:,:,::-1].argmax(2); ok=(g<0).any(2); H=np.where(ok,Zt[::-1][i],np.nan); g0=np.take_along_axis(g[:,:,::-1],i[...,None],2)[...,0]; g1=np.take_along_axis(g[:,:,::-1],np.maximum(i-1,0)[...,None],2)[...,0]; H=H+v.R*np.clip(-g0/(g1-g0+1e-9),0,1); j=nd.distance_transform_edt(np.isnan(H),return_distances=False,return_indices=True); H=nd.gaussian_filter(H[j[0],j[1]],1.2); gx,gy=np.gradient(H,v.R)
    def at(P,h=0.): P=np.asarray(P,'f8'); c_=[(P[...,0]-v.ax[0][0])/v.R,(P[...,1]-v.ax[1][0])/v.R]; f_=lambda A:nd.map_coordinates(A,c_,order=1,mode='nearest'); n=np.stack([-f_(gx),-f_(gy),np.ones(P.shape[:-1])],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return np.stack([P[...,0],P[...,1],f_(H)],-1)+n*np.asarray(h)[...,None],n
    XX,YY=np.meshgrid(v.ax[0],v.ax[1],indexing='ij'); near=(np.abs(XX)<nx+12)&(np.abs(YY-cy)<max(nf,nb)+12); inn=np.full(XX.shape,-99.); inn[near]=F.sdist(line(1.5),np.c_[XX[near],YY[near]]); g=smax(g,np.minimum(inn[...,None],Zt[None,None]-(H-7.)[...,None]),.9)
    V,T=v.mesh(g,.75); N=F.normals(V,T); P=G-V[:,2]; C=mix(BLUE,BLUE_L,.35*st(N[:,2],0,1)); C=mix(C,BLUE_D,.35*st(-N[:,2],.1,1)); X=np.abs(V[:,0]); tv=(X-SA[0])*sd[0]+(V[:,1]-SA[1])*sd[1]+(V[:,2]-SA[2])*sd[2]; o=np.c_[X,V[:,1:]]-SA-tv[:,None]*sd; rv=np.sqrt(o[:,0]**2+(o[:,1]/sy)**2+o[:,2]**2); Rv=r0+(r1-r0)*tv/L; C=mix(C,BLUE_D*.6,.85*(tv>L-13)*(X>SA[0]*1.2)*(1-st(rv,Rv-3.6,Rv-1.6))); C=mix(C,BLUE_D,.7*np.clip(np.exp(-((tv-(tm+.010/k*rv**2))/1.1)**2)*(X>SA[0]*.8)*(P<G-SB[2]+6)*(rv<Rv*1.25)+np.exp(-((P-hem+13)/1.1)**2)*(X<hw*1.03),0,1)); D['Shirt']=dict(V=V,N=N,T=T,C=C,mat='cloth')
    e=np.linspace(0,1,13); hgt=1.9*np.clip(1-(2*e-1)**6,0,1)**.5-.8; q_=np.stack([line(-1.5+nw*u) for u in e],1); q_=np.concatenate([q_,q_[:1]]); W,_=at(q_,hgt[None]); V,T=F.grid_mesh(W); add(D,'Collar',V,F.orient(V,T,lambda m:m*0+[0,0,1.]),mix(WHITE_D,WHITE,np.tile(st(e,0,.15)*st(1-e,0,.15),241)),'cloth')
    if skin: V,T,q,d=sheet_top(at,line(2.5)); N=F.normals(V,T); s_,m_=skin; V2,N2,C=s_(V,N,T,'neck'); D['Chest']=dict(V=V,N=N,T=T,C=C*.75,mat=m_)
    for nm,s in(('R',-1),('L',1)):
        A=SA*[s,1,1]; e_=sd*[s,1,1]; k8=np.linspace(0,1,8); wd=9.5*k**.7; h=np.sqrt(np.clip(1-(2*k8-1)**8,0,1)); rr=lambda u:r0+(r1-r0)*u/L; V,T,u,_,_=tube([A+e_*(L-wd-6*k**.5+wd*q) for q in k8],[((rr(L-6)+.3+1.1*m)*sy,rr(L-6)+.3+1.1*m) for m in h],nu=44,nv=140); add(D,'Cuff_'+nm,V,T,mix(WHITE_D,WHITE,st(u,0,.1)*st(1-u,0,.1)),'cloth')
    number(D,Surf(v,g,'f'),txt,*p['num'],'Number_Front')
    if back: number(D,Surf(v,g,'b'),back,*p['bnum'],'Number_Back',True)
    return D
def sheet_top(at,poly,step=1.1,drop=-1.6):
    lo,hi=poly.min(0)-1,poly.max(0)+1; q=np.stack(np.meshgrid(np.arange(lo[0],hi[0],step),np.arange(lo[1],hi[1],step),indexing='ij'),-1); sh=q.shape[:2]; W=q.reshape(-1,2); d=F.sdist(poly,W); P,_=at(W,np.full(len(W),drop)); V,T=F.grid_mesh(P.reshape(*sh,3)); T=T[(d>-.6)[T].all(1)]; u,i=np.unique(T,return_inverse=True); T=i.reshape(-1,3); return V[u],F.orient(V[u],T,lambda m:m*0+[0,0,1.]),W[u],d[u]
_K=None
def shorts(rows,xs,ys,gap=0.,cy=0.):
    """Wind's shorts and stripes fitted to a body: rows old->new, width and depth factors by old row"""
    global _K; _K=_K or {k:v for k,v in B.pieces().items() if k.startswith(('Shorts','Stripe'))}; D={}; a,b=zip(*rows); fx,fy=cv(xs),cv(ys)
    for n,e in _K.items():
        V=e['V'].copy(); r=G-V[:,2]; s=np.sign(V[:,0]); V[:,0]=V[:,0]*fx(r)+s*gap*st(r,560,600)*(1-st(np.abs(V[:,0]),5,70)); V[:,1]=(V[:,1]-8)*fy(r)+8+cy; rr=np.interp(r,a,b); rr=np.where(r>a[-1],b[-1]+(r-a[-1]),rr); rr=np.where(r<a[0],b[0]+(r-a[0]),rr); V[:,2]=G-rr; D[n]=dict(e,V=V,N=F.normals(V,e['T']))
    return D
def paint(D,nm,V,T,style,mat,part): V,N,C=style(V,F.normals(V,T),T,part); D[nm]=dict(V=V,N=N,T=T,C=C,mat=mat)
def fist(D,nm,W0,d,o,sc,style,mat,R=.72):
    """palm, four curled fingers and a thumb. d down the arm, o the back of the hand"""
    W0,d,o=[np.array(q,'f8') for q in(W0,d,o)]; d/=np.linalg.norm(d); o-=(o@d)*d; o/=np.linalg.norm(o); f=np.array([0,-1.,0]); f-=(f@d)*d; f-=(f@o)*o; f/=np.linalg.norm(f); at=lambda i,j,k:W0+(d*i+f*j+o*k)*sc; c=at(24,0,-6); v=Vol(c-41*sc,c+41*sc,R); X=v.P; loc=[sum((X[i]-W0[i])*e[i] for i in range(3))/sc for e in(d,f,o)]; bx=lambda ce,h,rr:(lambda q:np.sqrt(sum(np.maximum(k,0)**2 for k in q))-rr)([np.abs(l-c_)-(hh-rr) for l,c_,hh in zip(loc,ce,h)])*sc
    p=bx((20.5,0,0),(16.5,20.5,10.5),9.); p=smin(p,cone(X,at(-5,0,0),at(9,0,0),12.*sc,12.5*sc),9.*sc); fg=((15.6,7.3),(5.2,7.7),(-5.4,7.4),(-15.2,6.5))
    for fj,rf in fg: p=smin(p,cone(X,at(24,fj*.95,3),at(33.5,fj,4.5),rf*.9*sc,rf*sc),4.*sc)
    V,T=v.mesh(p,.8); paint(D,'Palm_'+nm,V,T,style,mat,'hand')
    for j,(fj,rf) in enumerate(fg): L_=1-.05*abs(j-1.2); g=chain(X,[at(30,fj,4.),at(41.5*L_,fj,-1.5),at(41*L_,fj*.97,-14),at(30.5,fj*.95,-17.5),at(24,fj*.93,-13)],[rf*q*sc*.96 for q in(.96,1,.97,.9,.8)],2.*sc); V,T=v.mesh(g,.8); paint(D,f'Finger_{j+1}_{nm}',V,T,style,mat,'hand')
    V,T=v.mesh(chain(X,[at(8,13,-3),at(18,21.5,-9),at(29,21.5,-17),at(37,14.5,-22.5)],[8.4*sc,8.2*sc,7.6*sc,6.2*sc],3.*sc),.8); paint(D,'Thumb_'+nm,V,T,style,mat,'hand')
def openhand(D,nm,W0,d,o,sc,style,mat,claw=0.,R=.72):
    """the same hand as fist(), with open fingers: claw 0 = relaxed open, 1 = hooked"""
    W0,d,o=[np.array(q,'f8') for q in(W0,d,o)]; d/=np.linalg.norm(d); o-=(o@d)*d; o/=np.linalg.norm(o); f=np.array([0,-1.,0]); f-=(f@d)*d; f-=(f@o)*o; f/=np.linalg.norm(f); at=lambda i,j,k:W0+(d*i+f*j+o*k)*sc; c=at(38,2,-6); v=Vol(c-58*sc,c+58*sc,R); X=v.P; loc=[sum((X[i]-W0[i])*e[i] for i in range(3))/sc for e in(d,f,o)]; bx=lambda ce,h,rr:(lambda q:np.sqrt(sum(np.maximum(k,0)**2 for k in q))-rr)([np.abs(l-c_)-(hh-rr) for l,c_,hh in zip(loc,ce,h)])*sc
    p=bx((20.5,0,0),(16.5,20.5,10.),9.); p=smin(p,cone(X,at(-5,0,0),at(9,0,0),12.*sc,12.5*sc),9.*sc); fg=((15.6,8.6,.26,.84),(5.0,9.,.06,.90),(-5.8,8.7,-.12,.85),(-15.6,7.8,-.32,.74)); V,T=v.mesh(p,.8); paint(D,'Palm_'+nm,V,T,style,mat,'hand')
    for j,(fj,rf,sp,L_) in enumerate(fg):
        P=[np.array([29.,fj,1.])]; a=.10+.25*claw
        for q,l in enumerate((16.5,13.,10.)): P.append(P[-1]+l*L_*np.array([np.cos(a)*np.cos(sp),np.sin(sp),-np.sin(a)])); a+=.24+.62*claw
        g=chain(X,[at(*q) for q in P],[rf*q*sc for q in(.98,1.02,.98,.84-.3*claw)],2.*sc); V,T=v.mesh(g,.8); paint(D,f'Finger_{j+1}_{nm}',V,T,style,mat,'hand')
    V,T=v.mesh(chain(X,[at(8,13,-2),at(18,25,-5),at(28,33,-9-6*claw),at(37,37,-12-14*claw)],[8.8*sc,8.6*sc,8.*sc,(6.6-2.4*claw)*sc],3.*sc),.8); paint(D,'Thumb_'+nm,V,T,style,mat,'hand')
def boots(sc,x,y):
    import boot_master as BM; D={}
    for k,(V0,N0,T0,ao) in BM.pieces().items():
        V1,N1=BM.place(V0,N0,sc,np.array([-x,y],'f8')); c=np.array(BM.COL[k],'f8')/255; C=mix(c*[.55,.62,.82],c,st(ao,.1,.95))
        for nm,s in(('R',1),('L',-1)): V=V1*[s,1,1]; D[f'Boot_{k}_{nm}']=dict(V=V,T=F.orient(V,T0 if s>0 else T0[:,::-1],lambda m:m-V.mean(0)),N=N1*[s,1,1],C=C,mat='boot')
    return D
ARM=[(74,20,448),(84,20,461),(95,21,478),(106,20,496),(117,15,513),(126,11,527),(131,9,536)]; ARMR=[(22,20.5),(23.5,21.5),(28,25.5),(31,28),(28,25.5),(22,20.5),(21.,19.5)]
LEG=[(48,12,602),(50,12.5,618),(53,16,636),(56,20,654),(59.5,25,676),(62.5,27,696),(65,28,714),(67,30,732),(68,33,748),(68,33,756)]; LEGR=[(32,30),(32,30),(31,29),(32,30),(36.5,34.5),(33,31.5),(26,25),(17.5,17),(15.5,15.5),(15.5,15.5)]
NUM=dict(ice='10',fire='7',water='8',sand='6',shadow='13',tree='4',lightning='11'); BACK=dict(shadow='13',ice='10',fire='7',water='8',sand='6',tree='4',lightning='11')
def body(k):
    sy,mt=ST.STYLE[k],ST.MAT[k]; p=dict(SLIM); n=len(NUM[k]); p['num']=(0,461,25 if n>1 else 31,51); p['bnum']=(0,468,28 if n>1 else 36,58); D=shirt(p,NUM[k],BACK[k],(sy,mt)); D.update(shorts([(511,523),(552,572),(601,617),(609,625)],[(511,1.05),(522,1.07),(540,1.12),(570,1.11),(609,1.09)],[(511,1.10),(609,1.02)],3.)); D.update(boots(1.12,68,33))
    for nm,s in(('R',-1),('L',1)):
        q=np.array([s,1,1]); V,T,u,a,_=tube([(x*s,y,G-r) for x,y,r in ARM],ARMR,nu=230,nv=170); paint(D,'Arm_'+nm,V,T,sy,mt,'arm'); V,T,u,a,_=tube([(x*s,y,G-r) for x,y,r in LEG],LEGR,nu=300,nv=190); paint(D,'Leg_'+nm,V,T,sy,mt,'leg'); fist(D,nm,(128*s,9,G-531),(.26*s,-.12,-.95),(.95*s,0,.30),1.55,sy,mt)
    return D
if __name__=='__main__':
    import time
    for k in sys.argv[2:]: t=time.time(); D=body(k); pickle.dump(D,open(f'{sys.argv[1]}/{k}_body.pkl','wb')); print(k,round(time.time()-t),'s',len(D),sum(len(e['T']) for e in D.values()))
