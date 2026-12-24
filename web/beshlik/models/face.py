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
OPEN=np.r_[arc([(-.462,4.715),(-.40,4.700),(-.20,4.668),(0,4.660),(.20,4.668),(.40,4.700),(.462,4.715)],70)[:-1],arc([(.462,4.715),(.425,4.585),(.335,4.440),(.19,4.335),(0,4.300),(-.19,4.335),(-.335,4.440),(-.425,4.585),(-.462,4.715)],100)[:-1]]
OTEETH=np.r_[arc([(-.345,4.694),(-.20,4.668),(0,4.660),(.20,4.668),(.345,4.694)],60)[:-1],arc([(.345,4.694),(.315,4.650),(.18,4.628),(0,4.622),(-.18,4.628),(-.315,4.650),(-.345,4.694)],70)[:-1]]
TONGUE=arc([(-.262,4.45),(-.240,4.500),(-.16,4.545),(-.06,4.553),(0,4.546),(.06,4.553),(.16,4.545),(.240,4.500),(.262,4.45),(.20,4.350),(.10,4.312),(0,4.302),(-.10,4.312),(-.20,4.350),(-.262,4.45)],110)[:-1]
GRIN=np.r_[arc([(-.34,4.66),(-.18,4.585),(0,4.560),(.18,4.585),(.34,4.66)],50)[:-1],arc([(.34,4.66),(.20,4.500),(0,4.455),(-.20,4.500),(-.34,4.66)],50)[:-1]]
LINE=np.r_[arc([(-.34,4.615),(-.20,4.560),(0,4.535),(.20,4.550),(.38,4.650)],50),arc([(.38,4.625),(.20,4.518),(0,4.503),(-.20,4.532),(-.33,4.600)],50)]
SLIT=np.r_[arc([(.13,4.86),(.30,4.96),(.48,5.08),(.62,5.20)],40)[:-1],arc([(.62,5.20),(.60,5.04),(.50,4.90),(.36,4.82),(.22,4.81),(.13,4.86)],50)[:-1]]
# wide even grin, measured on Fire's front view
sym=lambda P:P+[(-x,y) for x,y in P[::-1] if x!=0]
BEAM=np.r_[arc(sym([(-.505,4.676),(-.400,4.636),(-.200,4.608),(0,4.600)]),80)[:-1],arc([(-x,y) for x,y in sym([(-.505,4.676),(-.462,4.580),(-.375,4.488),(-.240,4.418),(0,4.383)])],110)[:-1]]
BTEETH=np.r_[arc(sym([(-.440,4.668),(-.400,4.650),(-.200,4.622),(0,4.614)]),80)[:-1],arc([(-x,y) for x,y in [(-.440,4.668),(-.432,4.600),(-.398,4.548)]],20)[:-1],arc([(-x,y) for x,y in sym([(-.398,4.548),(-.372,4.496),(-.240,4.414),(0,4.376)])],100)[:-1],arc([(-.398,4.548),(-.432,4.600),(-.440,4.668)],20)[:-1]]
BGAP=sym([(-.60,4.640),(-.398,4.548),(-.200,4.500),(0,4.486)])
up_=lambda P:np.array(P,'f8')*[1,.90]+[0,4.655-.90*4.600]
BEAM,BTEETH,BGAP=up_(BEAM),up_(BTEETH),[tuple(q) for q in up_(BGAP)]
MOUTH0,TEETH0,GAP0=MOUTH,TEETH,GAP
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
    global MOUTH,TEETH,GAP
    kind=SK.get('mouth','smile'); MOUTH=dict(smile=MOUTH0,open=OPEN,grin=GRIN,line=LINE,beam=BEAM)[kind]; TEETH,GAP=(BTEETH,BGAP) if kind=='beam' else (TEETH0,GAP0)
    c_=H.S+'/skull_'+H.K+'.npz'
    old=None
    if (part=='skin' and SK.get('ears')) or not os.path.exists(c_): H.headfit(); old=H.h
    if os.path.exists(c_): D=np.load(c_); m,err=M(D['v'],D['f']),0.
    else: m,err=skull(old); np.savez(c_,v=m.v,f=m.f)
    if kind in('beam','open'): m.v=m.v-np.stack([0*m.v[:,0],(.10 if kind=='beam' else .19)*st(4.72,4.34,m.v[:,1])*st(-.5,.2,m.v[:,2]),0*m.v[:,0]],1)+(np.stack([.05*m.v[:,0]*st(4.95,4.6,m.v[:,1]),0*m.v[:,0],.13*st(4.72,4.36,m.v[:,1])*st(.62,.15,np.abs(m.v[:,0]))*st(-.1,.3,m.v[:,2])],1) if kind=='open' else 0)      # room for the wide grin
    v=m.v; print('skull fit',round(err,4)); x,y=v[:,0],v[:,1]; fr=st(.0,.25,v[:,2]); ax=np.abs(x); base=field(v,2)
    eyes=np.minimum(poly(np.c_[ax,y],EYE),1); mo=poly(v[:,:2],MOUTH)
    d=.030*E2(ax,y,.56,4.70,.16,.12)                                                      # cheeks
    d+=.034*E2(x,y,0,4.845,.050,.050)+.018*E2(x,y,0,4.95,.05,.12)                          # only a hint of a nose, as in the picture
    d+=.030*E2(x,y,-.05,4.32,.20,.07)+.018*E2(ax,y,.44,5.34,.30,.09)-.020*E2(ax,y,.40,4.97,.34,.26)
    d+=.022*np.exp(-((eyes-.020)/.024)**2)*(y<5.15)+.006*np.exp(-((mo-.022)/.026)**2)
    if SK.get('wink'): d=np.where(x>.02,d*st(.10,.02,x)+.026*E2(x,y,.42,4.80,.2,.10),d)
    n=m.n; m.v=v=v+n*np.array([.35,.25,1.])*(d*fr)[:,None]; m.smooth(4); v=m.v; x,y=v[:,0],v[:,1]; ax=np.abs(x); surf=field(v,1)
    if part=='skin': return skin(G,add,SK,m,old)
    if SK.get('void'): return void(G,add,SK,surf)
    flip=lambda q:M(q.v,q.f if q.tm().volume>0 else q.f[:,::-1])
    ln_=G.material('Outline',SK['line'],.30); 
    # ---- eyes
    N=512; yy,xx=np.mgrid[1:-1:N*1j,-1:1:N*1j]; rr=np.hypot(xx,yy); t=np.clip(.5-yy*.62,0,1)[...,None]; i0,i1=[np.array(c,'f8') for c in(SK['iris'] if not SK.get('ears') else [(6,62,178),(28,206,255)])]; im=i0*(1-t)+i1*t; im*=(1-.42*np.clip((rr-.88)/.12,0,1))[...,None]
    imt=G.material('Iris',tex=G.image(Image.fromarray(im.clip(0,255).astype('u1'))),rough=.12,glow=.28); pm=G.material('Pupil',SK['pupil'],.10); gm=G.material('Glint',SK['glint'],.1,glow=.5)
    rim=G.material('Rim',SK['rim'],.35,glow=.35 if SK.get('glow',1)>.2 or SK.get('ears') else .02)
    for sg,s in((-1,'R'),(1,'L')):
        if SK.get('wink') and s=='L': wink(add,SK,ln_,surf,flip,G); continue
        P=EYE*[sg,1]; f=lambda x,y,sg=sg:base(x,y)-.040+.026*np.clip(1-((np.asarray(x)*sg-.40)/.32)**2-((np.asarray(y)-4.95)/.32)**2,0,1)
        c=P.mean(0); add('Eyeshade_'+s,*(lambda q:(q,ln_,one(q,'head')))(flip(plate(c+(P-c)*(1.05 if SK.get('eye') else 1.09),lambda x,y:f(x,y)-.012,.02,.04,.01))))   # the dark crescent on the outer side
        W2=WHITE*[sg,1]; q=flip(plate(np.where((np.abs(W2[:,0])<.40)[:,None],c+(W2-c)*1.09,W2),f,.02,.012,.008)); w=unwrap(q)
        def white(p,n,z,sg=sg): cut=np.interp(p[:,0]*sg,[a for a,_ in CUT],[b for _,b in CUT])-p[:,1]; k=np.clip(1-cut/.13,0,1)**1.4; e=np.clip(1+poly(p[:,:2]*[sg,1],WHITE)/.05,0,1)**2; c=np.array([240,250,255.]); c=c+(np.array(SK['shade'],'f8')-c)*(.85*k)[:,None]; return c+(np.array(SK['shade'],'f8')-c)*(.5*e)[:,None]
        add('Eye_'+s,w,G.material('Eye_White_'+s,tex=G.image(paint(w,512,white)),rough=.14,glow=.25),one(w,'head'),w.uv)
        irx,iry=SK['eye'][1:] if SK.get('eye') else(.114,.172); ix,iy=sg*(SK['eye'][0] if SK.get('eye') else .365),4.945-(.012 if SK.get('eye') else 0); ell=lambda cx,cy,rx,ry,n=72:np.stack([cx+rx*np.cos(np.linspace(0,2*np.pi,n,endpoint=False)),cy+ry*np.sin(np.linspace(0,2*np.pi,n,endpoint=False))],1)
        def under(P,sg=sg): P=P.copy(); t=np.interp(P[:,0]*sg,[a for a,_ in CUT],[b for _,b in CUT])+(-.012 if SK.get('eye') else .02); P[:,1]=np.minimum(P[:,1],t); return P
        def put(nm,P,z0,h_,e,mt,uvf=None,step=.007): q=flip(plate(P,lambda x,y:f(x,y)+z0+(.016 if SK.get('eye') else 0),h_,e,step)); add(nm+'_'+s,q,mt,one(q,'head'),uvf(q.v) if uvf else None)
        put('Iris',under(ell(ix,iy,irx,iry)),.021,.006,.01,imt,lambda p:np.stack([.5+.5*(p[:,0]-ix)/irx,.5-.5*(p[:,1]-iy)/iry],1)); put('Pupil',under(ell(ix,iy+.012,.058,.120)),.028,.005,.01,pm)
        put('Glint',under(ell(ix+(sg*.088 if SK.get('eye') else .068),iy+.052,.024,.030,30)),.0335,.004,.008,gm)
        low=EYE[42:]*[sg,1]; q=ribbon(EYE*[sg,1],surf,.0035+.0035*(EYE[:,1]<np.interp(EYE[:,0],[a for a,_ in CUT],[b for _,b in CUT])-.03),.003,.007); add('Eyerim_'+s,q,rim,one(q,'head'))
        b=BROW*[sg,1]; q=flip(plate(b,lambda x,y:surf(x,y)+(.026 if SK.get('eye') else .008),.026,.010,.009)); add('Brow_'+s,q,G.material('Brow',SK['brow'],.42),one(q,'head'))
    # ---- mouth: two smooth tooth rows with only fine lines between the teeth
    if kind=='line': q=flip(plate(MOUTH,lambda x,y:surf(x,y)+.002,.010,.008,.006)); add('Mouth',q,ln_,one(q,'head')); return
    mp=MOUTH; sm=field(v,5); fm=lambda x,y:sm(x,y)-.026; c=mp.mean(0); mid=lambda x:np.interp(x,arc(GAP,80)[:,0],arc(GAP,80)[:,1])
    if kind=='open':
        q=flip(plate(OTEETH,lambda x,y:fm(x,y)-.018,.026,.018,.006)); add('Teeth_Upper',q,G.material('Teeth',(.90,.90,.97),.16,glow=.22),one(q,'head'))
        q=flip(plate(TONGUE,lambda x,y:fm(x,np.maximum(y,4.40))-.066+.034*np.clip(1-(np.asarray(x)/.27)**2,0,1)-.006*np.exp(-(np.asarray(x)/.030)**2),.026,.09,.008)); q.v[:,2]=np.maximum(q.v[:,2],-9); add('Tongue',q,G.material('Tongue',(.62,.14,.33),.35,glow=.06),one(q,'head'))
    for nm,sg in(('Teeth_Upper',1),('Teeth_Lower',-1)) if kind in('smile','beam') else ():
        q=flip(plate(TEETH,fm,.026,.014,.006)); q=cut(q,sg*(mid(q.v[:,0])-q.v[:,1])+.0022)[0]; w=unwrap(q)
        def tth(p,n,z): e=np.abs(p[:,1]-mid(p[:,0])); t=np.clip(-poly(p[:,:2],TEETH)/.05,0,1); lo_=np.array([176,204,246.]) if SK.get('ears') else np.array(SK['shade'],'f8')*.92; c=lo_+(np.array([240,245,255.] if SK.get('ears') else [250,246,240.])-lo_)*(t**.6)[:,None]; return c+((np.array([120,160,225.]) if SK.get('ears') else lo_*.68)-c)*(.75*np.exp(-e/.006))[:,None]
        add(nm,w,G.material(nm,tex=G.image(paint(w,1024,tth)),rough=.16,glow=.30),one(w,'head'),w.uv)
    op=kind=='open'; q=flip(plate(c+(mp-c)*([1.16,1.42] if op else 1.06),lambda x,y:fm(x,np.maximum(y,4.42) if op else y)-(.115 if op else .030),.02,.03,.012)); add('Mouth',q,G.material('Mouth_In',(.050,.006,.040),.95) if op else ln_,one(q,'head'))
    q=ribbon(mp,surf,.0045,.003,.007); add('Lipline',q,rim,one(q,'head'))
