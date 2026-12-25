"""WIND, details 3-8: shirt, shorts, scarf, arms, hands, legs, boots. Sculpted pieces with fixed colours; sizes read off the sheet by eye. Same units as wind_face.py."""
import numpy as np,sys,os,pickle; from scipy import ndimage as nd; from skimage.measure import marching_cubes; import wind_face as F, wind_hair as HR
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../pro')); cv,st,mix,hexc=F.cv,F.st,F.mix,F.hexc; G=812.
BLUE,BLUE_D,BLUE_L=hexc(26,74,224),hexc(12,38,150),hexc(58,112,246); WHITE,WHITE_D=hexc(244,246,253),hexc(196,204,228); AQ,TE,DEEP,CREST=hexc(150,238,236),hexc(96,220,220),hexc(58,190,196),hexc(232,254,252)
smin=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1)); smax=lambda a,b,k:-smin(-a,-b,k) # distances: inside negative
def cone(P,a,b,ra,rb,sq=None):
    a,b=np.array(a,'f8'),np.array(b,'f8'); d=b-a; t=np.clip(sum((P[i]-a[i])*d[i] for i in range(3))/(d@d),0,1); q=[P[i]-a[i]-t*d[i] for i in range(3)]; return np.sqrt(sum(v*v for v in q))-(ra+(rb-ra)*t)
def chain(P,pts,rs,k=3.): 
    r=None
    for a,b,ra,rb in zip(pts[:-1],pts[1:],rs[:-1],rs[1:]): c=cone(P,a,b,ra,rb); r=c if r is None else smin(r,c,k)
    return r
class Vol:
    def __init__(s,lo,hi,R): s.R=R; s.ax=[np.arange(l,h+R,R) for l,h in zip(lo,hi)]; s.P=np.meshgrid(*s.ax,indexing='ij',sparse=True)
    def mesh(s,g,blur=.5):
        g=np.broadcast_to(g,[len(a) for a in s.ax]); g=nd.gaussian_filter(g,blur) if blur else g; g=np.pad(g,1,constant_values=5.); V,T,_,_=marching_cubes(-g,0,spacing=(s.R,)*3); V=V+[a[0]-s.R for a in s.ax]; n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); vol=(V[T].mean(1)*n).sum(); T=T if vol>0 else T[:,::-1]; return V,T
class Surf:
    """a face of a volume seen along one axis; lays drawn shapes on it. side 'f' front, 'b' back, 'r' his right (x<0), 'l' his left"""
    def __init__(s,vol,g,side):
        s.side=side; g=np.broadcast_to(g,[len(a) for a in vol.ax]); X,Y,Z=vol.ax; R=vol.R; a=g if side in'fb' else g.transpose(1,0,2); s.u=X if side in'fb' else Y; s.d=Y if side in'fb' else X; rev=side in'bl'; a=a[:,::-1] if rev else a; d=s.d[::-1] if rev else s.d; i=np.argmax(a<0,1); ok=(a<0).any(1); p=np.take_along_axis(a,np.maximum(i-1,0)[:,None],1)[:,0]; q=np.take_along_axis(a,i[:,None],1)[:,0]; h=np.where(ok,d[np.maximum(i-1,0)]+(d[1]-d[0])*p/(p-q+1e-9),np.nan); j=nd.distance_transform_edt(np.isnan(h),return_distances=False,return_indices=True); s.h=nd.gaussian_filter(h[j[0],j[1]],1.); s.sg=1. if rev else -1.; gu,gz=np.gradient(s.h,R); n=np.stack([-s.sg*gu,s.sg*np.ones_like(gu),-s.sg*gz],-1); s.n=n*1./np.linalg.norm(n,axis=-1,keepdims=True); s.Z=Z; s.R=R
        s.n[...,0]*=1; s.n=np.stack([-s.sg*gu,np.full_like(gu,s.sg),-s.sg*gz],-1); s.n/=np.linalg.norm(s.n,axis=-1,keepdims=True)
    def at(s,q,h=0.):
        q=np.asarray(q,'f8'); c=[(q[...,0]-s.u[0])/s.R,(G-q[...,1]-s.Z[0])/s.R]; f=lambda a:nd.map_coordinates(a,c,order=1,mode='nearest'); n=np.stack([f(s.n[...,k]) for k in range(3)],-1); P=np.stack([q[...,0],f(s.h),G-q[...,1]],-1)+n*np.asarray(h)[...,None]; return P if s.side in'fb' else P[...,[1,0,2]]
