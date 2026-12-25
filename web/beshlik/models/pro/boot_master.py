"""ONE boot for every hero: built once from formulas (no drawing on it), every piece separate.
pieces() -> {name: (V, N, T, ao)} for the right boot. Units = canvas px (1 px = 1 cm). x across, y back (toe at y = 0, heel at 134), z up, sole on 0. The ankle goes in at (0, 95).
fit(leg, box) -> scale and place for one hero. Used by hero_split.py."""
import numpy as np,os,pickle,sys; from scipy import ndimage as nd; from skimage.measure import marching_cubes
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import sheet_hull as SH
R=.8; X=np.arange(-46,46.1,R); Y=np.arange(-8,143,R); Z=np.arange(-4,100,R); ANK=(0.,95.); HERE=os.path.dirname(os.path.abspath(__file__))
x,y,z=np.meshgrid(X,Y,Z,indexing='ij',sparse=True); st=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def curve(p,v): from scipy.interpolate import PchipInterpolator as P; a=np.array(p,'f8'); return P(a[:,0],a[:,1],extrapolate=False)(np.clip(v,a[0,0],a[-1,0]))
def half(t,o=0.): # half width of the sole seen from above
    t=np.asarray(t,'f8'); w=curve([(0,37),(36,37),(76,31),(108,32.5),(134,32.5)],t); r=np.clip((36-t)/36,0,1); q=np.clip((t-108)/26,0,1); return w*(1-r**2.35)**(1/2.35)*(1-q**2.5)**(1/2.5)
