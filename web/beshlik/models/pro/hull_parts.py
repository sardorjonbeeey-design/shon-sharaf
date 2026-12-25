"""Sheet -> solids: every body part is a volume that has the sheet's front AND side outline. No Blender here.
build(k) -> list of (name, group, V (canvas px: x, y back, z up), N, T) and the painted atlases per group."""
import numpy as np,sys,os,pickle; from scipy import ndimage as nd; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import canon as C, sheet_hull as SH; from canon import W,H,CX,GR,K
G1=nd.gaussian_filter1d
big=lambda m:(lambda l,n:l==1+int(np.argmax(nd.sum(m,l,range(1,n+1)))) if n else m)(*nd.label(m))
fill=lambda m,r=3:nd.binary_fill_holes(nd.binary_closing(np.pad(m,r+1),iterations=r)[r+1:-r-1,r+1:-r-1])
# face: rows top, chin, widest row, half widths at top / widest / chin, roundness; hair e = how slim the tips are
HERO=dict(ice=dict(face=(272,379,325,50,68,26),hair=1.6),fire=dict(face=(258,373,318,56,72,26),hair=1.35),
 lightning=dict(face=(258,392,322,66,84,30),hair=1.7),water=dict(face=(262,398,325,60,76,24),hair=1.35),wind=dict(face=(260,390,322,54,70,22),hair=1.3),sand=dict(face=(258,398,330,82,90,32),hair=1.9),shadow=dict(face=(268,394,338,34,78,34),hair=1.35),tree=dict(face=(262,388,322,64,78,26),hair=1.8),
 stone=dict(face=(338,399,362,33,37,17),hair=2.4),iron=dict(face=None,hair=5.))
def neck(z,s,i=0): # the neck goes straight down into the collar
    if s.k=='ice': l,r=[(CX-23,CX+30),(CX-6,CX+33)][i]; z=z.copy(); z[364:s.col+12]|=(np.arange(W)>=l)&(np.arange(W)<=r); return z
    if s.k in('stone','wind','iron'): return z
    a=[p for p in range(s.col-30,s.col-7) if z[p].any()]; w=[min(runs(z[p]),key=lambda q:abs((q[0]+q[1])/2-CX-6)) for p in a]; q=int(np.argmin([r-l+99*(r-l<16) for l,r in w])); l,r=w[q]; r-=1; z=z.copy(); z[a[q]:s.col+12]|=(np.arange(W)>=l)&(np.arange(W)<=r); return z
