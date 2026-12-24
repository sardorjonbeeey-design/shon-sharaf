"""Boot: TripoSG shape, polished and cut into Upper, Sole, Studs, Laces and a crisp girih Star (a separate piece on each side)."""
from body2 import *
from kit import simp,cloth
def star(cx,cy,R1,r=.62,n=8,rot=np.pi/8*0): a=np.arange(2*n)*np.pi/n+np.pi/2; q=np.where(np.arange(2*n)%2==0,R1,R1*r); return np.stack([cx+q*np.cos(a),cy+q*np.sin(a)],1)
def build(raw,G,add,white=(222,229,246),accent=(158,188,240)):
    m=simp(raw.tidy(),160000); v=m.v; C=(.20,-.06); d=np.hypot(v[:,0]-C[0],v[:,1]-C[1]); side=np.abs(v[:,2])>.16
    out=(np.abs(v[:,2])>.24)&(v[:,1]>-.25); F=lambda a,b:np.stack([np.ones_like(a),a,b,a*a,a*b,b*b],-1)
    for g in(-1,1):   # erase the rough moulded star: the wall becomes a smooth surface again
        o=out&(v[:,2]*g>0); q=o&(d>.265)&(d<.40)&(v[:,1]<.12); k=np.linalg.lstsq(F(v[q,0],v[q,1]),v[q,2],rcond=None)[0]; t=st(.285,.235,d[o])[:,None][:,0]; v[o,2]=v[o,2]*(1-t)+t*(F(v[o,0],v[o,1])@k)
    m.v=v; m.smooth(25,.5,-.45,keep=~(out&(d<.33))); m.smooth(3); v=m.v; x,y,z=v.T
    lo,hi=y.min(),y.max(); H=hi-lo; f=(y-lo)/H; xs=[-.95,-.5,0,.4,.7,.95]; top=np.interp(x,xs,[.30,.262,.252,.275,.33,.385])
    up,sole=cut(m,top-f); y=sole.v[:,1]; f=(y-lo)/H; x=sole.v[:,0]; bot=np.interp(x,[-.95,-.6,-.2,.3,.95],[.145,.112,.112,.135,.145]); sole,studs=cut(sole,bot-f)
    p=up.v[:,:2]; L=[((-.065,.335),(.075,.205)),((-.215,.205),(-.062,.140)),((-.330,.118),(-.243,.045))]; g=np.min([line(p,np.array(l))[0] for l in L],0)-.046; laces,up=cut(up,g)
    B=[np.array([(a,.14),(a+.095,.14),(a+.215,-.20),(a+.12,-.20)]) for a in(-.02,.15)]; s1=np.where(np.abs(up.v[:,2])>.12,np.minimum(*[poly(up.v[:,:2],b) for b in B]),1.); st_=cut(up,s1)[0]; r=np.hypot(st_.v[:,0]-C[0],st_.v[:,1]-C[1]); a=np.arctan2(st_.v[:,1]-C[1],st_.v[:,0]-C[0]); n=st_.n; hgt=.010+0*r+.010*np.abs(np.cos(a*4+np.pi*.0))*np.clip(r/.1,0,1)*0; st_=shell(M(st_.v+n*hgt[:,None],st_.f),.004); st_.v=st_.v
    w,ac=[tuple((np.array(c)/255)**2.2) for c in(white,accent)]
    def put(q):
        t=np.radians(-9); q=q.copy(); X=np.stack([q.v[:,2]*1.42,(q.v[:,1]-lo)*.83,-q.v[:,0]*.745],1); c,s=np.cos(t),np.sin(t); X=np.stack([X[:,0]*c+X[:,2]*s,X[:,1],-X[:,0]*s+X[:,2]*c],1); q.v=X+[R['ank'][0]-.02,0,.19]
        if q.tm().volume<0: q.f=q.f[:,::-1]
        return q
    for nm,q,col,ro,n in(('Boot_Upper',up,white,.42,90000),('Boot_Sole',sole,(214,223,244),.5,20000),('Boot_Studs',studs,(176,200,242),.35,20000),('Boot_Laces',laces,(236,241,252),.6,26000),('Boot_Bars',st_,accent,.3,9000)):
        q=put(q)
        if nm=='Boot_Upper':
            u,mt=cloth(q,2048,col,G,nm,rough=ro,tris=n); uv=u.uv
        else: u=simp(q,n); mt=G.material(nm,tuple((np.array(col)/255)**2.2),ro); uv=None
        for s in'RL':
            k=u if s=='R' else mirror(u); add(f'{nm}_{s}',k,mt,W(k,**{'boot'+s:1.}),uv)
