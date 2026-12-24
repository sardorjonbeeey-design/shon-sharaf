"""Face v3: a smooth sculpted head (soft cheeks, small round nose, real eyelids) with eyes and a cheeky smile cut into it.
Every detail is its own object: head, neck, ears, eye whites, irises, pupils, glints, eyelines, brows, two tooth rows, gums/mouth, lip line."""
from body2 import *
import os
import hero2 as H
from hero2 import plate,curve,soft_skin,simp,one,join
from scipy.interpolate import griddata
from scipy.ndimage import map_coordinates,gaussian_filter
E2=lambda x,y,cx,cy,rx,ry:np.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2)
# outlines traced from the locked picture and projected onto the head (x>0 is his left; both eyes agree within .03)
def arc(P,n=60):
    """smooth open line through points"""
    from scipy.interpolate import splprep,splev
    P=np.array(P); t,_=splprep(P.T,s=0,k=min(3,len(P)-1)); return np.stack(splev(np.linspace(0,1,n),t),1)
CUT=[(.150,4.950),(.240,4.990),(.380,5.075),(.500,5.146),(.625,5.222)]                       # the brow cuts the eye along this line
EYE=np.r_[arc(CUT,40)[:-1],arc([(.625,5.222),(.652,5.150),(.648,5.055),(.615,4.955),(.562,4.862),(.490,4.783),(.400,4.738),(.300,4.735),(.225,4.770),(.176,4.840),(.150,4.950)],110)[:-1]]
WHITE=np.r_[arc(CUT,40)[:-6],arc([(.572,5.190),(.594,5.105),(.584,5.015),(.545,4.915),(.485,4.830),(.410,4.768)],60),arc([(.410,4.768),(.400,4.738),(.300,4.735),(.225,4.770),(.176,4.840),(.150,4.950)],60)[:-1]]
BROW=np.r_[arc([(.128,4.942),(.240,4.978),(.380,5.062),(.500,5.134),(.655,5.232)],40),arc([(.655,5.232),(.690,5.275),(.722,5.322)],8)[1:],arc([(.722,5.322),(.665,5.372),(.600,5.405)],10)[1:],arc([(.600,5.405),(.500,5.322),(.360,5.186),(.225,5.058),(.137,5.002)],40)[1:]]
MOUTH=np.r_[arc([(-.545,4.738),(-.440,4.692),(-.300,4.652),(-.130,4.624),(.030,4.612),(.180,4.612),(.312,4.642)],70)[:-1],arc([(.312,4.642),(.262,4.562),(.195,4.496),(.110,4.458),(-.080,4.447),(-.230,4.455),(-.330,4.480),(-.430,4.535),(-.505,4.612),(-.545,4.738)],90)[:-1]]
TEETH=np.r_[arc([(-.510,4.678),(-.480,4.688),(-.370,4.660),(-.200,4.622),(-.020,4.602),(.120,4.598),(.222,4.600)],70)[:-1],arc([(.222,4.600),(.216,4.565),(.165,4.525),(.158,4.480),(.060,4.452),(-.090,4.446),(-.230,4.452),(-.330,4.482),(-.430,4.550),(-.490,4.625),(-.510,4.678)],90)[:-1]]
GAP=[(-.70,4.660),(-.500,4.605),(-.430,4.560),(-.320,4.526),(-.200,4.510),(-.050,4.505),(.080,4.510),(.160,4.518),(.40,4.545)]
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
def build(G,add,SK,part):
    c_=H.S+'/skull_'+H.K+'.npz'
    if part=='skin' or not os.path.exists(c_): H.headfit(); old=H.h
    if os.path.exists(c_): D=np.load(c_); m,err=M(D['v'],D['f']),0.
    else: m,err=skull(old); np.savez(c_,v=m.v,f=m.f)
    v=m.v; print('skull fit',round(err,4)); x,y=v[:,0],v[:,1]; fr=st(.0,.25,v[:,2]); ax=np.abs(x); base=field(v,2)
    eyes=np.minimum(poly(np.c_[ax,y],EYE),1); mo=poly(v[:,:2],MOUTH)
    d=.030*E2(ax,y,.56,4.70,.16,.12)                                                      # cheeks
    d+=.034*E2(x,y,0,4.845,.050,.050)+.018*E2(x,y,0,4.95,.05,.12)                          # only a hint of a nose, as in the picture
    d+=.030*E2(x,y,-.05,4.32,.20,.07)+.018*E2(ax,y,.44,5.34,.30,.09)-.020*E2(ax,y,.40,4.97,.34,.26)
    d+=.022*np.exp(-((eyes-.020)/.024)**2)*(y<5.15)+.006*np.exp(-((mo-.022)/.026)**2)
    n=m.n; m.v=v=v+n*np.array([.35,.25,1.])*(d*fr)[:,None]; m.smooth(4); v=m.v; x,y=v[:,0],v[:,1]; ax=np.abs(x); surf=field(v,1)
    if part=='skin': return skin(G,add,SK,m,old)
    flip=lambda q:M(q.v,q.f if q.tm().volume>0 else q.f[:,::-1])
    ln_=G.material('Outline',SK['line'],.30); 
    # ---- eyes
    N=512; yy,xx=np.mgrid[1:-1:N*1j,-1:1:N*1j]; rr=np.hypot(xx,yy); t=np.clip(.5-yy*.62,0,1)[...,None]; im=np.array([6,62,178.])*(1-t)+np.array([28,206,255.])*t; im*=(1-.42*np.clip((rr-.88)/.12,0,1))[...,None]
    imt=G.material('Iris',tex=G.image(Image.fromarray(im.clip(0,255).astype('u1'))),rough=.12,glow=.28); pm=G.material('Pupil',(.006,.030,.19),.10); gm=G.material('Glint',(.45,.80,1.),.1,glow=.5)
    rim=G.material('Rim',(.42,.78,1.),.25,glow=.35)
    for sg,s in((-1,'R'),(1,'L')):
        P=EYE*[sg,1]; f=lambda x,y,sg=sg:base(x,y)-.040+.026*np.clip(1-((np.asarray(x)*sg-.40)/.32)**2-((np.asarray(y)-4.95)/.32)**2,0,1)
        c=P.mean(0); add('Eyeshade_'+s,*(lambda q:(q,ln_,one(q,'head')))(flip(plate(c+(P-c)*1.09,lambda x,y:f(x,y)-.012,.02,.04,.01))))   # the dark crescent on the outer side
        W2=WHITE*[sg,1]; q=flip(plate(np.where((np.abs(W2[:,0])<.40)[:,None],c+(W2-c)*1.09,W2),f,.02,.012,.008)); w=unwrap(q)
        def white(p,n,z,sg=sg): cut=np.interp(p[:,0]*sg,[a for a,_ in CUT],[b for _,b in CUT])-p[:,1]; k=np.clip(1-cut/.13,0,1)**1.4; e=np.clip(1+poly(p[:,:2]*[sg,1],WHITE)/.05,0,1)**2; c=np.array([240,250,255.]); c=c+(np.array([150,196,248.])-c)*(.85*k)[:,None]; return c+(np.array([176,216,250.])-c)*(.5*e)[:,None]
        add('Eye_'+s,w,G.material('Eye_White_'+s,tex=G.image(paint(w,512,white)),rough=.14,glow=.25),one(w,'head'),w.uv)
        ix,iy=sg*.365,4.945; ell=lambda cx,cy,rx,ry,n=72:np.stack([cx+rx*np.cos(np.linspace(0,2*np.pi,n,endpoint=False)),cy+ry*np.sin(np.linspace(0,2*np.pi,n,endpoint=False))],1)
        def under(P,sg=sg): P=P.copy(); t=np.interp(P[:,0]*sg,[a for a,_ in CUT],[b for _,b in CUT])+.02; P[:,1]=np.minimum(P[:,1],t); return P
        def put(nm,P,z0,h_,e,mt,uvf=None,step=.007): q=flip(plate(P,lambda x,y:f(x,y)+z0,h_,e,step)); add(nm+'_'+s,q,mt,one(q,'head'),uvf(q.v) if uvf else None)
        put('Iris',under(ell(ix,iy,.114,.172)),.021,.006,.01,imt,lambda p:np.stack([.5+.5*(p[:,0]-ix)/.114,.5-.5*(p[:,1]-iy)/.172],1)); put('Pupil',under(ell(ix,iy+.012,.058,.120)),.028,.005,.01,pm)
        put('Glint',under(ell(ix+.068,iy+.058,.020,.030,30)),.0335,.004,.008,gm)
        low=EYE[42:]*[sg,1]; q=ribbon(EYE*[sg,1],surf,.0035+.0035*(EYE[:,1]<np.interp(EYE[:,0],[a for a,_ in CUT],[b for _,b in CUT])-.03),.003,.007); add('Eyerim_'+s,q,rim,one(q,'head'))
        b=BROW*[sg,1]; q=flip(plate(b,lambda x,y:surf(x,y)+.008,.026,.010,.009)); add('Brow_'+s,q,G.material('Brow',SK['brow'],.42),one(q,'head'))
    # ---- mouth: two smooth tooth rows with only fine lines between the teeth
    mp=MOUTH; sm=field(v,5); fm=lambda x,y:sm(x,y)-.026; c=mp.mean(0); mid=lambda x:np.interp(x,arc(GAP,80)[:,0],arc(GAP,80)[:,1])
    for nm,sg in(('Teeth_Upper',1),('Teeth_Lower',-1)):
        q=flip(plate(TEETH,fm,.026,.014,.006)); q=cut(q,sg*(mid(q.v[:,0])-q.v[:,1])+.0022)[0]; w=unwrap(q)
        def tth(p,n,z): e=np.abs(p[:,1]-mid(p[:,0])); t=np.clip(-poly(p[:,:2],TEETH)/.05,0,1); c=np.array([176,204,246.])+(np.array([240,245,255.])-np.array([176,204,246.]))*(t**.6)[:,None]; return c+(np.array([120,160,225.])-c)*(.75*np.exp(-e/.006))[:,None]
        add(nm,w,G.material(nm,tex=G.image(paint(w,1024,tth)),rough=.16,glow=.30),one(w,'head'),w.uv)
    q=flip(plate(c+(mp-c)*1.06,lambda x,y:fm(x,y)-.030,.02,.03,.012)); add('Mouth',q,ln_,one(q,'head'))
    q=ribbon(mp,surf,.0045,.003,.007); add('Lipline',q,rim,one(q,'head'))
