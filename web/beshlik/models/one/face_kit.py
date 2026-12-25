"""The shared face of the team: head, eyes, brows, mouth, nose, neck as separate sculpted pieces. face(spec) -> pieces. Rows as on the sheets, middle of the face x = 0."""
import numpy as np; from scipy import ndimage as nd; from skimage.measure import marching_cubes; import wind_face as F, styles as ST
G=812.; R=.62; cv,st,mix,hexc,dense,loop,sdist=F.cv,F.st,F.mix,F.hexc,F.dense,F.loop,F.sdist; tw=F.toward
WI=[(206,1),(207,12),(209.5,23),(215,35),(225,48),(240,59),(262,66),(290,69),(315,68.5),(335,64.5),(348,57),(358,45),(365,30),(369,13),(371,1)]
FR=[(206,2),(207,14),(209.5,24),(215,35),(225,46),(240,56),(262,63),(290,65),(310,63),(322,60),(334,59),(345,56),(356,50),(364,42),(369,33),(371,30)]
BA=[(206,2),(207,-9),(209.5,-18),(215,-29),(225,-41),(240,-52),(262,-60),(290,-62),(315,-57),(332,-46),(347,-30),(359,-12),(366,6),(369,18),(371,28)]
UP=[(-63,297),(-61.8,289),(-57,284.8),(-46,290.5),(-32,299),(-20,307.5),(-16.5,313)]; LO=[(-63,297),(-61.2,308),(-54.5,319),(-43.5,325.6),(-31,326.6),(-20.8,322.2),(-16.5,313)]
BU=[(-67.5,280.5),(-61,272.6),(-52,270.3),(-38,277.5),(-22,289.5),(-9,300.5),(-8.2,306.5)]; BL=[(-67.5,280.5),(-61.5,283.2),(-50,288.6),(-36,296.4),(-23,305.4),(-14,310.8),(-8.2,306.5)]
MU=[(-50,332),(-38,335.6),(-20,338),(0,338.7),(20,338),(38,335.6),(50,332)]; ML=[(-50,332),(-45.5,341.5),(-34,351.5),(-18,358),(0,359.8),(18,358),(34,351.5),(45.5,341.5),(50,332)]
sh=lambda p,d,dx=0:[(a+dx*np.sign(a),b+d) for a,b in p]
def face(k,style,mat,iris,ink,brow,inner,eye=0,mouth=0,chin=0,kind='grin',lids=None,brows=None,ic=(-35,307),ir=(12.6,15.6),pr=(6.4,9.6),lips=None,lift=0,nose=1.,ears=False,skin2=None,white=(250,252,255)):
    D={}; up,lo=lids or (sh(UP,eye),sh(LO,eye)); bu,bl=brows or (sh(BU,eye),sh(BL,eye)); mu,ml=lips or (sh(MU,mouth),sh(ML,mouth)); ic=(ic[0],ic[1]+eye); EYE=loop(up,lo); MOUTH=loop(mu,ml)
    low=lambda t:[(r+chin*max(0,min(1,(r-300)/50)),v) for r,v in t]; W_,F_,B_=cv(low(WI)),cv(low(FR)),cv(low(BA)); bot=371+chin; X=np.arange(-82,82.1,R); Y=np.arange(-74,74,R); Z=np.arange(G-bot-6,G-198,R); x,y,z=np.meshgrid(X,Y,Z,indexing='ij',sparse=True); row=G-Z
    A,B=np.meshgrid(X,row,indexing='ij'); plane=lambda p,m=1:sdist(p*[m,1],np.c_[A.ravel(),B.ravel()]).reshape(A.shape); W,Fr,Ba=np.maximum(W_(row),.6),F_(row),B_(row); c=(Fr+Ba)/2; Dp=np.maximum((Fr-Ba)/2,.6); q=(np.abs(x/W)**2.1+np.abs((-y-c)/Dp)**2.1)**(1/2.1); g=(1-q)*np.minimum(W,Dp); g=np.minimum(g,np.minimum(Z-(G-bot+.4),(G-206.4)-Z))
    e=lambda cx,cr,sx,sr:np.exp(-((A-cx)/sx)**2-((B-cr)/sr)**2); h=0*A
    for s in(1,-1): h+=-3.4*e(s*36,308+eye,18,14)+2.2*e(s*49,336+mouth,11,8)+1.8*e(s*30,279+eye,22,6)
    nr=329+(eye+mouth)/2; h+=nose*(4.6*e(0,nr,5.6,4.6)+1.5*e(0,nr-9,4,9))+1.*e(0,365+chin,12,4); g=g+h[:,None,:]*st(-y,8,34); g=nd.gaussian_filter(np.maximum(g,-8),1.8); i_=np.argmax(g>0,1); ok=(g>0).any(1); a=np.take_along_axis(g,np.maximum(i_-1,0)[:,None],1)[:,0]; b=np.take_along_axis(g,i_[:,None],1)[:,0]; ys=np.where(ok,Y[np.maximum(i_-1,0)]+R*(-a)/(b-a+1e-9),np.nan)
    sk=F.Skin.__new__(F.Skin); j=nd.distance_transform_edt(np.isnan(ys),return_distances=False,return_indices=True); sk.y=nd.gaussian_filter(ys[j[0],j[1]],1.6); gx,gz=np.gradient(sk.y,R); n=np.stack([gx,-np.ones_like(gx),gz],-1); sk.n=n/np.linalg.norm(n,axis=-1,keepdims=True)
    def at(q,h=0.): q=np.asarray(q,'f8'); c=[(q[...,0]-X[0])/R,(G-q[...,1]-Z[0])/R]; f=lambda a:nd.map_coordinates(a,c,order=1,mode='nearest'); n=np.stack([f(sk.n[...,j]) for j in range(3)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return np.stack([q[...,0],f(sk.y),G-q[...,1]],-1)+n*np.asarray(h)[...,None]
    sk.at=at; yy=np.nan_to_num(ys,nan=70.)[:,None,:]; dep=y-yy; cut=np.full(g.shape,-9.); holes=[(plane(EYE),7.),(plane(EYE,-1),7.)]+([(plane(MOUTH),9.)] if kind!='smirk' else [])
    for d,de in holes: cut=np.maximum(cut,np.where(dep<20,np.minimum(d[:,None,:]+.8*np.exp(-np.maximum(dep,0)/1.1),de-dep),-9.))
    s=nd.gaussian_filter(np.minimum(g,-cut),.45); V,T,_,_=marching_cubes(s,0,spacing=(R,)*3); V=V+[X[0],Y[0],Z[0]]; T=F.orient(V,T,lambda c:c-[0,0,G-290]); N=F.normals(V,T)
    qe=np.c_[V[:,0],G-V[:,2]]; fr=V[:,1]<-12; ds=np.maximum(sdist(EYE,qe),sdist(EYE*[-1,1],qe)); ds=np.maximum(ds,sdist(MOUTH,qe)) if kind!='smirk' else ds; ds=np.where(fr,ds,-99.); W2,N2,C=style(V,N,T,'head'); k_=st(-ds,.6,3.2)[:,None]; V2=V*(1-k_)+W2*k_; N2=N*(1-k_)+N2*k_; N2/=np.linalg.norm(N2,axis=1,keepdims=True); C=mix(C,hexc(*inner),.9*st(ds,-.8,.9)); D['Head']=dict(V=V2,N=N2,T=T,C=C,mat=mat)
    ihi,ilo,irim,pup=[hexc(*c) for c in iris]; ink_,ink2=[hexc(*c) for c in ink]; wh=hexc(*white)
    for nm,m in(('R',1),('L',-1)):
        f=lambda q:np.asarray(q,'f8')*[m,1]; V,T,q,d=F.sheet(sk,f(EYE),-3.2,4.,bulge=1.1); u=dense(f(up),300); o=np.argsort(u[:,0]); lid=np.interp(q[:,0],u[o,0],u[o,1]); C=mix(wh,wh*[.62,.70,.86],.8*(1-st(q[:,1]-lid,0,9))); C=mix(C,wh*[.78,.84,.93],.5*(1-st(d,0,3.5))); D['Eye_White_'+nm]=dict(V=V,N=F.normals(V,T),T=T,C=C,mat='eye')
        c=f([ic])[0]; V,T,a,t=F.disc(sk,c,ir[0],ir[1],-1.5,dome=.45); w=(np.sin(t)*a+1)/2; C=mix(ilo,ihi,st(w,.18,.9)); fi=.5+.5*np.cos(t*34+3*np.sin(t*5)); C=mix(C,np.minimum(ihi*1.25+.08,1),.25*fi*st(a,.45,.75)*(1-st(a,.8,.95))*w); C=mix(C,irim,st(a,.85,.97)); D['Iris_'+nm]=dict(V=V,N=F.normals(V,T),T=T,C=C,mat='eye')
        V,T,a,t=F.disc(sk,c+[0,-1.],pr[0],pr[1],-.85,nr=16,dome=.15); D['Pupil_'+nm]=dict(V=V,N=F.normals(V,T),T=T,C=mix(pup*.8,np.minimum(pup*1.25+.02,1),st(a,.6,1.)),mat='eye')
        for i,(dx,dy,rx,ry) in enumerate(((-6.6,-3.6,2.7,3.),(6.4,1.4,1.4,1.9))): V,T,a,t=F.disc(sk,c+[dx,dy],rx,ry,-.35,nr=8,na=40); D[f'Glint_{i+1}_{nm}']=dict(V=V,N=F.normals(V,T),T=T,C=np.tile(hexc(255,255,255),(len(V),1)),mat='glint')
        l=dense(f(lo),60); out_=(l-f([ic])[0]); out_/=np.linalg.norm(out_,axis=1,keepdims=True); tp=np.sin(np.linspace(.05,np.pi,60))[:,None]**.5; V,T=F.stroke(sk,l+out_*1.5*tp,l-out_*.5*tp,.9); D['Eye_Line_'+nm]=dict(V=V,T=T,mat='ink'); V,T=F.stroke(sk,f(bu),f(bl),brow[2] if len(brow)>2 else 2.4,sink=2.4,nv=28); D['Brow_'+nm]=dict(V=V,T=T,mat='brow2')
    um,lm=dense(mu,300),dense(ml,300); U=lambda v:np.interp(v,um[:,0],um[:,1]); L=lambda v:np.interp(v,lm[:,0],lm[:,1]); xm=mu[-1][0]; dark=hexc(*inner)
    def row_(a,b,xa,h,nm,c0,c1,m='teeth',rd=6.): xs=np.linspace(-xa,xa,170); vs=np.linspace(0,1,24); e=np.minimum(1,np.minimum(xs+xa,xa-xs)/rd)**.5; q=np.stack([np.repeat(xs[:,None],24,1),a(xs)[:,None]*(1-vs)+b(xs)[:,None]*vs],-1); hh=h-1.8*(np.abs(2*vs-1)**4)[None]-1.6*(1-e)[:,None]; V,T=F.grid_mesh(at(q,hh)); T=F.orient(V,T,tw); D[nm]=dict(V=V,T=T,C=mix(c0,c1,.9*np.maximum(1-np.repeat(e,24),np.abs(2*np.tile(vs,170)-1)**6*.9)),mat=m)
    tw_,ts=wh,wh*[.74,.80,.90]; of=lambda p,a:(lambda q:np.stack([q[:,0],q[:,1]+a*np.sin(np.linspace(0,np.pi,len(q)))**.6],1))(dense(p,40))
    if kind!='smirk':
        V,T,q,d=F.sheet(sk,MOUTH,-7.,3.); D['Mouth_Inside']=dict(V=V,T=T,C=mix(dark,dark*.5,st(d,0,7)),mat='soft'); V,T=F.stroke(sk,of(mu,-.9),of(mu,.7),1.); D['Lip_Up']=dict(V=V,T=T,mat='lip'); V,T=F.stroke(sk,of(ml,-.5),of(ml,.6),.7); D['Lip_Low']=dict(V=V,T=T,mat='lip')
    if kind=='grin': sp=lambda v:U(v)+(L(v)-U(v))*.55; row_(lambda v:U(v)-2.5,lambda v:sp(v)-.2,xm-2.5,-1.6,'Teeth_Up',tw_,ts); row_(lambda v:sp(v)+.4,lambda v:L(v)+2.5,xm-6,-2.2,'Teeth_Low',tw_,ts)
    if kind=='laugh':
        row_(lambda v:U(v)-2.5,lambda v:U(v)+6.5*np.sqrt(np.clip(1-(v/(xm-11))**2,0,1))-.2,xm-11.5,-1.6,'Teeth_Up',tw_,ts); b_=ml[len(ml)//2][1]; V,T,a,t=F.disc(sk,(0,b_-5.5),24,10.,-5.6,dome=3.2); q_=np.c_[V[:,0],G-V[:,2]]; D['Tongue']=dict(V=V,T=T,C=mix(hexc(226,92,168),hexc(168,44,120),.8*st(a,.55,1)+.4*np.exp(-(V[:,0]/2.2)**2)*(1-a)),mat='teeth')
    if kind=='smirk': V,T=F.stroke(sk,of(mu,-1.5),of(mu,1.7),1.); D['Lip_Up']=dict(V=V,T=T,mat='lip'); ww=np.linspace(-.6,.6,60)*xm; e_=np.sin(np.linspace(0,np.pi,60))**.5; V,T=F.stroke(sk,np.c_[ww,U(ww)+.3],np.c_[ww,U(ww)+.3+2.4*e_],1.6,base=.5); D['Teeth_Up']=dict(V=V,T=T,C=np.tile(wh*.95,(len(V),1)),mat='teeth')
    t=np.linspace(0,2*np.pi,161); w=np.linspace(0,1,70); P=np.stack([(20.5+3*w[:,None]**3)*np.cos(t),7+(19.5+3*w[:,None]**3)*np.sin(t),np.repeat(G-bot+24-w[:,None]*(52+lift),161,1)],-1); V,T=F.grid_mesh(P); T=F.orient(V,T,lambda q:q*[1,1,0]-[0,7,0]); V,N,C=style(V,F.normals(V,T),T,'neck'); C=mix(C,C*.55,.7*st(V[:,2],G-bot-16,G-bot+6)); D['Neck']=dict(V=V,N=N,T=T,C=C,mat=mat)
    for n,e_ in D.items():
        if 'N' not in e_: e_['T']=F.orient(e_['V'],e_['T'],(lambda c:c-e_['V'].mean(0)) if e_['mat'] in('ink','brow2','lip') else tw); e_['N']=F.normals(e_['V'],e_['T'])
        if 'C' not in e_:
            u=np.clip(e_['N'][:,2]*.5+.5,0,1); e_['C']=mix(ink_,ink2,.4*u) if e_['mat']=='ink' else mix(hexc(*brow[0]),hexc(*brow[1]),u**1.2) if e_['mat']=='brow2' else np.tile(dark*.9+.03,(len(e_['V']),1))
        e_['V']=e_['V']+[0,0,lift]
    D['_skin']=(sk,lift); return D
SPEC=dict(
 ice=dict(iris=((60,232,255),(8,120,226),(6,60,160),(4,30,96)),ink=((8,48,140),(30,100,210)),brow=((6,40,130),(28,92,206)),inner=(10,66,170),eye=7,mouth=8,chin=2),
 fire=dict(iris=((255,186,24),(196,58,4),(110,26,4),(52,12,6)),ink=((70,22,10),(130,50,20)),brow=((48,20,14),(104,52,36)),inner=(120,28,6),white=(255,248,244)),
 water=dict(iris=((40,220,250),(4,128,214),(2,66,150),(2,34,92)),ink=((4,58,140),(20,110,206)),brow=((4,48,140),(20,96,206)),inner=(4,70,150),eye=3.5,mouth=2),
 sand=dict(iris=((255,206,36),(200,104,6),(116,54,6),(62,28,6)),ink=((84,46,16),(140,86,34)),brow=((64,34,18),(118,72,42)),inner=(104,56,18),mouth=1,white=(255,252,246)),
 tree=dict(iris=((128,236,56),(14,104,24),(6,54,14),(4,26,8)),ink=((50,30,18),(92,60,36)),brow=((36,26,20),(80,60,46)),inner=(70,40,22),eye=6,kind='smirk',lips=([(-39,337),(-28,344),(-14,348),(0,349.3),(14,348),(28,344),(39,337)],[(-39,337),(0,352),(39,337)]),ic=(-33,307)),
 lightning=dict(iris=((255,232,30),(226,172,6),(120,92,10),(56,48,26)),ink=((30,22,54),(60,46,100)),brow=((26,20,48),(62,48,104)),inner=(52,14,50),chin=9,kind='laugh',ic=(-34,313),ir=(14.5,19.),pr=(7.,14.),
  lids=([(-65,302),(-64.5,289),(-60,281.5),(-46,289),(-30,302),(-18,315),(-13.5,323)],[(-65,302),(-62.5,318),(-54,331),(-42,337.5),(-28,337),(-17.5,331),(-13.5,323)]),brows=([(-68.5,277),(-62.5,267.6),(-55,265.5),(-40,275.5),(-23,291.5),(-9.5,307),(-8.5,316)],[(-68.5,277),(-62.5,280.2),(-53,283),(-37,293),(-23,306),(-13.5,317.5),(-8.5,316)]),
  lips=([(-50,343),(-38,346.5),(-20,349),(0,350),(20,349),(38,346.5),(50,343)],[(-50,343),(-44.5,355),(-32,366),(-16,371.5),(0,373),(16,371.5),(32,366),(44.5,355),(50,343)]),lift=6))
def build(k):
    s=dict(SPEC[k]); return face(k,ST.STYLE[k],ST.MAT[k],**s)
if __name__=='__main__':
    import sys,pickle,time
    for k in sys.argv[2:]: t=time.time(); D=build(k); D.pop('_skin'); import hair_kit; hair_kit.headfit(D); pickle.dump(D,open(f'{sys.argv[1]}/{k}_face.pkl','wb')); print(k,round(time.time()-t),'s',len(D))