def runs(r): d=np.flatnonzero(np.diff(np.r_[0,r.astype(int),0])); return list(zip(d[::2],d[1::2]))
class Hero:
    def __init__(s,k):
        a,V=C.load(k); R=[C.rows(a,m) for m in V]; s.k=k; s.v=[]; s.m=[]; bot=[r[1] for r in R]; hem=float(np.median([r[3] for r in R])); s.im=[]
        for i,(m,r) in enumerate(zip(V,R)):
            bl,wh=C.classes(a); b=bl&m; q=np.arange(int(hem)-45,int(hem)-8); e=np.array([np.flatnonzero(m[p])[[0,-1]] for p in q],'f8') if i in(1,3) else None
            if i in(0,2): f=np.flatnonzero(m[bot[i]-30:bot[i]-6].any(0)); c=(f[0]+f[-1])/2
            else: c=np.median(e.mean(1))
            dy=GR-bot[i]; P,X=np.mgrid[0:H,0:W]; g=lambda z,o=1:nd.map_coordinates(z.astype('f4'),[P-dy,X-CX+c],order=o,mode='nearest'); s.im.append((a,c,dy)); s.v.append(np.stack([g(a[...,j]) for j in range(3)],-1)); s.m.append(g(m)>.5)
        s.cl=[C.classes(v) for v in s.v]; s.hem=int(round(hem+GR-np.median(bot))); s.col=int(round(np.median([r[2]-b for r,b in zip(R,bot)])+GR)); s.top=int(min(np.flatnonzero(m.any(1))[0] for m in s.m)); s.p=HERO[k]; s.measure(); s.ff=None
    def measure(s):
        F,Sd=s.m[0],s.m[1]; bl,wh=s.cl[0]; hm=s.hem
        # torso half width: middle run where a gap to the arms exists
        tw=np.full(H,np.nan)
        for p in range(s.col,hm+1):
            r=[q for q in runs(F[p]) if q[0]<=CX<q[1]]
            if r and len(runs(F[p]))>=3: tw[p]=min(CX-r[0][0],r[0][1]-CX)
        ok=np.flatnonzero(np.isfinite(tw)); s.arm=int(ok[0]) if len(ok) else s.col+80; s.tw=np.interp(np.arange(H),ok,tw[ok]); s.tw[hm-4:]=s.tw[hm-5]; s.tw[s.arm:hm+20]=G1(nd.median_filter(s.tw,7),3)[s.arm:hm+20]; s.tw=np.minimum(s.tw,s.tw[hm]*1.08) if s.k in('ice','fire') else s.tw; s.tw[:s.arm]=s.tw[s.arm]
        # shorts
        z=(wh|bl)&F; z[:hm+1]=0; z[hm+150:]=0; z&=np.abs(np.arange(W)-CX)[None]<s.tw[hm]+22; z=big(fill(z,4)); z=nd.binary_opening(z,iterations=2); s.shorts=z; s.sb=int(np.flatnonzero(z.sum(1)>12)[-1])
        # boots: white from the ground up
        bt=[]
        for sd in(-1,1):
            q=F.copy(); q[:, CX:]&=sd>0; q[:, :CX]&=sd<0
            for p in range(GR-25,s.sb+20,-1):
                r=q[p]
                if r.any() and (wh[p]&r).sum()/r.sum()<.45: break
            bt.append(p)
        s.bt=int(np.mean(bt))
        # side arm
        def side(i): b1,w1=s.cl[i]; a=s.m[i]&~b1&~w1; a[:s.arm-25]=0; a[s.sb+4:]=0; return big(nd.binary_opening(fill(a,3),iterations=2))
        a=side(1); s.arm_side3=side(3); r=np.flatnonzero(a.sum(1)>6); s.arm_side=a; s.a0,s.a1=int(r[0]),int(r[-1])
        print(s.k,'col',s.col,'armpit',s.arm,'hem',hm,'shorts',s.sb,'boot',s.bt,'arm side',s.a0,s.a1,'tw',round(s.tw[s.arm]),round(s.tw[hm]))
def ext(m,p): r=np.flatnonzero(m[p]); return (r[0],r[-1]) if len(r) else (np.nan,np.nan)
def table(m,ps): e=np.array([ext(m,p) for p in ps],'f8'); ok=np.isfinite(e[:,0]); return np.stack([np.interp(ps,np.array(ps)[ok],e[ok,j]) for j in(0,1)],1)
def band(ps,lo,hi): m=np.zeros((H,W),bool); X=np.arange(W); [m.__setitem__(p,(X>=a)&(X<=b)) for p,a,b in zip(ps,lo,hi)]; return m
def solid(F,Sd,e,cap,it=12,blur=.7,also=None,lvl=0.):
    A=np.any(F,1)&np.any(Sd,1); p=np.flatnonzero(A); p0,p1=p[0],p[-1]+1; x=np.flatnonzero(F.any(0)); y=np.flatnonzero(Sd.any(0)); x0,x1,y0,y1=x[0]-2,x[-1]+3,y[0]-2,y[-1]+3; f=SH.field(F[p0:p1,x0:x1],Sd[p0:p1,y0:y1],cap,e)
    if also is not None:
        for (F2,S2,e2,c2) in also: f=np.maximum(f,SH.field(F2[p0:p1,x0:x1],S2[p0:p1,y0:y1],c2,e2))
    f=nd.gaussian_filter(np.pad(np.clip(f,-6,6),3,constant_values=-6.),blur); V,T=SH.mesh(f,lvl); V=np.stack([V[:,1]-3+x0-CX,V[:,2]-3+y0-CX,GR-(V[:,0]-3+p0)],1); n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
    if (V[T].mean(1)*n).sum()<0: T=T[:,::-1]
    V=SH.smooth(V,T,it); return V,SH.normals(V,T),T