TOP=[(0,24),(2,33),(6,39),(14,44.5),(26,48),(38,52),(48,58),(58,65),(68,69),(76,69),(88,62),(102,60),(116,63),(126,62),(131,50),(134,24)]
smin=lambda a,b,k:-np.log(np.exp(-a/k)+np.exp(-b/k))*k
smax=lambda a,b,k:-smin(-a,-b,k)
def seg(p,a,b): a,b=np.array(a,'f8'),np.array(b,'f8'); d=b-a; t=np.clip(sum((p[i]-a[i])*d[i] for i in range(len(a)))/(d@d),0,1); return np.sqrt(sum((p[i]-a[i]-t*d[i])**2 for i in range(len(a))))
def line(p,pts): return np.min([seg(p,a,b) for a,b in zip(pts[:-1],pts[1:])],0)
def bez(pts,n=14): t=np.linspace(0,1,n)[:,None]; a,b,c=[np.array(q,'f8') for q in pts]; return a*(1-t)**2+2*b*t*(1-t)+c*t*t
def volumes():
    P=np.maximum(half(y),.01); H=curve(TOP,y); D={}; full=lambda f:np.broadcast_to(f,(len(X),len(Y),len(Z)))
    from matplotlib.path import Path; a=np.linspace(0,np.pi,240); t=67-67*np.cos(a); w=half(t); c=np.r_[np.c_[w,t],np.c_[-w,t][-2:0:-1]]; G=np.stack(np.meshgrid(X,Y,indexing='ij'),-1).reshape(-1,2); q=np.roll(c,-1,0); best=np.full(len(G),1e9)
    for u,v in zip(c,q): e_=v-u; k=np.clip(((G-u)@e_)/(e_@e_+1e-9),0,1); best=np.minimum(best,np.hypot(*(G-u-k[:,None]*e_).T))
    p2=np.where(Path(c).contains_points(G),best,-best).reshape(len(X),len(Y))[:,:,None]
    # sole: a band with round edges
    a=np.minimum(p2,7.-np.abs(z-19.)); q0,q1=np.maximum(3.5-p2,0),np.maximum(3.5-(7.2-np.abs(z-19.2)),0); D['Sole']=np.where((q0>0)|(q1>0),3.5-np.sqrt(q0**2+q1**2),a)
    # upper: domed over the toes, side outline from TOP
    h=np.clip((z-20)/np.maximum(H-20,1),0,None); e=2.5+1.3*st(y,70,105); r=((np.abs(x)/np.maximum(P-1.6,.5))**e+h**e)**(1/e); size=np.minimum(np.maximum(P,1),np.maximum(H-20,1)); up=(1-r)*np.clip(size,4,30); up=np.minimum(np.minimum(up,z-16),p2-1.2)
    # opening for the ankle and padded collar round it
    ell=lambda rx,ry:np.sqrt((x/rx)**2+((y-ANK[1])/ry)**2); hole=(1-ell(21.,23.))*21; body=np.where(z>34,np.minimum(up,-smin(hole,z-34.,1.)),up); th=np.arctan2(y-ANK[1],x*23/27.)
    zc=62.5+4.5*np.sin(th)**2*np.where(y>ANK[1],1.25,.9); ring=np.sqrt((ell(26.,24.)-1)**2*25**2+((z-zc)*.86)**2); D['Collar']=np.where(y>70+0*x,6.7-ring,np.minimum(6.7-ring,(y-66)))
    lip=line((y,z),bez([(74,52),(100,38),(133,54)])); body=body-1.1*np.exp(-(lip/1.1)**2) # seam under the collar
    ax=np.abs(x); cap=line((y,z),bez([(56,24),(50,44),(30,51)])); toe=np.abs(y-(33+ax*.22))*1.; m=st(ax,14,20); body=body-.9*(np.exp(-(cap/1.)**2)*m)
    cnt=line((y,z),bez([(99,24),(103,44),(124,52)])); body=body-.9*np.exp(-(cnt/1.)**2)
    # raised eyestay that carries the laces
    c=np.minimum(np.minimum(23+(y-40)*.10-ax,y-31),82-y); ins=np.minimum(np.minimum(11.5-ax,y-37),90-y); body=body+1.5*st(c,-.8,1.2)*(z>40)-3.2*st(ins,-1.,1.8)*(z>40); D['Upper']=body
    # tongue: a thick pillow leaning back
    a0,b0=np.array([48.,51.]),np.array([76.,89.]); d=(b0-a0)/np.linalg.norm(b0-a0); L=np.linalg.norm(b0-a0); u=(y-a0[0])*d[0]+(z-a0[1])*d[1]; v=-(y-a0[0])*d[1]+(z-a0[1])*d[0]; w=curve([(-10,10),(8,12.),(26,15.5),(L,18)],u); q=[np.maximum(ax-(w-5.),0),np.maximum(np.abs(u-L/2)-(L/2-1),0),np.maximum(np.abs(v+.018*x*x*.6)-1.,0)]; D['Tongue']=5.2-np.sqrt(q[0]**2+q[1]**2+q[2]**2)
    # laces lie on what is under them
    base=np.maximum(D['Upper'],D['Tongue'])>0; zs=np.where(base.any(2),Z[len(Z)-1-np.argmax(base[:,:,::-1],2)],0.); zs=nd.gaussian_filter(zs,(1.6,1.2)); at=lambda a,b:nd.map_coordinates(zs,[(np.asarray(a)-X[0])/R,(np.asarray(b)-Y[0])/R],order=1); lace=np.full(D['Upper'].shape,-9.)
    for t,w_,r_ in((38.,17.5,2.8),(45.5,18.5,2.9),(53.,19.5,3.),(60.5,23.,3.6)):
        s=np.linspace(-1,1,15); px=s*w_; py=t+3.6*np.abs(s)**1.6; pz=at(px,py)+1.3; pz=np.maximum(pz,nd.gaussian_filter1d(pz,1.2,mode='nearest')); pz[[0,-1]]-=2.6; pz[[1,-2]]-=.3
        for i in range(14):
            lo,hi=(np.minimum(px[i],px[i+1])-7,np.maximum(px[i],px[i+1])+7); ix=slice(*np.searchsorted(X,(lo,hi))); iy=slice(*np.searchsorted(Y,(min(py[i],py[i+1])-7,max(py[i],py[i+1])+7))); iz=slice(*np.searchsorted(Z,(min(pz[i],pz[i+1])-7,max(pz[i],pz[i+1])+7))); lace[ix,iy,iz]=np.maximum(lace[ix,iy,iz],r_-seg((x[ix],y[:,iy],z[:,:,iz]*1.0),(px[i],py[i],pz[i]),(px[i+1],py[i+1],pz[i+1])))
    D['Laces']=lace
    # one wide panel on each side, our own shape: a leaning pale block
    def poly(pts):
        pts=np.array(pts,'f8'); f=np.full(np.broadcast_shapes(y.shape,z.shape),1e9)
        for a,b in zip(pts,np.roll(pts,-1,0)): n=np.array([-(b-a)[1],(b-a)[0]]); n/=np.linalg.norm(n); f=np.minimum(f,(y-a[0])*n[0]+(z-a[1])*n[1])
        return f
    g=poly([(64,30),(86,30),(76,51),(56,51)]); D['Panel']=np.minimum(np.minimum(body+1.,g),ax-15)
    s=np.full(D['Upper'].shape,-9.)
    for cx,cy in((-13,12),(13,12),(-27,31),(27,31),(-25,54),(25,54),(0,38),(-20,101),(20,101),(-17,122),(17,122)): rr=5.6+z*.14; s=np.maximum(s,np.minimum(rr-np.sqrt((x-cx)**2+(y-cy)**2),np.minimum(z+.0,15-z)))
    D['Studs']=s; return {k:np.array(full(v)) for k,v in D.items()}
