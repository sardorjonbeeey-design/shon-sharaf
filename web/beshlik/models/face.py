"""Face v3: a smooth sculpted head (soft cheeks, small round nose, real eyelids) with eyes and a cheeky smile cut into it.
Every detail is its own object: head, neck, ears, eye whites, irises, pupils, glints, eyelines, brows, two tooth rows, gums/mouth, lip line."""
from body2 import *
import hero2 as H
from hero2 import plate,curve,soft_skin,simp,one,join
from scipy.interpolate import griddata
from scipy.ndimage import map_coordinates,gaussian_filter
E2=lambda x,y,cx,cy,rx,ry:np.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2)
# outlines, x>0 is his left. Open, friendly eyes; the lower lids are pushed up a little by the smile
EYE=[(.130,5.020),(.185,4.912),(.300,4.852),(.430,4.866),(.560,4.936),(.632,5.050),(.638,5.165),(.565,5.236),(.430,5.232),(.285,5.186),(.178,5.112)]
MOUTH=[(-.375,4.700),(-.20,4.652),(.0,4.638),(.20,4.660),(.36,4.722),(.470,4.800),(.462,4.700),(.375,4.572),(.225,4.475),(.03,4.436),(-.165,4.468),(-.300,4.565)]
BROW=[(.085,5.182),(.200,5.226),(.335,5.286),(.470,5.326),(.600,5.328),(.735,5.262),(.668,5.390),(.525,5.434),(.355,5.402),(.205,5.330),(.105,5.262)]
def skull(h):
    v=h.v; ax=np.abs(v[:,0]); y,z=v[:,1],v[:,2]; bad=(np.hypot((ax-.37)/.42,(y-5.10)/.36)<1)&(z>0); bad|=(np.hypot(v[:,0]/.58,(y-4.60)/.32)<1)&(z>0); bad|=(np.hypot(v[:,0],y-4.80)<.17)&(z>0)
    bad|=np.hypot((y-4.985)/.42,(z+.495)/.38)<1.; bad|=(y<4.52)&(z<.12); C=np.array([0,5.12,-.16]); d=v[~bad]-C; r=np.linalg.norm(d,axis=1); d/=r[:,None]
    ex=[(i,j,k) for i in(0,2,4,6) for j in range(7) for k in range(7) if i+j+k<=6 and not(j>=2 and i+j+k>99)]; F=lambda u:np.stack([u[:,0]**i*u[:,1]**j*u[:,2]**k for i,j,k in ex],1); A=F(d); w=np.ones(len(A)); lam=np.eye(len(ex))*len(A)*2e-5
    for _ in range(6): c=np.linalg.solve((A*w[:,None]).T@A+lam,(A*w[:,None]).T@r); e=np.abs(A@c-r); w=1/np.maximum(e,.01)*.01
    s=trimesh.creation.icosphere(7); u=np.asarray(s.vertices); return M(C+u*(F(u)@c)[:,None],s.faces),float(np.median(e))
def field(v,q=None):
    """front surface as a smooth function z(x,y)"""
    n=220; g=np.stack(np.meshgrid(np.linspace(-1,1,n),np.linspace(4.1,5.9,n),indexing='ij'),-1); k=(v[:,2]>-.15); z=griddata(v[k][:,:2],v[k][:,2],g,method='linear'); z=np.where(np.isnan(z),np.nanmin(z),z); z=gaussian_filter(z,q) if q else z
    return lambda x,y:map_coordinates(z,[(np.asarray(x)+1)/2*(n-1),(np.asarray(y)-4.1)/1.8*(n-1)],order=1,mode='nearest')
def ribbon(P,z,w,lift=.004,h=.012):
    """soft raised line along a closed outline; w = half width at every point"""
    P=np.asarray(P); n=len(P); t=np.roll(P,-1,0)-np.roll(P,1,0); t/=np.linalg.norm(t,axis=1)[:,None]; o=np.stack([t[:,1],-t[:,0]],1); w=np.broadcast_to(w,(n,)); k=10; V=[]
    for a in np.arange(k)*2*np.pi/k: q=P+o*(w*np.cos(a))[:,None]; V.append(np.c_[q,z(q[:,0],q[:,1])+lift+h*np.sin(a)])
    V=np.concatenate(V); i=np.arange(n); j=(i+1)%n; F=[]
    for a in range(k): b=(a+1)%k; F+=[np.stack([a*n+i,a*n+j,b*n+j],1),np.stack([a*n+i,b*n+j,b*n+i],1)]
    m=M(V,np.concatenate(F)); m.f=m.f if m.tm().volume>0 else m.f[:,::-1]; return m