def lastshape(V,N,T):
    """round toe and heel seen from above, like the top drawing; front and side outlines stay"""
    V=V.copy(); y0,y1=V[:,1].min(),V[:,1].max(); L=y1-y0; b=V[V[:,2]<V[:,2].min()+14]; x0,x1=b[:,0].min(),b[:,0].max(); c,w=(x0+x1)/2,(x1-x0)/2
    for y_,l,sg,cx,ww in((y0,.40*L,1,c-.04*w,w*1.01),(y1,.26*L,-1,c+.16*w,w*1.10)):
        r=np.clip(np.abs(V[:,0]-cx)/ww,0,1); s=l*(1-(1-r**2.25)**(1/2.25)); d=(V[:,1]-y_)*sg; R=2.1*l; q=d<R; V[q,1]=y_+sg*(s[q]+d[q]*(1-s[q]/R))
    V=SH.smooth(V,T,5); return V,SH.normals(V,T),T
def rowsm(a,b): return ((np.arange(H)>=a)&(np.arange(H)<=b))[:,None]
XX=(np.arange(W)-CX)[None]; PP=np.arange(H)[:,None]
def sm2(e,a=2.): return np.stack([G1(e[:,0],a),G1(e[:,1],a)],1)
def boots(s,M,bl,wh): # the shoe alone; the leg goes down into it
    q=M&rowsm(s.bt-10,H)&((wh&~bl)|(PP>s.bt+34)); q=nd.binary_opening(fill(q,3),iterations=1)&M; l,n=nd.label(q); c=nd.sum(q,l,range(1,n+1)); q=np.isin(l,1+np.flatnonzero(c>400)); return q,q