def tube_neck():
    a=np.linspace(0,2*np.pi,64,endpoint=False); L=np.linspace(0,1,26); V=[np.stack([(.375-.05*t)*np.cos(a),np.full(64,4.05+.75*t),-.20+.02*t+(.24+.02*t)*np.sin(a)],1) for t in L]; n=64; F=[]
    for l in range(len(L)-1): i=np.arange(n); j=(i+1)%n; F+=[np.stack([l*n+i,(l+1)*n+j,l*n+j],1),np.stack([l*n+i,(l+1)*n+i,(l+1)*n+j],1)]
    m=M(np.concatenate(V),np.concatenate(F)); m=M(m.v*(1+.0*m.v),m.f); m.v=m.v+m.n*(.05*(fbm(m.v,4.)-.5))[:,None]; c=(m.n*[1,0,1]*(m.v-[0,0,-.3])).sum(1).mean(); m.f=m.f if c>0 else m.f[:,::-1]; return m
def skin(G,add,SK,m,old):
    v=m.v; x,y=v[:,0],v[:,1]; ax=np.abs(x)
    fill=np.where(v[:,2]>.05,1,0); g=np.minimum(poly(np.c_[ax,y],EYE),poly(v[:,:2],MOUTH)); hole,hd=cut(m,np.where(fill>0,g,1.)); 
    u,t=soft_skin(hd,SK['face'],2048,14,'Skin_Face',2.6,-.06,110000,.03); add('Head',u,t,one(u,'head'),u.uv)
    nk=tube_neck(); u,t=soft_skin(nk,60,512,5,'Skin_Neck',1.2,.02,9000,.05); add('Neck',u,t,W(u,head=st(4.15,4.55,u.v[:,1]),chest=1-st(4.15,4.55,u.v[:,1])),u.uv)
    v0=old.v; ax0=np.abs(v0[:,0]); er=np.hypot((v0[:,1]-4.985)/.34,(v0[:,2]+.495)/.30); sel=(er>1.05)&(er<1.6)&(ax0>.55); P=v0[sel]; A=lambda y,z:np.stack([np.ones_like(y),y,z,y*y,y*z,z*z],-1); k=np.linalg.lstsq(A(P[:,1],P[:,2]),np.abs(P[:,0]),rcond=None)[0]; sk=A(v0[:,1],v0[:,2])@k
    ear=cut(old,np.maximum((er-1.03)*.3,sk-.02-ax0))[0]
    for sg,s in((-1,'R'),(1,'L')): q=M(ear.v,ear.f[(ear.v[ear.f][:,:,0].mean(1)*sg)>0]).tidy(); q.smooth(3); u,t=soft_skin(q,60,512,7,'Skin_Ear_'+s,.4,-.2,12000,.05); add('Ear_'+s,u,t,one(u,'head'),u.uv)
