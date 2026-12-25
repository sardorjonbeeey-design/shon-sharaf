"""hair_round.py <scratch> <id..> : the back of the hair came from flat drawings, so from behind and above it looked like stacked slabs. In the match copy only, round it off and give it relief from its own painted colours.
Reads <scratch>/hb/<id>_web.npz (keeps the untouched copy as <id>_flat.npz). Works on the hair part alone: head, face, eyes, apples and bolts are other parts and are never touched."""
HAIR=dict(ice='Crystals',fire='Flames',lightning='Cloud',shadow='Smoke',tree='Leaves')
import sys,os,shutil,numpy as np; from scipy.sparse import coo_matrix,diags; from scipy.sparse.csgraph import connected_components
S=sys.argv[1]; P=dict(ice=(70,.10,.25),fire=(60,.12,.5),tree=(60,.45,.35),lightning=(40,.36,.45),shadow=(60,.12,.5)) # smoothing steps, relief, how much of the tips stays
def noise(x,y,seed): # smooth value noise
    g=np.random.default_rng(seed).random((64,64)); i,j=np.floor(x).astype(int),np.floor(y).astype(int); u,v=x-i,y-j; u=u*u*(3-2*u); v=v*v*(3-2*v); G=lambda a,b:g[a%64,b%64]; return (G(i,j)*(1-u)+G(i+1,j)*u)*(1-v)+(G(i,j+1)*(1-u)+G(i+1,j+1)*u)*v
def tongues(n,seed,wave): # rows of flames that climb, lean out and overlap like in the drawings
    def f(Y,c):
        d=Y-c; th=np.arctan2(d[:,0],d[:,1]); R=np.linalg.norm(d,axis=1); h=np.arcsin(np.clip(d[:,2]/R,-1,1)); g=np.random.default_rng(seed); J=g.random((40,64,3)); best=np.full(len(Y),.0); rh=.36
        for k in(0,1,2):
            j=np.floor(h/rh).astype(int)-k; m=np.maximum(4,np.round(n*np.cos(np.clip(j*rh+.2,-1.35,1.35)))).astype(int); x=th*m/(2*np.pi)+.5*(j%2)+wave*np.sin(h*4.2+j*1.7+th*2)
            for o in(-1,0,1):
                i=np.floor(x).astype(int)+o; q=J[(j+20)%40,i%64]; v=(h/rh-j-.35*q[:,0])/(1.9+.8*q[:,1]); u=x-i-.5-.25*(q[:,2]-.5)-.22*np.sin(v*3.4+q[:,0]*6)*v; wd=.56*np.clip(1-v,0,1)**.95*np.clip(v*3+.5,0,1); a=np.abs(u)/np.maximum(wd,1e-3); best=np.maximum(best,np.where((v>0)&(v<1)&(a<1),0.34+.66*np.clip(v,0,1)**.8-.62*a**2,0))
        return best
    return f
def crystals(n,seed): # cut faces like a gem: many flat planes around the head, each with its own tone and a bright edge
    g=np.random.default_rng(seed); p=g.normal(size=(n*6,3)); p/=np.linalg.norm(p,axis=1,keepdims=True); q=[p[0]]
    for i in range(n-1): D=np.min(((p[:,None]-np.array(q)[None])**2).sum(2),1)*g.uniform(.45,1,len(p)); q.append(p[D.argmax()]) # spread out, not regular
    p=np.array(q); tone=g.random(n); cut=g.uniform(.94,1.06,n)
    def planes(Y,c):
        d=Y-c; r=np.linalg.norm(d,axis=1); d=d/r[:,None]; R=np.array([np.percentile(r[(d@a)>.93],60) if ((d@a)>.93).sum()>5 else 9. for a in p])*cut; m=d@p.T; T=np.where(m>.45,R/np.maximum(m,.45),99.); o=np.sort(T,1); return d,r,T.argmin(1),o[:,0],o[:,1]-o[:,0]
    def f(Y,c): d,r,i,a,e=planes(Y,c); return np.where(e<.022,1.25-e*8,tone[i]*.8+(d*p[(i+7)%n]).sum(1)*.18)
    f.shape=lambda Y,c:(lambda d,r,i,a,e:c+d*np.clip(a,r*.72,r*1.12)[:,None])(*planes(Y,c)); return f