def tube_neck():
    a=np.linspace(0,2*np.pi,64,endpoint=False); L=np.linspace(0,1,26); V=[np.stack([(.375-.05*t)*np.cos(a),np.full(64,4.05+.75*t),-.20+.02*t+(.24+.02*t)*np.sin(a)],1) for t in L]; n=64; F=[]
    for l in range(len(L)-1): i=np.arange(n); j=(i+1)%n; F+=[np.stack([l*n+i,(l+1)*n+j,l*n+j],1),np.stack([l*n+i,(l+1)*n+i,(l+1)*n+j],1)]
    m=M(np.concatenate(V),np.concatenate(F)); m=M(m.v*(1+.0*m.v),m.f); m.v=m.v+m.n*(.05*(fbm(m.v,4.)-.5))[:,None]; c=(m.n*[1,0,1]*(m.v-[0,0,-.3])).sum(1).mean(); m.f=m.f if c>0 else m.f[:,::-1]; return m
def wink(add,SK,ln_,surf,flip,G):
    """closed left eye: a smiling arc with two lashes, and its thin brow"""
    P=arc([(.18,4.90),(.30,4.965),(.42,4.975),(.54,4.93),(.64,4.86)],40); w=np.interp(np.linspace(0,1,40),[0,.35,.8,1],[.010,.026,.024,.008]); L=[np.r_[P+np.c_[0*w,w],(P-np.c_[0*w,w])[::-1]],np.array([(.60,4.90),(.72,4.875),(.62,4.865)]),np.array([(.54,4.94),(.68,4.965),(.58,4.905)])]
    for i,o in enumerate(L): q=flip(plate(o,lambda x,y:surf(x,y)+.002,.012,.01,.006)); add('Wink_L' if i==0 else f'Wink_Lash{i}_L',q,ln_,one(q,'head'))
    P=arc([(.20,5.12),(.36,5.20),(.52,5.22),(.68,5.15)],30); w=np.interp(np.linspace(0,1,30),[0,.4,1],[.030,.034,.006]); q=flip(plate(np.r_[P+np.c_[0*w,w],(P-np.c_[0*w,w])[::-1]],lambda x,y:surf(x,y)+.006,.016,.010,.007)); add('Brow_L',q,G.material('Brow',SK['brow'],.42),one(q,'head'))