def pieces(cache=os.path.join(HERE,'boot_master.pkl')):
    if cache and os.path.exists(cache) and os.path.getmtime(cache)>os.path.getmtime(__file__): return pickle.load(open(cache,'rb'))
    D=volumes(); solid=nd.gaussian_filter(np.max([np.clip(v,-1,1) for v in D.values()],0)*.5+.5,2.6/R); wide=nd.gaussian_filter(solid,5/R); O={}
    for k,f in D.items():
        f=nd.gaussian_filter(np.pad(np.clip(f,-5,5),2,constant_values=-5.),.75); V,T,_,_=marching_cubes(f,0.); T=T[:,[0,2,1]] if False else T; V=(V-2)*R+[X[0],Y[0],Z[0]]; n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
        if (V[T].mean(1)*n).sum()<0: T=T[:,::-1]
        T=T.astype('i8'); V=SH.smooth(V,T,4 if k!='Studs' else 2); N=SH.normals(V,T); s=lambda G,o:nd.map_coordinates(G,((V+N*o-[X[0],Y[0],Z[0]])/R).T,order=1,mode='nearest'); ao=np.clip(1.12-1.35*np.clip(s(solid,2.6)-.12,0,1)-.55*np.clip(s(wide,5.)-.22,0,1),0,1); O[k]=(V,N,T,ao); print('BOOT',k,len(T),np.round(V.min(0)),np.round(V.max(0)))
    if cache: pickle.dump(O,open(cache,'wb'))
    return O
def fit(leg,boot):
    """leg, boot = points of one hero's right leg and old boot. -> scale, ankle place, squeezed leg (it has to fit into the opening)"""
    L_=np.ptp(boot[:,1]); s=L_/136.; a=leg[(leg[:,2]>62*s)&(leg[:,2]<92*s)]; c=np.array([(a[:,0].min()+a[:,0].max())/2,boot[:,1].max()-39*s-1]); q=leg.copy(); t=st(-leg[:,2],-118*s,-84*s); o=(a[:,1].min()+a[:,1].max())/2
    kx=min(1,19.*s/(np.ptp(a[:,0])/2)); ky=min(1,19.*s/(np.ptp(a[:,1])/2)); q[:,0]=c[0]+(leg[:,0]-c[0])*(1+(kx-1)*t); q[:,1]=(o+(leg[:,1]-o)*(1+(ky-1)*t))+(c[1]+1.5*s-o)*t; return s,c,q
def place(V,N,s,c,deg=9.):
    a=np.radians(deg); f=lambda p:np.stack([p[:,0]*np.cos(a)+p[:,1]*np.sin(a),-p[:,0]*np.sin(a)+p[:,1]*np.cos(a),p[:,2]],1); q=f(V-[ANK[0],ANK[1],0])*s; return q+[c[0],c[1],0],f(N)
COL=dict(Upper=(236,240,250),Sole=(226,232,247),Studs=(150,176,222),Collar=(240,243,252),Tongue=(233,237,249),Laces=(250,251,255),Panel=(176,196,236))
if __name__=='__main__': pieces()