def build(G,add,SK):
    H.headfit(); old=H.h; m,err=skull(old); v=m.v; print('skull fit',round(err,4)); x,y=v[:,0],v[:,1]; fr=st(.0,.25,v[:,2]); ax=np.abs(x); base=field(v,2)
    eyes=np.minimum(poly(np.c_[ax,y],curve(EYE,8)),1); mo=poly(v[:,:2],curve(MOUTH,8))
    d=.055*E2(ax,y,.50,4.775,.17,.13)                                   # cheeks lifted by the smile
    d+=.030*E2(x,y,.52,4.80,.10,.10)-.018*(E2(x,y,.50,4.66,.05,.12)+E2(x,y,-.44,4.62,.05,.12))  # the higher corner of the smile, small folds beside it
    d+=.075*E2(x,y,0,4.862,.060,.050)+.016*E2(x,y,0,4.95,.05,.09)   # small round nose, wings, bridge
    d+=.050*E2(x,y,.01,4.335,.17,.085)-.022*E2(x,y,.01,4.415,.16,.03)       # chin
    d+=.030*E2(ax,y,.42,5.44,.30,.10)-.030*E2(ax,y,.37,5.08,.36,.30)         # soft brow bone, shallow sockets
    d+=.030*np.exp(-((eyes-.022)/.030)**2)*(1+.35*(y>5.1))+.010*np.exp(-((mo-.026)/.030)**2)   # eyelids, lips
    n=m.n; m.v=v=v+n*np.array([.35,.25,1.])*(d*fr)[:,None]; m.smooth(4); v=m.v; x,y=v[:,0],v[:,1]; ax=np.abs(x); surf=field(v,1)
    fill=np.where(v[:,2]>.05,1,0); g=np.minimum(poly(np.c_[ax,y],curve(EYE,14)),poly(v[:,:2],curve(MOUTH,14))); hole,hd=cut(m,np.where(fill>0,g,1.)); 
    u,t=soft_skin(hd,SK['face'],2048,14,'Skin_Face',.50,-.24,110000,.035); add('Head',u,t,one(u,'head'),u.uv)
    nk=tube_neck(); u,t=soft_skin(nk,60,512,5,'Skin_Neck',.45,-.1,9000,.05); add('Neck',u,t,W(u,head=st(4.15,4.55,u.v[:,1]),chest=1-st(4.15,4.55,u.v[:,1])),u.uv)
    v0=old.v; ax0=np.abs(v0[:,0]); er=np.hypot((v0[:,1]-4.985)/.34,(v0[:,2]+.495)/.30); sel=(er>1.05)&(er<1.6)&(ax0>.55); P=v0[sel]; A=lambda y,z:np.stack([np.ones_like(y),y,z,y*y,y*z,z*z],-1); k=np.linalg.lstsq(A(P[:,1],P[:,2]),np.abs(P[:,0]),rcond=None)[0]; sk=A(v0[:,1],v0[:,2])@k
    ear=cut(old,np.maximum((er-1.03)*.3,sk-.02-ax0))[0]
    for sg,s in((-1,'R'),(1,'L')): q=M(ear.v,ear.f[(ear.v[ear.f][:,:,0].mean(1)*sg)>0]).tidy(); q.smooth(3); u,t=soft_skin(q,60,512,7,'Skin_Ear_'+s,.4,-.2,12000,.05); add('Ear_'+s,u,t,one(u,'head'),u.uv)
    flip=lambda q:M(q.v,q.f if q.tm().volume>0 else q.f[:,::-1])
    ln_=G.material('Outline',SK['line'],.30); 
    # ---- eyes
    N=512; yy,xx=np.mgrid[1:-1:N*1j,-1:1:N*1j]; a,b=[np.array(c,'f8') for c in SK['iris']]; rr=np.hypot(xx,yy); an=np.arctan2(yy,xx); im=a+(b-a)*np.clip(.42-yy*.62,0,1)[...,None]
    im*=(1+.07*np.sin(an*38+3*np.sin(an*7))*np.clip((rr-.42)*4,0,1)*np.clip((.95-rr)*6,0,1))[...,None]; im+=(np.array([190,250,255])-im)*(.60*np.exp(-((rr-.70)/.13)**2)*np.clip(-yy*1.4,0,1))[...,None]; im*=(1-.80*np.clip((rr-.80)/.13,0,1))[...,None]; im*=(1-.45*np.clip((yy-.25)*1.6,0,1))[...,None]
    imt=G.material('Iris',tex=G.image(Image.fromarray(im.clip(0,255).astype('u1'))),rough=.08,glow=.30); pm=G.material('Pupil',(.003,.012,.06),.06); gm=G.material('Glint',(1,1,1),.1,glow=.9)
    ey=curve(EYE,14)
    for sg,s in((-1,'R'),(1,'L')):
        P=ey*[sg,1]; f=lambda x,y,sg=sg:base(x,y)-.044+.032*np.clip(1-((np.asarray(x)*sg-.38)/.30)**2-((np.asarray(y)-5.08)/.30)**2,0,1)
        c=P.mean(0); q=flip(plate(c+(P-c)*1.09,f,.02,.04,.01)); w=unwrap(q); p2=P
        def white(p,n,z,p2=p2): e=-poly(p[:,:2],p2); top=np.clip((p[:,1]-5.02)/.28,0,1); k=np.clip(1-e/(.035+.075*top),0,1)**1.5; c=np.array([236,244,255.]); return c+(np.array([96,140,214.])-c)*(.80*k)[:,None]
        add('Eye_'+s,w,G.material('Eye_White_'+s,tex=G.image(paint(w,512,white)),rough=.12,glow=.06),one(w,'head'),w.uv)
        ix,iy=sg*.360+.012,5.070; ell=lambda cx,cy,rx,ry,n=72:np.stack([cx+rx*np.cos(np.linspace(0,2*np.pi,n,endpoint=False)),cy+ry*np.sin(np.linspace(0,2*np.pi,n,endpoint=False))],1)
        def put(nm,P,z0,h_,e,mt,uvf=None,step=.01): q=flip(plate(P,lambda x,y:f(x,y)+z0,h_,e,step)); add(nm+'_'+s,q,mt,one(q,'head'),uvf(q.v) if uvf else None)
        put('Iris',ell(ix,iy,.158,.188),.014,.010,.03,imt,lambda p:np.stack([.5+.5*(p[:,0]-ix)/.160,.5-.5*(p[:,1]-iy)/.192],1)); put('Pupil',ell(ix,iy-.004,.082,.108),.022,.008,.02,pm); put('Glint',ell(ix+.058,iy+.082,.042,.046),.029,.006,.012,gm); put('Glint2',ell(ix-.062,iy-.085,.019,.019,24),.029,.005,.008,gm,None,.006)
        t=np.clip((P[:,1]-4.98)/.25,0,1); q=ribbon(P,surf,.0075+.013*t); add('Eyeline_'+s,q,ln_,one(q,'head'))
        up=.05 if s=='L' else 0.; b=curve([(sg*a,c+up*(.35+a)) for a,c in BROW],10); q=flip(plate(b,lambda x,y:surf(x,y)+.004,.026,.040,.008)); q.smooth(4); q=simp(q,5000); add('Brow_'+s,q,G.material('Brow',SK['brow'],.38),one(q,'head'))
    # ---- mouth: two smooth tooth rows with only fine lines between the teeth
    mp=curve(MOUTH,14); sm=field(v,5); fm=lambda x,y:sm(x,y)-.030; c=mp.mean(0); mid=lambda x:4.545+.36*(np.asarray(x)-.03)**2+.09*np.asarray(x); tm=G.material('Teeth',(.90,.935,1.),.16,glow=.07)
    big=c+(mp-c)*1.10; ed={'Teeth_Upper':[0,.092,.182,.264,.336,.40,.46],'Teeth_Lower':[0,.074,.148,.220,.290,.356,.42]}
    for nm,sg in(('Teeth_Upper',1),('Teeth_Lower',-1)):
        q=flip(plate(big,lambda x,y:fm(x,y),.03,.03,.006)); q=cut(q,sg*(mid(q.v[:,0])-q.v[:,1])+.0035)[0]; v=q.v; e=np.abs(v[:,1]-mid(v[:,0])); gx=np.min([np.abs(np.abs(v[:,0]-.03)-a) for a in ed[nm]],0); front=v[:,2]>fm(v[:,0],v[:,1])
        v[:,2]-=front*(.011*np.exp(-(gx/.0065)**2)+.020*np.exp(-e/.010)+.05*np.clip(np.abs(v[:,0]-.03)-.25,0,1)); q.v=v; q=simp(q,14000); add(nm,q,tm,one(q,'head'))
    q=flip(plate(big,lambda x,y:fm(x,y)-.075,.02,.03,.012)); add('Mouth',q,G.material('Mouth',(.006,.018,.11),.6),one(q,'head'))
    dx=(mp[:,0]-.04)/.42; q=ribbon(mp,surf,0.0060+.003*(np.abs(dx)>.8)+.002*(mp[:,1]>4.6)); add('Lipline',q,ln_,one(q,'head'))
def tube_neck():
    a=np.linspace(0,2*np.pi,64,endpoint=False); L=np.linspace(0,1,26); V=[np.stack([(.375-.05*t)*np.cos(a),np.full(64,4.05+.75*t),-.20+.02*t+(.24+.02*t)*np.sin(a)],1) for t in L]; n=64; F=[]
    for l in range(len(L)-1): i=np.arange(n); j=(i+1)%n; F+=[np.stack([l*n+i,(l+1)*n+j,l*n+j],1),np.stack([l*n+i,(l+1)*n+i,(l+1)*n+j],1)]
    m=M(np.concatenate(V),np.concatenate(F)); m=M(m.v*(1+.0*m.v),m.f); m.v=m.v+m.n*(.05*(fbm(m.v,4.)-.5))[:,None]; c=(m.n*[1,0,1]*(m.v-[0,0,-.3])).sum(1).mean(); m.f=m.f if c>0 else m.f[:,::-1]; return m