class Flames: # a smooth head with tongues that climb and lean out at the top
    def __init__(s,n,seed,up,k): s.t=tongues(n,seed,up); s.k=k
    def __call__(s,Y,c): return s.t(Y,c)
    def shape(s,Y,c):
        d=Y-c; r=np.linalg.norm(d,axis=1); d/=r[:,None]; g=np.random.default_rng(1); q=g.choice(len(Y),min(900,len(Y)),False); R=np.concatenate([(lambda W:((W*r[q]**8).sum(1)/W.sum(1))**.125)(np.exp((D@d[q].T-1)*38)) for D in np.array_split(d,20)]); t=s.t(Y,c); return c+d*np.clip(R*(1+s.k*(t-.62)),r*.70,r*(1.03+s.k*t*.6))[:,None]
TONE=dict(fire=((.32,.014,.002),(.66,.055,.004),(.90,.19,.010),(1.,.50,.07)),shadow=((.014,.004,.08),(.05,.015,.26),(.13,.036,.55),(.36,.17,.92))) # root to tip, from the hero's drawing
PAT=dict(ice=crystals(110,4),fire=Flames(12,3,.16,.30),shadow=Flames(10,8,.24,.28))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def split(z,hd,L): # cut long triangles on the hair, so the new pattern has points to sit on
    V=z['V']; h=z['PT']==hd; _,rep,inv=np.unique(np.c_[np.round(V,4),z['PT']],axis=0,return_index=True,return_inverse=True); to=rep[inv.ravel()]; to=np.where(h&h[to]&(V[:,1]>-.1),to,np.arange(len(V))); F=to[z['F']]; ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0]); z['F']=F[ok].astype(z['F'].dtype)
    for _ in range(4):
        V,F=z['V'],z['F'].astype('i8'); h=z['PT']==hd; e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,inv=np.unique(e,axis=0,return_inverse=True); inv=inv.ravel(); long=(np.linalg.norm(V[u[:,0]]-V[u[:,1]],axis=1)>L)&h[u[:,0]]&h[u[:,1]]&(np.maximum(V[u[:,0],1],V[u[:,1],1])>-.05)
        if not long.any(): break
        n=len(V); mid=np.full(len(u),-1); mid[long]=n+np.arange(long.sum()); a,b=u[long].T; z['V']=np.r_[V,(V[a]+V[b])/2]; z['C']=np.r_[z['C'],(z['C'][a]+z['C'][b])/2]; [z.__setitem__(q,np.r_[z[q],z[q][a]]) for q in('I','W','K','PT')]; m=mid[inv].reshape(3,-1).T; O=[]
        for (p0,p1,p2),(x,y,w) in zip(F,m): # x on 01, y on 12, w on 20
            c=int(x>=0)+int(y>=0)+int(w>=0)
            if c==0: O.append((p0,p1,p2)); continue
            if c==3: O+=[(p0,x,w),(x,p1,y),(w,y,p2),(x,y,w)]; continue
            while not(x>=0 and (c==1 or y>=0)): p0,p1,p2,x,y,w=p1,p2,p0,y,w,x
            O+=[(p0,x,p2),(x,p1,p2)] if c==1 else [(x,p1,y),(p0,x,y),(p0,y,p2)]
        z['F']=np.array(O,z['F'].dtype)
    return z
