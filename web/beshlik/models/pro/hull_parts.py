"""Sheet -> solids: every body part is a volume that has the sheet's front AND side outline. No Blender here.
build(k) -> list of (name, group, V (canvas px: x, y back, z up), N, T) and the painted atlases per group."""
import numpy as np,sys,os,pickle; from scipy import ndimage as nd; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import canon as C, sheet_hull as SH; from canon import W,H,CX,GR,K
G1=nd.gaussian_filter1d
big=lambda m:(lambda l,n:l==1+int(np.argmax(nd.sum(m,l,range(1,n+1)))) if n else m)(*nd.label(m))
fill=lambda m,r=3:nd.binary_fill_holes(nd.binary_closing(np.pad(m,r+1),iterations=r)[r+1:-r-1,r+1:-r-1])
# face: rows top, chin, widest row, half widths at top / widest / chin, roundness; hair e = how slim the tips are
HERO=dict(lightning=dict(face=(255,398,322,46,66,26),hair=1.7),water=dict(face=(262,398,325,58,72,24),hair=1.35),wind=dict(face=(262,396,320,50,66,22),hair=1.3),sand=dict(face=(255,405,330,80,84,30),hair=1.9),shadow=dict(face=(285,398,340,40,58,30),hair=1.35),tree=dict(face=(270,394,322,60,72,24),hair=1.8),
 stone=dict(face=None,hair=2.4),iron=dict(face=None,hair=5.))
