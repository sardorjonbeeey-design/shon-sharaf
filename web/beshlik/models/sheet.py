"""Hair taken from the turnaround sheet: a body turned from the front and side outlines, painted by the four views,
plus thin fins that carry the exact outline of the tongues."""
from body2 import *
from PIL import Image as PI
from scipy import ndimage as nd
import hero2 as H
nz=lambda a:np.asarray(a)/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
s_=.0101                                                                  # model units per sheet pixel (from the distance between the eyes)
# column of the middle of the head and row of height 4.95 in every view; f = column of the front of the face in the side views
AL=dict(water=dict(c=203.4,row=329.,cols=[(35,340),(350,640),(645,930),(935,1200)]),fire=dict(c=185.2,row=319.3,cols=[(30,340),(350,625),(630,910),(912,1200)]),shadow=dict(c=184.6,row=336.,cols=[(30,345),(355,630),(635,920),(922,1230)]))
sm=lambda a,r:nd.gaussian_filter(a.astype('f8'),r)
class Sheet:
    def __init__(o,K,face,bottom=4.28,zf=.62,**mat):
        o.mat=mat
        A=AL[K]; im=np.asarray(PI.open(f'../art/turn/{K}.jpg').convert('RGB')).astype('f8'); o.row=A['row']; r0=60; r1=int(A['row']+(4.95-bottom)/s_)+1; o.r0=r0; o.V=[]
        for i,(a,b) in enumerate(A['cols']):
            c=im[r0:r1,a:b]; bg=np.median(np.r_[c[:8].reshape(-1,3),c[:,:4].reshape(-1,3)],0); sat=c.max(2)-c.min(2); m=((np.abs(c-bg).sum(2)>70)&(sat>34)|(c.sum(2)<330)) if K!='water' else (sat>14)|(c.min(2)>bg.max()+12)|(c.sum(2)<330); m=nd.binary_closing(m,iterations=2); L,n=nd.label(m); z=nd.sum(m,L,range(1,n+1)); m=nd.binary_fill_holes(L==1+int(np.argmax(z)))
            x=np.where(m.any(0))[0]; low=np.where(m[int(A['row']-r0-5):int(A['row']-r0+45)].any(0))[0]
            if i==0: org=A['c']-a; sg=1
            elif i==2: org=(np.where(m[-3:].any(0))[0].mean() if m[-3:].any() else x.mean()); sg=-1
            elif i==1: org=low.min()+zf/s_; sg=-1                         # z = 0 lies here; picture right = back
            else: org=low.max()-zf/s_; sg=1
            Y,X=np.mgrid[:c.shape[0],:c.shape[1]]; h=(X-org)*s_*sg; y=4.95+(A['row']-r0-Y)*s_; ok=nd.binary_erosion(m,iterations=2)&~face(i,h,y); j=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); col=c[j[0],j[1]]
            o.V.append(dict(ok=sm(~face(i,h,y),2.5),m=m,org=org,sg=sg,col=np.stack([nd.zoom(col[...,k],3,order=3) for k in range(3)],-1).clip(0,255),d=nd.distance_transform_edt(m)-nd.distance_transform_edt(~m)))
        for v in o.V: b=np.stack([sm(v['col'][...,k],4) for k in range(3)],-1); v['col']=(v['col']+.45*(v['col']-b)).clip(0,255)          # crisper lines after enlarging
        w=max(v['col'].shape[1] for v in o.V); h=o.V[0]['col'].shape[0]; o.W,o.Hh=w,h; o.atlas=np.concatenate([np.pad(v['col'],((0,0),(0,w-v['col'].shape[1]),(0,0)),mode='edge') for v in o.V],1)
    def px(o,i,h,y): v=o.V[i]; return v['org']+h*v['sg']/s_,o.row-o.r0-(y-4.95)/s_
    def color(o,i,h,y): x,r=o.px(i,h,y); return np.stack([nd.map_coordinates(o.V[i]['col'][...,k],[r*3+1,x*3+1],order=1,mode='nearest') for k in range(3)],1)
    def uv(o,i,h,y): x,r=o.px(i,h,y); return np.stack([(i*o.W+np.clip(x*3+1,1,o.V[i]['col'].shape[1]-2))/(4*o.W),np.clip((r*3+1)/o.Hh,.002,.998)],1)
    def seen(o,i,h,y): x,r=o.px(i,h,y); return nd.map_coordinates(o.V[i]['ok'],[r,x],order=1,mode='nearest').clip(0,1)**2+1e-3
    def dist(o,i,h,y): x,r=o.px(i,h,y); return nd.map_coordinates(sm(o.V[i]['d'],.7),[r,x],order=1,mode='nearest')*s_
    def body(o,i,R=30):
        """the outline without its tongues: left and right edge of every row"""
        m=o.V[i]['m']; p=np.pad(m,R+4); yy,xx=np.mgrid[-R:R+1,-R:R+1]; d1=nd.distance_transform_edt(p)>R; b=nd.distance_transform_edt(~d1)<=R; b=b[R+4:-R-4,R+4:-R-4]; return b