def plate(sf,polys,h,th=.9,step=.55):
    """flat shapes with a crisp edge laid on a surface (numbers, stripes); polys[1:] are holes"""
    ps=[np.array(p,'f8') for p in polys]; lo,hi=ps[0].min(0)-1,ps[0].max(0)+1; q=np.stack(np.meshgrid(np.arange(lo[0],hi[0]+step,step),np.arange(lo[1],hi[1]+step,step),indexing='ij'),-1); sh=q.shape[:2]; W=q.reshape(-1,2).copy()
    def dist(p): d=F.sdist(ps[0],p); return np.min([d]+[-F.sdist(o,p) for o in ps[1:]],0)
    d=dist(W)
    for _ in range(3): # the outermost points slide onto the line
        e=.05; m=np.abs(d)<step*.8; gd=np.stack([dist(W[m]+[e,0])-dist(W[m]-[e,0]),dist(W[m]+[0,e])-dist(W[m]-[0,e])],1)/(2*e); W[m]-=gd*d[m][:,None]/np.maximum((gd**2).sum(1),.2)[:,None]; d[m]=dist(W[m])
    V,T=F.grid_mesh(np.c_[W,0*W[:,:1]].reshape(*sh,3)); keep=(d>-.12)[T].all(1); T=T[keep]; u,i=np.unique(T,return_inverse=True); T=i.reshape(-1,3); W,d=W[u],d[u]; top=sf.at(W,h+th*np.clip(d/.9,0,1)**.5); return top,T,W
def out(V,T,c): return F.orient(V,T,lambda q:q-c)
def tube(pts,rs,nu=150,nv=88,relief=None,ref=(0,-1,0),power=2.):
    """a limb: rings along a curve; rs = (along the first axis, along the second)"""
    from scipy.interpolate import PchipInterpolator as PI
    P=np.array(pts,'f8'); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,1,nu); c=PI(s,P)(u*s[-1]); c=nd.gaussian_filter1d(c,3,axis=0,mode='nearest'); r=nd.gaussian_filter1d(PI(s,np.array(rs,'f8'))(u*s[-1]),3,axis=0,mode='nearest'); t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); a=np.tile(np.array(ref,'f8'),(nu,1)); a-=(a*t).sum(1,keepdims=True)*t; a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(t,a); f=np.linspace(0,2*np.pi,nv+1); k=np.zeros((nu,nv+1)) if relief is None else relief(u[:,None],f[None]); co,si=np.cos(f),np.sin(f); q=(np.abs(co)**power+np.abs(si)**power)**(-1/power); V=c[:,None]+(a[:,None]*(r[:,:1]*co*q)[...,None]+b[:,None]*(r[:,1:]*si*q)[...,None])*(1+k)[...,None]; V,T=F.grid_mesh(V); ci=np.repeat(c,nv+1,0); return V,F.orient(V,T,lambda m:m-c[np.argmin(((m[:,None]-c[None,::8])**2).sum(-1),1)*8]),np.repeat(u,nv+1),np.tile(f,nu),k.ravel()
def wind_relief(tw,seed):
    """bands of air that wind round the limb"""
    def f(u,a): p=2*a+tw*u*2*np.pi+.9*np.sin(u*9+seed)+.35*np.sin(3*a+seed); h=.5+.5*np.cos(p); p2=a+tw*1.6*u*2*np.pi+1.1*np.sin(u*7+seed*2)+.5*np.sin(2*a); p3=3*a+tw*.9*u*2*np.pi+1.3*np.sin(u*11+seed); return .105*(h**2.2)-.045+.03*np.exp(-((h-.72)/.09)**2)+.027*np.exp(-(np.sin(p2/2)/.13)**2)+.022*np.exp(-(np.sin(p3/2)/.16)**2)
    return f