def side_masks(s,i):
    """outlines of every part in a side drawing (turned so that he faces left): hull masks and visible-pixel masks"""
    fl=(lambda z:z[:,np.clip(2*CX-np.arange(W),0,W-1)]) if i==3 else (lambda z:z); M=fl(s.m[i]); bl,wh=[fl(c) for c in s.cl[i]]; kit=nd.binary_closing(bl|wh,iterations=2)&M; hm,k=s.hem,s.k; h,v={},{}
    a=M&~bl&~wh; a[:s.arm-25]=0; a[s.sb+4:]=0; a=big(nd.binary_opening(fill(a,3),iterations=2)); r=np.flatnonzero(a.sum(1)>6); a0,a1=int(r[0]),int(r[-1]); ad=nd.binary_dilation(a,iterations=3); cuff=rowsm(a0-20,a0+4)
    # shirt
    z=kit&rowsm(s.col-26,hm+1); z=z&~(cuff&wh)&~ad; l_,n_=nd.label(z); z=np.isin(l_,1+np.flatnonzero(nd.sum(z,l_,range(1,n_+1))>150)); top=int(np.flatnonzero(z.sum(1)>4)[0]); ps=list(range(top,hm+10)); e=table(z&(bl|(PP<s.col+16)),ps)
    for q,dx in((0,-1),(1,1)): # rows where the arm hides the edge of the shirt
        bad=np.array([ad[p,np.clip(int(e[j,q])+dx*np.arange(1,32 if dx>0 else 8),0,W-1)].any() for j,p in enumerate(ps)]); g_=np.arange(len(ps)); ok_=~bad; xs_,ys_=list(g_[ok_]),list(e[ok_,q])
        if q==1 and (not len(xs_) or xs_[-1]<len(ps)-30): zz=table(nd.binary_closing(kit&~ad&rowsm(s.sb-26,s.sb-4),iterations=2),range(s.sb-24,s.sb-6)); xs_.append(len(ps)-1); ys_.append(zz[:,1].mean()-3)
        e[:,q]=np.interp(g_,xs_,ys_) if len(xs_)>6 else e[:,q]
    r0=(np.arange(len(e))<50); e=np.stack([np.where(r0,nd.median_filter(e[:,q],3),nd.percentile_filter(e[:,q],[20,80][q],15)) for q in(0,1)],1)
    if k=='stone': me=table(M,ps); e[:,0]=np.maximum(e[:,0],CX+s.off+62-(np.array(ps)-345)*1.4); e[:,1]=np.where(np.array(ps)>395,nd.percentile_filter(me[:,1],20,25)-14,e[:,1])
    e=np.stack([nd.median_filter(e[:,q],7) for q in(0,1)],1); w_=np.clip((np.arange(len(e))-24)/20,0,1)[:,None]; e=sm2(e,1.5)*(1-w_)+sm2(e,6.)*w_; h['torso']=band(ps,e[:,0],e[:,1]); v['torso']=z&(bl|((PP<s.col+3)&(k not in('stone','iron')))); ax=e[len(e)//3:].mean()
    # arm with sleeve
    ae=table(a,range(a0,a1+1)); w=(ae[3:9,1]-ae[3:9,0]).mean()/2+2.5; c=ae[3:9].mean(); sh=s.sh; t=[]; pa=list(range(sh,a1+1)); wide=10 if k=='iron' else 3
    for p in pa:
        if k=='stone' and p<a0+12: m=ext(M,p); lo=62 if p<345 else max(62-(p-345)*.7,24); lo=lo+s.off; t.append((CX+lo,m[1]))
        elif p<a0+3: q=(a0+3-p)/max(a0+3-sh,1); u=np.clip((p-sh+3)/24,0,1); hh=(w+wide*q)*np.sqrt(u*(2-u)); m=c+(ax-c)*q; t.append((m-hh,m+hh))
        else: t.append(tuple(ae[p-a0]))
    t=np.array(t,'f8'); n=a0+3-sh; t[:n+8]=np.stack([nd.gaussian_filter1d(t[:,q],2.5,mode='nearest') for q in(0,1)],1)[:n+8]
    if k=='stone': # the leg behind the fist is not part of it
        j0=len(t)-40; c0,w0=t[j0].mean(),(t[j0,1]-t[j0,0])/2; q=np.arange(40)/40.; hh=w0*np.sqrt(1-.72*q*q); t[j0:,0]=np.maximum(t[j0:,0],c0-hh); t[j0:,1]=np.minimum(t[j0:,1],c0+hh)
    b=band(pa,t[:,0],t[:,1]); h['arm']=b&(rowsm(0,a0+7)|a); v['arm']=M&b&(rowsm(0,a0+5)|a)&~nd.binary_dilation(wh&rowsm(0,a0-(24 if k!='stone' else 200)),iterations=2)
    # shorts
    z=kit&~ad&rowsm(hm+5,s.sb+2); v['shorts']=z; te=table(h['torso'],[hm-3])[0]; r1=min(max(a1+7,hm+30),s.sb-14); lw=table(nd.binary_closing(z,iterations=3),range(r1,s.sb-2)); lw=lw if k!='stone' else np.stack([lw[:,0],0*lw[:,1]+te[1]-8],1); up=np.stack([np.linspace(te[q]+[-1,1][q],lw[:4,q].mean(),r1-hm-5) for q in(0,1)],1); e=np.r_[up,lw]; e=sm2(np.r_[np.repeat(e[:1],14,0),e,np.repeat(e[-1:],3,0)],4.); e[:13]+=[[13,-13]]; h['shorts']=band(range(hm-9,s.sb+1),e[:,0],e[:,1])
    # leg, boot
    z=M&rowsm(s.sb+4,s.bt-2)&~nd.binary_dilation(a,iterations=2); u=ext(z,s.sb+12); d=ext(z,s.bt-4); z[s.sb-26:s.sb+12]=(np.arange(W)>=u[0]+1)&(np.arange(W)<=u[1]-1); z[s.bt-4:s.bt+34]=(np.arange(W)>=d[0]+1)&(np.arange(W)<=d[1]-1); h['leg']=z; bo=boots(s,M,bl,wh)[0]; v['leg']=M&rowsm(s.sb-14,s.bt+26)&~nd.binary_dilation(bo,iterations=2)&~nd.binary_dilation(kit&rowsm(0,s.sb+6),iterations=2)&~ad; h['boot'],v['boot']=boots(s,M,bl,wh)
    # head
    lo=s.col+4; z=M&rowsm(0,lo)&~(rowsm(s.col-24,H)&nd.binary_dilation(kit,iterations=1)&nd.binary_dilation(big(kit&rowsm(s.col-26,hm)),iterations=2))
    if k=='sand': z|=M&(XX>98)&rowsm(0,s.col+20)
    if k=='stone': z&=(XX<np.where(PP<345,62,62-(PP-345)*.7)+s.off)&rowsm(0,396)
    if k=='wind':
        hd=z&rowsm(0,356); fsh=M&~kit&~nd.binary_dilation(a,iterations=2); h['scarf']=big(fill(fsh&rowsm(354,396)&(XX>-36)&(XX<52),3)); v['scarf']=fsh&rowsm(352,466)&((PP<397)|(XX>44)); h['tail']=big(nd.binary_opening(fsh&rowsm(368,466)&(XX>44),iterations=1)); u=ext(hd,350); hd[350:372]=(np.arange(W)>=u[0]+14)&(np.arange(W)<=u[1]-14); z=hd
    vz=z&((PP<s.col-9)|(PP>=s.col+99))&~(rowsm(s.col-30,H)&nd.binary_dilation(wh,iterations=3))
    if k!='stone': z=z&~(rowsm(s.col-(8 if k=='iron' else 5),H)&(np.abs(np.arange(W)-ax)>(22 if k!='iron' else 30))[None])
    h['head']=big(z); v['head']=z if k in('stone','iron','wind') else vz
    if k=='lightning': y=fl(s.yel[i])&M; y=big(fill(y,2)); h['bolt']=y; v['bolt']=y; yd=nd.binary_dilation(y,iterations=5); c=h['head']&~nd.binary_dilation(y,iterations=1); c=nd.binary_opening(c&(PP>0),iterations=4); h['head']=big(fill(c,16)&M); v['head']=v['head']&~yd
    if i==3: h={g:fl(z) for g,z in h.items()}; v={g:fl(z) for g,z in v.items()}
    return h,v,a0,a1
def front_masks(s,i):
    M=s.m[i]; bl,wh=s.cl[i]; kit=nd.binary_closing(bl|wh,iterations=2)&M; hm,k=s.hem,s.k; h,v={},{}; tw=s.tw[:,None]; ax=np.abs(XX)
    z=big(kit&rowsm(s.col-26,hm+2)&((PP>=s.col)|(ax<58))); r=np.flatnonzero((z&(ax<30 if k!='stone' else ax<60)).sum(1)>2); ps=list(range(int(r[0]),hm+10)); e=table(z,ps); lim=G1(s.tw,3)[ps]; pa_=np.array(ps); e=np.stack([np.where(pa_>s.arm+2,CX-s.tw[ps],np.maximum(e[:,0],CX-lim-1)),np.where(pa_>s.arm+2,CX+s.tw[ps],np.minimum(e[:,1],CX+lim+1))],1); e=sm2(e,1.5); b=band(ps,e[:,0],e[:,1]); h['torso']=b; v['torso']=b&M&~(rowsm(0,s.arm)&~kit&(ax>34))
    shd=s.shorts if i==0 else None; arm0=M&(ax>tw+2)&~nd.binary_dilation(big(kit&rowsm(hm+4,s.sb+3)&(ax<s.tw[hm]+24)),iterations=2); q=nd.binary_closing(nd.binary_opening(kit&rowsm(hm+1,s.sb+3)&(ax<s.tw[hm]+24),iterations=1),iterations=3)|(M&rowsm(hm+1,s.sb-26)&(ax<s.tw[hm]+24)&~arm0); q=nd.binary_opening(big(q&M),iterations=1); v['shorts']=fill(q,7)&M&~arm0&rowsm(hm+5,H); q=big(fill(q,7)&M&~arm0); q=(nd.gaussian_filter(q.astype('f4'),(1.6,1.2))>.5)&(q|(PP>s.sb-34)); q=nd.binary_fill_holes(q); e=ext(q,hm+6); q=q.copy(); q[hm-9:hm+3]=(np.arange(W)>=e[0]+15)&(np.arange(W)<=e[1]-15); h['shorts']=q
    sd=nd.binary_dilation(q&rowsm(hm+1,H),iterations=2)
    a=M&(ax>tw+np.where(PP>s.arm+1,5,-22))&~sd&rowsm(s.sh,s.a1+3)
    if k=='stone': a=(a&(~rowsm(0,405)))|fill(M&~nd.binary_closing(bl,iterations=2)&(ax>37)&rowsm(s.sh,430)&(ax>37+np.clip((PP-372)*.75,0,45)),2)
    h['arm']=a; v['arm']=a
    l=M&rowsm(s.sb-14,s.bt+3)&~nd.binary_dilation(kit&rowsm(0,s.sb+6),iterations=2)&~nd.binary_dilation(a,iterations=2); v['leg']=M&rowsm(s.sb-14,s.bt+22)&~nd.binary_dilation(kit&rowsm(0,s.sb+6),iterations=2)&~nd.binary_dilation(a,iterations=2)&~nd.binary_dilation(boots(s,M,bl,wh)[0],iterations=2); h['leg']=l; h['boot'],v['boot']=boots(s,M,bl,wh)
    sk=nd.binary_dilation(big(kit&rowsm(s.col-26,hm)),iterations=2); z=M&rowsm(0,s.col+4)&~((rowsm(s.col-24,H)&sk)|(rowsm(s.col-(8),H)&(ax>(40 if k!='iron' else 30))))
    if k=='sand': z|=M&((XX<-94) if i==0 else (XX>94))&rowsm(0,s.col+20)&~kit
    if k=='stone': z=M&rowsm(0,400)&(ax<39)&~(sk&rowsm(352,H))
    if k=='wind':
        fsh=M&~kit; hd=M&rowsm(0,356); hd[350:372]=np.abs(np.arange(W)-CX)<22; tl=fsh&rowsm(382,458)&(ax<48) if i==2 else np.zeros_like(M); h['scarf']=big(fill(fsh&rowsm(354,396)&(ax<50),3)); v['scarf']=(h['scarf']|tl); h['tail']=big(fsh&rowsm(372,458)&(ax<48)) if i==2 else None; z=hd
    h['head']=big(z); v['head']=z
    if k=='lightning': y=fill(s.yel[i]&M,2); l,n=nd.label(y); c=nd.sum(y,l,range(1,n+1)); y=np.isin(l,1+np.argsort(c)[-2:]); h['bolt']=y; v['bolt']=y; yd=nd.binary_dilation(y,iterations=5); c=nd.binary_opening(h['head']&~nd.binary_dilation(y,iterations=1),iterations=4); h['head']=big(fill(c,16)&M); v['head']=v['head']&~yd
    return h,v
def build(k):
    s=Hero(k); F,Sd=s.m[0],s.m[1]; hm=s.hem; out={}; s.off=(-43 if k=='stone' else 0)
    s.sh=326 if k=='stone' else int(np.flatnonzero((s.cl[0][0]&(np.abs(XX)>s.tw[s.arm]-8)&rowsm(s.col-6,hm)).sum(1)>4)[0])
    s.yel=[(v[...,0]>190)&(v[...,1]>150)&(v[...,2]<150)&(PP<262) if k=='lightning' else None for v in s.v]
    h1,v1,a0,a1=side_masks(s,1); s.a0,s.a1=a0,a1; h3,v3,_,_=side_masks(s,3); h0,v0=front_masks(s,0); h2,v2=front_masks(s,2); s.keep=[v0,v1,v2,v3]; R_=XX<0
    SH.MS=9.; V,N,T=solid(h0['torso'],h1['torso'],2.3,60); V[:,2]=np.maximum(V[:,2],GR-hm-2.); out['torso']=(V,N,T); out['shorts']=solid(h0['shorts'],h1['shorts'],2.4,60)
    SH.MS=4.; out['arm']=solid(big(h0['arm']&R_),h1['arm'],2.05,34 if k not in('stone','iron') else 60)
    f=big(h0['leg']&R_); u=ext(f,s.sb+12); d=ext(f,s.bt-3); X0=np.arange(W); f[s.sb-26:s.sb+12]=(X0>=u[0]+1)&(X0<=u[1]-1); f[s.bt-3:s.bt+34]=(X0>=d[0]+1)&(X0<=d[1]-1); out['leg']=solid(f,h1['leg'],2.05,40)
    out['boot']=solid(big(h0['boot']&R_),big(h1['boot']),2.7,26,it=6,blur=.6); out['boot']=lastshape(*out['boot']); also=[]; f,z=neck(h0['head'],s),neck(h1['head'],s,1)
    if k=='sand': tf,ts=f&(XX<-92-np.clip(306-PP,0,40)*.5)&(PP>284),z&(XX>96+np.clip(296-PP,0,60)*.35)&(PP>258); tf,ts=big(nd.binary_opening(tf,iterations=2)),big(nd.binary_opening(ts,iterations=2)); s.tail=(tf,ts); f=f&~((XX<-100-np.clip(316-PP,0,40)*.5)&(PP>278)); z=z&~((XX>104+np.clip(300-PP,0,40)*.5)&(PP>256)); f,z=big(nd.binary_opening(f,iterations=2)),big(nd.binary_opening(z,iterations=2))
    if s.p['face']:
        a,b,m,w0,w1,w2=s.p['face']; ps=np.arange(a-14,b+1); hw=np.interp(ps,[a-14,a,m,(m+b)/2,b-8,b],[3,w0,w1,w1*.9,w2*1.35,w2*.7]); hw=G1(hw,4); also=[(band(ps,CX-hw,CX+hw)&f,z,1.5,60)]; s.ff=(ps,hw)
    out['head']=solid(f,z,s.p['hair'],70,it=26,blur=.8,also=also)
    if s.ff: # the face is one clean surface that follows his own profile
        V,N,T=out['head']; lo=table(z,ps)[:,0]-CX; lo=G1(nd.median_filter(lo,3),1.6); s.ff=(ps,hw,lo); s.erase=70 if k=='shadow' else 50; p_=GR-V[:,2]; h_=np.interp(p_,ps,hw,left=0,right=0); l_=np.interp(p_,ps,lo); u=np.clip(np.abs(V[:,0])/np.maximum(h_,1),0,1); fy=l_+.72*hw.max()*(1-(1-u**1.55)**(1/1.55)); sst=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1)); w=sst((h_*1.0-np.abs(V[:,0]))/12)*sst((p_-ps[0]-10)/16)*sst((ps[-1]-p_)/8)*(N[:,1]<.5)*(V[:,1]-fy<26)*(V[:,1]-fy>-70); rw=sst((p_-ps[0]-4)/24)*sst((ps[-1]-p_)/14); D_=.72*hw.max(); lim=l_+D_*.62; beyond=(h_>0)&(np.abs(V[:,0])>h_*.86)&(N[:,1]<.6)&(V[:,1]<lim); V=V.copy(); V[beyond,1]+=((lim-V[:,1])*rw*sst((np.abs(V[:,0])-h_*.86)/(h_*.14+1e-3)))[beyond]; V[:,1]=V[:,1]*(1-w)+fy*w; V=SH.smooth(V,T,6)
        if k=='shadow': # hood edge traced by hand: half width in the front drawing, depth in the side drawing; the surface goes through both
            q=np.arange(280,381,10); rw_=np.interp(p_,q,[9,27,46,62,74,82,86,85,78,61,35]); re=np.interp(p_,q,[-52,-34,-20,-12,-5,3,9,11,6,-6,-24]); l_=np.interp(p_,ps,lo); u=np.abs(V[:,0])/rw_; ty=np.where(u<1,l_+(re-l_)*np.clip(u,0,1)**2.1,re+(np.abs(V[:,0])-rw_)*1.1); w=sst((p_-274)/14)*sst((392-p_)/12)*(V[:,1]<ty+26)*(N[:,1]<.75); V[:,1]=V[:,1]*(1-w)+np.maximum(ty,np.where(u<1,-99,V[:,1]))*w; V=SH.smooth(V,T,8)
        out['head']=(V,SH.normals(V,T),T)
    if k=='sand':
        tf,ts=s.tail; a_,b_=np.flatnonzero(tf.any(1))[[0,-1]]; c_,d_=np.flatnonzero(ts.any(1))[[0,-1]]; out['tail']=solid(tf,ts,2.1,24,it=8,blur=.6); V,N,T=out['tail']; top=V[V[:,2]>V[:,2].max()-26]; a_=top.mean(0); hv=out['head'][0]; q=hv[np.abs(hv[:,2]-a_[2]-6)<4]; dr=a_[:2]/np.linalg.norm(a_[:2]); b_=q[np.argmax(q[:,:2]@dr-.6*np.abs(q[:,0]*dr[1]-q[:,1]*dr[0]))]*[.86,.86,1]; print('KNOT',a_.round(),b_.round())
        lo_=np.minimum(a_,b_)-24; g=np.stack(np.meshgrid(*[np.arange(lo_[i],max(a_[i],b_[i])+24) for i in range(3)],indexing='ij'),-1); u=np.clip(((g-a_)@(b_-a_))/((b_-a_)@(b_-a_)),0,1); f_=(12+7*u+1.6*np.sin(u*9))-np.linalg.norm(g-(a_+u[...,None]*(b_-a_)),axis=-1); V,T=SH.mesh(np.clip(f_,-6,6),0.); V=V+lo_; n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); T=T[:,::-1] if ((V[T].mean(1)-V.mean(0))*n).sum()<0 else T; V=SH.smooth(V,T,4); out['knot']=(V,SH.normals(V,T),T); TL=[(XX<-94)&(PP>290),(XX>100)&(PP>266),(XX>92)&(PP>290),(XX<-100)&(PP>266)]; s.keep=[dict(q,tail=q['head']&TL[j],knot=q['head'],head=q['head']&~TL[j]) for j,q in enumerate(s.keep)]
    if k=='lightning':
        B=[solid(big(h0['bolt']&r),h1['bolt'],4.,40,it=8,blur=.6) for r in(XX<0,XX>=0)]; out['bolt']=(np.r_[B[0][0],B[1][0]],np.r_[B[0][1],B[1][1]],np.r_[B[0][2],B[1][2]+len(B[0][0])])
    if k=='wind':
        out['scarf']=solid(h0['scarf'],h1['scarf'],2.4,40); t=h2['tail'][:,np.clip(2*CX-np.arange(W),0,W-1)]; V,N,T=solid(t,h1['tail'],2.4,30); V0,N0,T0=out['scarf']; out['scarf']=(np.r_[V0,V],np.r_[N0,N],np.r_[T0,T+len(V0)])
    return s,out
if __name__=='__main__':
    S=sys.argv[1]
    for k in sys.argv[2:]:
        s,o=build(k); pickle.dump(dict(k=k,parts=o,views=s.im,m=s.m,lm=dict(col=s.col,arm=s.arm,hem=s.hem,sb=s.sb,bt=s.bt,a0=s.a0,a1=s.a1,sh=s.sh,top=s.top,tw=s.tw,ff=s.ff,erase=getattr(s,'erase',0)),keep=s.keep),open(f'{S}/hull_{k}.pkl','wb')); print(k,{a:len(b[2]) for a,b in o.items()})