def turned(sh,push,face_low=(5.30,5.62),R=(30,30),n=165,na=215,shift=0.):
    """solid body from the front outline (width) and the side outline (depth)"""
    F,Sd=sh.body(0,R[0]),sh.body(1,R[1]); rows=np.where(F.any(1)&Sd.any(1))[0]; y=4.95+(sh.row-sh.r0-rows)*s_; e=lambda b,i,v:np.array([(lambda x:(x.min(),x.max()))(np.where(b[r])[0]) for r in rows])
    a=e(F,0,0); w=(a[:,1]-a[:,0])*s_/2; cx=((a[:,1]+a[:,0])/2-sh.V[0]['org'])*s_*shift; b=(e(Sd,1,0)-sh.V[1]['org'])*s_*sh.V[1]['sg']; zf,zb=b.max(1),b.min(1); w,zf,zb,cx=[nd.gaussian_filter1d(q,3) for q in(w,zf,zb,cx)]
    top,bot=y[0]+.02,y[-1]-.02; t=np.linspace(0,1,n); yy=bot+(top-bot)*(.5-.5*np.cos(np.pi*t)); o=np.argsort(y); f=lambda q:np.interp(yy,y[o],q[o]); w,zf,zb,cx=f(w),f(zf),f(zb),f(cx); cap=np.sqrt(np.clip(1-np.clip(1-np.minimum(yy-bot,top-yy)/.16,0,1)**2,0,1))
    zf=zf-push*st(face_low[1],face_low[0],yy); zc=np.minimum(-.18,(zf+zb)/2); w=w*cap; zf=zc+(zf-zc)*cap; zb=zc+(zb-zc)*cap; ang=np.linspace(0,2*np.pi,na,endpoint=False); c,s=np.cos(ang),np.sin(ang); p=.88; c,s=np.sign(c)*np.abs(c)**p,np.sign(s)*np.abs(s)**p
    v=np.stack([cx[:,None]+w[:,None]*c,np.repeat(yy[:,None],na,1),zc[:,None]+np.where(s>0,(zf-zc)[:,None]*s,(zc-zb)[:,None]*s)],-1).reshape(-1,3); i=np.arange(n*na).reshape(n,na); j=np.roll(i,-1,1); q=np.concatenate([np.stack([i[:-1],i[1:],j[:-1]],-1).reshape(-1,3),np.stack([j[:-1],i[1:],j[1:]],-1).reshape(-1,3)]); m=M(v,q)
    if m.tm().volume<0: m.f=m.f[:,::-1]
    return m