for k in sys.argv[2:]:
    f=f'{S}/hb/{k}_web.npz'; g=f'{S}/hb/{k}_flat.npz'; os.path.exists(g) or shutil.copy(f,g); z=dict(np.load(g)); import json; q0=len(z['F']); z=split(z,json.loads(str(z['meta']))['parts'].index(HAIR[k]),.075 if k in('fire','shadow') else .10); print(k,'triangles',q0,'->',len(z['F'])); V=z['V'].astype('f8'); F=z['F']; C=z['C']; import json; names=json.loads(str(z['meta']))['names']; hw=(z['PT']==json.loads(str(z['meta']))['parts'].index(HAIR[k])).astype('f8')
    # same place = same point, so seams stay closed
    _,rep,inv=np.unique(np.c_[np.round(V,4),z['PT']],axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); n=len(rep); X=V[rep]; f_=inv[F]; c=np.zeros((n,3)); np.add.at(c,inv,C); c/=np.bincount(inv,minlength=n)[:,None]; h=hw[rep]
    e=np.concatenate([f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,0]]]); e=e[(h[e[:,0]]>.5)&(h[e[:,1]]>.5)]; A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; nc,lab=connected_components(A,False); cnt=np.bincount(lab); big=(cnt[lab]>.18*(h>.5).sum())&(h>.5); print(k,'head points',int((h>.5).sum()),'parts',sorted(cnt[cnt>40])[::-1][:12],'used',int(big.sum()))
    y=X[:,1]; z0=X[big,2].min(); w=big*ss(-.12,.30,y)*ss(z0+.05,z0+.35,X[:,2]); d=np.asarray(A.sum(1)).ravel(); M=diags(1/np.maximum(d,1))@A; it,rel,tip=P[k]; Y=X.copy()
    lo,hi=np.percentile(X[big],[1,99],0); ctr=np.array([0,lo[1]*.55+hi[1]*.45,lo[2]*.66+hi[2]*.34]); dd=X-ctr; rr=np.linalg.norm(dd,axis=1); du=dd/np.maximum(rr,1e-6)[:,None]; qq=np.random.default_rng(2).choice(np.flatnonzero(big),1500); RR=np.concatenate([(lambda Q:((Q*rr[qq]**8).sum(1)/Q.sum(1))**.125)(np.exp((D@du[qq].T-1)*60)) for D in np.array_split(du,30)]); w=w*ss(.66,.84,rr/RR) # the hair is a shell: its hidden inside stays
    for i in range(it): Y+=(w*.62)[:,None]*(M@Y-Y)
    lo,hi=np.percentile(X[big],[1,99],0); ctr=np.array([0,lo[1]*.55+hi[1]*.45,lo[2]*.66+hi[2]*.34]); r0=np.linalg.norm(X-ctr,axis=1); r1=np.linalg.norm(Y-ctr,axis=1); keep=(ss(.26,.46,r0-r1) if hasattr(PAT.get(k),'shape') else ss(.10,.32,r0-r1))*tip; Y=Y+(X-Y)*(keep*w)[:,None] # long tips stay, slabs go
    if hasattr(PAT.get(k),'shape'): Y=Y+(PAT[k].shape(Y,ctr)-Y)*(w*(1-keep))[:,None]
    N=np.zeros((n,3)); q=np.cross(Y[f_[:,1]]-Y[f_[:,0]],Y[f_[:,2]]-Y[f_[:,0]]); [np.add.at(N,f_[:,j],q) for j in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    L=c@[.3,.55,.15]; pt=PAT.get(k)
    if pt: # the painted streaks ran sideways too: same colours, put back in the hero's own pattern
        t=pt(Y,ctr); m=w>.5; o=np.argsort(L[m]); pal=c[m][o]; pal=np.stack([np.convolve(np.pad(pal[:,j],30,'edge'),np.ones(61)/61,'valid') for j in range(3)],1); q=((np.searchsorted(np.sort(t[m]),t)/m.sum())**(1.9 if isinstance(pt,Flames) else 1.)*(m.sum()-1)).astype(int).clip(0,m.sum()-1); mixc=(w*.82)[:,None]; tg=pal[q] if k not in TONE else np.stack([np.interp(t,(.02,.30,.58,.92),[v[j] for v in TONE[k]]) for j in range(3)],1); c2=c+(tg-c)*mixc; cd=c2-c; C=C+cd[inv]; z['C']=C.clip(0,1).astype('f4'); c=c2; L=c@[.3,.55,.15]
    a=L.copy(); b=L.copy()
    for i in range(2): a=.5*a+.5*(M@a)
    for i in range(40): b=.5*b+.5*(M@b)
    D=np.clip((a-b)/(np.std((a-b)[w>.5])+1e-9),-2,2)*rel*.16; Y+=N*(D*w)[:,None]; o=V+(Y[inv]-X[inv]); print('  moved mean',np.linalg.norm(Y-X,axis=1)[w>.5].mean().round(3)); z['V']=o.astype('f4'); np.savez(f,**z)