def runs(r): d=np.flatnonzero(np.diff(np.r_[0,r.astype(int),0])); return list(zip(d[::2],d[1::2]))
class Hero:
    def __init__(s,k):
        a,V=C.load(k); R=[C.rows(a,m) for m in V]; s.k=k; s.v=[]; s.m=[]; bot=[r[1] for r in R]; hem=float(np.median([r[3] for r in R])); s.im=[]
        for i,(m,r) in enumerate(zip(V,R)):
            bl,wh=C.classes(a); b=bl&m; q=np.arange(int(hem)-45,int(hem)-8); e=np.array([np.flatnonzero(b[p])[[0,-1]] for p in q],'f8') if i in(1,3) else None
            if i in(0,2): f=np.flatnonzero(m[bot[i]-30:bot[i]-6].any(0)); c=(f[0]+f[-1])/2
            else: c=np.median(e.mean(1))
            dy=GR-bot[i]; P,X=np.mgrid[0:H,0:W]; g=lambda z,o=1:nd.map_coordinates(z.astype('f4'),[P-dy,X-CX+c],order=o,mode='nearest'); s.im.append((a,c,dy)); s.v.append(np.stack([g(a[...,j]) for j in range(3)],-1)); s.m.append(g(m)>.5)
        s.cl=[C.classes(v) for v in s.v]; s.hem=int(round(hem+GR-np.median(bot))); s.col=int(round(np.median([r[2]-b for r,b in zip(R,bot)])+GR)); s.top=int(min(np.flatnonzero(m.any(1))[0] for m in s.m)); s.p=HERO[k]; s.measure()
    def measure(s):
        F,Sd=s.m[0],s.m[1]; bl,wh=s.cl[0]; hm=s.hem
        # torso half width: middle run where a gap to the arms exists
        tw=np.full(H,np.nan)
        for p in range(s.col,hm+1):
            r=[q for q in runs(F[p]) if q[0]<=CX<q[1]]
            if r and len(runs(F[p]))>=3: tw[p]=min(CX-r[0][0],r[0][1]-CX)
        ok=np.flatnonzero(np.isfinite(tw)); s.arm=int(ok[0]) if len(ok) else s.col+80; s.tw=np.interp(np.arange(H),ok,tw[ok]); s.tw[:s.arm]=s.tw[s.arm]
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
def build(k):
    s=Hero(k); F,Sd=s.m[0],s.m[1]; b0,w0=s.cl[0]; b1,w1=s.cl[1]; X=np.arange(W)-CX; hm=s.hem; out={}; keep={}
    # torso
    ps=list(range(s.col-2,hm+3)); f=band(ps,CX-s.tw[ps]-1,CX+s.tw[ps]+1)&F; f[:s.arm]&=(b0|w0)[:s.arm]; f=big(fill(f,4)); e=table(b1&Sd,ps); r0=np.arange(len(e))<34; e=np.stack([G1(np.where(r0,nd.median_filter(e[:,j],5),nd.percentile_filter(e[:,j],[20,80][j],15)),2) for j in(0,1)],1); t=band(ps,e[:,0],e[:,1]); out['torso']=solid(f,t,2.3,60); s.torso_e=e
    # shorts, tucked under the shirt
    ps=list(range(hm-12,s.sb+1)); f=s.shorts.copy(); top=ext(f,hm+4); f[hm-12:hm+4]=(np.arange(W)>=top[0]+2)&(np.arange(W)<=top[1]-2); z=(w1|b1)&Sd; z[:hm+2]=0; z[s.sb+1:]=0; e=table(big(fill(z|(s.arm_side&(np.arange(H)>hm)[:,None]),3)),range(hm+4,s.sb-3)); e=np.r_[np.repeat(e[:1],16,0),e,np.repeat(e[-1:],4,0)]; e=np.stack([G1(e[:,0],2.5),G1(e[:,1],2.5)],1)[:len(ps)]; out['shorts']=solid(f,band(ps,e[:,0],e[:,1]),2.4,60)
    # arm with sleeve (his right one, mirrored later)
    f=F&(X[None]<-(s.tw[:,None]+np.where(np.arange(H)>s.arm+1,2,-9)[:,None])); f[hm:]&=~nd.binary_dilation(s.shorts,iterations=2)[hm:]; f[:s.col]=0; f[s.a1+3:]=0; f=big(f); sh=int(np.flatnonzero(f.sum(1)>4)[0]); ae=table(s.arm_side,range(s.a0,s.a1+1)); w=(ae[3:9,1]-ae[3:9,0]).mean()/2+2.5; c=ae[3:9].mean(); ps=list(range(sh,s.a1+1)); ax=np.mean(s.torso_e[5:40]); t=[]
    for p in ps:
        if p<s.a0+3: q=(s.a0+3-p)/max(s.a0+3-sh,1); h=(w+3*q)*np.sqrt(np.clip((p-sh+3)/24,0,1)*(2-np.clip((p-sh+3)/24,0,1))); m=c+(ax-c)*q; t.append((m-h,m+h))
        else: t.append(ae[p-s.a0])
    t=np.array(t); s.band=(ps,t); out['arm']=solid(f,band(ps,t[:,0],t[:,1])|(s.arm_side&(np.arange(H)>s.a0+6)[:,None]),2.05,34); s.sh=sh
    # leg and boot
    L=F&(X[None]<0); f=L.copy(); f[:s.sb-2]=0; f[s.bt+3:]=0; f&=~(s.shorts); f=big(f); u=ext(f,s.sb+6); d=ext(f,s.bt-3); f[s.sb-26:s.sb+6]=(np.arange(W)>=u[0]+1)&(np.arange(W)<=u[1]-1); f[s.bt-3:s.bt+16]=(np.arange(W)>=d[0]+1)&(np.arange(W)<=d[1]-1); z=Sd.copy(); z[:s.sb+4]=0; z[s.bt-2:]=0; u=ext(z,s.sb+7); d=ext(z,s.bt-4); z[s.sb-26:s.sb+7]=(np.arange(W)>=u[0]+1)&(np.arange(W)<=u[1]-1); z[s.bt-4:s.bt+16]=(np.arange(W)>=d[0]+1)&(np.arange(W)<=d[1]-1); out['leg']=solid(f,z,2.05,34)
    f=L.copy(); f[:s.bt-4]=0; z=Sd.copy(); z[:s.bt-4]=0; out['boot']=solid(big(f),big(z),2.7,26,it=6,blur=.6)
    # head
    f=F.copy(); f[s.col+4:]=0; z=Sd.copy(); z[s.col+4:]=0
    f[s.col-5:]&=(np.abs(X)<34)&~nd.binary_dilation(b0|w0,iterations=1)[s.col-5:]; z[s.col-3:]&=~(b1|w1)[s.col-3:]; also=[]
    if s.p['face']:
        a,b,m,h0,h1,h2=s.p['face']; ps=np.arange(a-14,b+1); hw=np.interp(ps,[a-14,a,m,(m+b)/2,b-8,b],[3,h0,h1,h1*.9,h2*1.35,h2*.7]); hw=G1(hw,4); g=band(ps,CX-hw,CX+hw)&f; also=[(g,z,2.05,60)]
    out['head']=solid(big(f),big(z),s.p['hair'],70,it=26,blur=.8,also=also)
    return s,out
if __name__=='__main__':
    S=sys.argv[1]
    for k in sys.argv[2:]:
        s,o=build(k); pickle.dump(dict(k=k,parts=o,views=s.im,m=s.m,lm=dict(col=s.col,arm=s.arm,hem=s.hem,sb=s.sb,bt=s.bt,a0=s.a0,a1=s.a1,sh=s.sh,top=s.top,tw=s.tw),shorts=s.shorts,arm_side=s.arm_side,arm_side3=s.arm_side3,band=s.band),open(f'{S}/hull_{k}.pkl','wb')); print(k,{a:len(b[2]) for a,b in o.items()})