def paint4(sh,p,n):
    W_=np.stack([np.clip(n[:,2],0,1),np.clip(n[:,0],0,1),np.clip(-n[:,2],0,1),np.clip(-n[:,0],0,1)],1)**4+1e-6; W_*=np.stack([sh.seen(0,p[:,0],p[:,1]),sh.seen(1,p[:,2],p[:,1]),sh.seen(2,p[:,0],p[:,1]),sh.seen(3,p[:,2],p[:,1])],1); W_/=W_.sum(1,keepdims=True); C=[sh.color(0,p[:,0],p[:,1]),sh.color(1,p[:,2],p[:,1]),sh.color(2,p[:,0],p[:,1]),sh.color(3,p[:,2],p[:,1])]; return sum(c*W_[:,k:k+1] for k,c in enumerate(C))
def fin(sh,i,back_view,place,keep,th=.13,e=.24,step=.022,soft=False,lo=4.2):
    """thin body with the outline of view i. place(h,y,t) -> point in space (t = across), keep(h,y) = which part"""
    h=np.arange(-1.75,1.75,step); y=np.arange(lo,7.05,step); k=np.arange(len(h)*len(y)).reshape(len(h),len(y)); g=np.stack(np.meshgrid(h,y,indexing='ij'),-1).reshape(-1,2); f=np.concatenate([np.stack([k[:-1,:-1],k[1:,:-1],k[1:,1:]],-1).reshape(-1,3),np.stack([k[:-1,:-1],k[1:,1:],k[:-1,1:]],-1).reshape(-1,3)])
    m=H.cut(M(np.c_[g,0*g[:,:1]],f),np.maximum(-sh.dist(i,g[:,0],g[:,1])+.012,keep(g[:,0],g[:,1])))[0]; a,b=m.v[:,0],m.v[:,1]; d=np.clip(sh.dist(i,a,b),0,e)/e; t=th*(d**.85 if soft else np.sqrt(np.clip(1-(1-d)**2,0,1))); nn=len(a)
    E=np.concatenate([m.f[:,[0,1]],m.f[:,[1,2]],m.f[:,[2,0]]]); _,ix,c=np.unique(np.sort(E,1),axis=0,return_index=True,return_counts=True); rim=np.zeros(nn,bool); rim[E[ix[c==1]].ravel()]=True; t[rim]=0; to=np.where(rim,np.arange(nn),np.arange(nn)+nn); r=M(np.r_[place(a,b,t),place(a,b,-t)],np.concatenate([m.f,to[m.f[:,::-1]]])); r.uv=np.tile(sh.uv(i,a,b),(2,1))
    used=np.unique(r.f); q=np.zeros(len(r.v),int); q[used]=np.arange(len(used)); uv=r.uv[used]; r=M(r.v[used],q[r.f]); r.uv=uv
    if r.tm().volume<0: r.f=r.f[:,::-1]
    return r
def flame_hair(G,add,sh,name,mat,push,look=lambda c:c,cutter=None,after=None,shape=None,shift=0.,rise=None,thick=1.,fs=1.08,inside=.07,turns=(20,-20,50,-50,78,-78),lines=3,bump=.05,R=(30,30),spread=(-.10,-.50),wide=(5.30,5.62)):
    import elements as E
    m=turned(sh,push,wide,R,shift=shift); m.smooth(4); m=shape(m) if shape else m; c=paint4(sh,m.v,m.n); l=(c@[.3,.6,.1])/255; l=l-l.mean(); m.v=m.v+m.n*(bump*np.clip(l*2.2,-1,1)+(rise(c) if rise else 0))[:,None]; m.smooth(lines)
    if cutter: m=H.cut(m,cutter(m.v))[0]
    if after: after(m)
    u=unwrap(m); im=paint(u,2048,lambda p,n,z:look(paint4(sh,p,n))); add(name+'_Base',u,G.material(mat,tex=G.image(im),**sh.mat),E.one(u,'head'),u.uv)
    at=G.image(PI.fromarray(look(sh.atlas.reshape(-1,3)).reshape(sh.atlas.shape).clip(0,255).astype('u1'))); mt=G.material(mat+'_Fins',tex=at,**sh.mat)
    B=sh.body(0,R[0]); D=nd.distance_transform_edt(B); f0=lambda h,y:(lambda x,r:nd.map_coordinates(D,[r,x],order=1,mode='nearest')*s_-inside)(*sh.px(0,h,y))
    q=fin(sh,0,2,lambda x,y,t:np.stack([x*fs,5.1+(y-5.1)*fs,spread[0]+spread[1]*np.abs(x)**1.5+t*.95*thick],1),f0,soft=True,e=.20); add(name+'_Front',q,mt,E.one(q,'head'),q.uv)
    tongues(sh,G,add,name,m,mt,turns=turns); return m