def void(G,add,SK,surf):
    """a face that is only darkness, two burning eyes and a thin grin"""
    a=G.material('Glow_Eye',(.95,.22,1.),.3,glow=1.3); b=G.material('Glow_Core',(1.,.78,1.),.3,glow=1.4); flip=lambda q:M(q.v,q.f if q.tm().volume>0 else q.f[:,::-1])
    for sg,s in((-1,'R'),(1,'L')): P=SLIT*[sg,1]; c=P.mean(0); q=flip(plate(P,lambda x,y:surf(x,y)+.015,.014,.02,.007)); add('Eye_'+s,q,a,one(q,'head')); q=flip(plate(c+(P-c)*.62,lambda x,y:surf(x,y)+.028,.012,.02,.007)); add('Eye_Core_'+s,q,b,one(q,'head'))
    q=flip(plate(GRIN,lambda x,y:surf(x,y)+.012,.012,.015,.007)); add('Teeth',q,G.material('Teeth',(.86,.78,1.),.3,glow=.5),one(q,'head'))
def skin(G,add,SK,m,old):
    if SK.get('void'): q=M(m.v,m.f); q=simp(q,30000); add('Head',q,G.material('Void',(.003,.001,.014),.9),one(q,'head')); nk=tube_neck(); u,t=soft_skin(nk,60,512,5,'Skin_Neck',1.2,.02,9000,.05); add('Neck',u,t,W(u,head=st(4.15,4.55,u.v[:,1]),chest=1-st(4.15,4.55,u.v[:,1])),u.uv); return
    v=m.v; x,y=v[:,0],v[:,1]; ax=np.abs(x)
    fill=np.where(v[:,2]>.05,1,0); g=np.minimum(np.where((x>0)&bool(SK.get('wink')),1.,poly(np.c_[ax,y],EYE)),poly(v[:,:2],MOUTH) if SK.get('mouth')!='line' else 1.); g=g*0+1. if SK.get('void') else g; hole,hd=cut(m,np.where(fill>0,g,1.)); 
    u,t=soft_skin(hd,SK['face'],2048,14,'Skin_Face',2.6,-.06,110000,.03); add('Head',u,t,one(u,'head'),u.uv)
    nk=tube_neck(); u,t=soft_skin(nk,60,512,5,'Skin_Neck',1.2,.02,9000,.05); add('Neck',u,t,W(u,head=st(4.15,4.55,u.v[:,1]),chest=1-st(4.15,4.55,u.v[:,1])),u.uv)
    if old is None: return
    v0=old.v; ax0=np.abs(v0[:,0]); er=np.hypot((v0[:,1]-4.985)/.34,(v0[:,2]+.495)/.30); sel=(er>1.05)&(er<1.6)&(ax0>.55); P=v0[sel]; A=lambda y,z:np.stack([np.ones_like(y),y,z,y*y,y*z,z*z],-1); k=np.linalg.lstsq(A(P[:,1],P[:,2]),np.abs(P[:,0]),rcond=None)[0]; sk=A(v0[:,1],v0[:,2])@k
    ear=cut(old,np.maximum((er-1.03)*.3,sk-.02-ax0))[0]
    for sg,s in((-1,'R'),(1,'L')): q=M(ear.v,ear.f[(ear.v[ear.f][:,:,0].mean(1)*sg)>0]).tidy(); q.smooth(3); u,t=soft_skin(q,60,512,7,'Skin_Ear_'+s,.4,-.2,12000,.05); add('Ear_'+s,u,t,one(u,'head'),u.uv)