def limbcol(k,u,dark0=.12,dark1=.0): h=np.clip((k+.045)/.13,0,1); C=mix(hexc(122,229,228),AQ,st(h,.05,.5)); C=mix(C,CREST,.85*st(h,.55,.92)); C=mix(C,TE,.7*(1-st(h,0,.22))); return mix(C,DEEP,.6*(1-st(u,0,dark0 if dark0>0 else 1e-6)))
def add(D,nm,V,T,C,mat): D[nm]=dict(V=V,T=T,N=F.normals(V,T),C=C,mat=mat)
def pieces():
    D={}
    # ---------- shirt: body and sleeves in one cloth, opened at the hems
    v=Vol((-106,-50,284),(106,58,446),.9); x,y,z=v.P; r=G-v.ax[2][None,None]; ax=np.abs(x)
    HW=cv([(366,24),(374,35),(382,44),(395,48.5),(420,49),(450,47.5),(480,47.5),(496,50.5),(510,55),(522,58.5)]); FF=cv([(366,14),(378,22),(395,30),(420,37.5),(450,41),(480,41.5),(505,42.5),(522,44)]); BB=cv([(366,36),(378,43),(400,48),(425,48),(455,44),(480,43),(505,46),(522,48)])
    w,f,b=HW(r),FF(r),BB(r); c=(b-f)/2; d_=(b+f)/2; q=(np.abs(x/w)**2.7+np.abs((y-c)/d_)**2.7)**(1/2.7); body=(q-1)*np.minimum(w,d_); fold=lambda a,b_,s,h:h*np.exp(-(F_seg(ax,r,a,b_)/s)**2)
    def F_seg(X,P,a,b_): e=np.array(b_,'f8')-a; t=np.clip(((X-a[0])*e[0]+(P-a[1])*e[1])/(e@e),0,1); return np.sqrt((X-a[0]-t*e[0])**2+(P-a[1]-t*e[1])**2)
    body=body-fold((44,452),(20,470),3.4,1.3)-fold((46,470),(26,482),3.,1.)+fold((45,461),(24,476),2.4,.9)-fold((50,492),(14,498),3.6,1.1)+fold((50,500),(20,504),2.4,.8)
    body=np.maximum(body,np.maximum(r-520.5,368-r)); body=body-.8*np.exp(-((r-514)/6.)**2); hemseam=.9*np.exp(-((r-508)/.9)**2)
    SA,SB=(40,16,G-401),(79.5,20.5,G-446.5); sd=np.array(SB)-SA; L=np.linalg.norm(sd); sd=sd/L; t=(ax-SA[0])*sd[0]+(y-SA[1])*sd[1]+(z-SA[2])*sd[2]; qx,qy,qz=ax-SA[0]-t*sd[0],y-SA[1]-t*sd[1],z-SA[2]-t*sd[2]; rad=np.sqrt(qx**2+(qy/1.04)**2+qz**2); R_=21.5+3.*np.clip(t/L,-.4,1.1); sl=np.maximum(np.where(t<6,np.sqrt(qx**2+(qy/1.04)**2+qz**2+np.minimum(t-6,0)**2)-R_,rad-R_),t-L); 
    arm=np.maximum(rad-(R_-3.),(L-13)-t); g=smin(body,sl,9.); seam=np.abs(t-(9+ .010*(rad**2)))+(rad<14)*0.; g=g+.9*np.exp(-(seam/.9)**2)*(ax>40)*(r<452); g=g+hemseam*(ax<62); g=smax(g,-arm,1.2)
    und=np.maximum(q*0+(q-1)*np.minimum(w,d_)+3.2,513-r); g=smax(g,-und,1.)
    V,T=v.mesh(g,.75); N=F.normals(V,T); p=G-V[:,2]; C=mix(BLUE,BLUE_L,.35*st(N[:,2],0,1)); C=mix(C,BLUE_D,.35*st(-N[:,2],.1,1)); tv=((np.abs(V[:,0])-SA[0])*sd[0]+(V[:,1]-SA[1])*sd[1]+(V[:,2]-SA[2])*sd[2]); rv=np.linalg.norm(np.c_[np.abs(V[:,0]),V[:,1:]]-np.array(SA)-tv[:,None]*sd,axis=1); inn=(tv>L-12)&(rv<20.8+2.6)&(np.abs(V[:,0])>56); C=mix(C,BLUE_D*.6,.85*inn*(1-st(rv,20.4,22.4))); se=np.exp(-((tv-(9+.010*rv**2))/1.1)**2)*(np.abs(V[:,0])>40)*(p<452)+np.exp(-((p-508)/1.1)**2)*(np.abs(V[:,0])<62); C=mix(C,BLUE_D,.7*np.clip(se,0,1)); D['Shirt']=dict(V=V,N=N,T=T,C=C,mat='cloth')
    gs=np.broadcast_to(g,(len(v.ax[0]),len(v.ax[1]),len(v.ax[2])))
    for nm,s in(('R',-1),('L',1)): # white band round each sleeve
        A=np.array(SA)*[s,1,1]; e=sd*[s,1,1]; o_=np.linspace(0,1,14); R0=lambda t_:21.5+3.*t_/L; pts=[A+e*(L-17+9.5*k) for k in np.linspace(0,1,8)]; h=np.sqrt(np.clip(1-(2*np.linspace(0,1,8)-1)**8,0,1)); V,T,u,a,_=tube(pts,[(1.04*(R0(L-17+9.5*k)+.2+.9*m),R0(L-17+9.5*k)+.2+.9*m) for k,m in zip(np.linspace(0,1,8),h)],nu=40,nv=120); add(D,'Cuff_'+nm,V,T,mix(WHITE_D,WHITE,st(u,0,.1)*st(1-u,0,.1)),'cloth')
    # ---------- number 9, block letters, front and back
    def nine(cx,cy,w,h,m=1):
        a,b_,t_,k=w/2,h/2,w*.29,w*.2; o=[(-a+k,-b_),(a-k,-b_),(a,-b_+k),(a,b_-k),(a-k,b_),(-a+k,b_),(-a,b_-k),(-a,b_-k-t_*.55),(-a+t_,b_-k-t_*.55),(-a+t_,b_-t_),(a-t_,b_-t_),(a-t_,t_*.62),(-a+k,t_*.62),(-a,t_*.62-k),(-a,-b_+k)]; i=[(-a+t_,-b_+t_),(a-t_,-b_+t_),(a-t_,t_*.62-t_),(-a+t_,t_*.62-t_)]; return [[(cx+m*p_,cy+q_) for p_,q_ in l] for l in(o,i)]
    fr=Surf(v,gs,'f'); V,T,W=plate(fr,nine(0,433,34,50),.15); add(D,'Number_Front',V,F.orient(V,T,F.toward),np.tile(WHITE,(len(V),1)),'print'); bk=Surf(v,gs,'b'); V,T,W=plate(bk,nine(0,446,42,62,-1),.15); add(D,'Number_Back',V,F.orient(V,T,lambda m:-F.toward(m)),np.tile(WHITE,(len(V),1)),'print')
    # ---------- shorts
    v=Vol((-88,-48,190),(88,66,304),.9); x,y,z=v.P; r=G-v.ax[2][None,None]; ax=np.abs(x); xi=cv([(510,-30),(548,-12),(562,1),(580,2.5),(612,4)])(r); xo=cv([(508,49),(518,51.5),(526,57),(560,68),(600,81),(612,83)])(r); yf=cv([(508,34),(518,36),(528,39.5),(570,35),(612,32)])(r); yb=cv([(508,37),(518,40),(530,48),(570,54),(612,59)])(r); cx,wx=(xi+xo)/2,(xo-xi)/2; cy,wy=(yb-yf)/2,(yb+yf)/2; q=(np.abs((ax-cx)/wx)**2.8+np.abs((y-cy)/wy)**2.8)**(1/2.8); leg=(q-1)*np.minimum(wx,wy); wst=((np.abs(x/xo)**2.8+np.abs((y-cy)/wy)**2.8)**(1/2.8)-1)*np.minimum(xo,wy); wst=np.maximum(wst,r-(552+.0*x)); g=smin(leg,wst,7.); seg=lambda a,b_:F_seg2(ax,r,a,b_)
    def F_seg2(X,P,a,b_): e=np.array(b_,'f8')-a; t=np.clip(((X-a[0])*e[0]+(P-a[1])*e[1])/(e@e),0,1); return np.sqrt((X-a[0]-t*e[0])**2+(P-a[1]-t*e[1])**2)
    g=g-1.5*np.exp(-(seg((6,552),(34,540))/3.4)**2)+1.2*np.exp(-(seg((7,560),(40,553))/3.)**2)-1.1*np.exp(-(seg((10,572),(34,566))/3.6)**2)-1.*np.exp(-(seg((62,560),(52,590))/4.5)**2); hem=608.5-.085*ax+ .03*(y-10)*-1; g=np.maximum(g,np.maximum(r-hem,511-r)); g=g+.85*np.exp(-((r-hem+13)/.9)**2)+.8*np.exp(-(ax/.9)**2)*(r<556); ins=np.maximum((q-1)*np.minimum(wx,wy)+3.,(hem-15)-r); g=smax(g,-ins,1.2)
    V,T=v.mesh(g,.75); N=F.normals(V,T); p=G-V[:,2]; C=mix(WHITE,WHITE_D,.55*st(-N[:,2],.0,1)); hv=608.5-.085*np.abs(V[:,0])-.03*(V[:,1]-10); C=mix(C,WHITE_D*.92,.8*np.exp(-((p-hv+13)/1.1)**2)); qv=(np.abs((np.abs(V[:,0])-np.interp(p,r.ravel()[::-1],cx.ravel()[::-1]))/np.interp(p,r.ravel()[::-1],wx.ravel()[::-1]))**2.8+np.abs((V[:,1]-np.interp(p,r.ravel()[::-1],cy.ravel()[::-1]))/np.interp(p,r.ravel()[::-1],wy.ravel()[::-1]))**2.8)**(1/2.8); C=mix(C,hexc(120,134,176),.8*(qv<.93)*(p>590)); D['Shorts']=dict(V=V,N=N,T=T,C=C,mat='cloth')
    for nm,sd_ in(('R','r'),('L','l')):
        sf=Surf(v,g,sd_)
        for i,(a,b_) in enumerate(((13,20.),(26,33))): e=lambda p_:(p_-512)/90.; po=[(a-9+9*e(k)+0,k) for k in np.linspace(512,601.2,20)]+[(b_-9+10*e(k),k) for k in np.linspace(601.2,512,20)]; V,T,W=plate(sf,[po],.12,th=.7); add(D,f'Stripe_{i+1}_{nm}',V,out(V,T,np.array([0,V[:,1].mean(),V[:,2].mean()])),mix(BLUE,BLUE_L,.15*np.ones(len(V))),'print')
    # ---------- arms and legs
    for nm,s in(('R',-1),('L',1)):
        m=np.array([s,1,1]); q=[(70*s,19,G-434),(79*s,20,G-447),(90*s,20.5,G-464),(99*s,19,G-481),(110*s,15,G-498),(119*s,12,G-511),(124*s,10.5,G-519)]; V,T,u,a,k=tube(q,[(17.5,16),(18,16.5),(19.5,17.5),(18.5,16.5),(15.5,14),(13.4,11.8),(13.5,12)],relief=(lambda u,a,s=s:wind_relief(1.5*s,1.3)(u,a)*(1-.75*st(u,.82,1)))); add(D,'Arm_'+nm,V,T,limbcol(k,u,.35),'air')
        q=[(41*s,12,G-588),(43*s,12.5,G-606),(45*s,17,G-624),(47*s,22,G-641),(51.5*s,25.5,G-664),(55*s,26.5,G-686),(58*s,27.5,G-706),(60.5*s,31,G-726),(62*s,33,G-744),(62*s,33,G-752)]; V,T,u,a,k=tube(q,[(27,23.5),(26.5,23),(23,19.5),(22.5,18.5),(27.5,24.5),(23.5,21),(17.5,16),(13.8,13.2),(13,12.6),(13,12.6)],nu=190,relief=(lambda u,a,s=s:wind_relief(1.9*s,.4)(u,a)*(1-.8*st(u,.8,.95)))); add(D,'Leg_'+nm,V,T,limbcol(k,u,.22),'air')
        # hand: palm, four curled fingers, thumb. o = back of the hand, f = to the front, d = down the arm
        W0=np.array([122.5*s,11,G-515.]); d=np.array([.30*s,-.10,-.95]); d/=np.linalg.norm(d); o_=np.array([.95*s,0,.30]); o_-=(o_@d)*d; o_/=np.linalg.norm(o_); f_=np.array([0,-1.,0]); f_-=(f_@d)*d; f_/=np.linalg.norm(f_); at=lambda i,j,k_:W0+d*i+f_*j+o_*k_
        c=at(24,0,-6); v=Vol(c-42,c+42,.7); X_=v.P; loc=[sum((X_[i]-W0[i])*e[i] for i in range(3)) for e in(d,f_,o_)]; bx=lambda ce,h,rr:(lambda q:np.sqrt(sum(np.maximum(k_,0)**2 for k_ in q))-rr)([np.abs(l-c_)-(hh-rr) for l,c_,hh in zip(loc,ce,h)]); palm=bx((20.5,0,0),(16.5,20.5,10.5),9.); palm=smin(palm,cone(X_,at(-5,0,0),at(9,0,0),12.2,12.5),9.); fg=((15.6,7.3),(5.2,7.7),(-5.4,7.4),(-15.2,6.5)); 
        for j,(fj,rf) in enumerate(fg): palm=smin(palm,cone(X_,at(24,fj*.95,3),at(33.5,fj,4.5),rf*.9,rf),4.)
        def skincol(V,N,ce): dd=np.clip((np.linalg.norm(V-ce,axis=1)-12)/26,0,1); C=mix(hexc(122,229,228),AQ,st(dd,0,.6)); sw=.5+.5*np.sin((V@d)*.23+(V@f_)*.17+2*np.sin((V@f_)*.12)); C=mix(C,CREST,.42*st(sw,.78,1.)); return mix(C,CREST,.35*st(N@o_,.3,1.))
        V,T=v.mesh(palm,.8); D['Palm_'+nm]=dict(V=V,T=T,N=F.normals(V,T),C=skincol(V,F.normals(V,T),c),mat='air')
        for j,(fj,rf) in enumerate(fg): L_=1-.05*abs(j-1.2); g=chain(X_,[at(30,fj,4.),at(41.5*L_,fj,-1.5),at(41*L_,fj*.97,-14),at(30.5,fj*.95,-17.5),at(24,fj*.93,-13)],[rf*.96,rf,rf*.97,rf*.9,rf*.8],2.6); V,T=v.mesh(g,.8); N=F.normals(V,T); C=skincol(V,N,c); cr=np.min([np.abs((V-at(41.5*L_,fj,-1.5))@((d-o_)/2**.5)*0+np.linalg.norm(V-at(39,fj,-6),axis=1)-9e9)],0); add(D,f'Finger_{j+1}_{nm}',V,T,C,'air')
        g=chain(X_,[at(8,13,-3),at(18,21.5,-9),at(29,21.5,-17),at(37,14.5,-22.5)],[8.4,8.2,7.6,6.2],3.); V,T=v.mesh(g,.8); add(D,'Thumb_'+nm,V,T,skincol(V,F.normals(V,T),c),'air')
    # ---------- scarf: two soft rolls and a tail that blows back
    def roll(rows,rx,ry,th,cy,nm,ph):
        a=np.linspace(0,2*np.pi,161); b_=np.linspace(0,2*np.pi,49); fr_=np.cos(a); row=rows[0]+(rows[1]-rows[0])*(.5+.5*fr_)**1.4; R1=1+.012*np.sin(5*a+ph); wob=1+.10*np.sin(3*a+ph)+.05*np.sin(7*a+2*ph); cx=np.stack([rx*R1*np.sin(a),cy-ry*R1*np.cos(a),G-row],1); n=np.stack([np.sin(a)/rx,-np.cos(a)/ry,0*a],1); n/=np.linalg.norm(n,axis=1,keepdims=True); up=np.array([0,0,1.]); f1=.10*np.cos(3*b_+ph); V=cx[:,None]+n[:,None]*((th[0]*wob)[:,None]*np.cos(b_)*(1+f1))[...,None]+up*((th[1]*wob)[:,None]*np.sin(b_)*(1+f1+.10*np.sin(4*b_[None]+3*np.sin(a*2)[:,None]+ph)))[...,None]; V,T=F.grid_mesh(V); T=F.orient(V,T,lambda m:m-cx[np.argmin(((m[:,None]-cx[None,::8])**2).sum(-1),1)*8]); N=F.normals(V,T); C=mix(hexc(120,216,196),hexc(204,250,234),st(N[:,2],-.5,.8)); add(D,nm,V,T,C,'cloth')
    roll((371,381.5),34,31,(9.5,11.5),7,'Scarf_Low',.6); roll((358,365),28.5,26,(8.5,10.5),7,'Scarf_Top',2.1)
    def tail(pts,w,nm,ph):
        from scipy.interpolate import CubicSpline as CS
        P=np.array(pts,'f8'); P=np.c_[P[:,:2],G-P[:,2]]; u=np.linspace(0,1,120); c=CS(np.linspace(0,1,len(P)),P)(u); t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); a=np.tile([1.,.15,.25],(120,1)); a-=(a*t).sum(1,keepdims=True)*t; a/=np.linalg.norm(a,axis=1,keepdims=True); n=np.cross(t,a); wi=np.interp(u,[0,.15,.6,1],[.45,.62,.9,1.])*w; b_=np.linspace(0,2*np.pi,65); e=np.cos(b_); s_=np.sin(b_); skew=9*e[None]*(st(u,.8,1.)[:,None]); wave=(2.6*np.sin(e*4.2+u[:,None]*5+ph)*(1-.25*u[:,None])); th=2.3*np.sign(s_)*np.abs(s_)**.5*np.minimum(1,((1-u)*26))[:,None]**.5; V=c[:,None]+a[:,None]*(wi[:,None]*e)[...,None]+n[:,None]*(wave+th)[...,None]+t[:,None]*skew[...,None]; V,T=F.grid_mesh(V); T=F.orient(V,T,lambda m:n[np.argmin(((m[:,None]-c[None,::6])**2).sum(-1),1)*6]*np.sign(((m-c[np.argmin(((m[:,None]-c[None,::6])**2).sum(-1),1)*6])*n[np.argmin(((m[:,None]-c[None,::6])**2).sum(-1),1)*6]).sum(1))[:,None]); N=F.normals(V,T); k=np.tile(e,120); C=mix(hexc(132,224,204),hexc(206,250,236),.5+.5*np.sin(k*4.2+np.repeat(u,65)*5+ph)); add(D,nm,V,T,C,'cloth')
    tail([(-8,40,376),(-13,52,392),(-18,62,414),(-22,74,436),(-25,90,458)],21,'Scarf_Tail',.4); tail([(-2,41,377),(2,54,396),(7,70,416),(11,88,430)],14,'Scarf_Tail_2',2.2)
    v=Vol((-26,30,G-394),(12,58,G-362),.8); g=np.sqrt(((v.P[0]+7)/12.5)**2+((v.P[1]-44)/8.5)**2+((v.P[2]-(G-378))/11.)**2)-1; g=g*9+.9*np.sin(v.P[0]*.55+v.P[2]*.12); V,T=v.mesh(g,1.); N=F.normals(V,T); add(D,'Scarf_Knot',V,T,mix(hexc(120,216,196),hexc(204,250,234),st(N[:,2],-.6,.9)),'cloth')
    # ---------- the shared boot
    import boot_master as BM; bs,bc=1.12,np.array([-62.,33.])
    for k,(V0,N0,T0,ao) in BM.pieces().items():
        V1,N1=BM.place(V0,N0,bs,bc); c=np.array(BM.COL[k],'f8')/255; C=mix(c*[.55,.62,.82],c,st(ao,.1,.95))
        for nm,s in(('R',1),('L',-1)): T1=T0 if s>0 else T0[:,::-1]; V=V1*[s,1,1]; add(D,f'Boot_{k}_{nm}',V,F.orient(V,T1,lambda m:m-V.mean(0)),C,'boot'); D[f'Boot_{k}_{nm}']['N']=N1*[s,1,1]
    return D
if __name__=='__main__':
    import time; t=time.time(); D=pieces(); pickle.dump(D,open(sys.argv[1],'wb')); print(round(time.time()-t),'s',len(D),'pieces',sum(len(v['T']) for v in D.values()),'tris')