def tongues(sh,G,add,name,m,mt,scale=1.,turns=(20,-20,50,-50,78,-78),zc=-.18):
    """every tongue of the side outline as its own blade, standing on the body m in several directions"""
    import elements as E
    v=sh.V[1]; B=sh.body(1); T=v['m']&~B; L,n=nd.label(T); far=nd.distance_transform_edt(~B); D=nz((m.v-[0,0,zc])*[1,0,1]); O={}; g=np.random.default_rng(3); c=0
    for t in range(1,n+1):
        k=L==t
        if k.sum()<60: continue
        r,x=np.where(k&(far<2.5)); 
        if not len(r): continue
        h0,y0=(x.mean()-v['org'])*s_*v['sg'],4.95-(r.mean()+sh.r0-sh.row)*s_
        if h0>.15 and y0<5.6: continue
        near=nd.distance_transform_edt(~k,return_distances=True); W_=(near<=9)&v['m']; dk=nd.gaussian_filter((nd.distance_transform_edt(W_)-nd.distance_transform_edt(~W_)).astype('f8'),.7)
        def own(h,y,dk=dk): a,b=sh.px(1,h,y); return -nd.map_coordinates(dk,[b,a],order=1,mode='nearest')*s_
        q=fin(sh,1,3,lambda z,y,t:np.stack([t,y,z],1),own,th=.150,e=.17,step=.020,soft=True)
        if len(q.f)<20: continue
        top=h0>-.45; A=(0,) if top else turns
        for j,a in enumerate(A):
            a=np.radians(a+(0 if a==0 else g.uniform(-7,7))); dy=0 if top else g.uniform(-.14,.14); f=(1 if j==0 and a==0 else g.uniform(.82,1.0))*scale; d=np.array([-np.sin(a),0,-np.cos(a)])*(1 if h0<=0 or not top else 1); yy=float(np.clip(y0+dy,m.v[:,1].min()+.08,m.v[:,1].max()-.08))
            if top: p=np.array([-np.sin(a)*(.18+abs(h0-zc)*.9),yy,zc-(np.cos(a))*(zc-h0)]); w=m.v[np.argmin(np.hypot(m.v[:,0]-p[0],m.v[:,2]-p[2])+9*(m.v[:,1]<5.5))]; p=np.array([0,y0,h0])
            else: k_=np.abs(m.v[:,1]-yy)<.05; k_=np.where(k_)[0]; w=m.v[k_[np.argmax(D[k_]@d)]]; p=w-d*.05
            z=M((q.v[:,2]-h0)[:,None]*-d*f+(q.v[:,1]-y0)[:,None]*[0,f,0]+q.v[:,:1]*np.cross(d,[0,1,0])+p,q.f.copy()); z.uv=q.uv
            if z.tm().volume<0: z.f=z.f[:,::-1]
            O.setdefault('Top' if top else 'Back' if abs(np.degrees(a))<40 else 'Side_L' if a<0 else 'Side_R',[]).append(z)
    for k,l in O.items(): q=E.bundle(l); add(f'{name}_{k}',q,mt,E.one(q,'head'),q.uv)
