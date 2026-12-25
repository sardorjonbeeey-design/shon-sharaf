"""the painted pictures of an original hero, cleaned for a game file (arrays in memory only): no number on the cloth, no stripes, no boot bars"""
import numpy as np; from scipy import ndimage as nd
KK=3; W=440; H=860; CX=220; g3=lambda a,s:nd.gaussian_filter(a,(s,s,0))
def inpaint(a,m,blur=6):
    ix=nd.distance_transform_edt(m,return_distances=False,return_indices=True); q=a[tuple(ix)]; f=g3(q,blur); w=nd.gaussian_filter(m.astype('f4'),1.5)[...,None]; w=np.clip(w*1.6,0,1); grain=a-g3(a,3); r=np.where(m[...,None],f,a); return r*w+a*(1-w)
def masked_blur(a,m,s): w=nd.gaussian_filter(m.astype('f4'),s)[...,None]; return g3(a*m[...,None],s)/np.maximum(w,1e-4),w[...,0]
def grain(shape,amp,seed=3): r=np.random.default_rng(seed).normal(0,1,shape); return ((nd.gaussian_filter(r,1.2)*3.+nd.gaussian_filter(r,3)*5)*amp)[...,None]
def blue(a): return (a[...,2]-a[...,0]>60)&(a[...,2]-a[...,1]>45)&(a[...,1]<150)
def flatten(a,m,s,k,lim=.45):
    """takes the big painted shadows out of cloth: every place is moved towards the usual brightness"""
    f,_=masked_blur(a,m,s); L=f.mean(-1); md=np.median(a[m].mean(-1)); q=np.clip((md/np.maximum(L,8))**k,1-lim,1+lim*1.6); return np.where(m[...,None],a*q[...,None],a)
def edit(I,K,L,P):
    A={g[6:]:I[g].astype('f4').copy() for g in I if g[:6]=='Atlas_' and g not in('Atlas_head_side','Atlas_shorts_plain')}; Y=np.arange(H*KK)[:,None]/KK; X=np.arange(W*KK)[None]/KK-CX; pan=lambda k:np.s_[:,k*W*KK:(k+1)*W*KK]; num={}; col,hem=L['col'],L['hem']
    # shirt: number off the cloth
    t=A['torso']
    for k,nm in((0,'Number'),(2,'Number_Back')):
        a=t[pan(k)]
        if nm in P:
            v=P[nm]['v']; x=v[:,0]*100*(1 if k==0 else -1); y=812-v[:,2]*100; q=lambda a_,p:np.percentile(a_,p); m=(a.min(-1)>120)&(np.ptp(a,-1)<100)&(X>q(x,.5)-3)&(X<q(x,99.5)+3)&(Y>q(y,.5)-3)&(Y<q(y,99.5)+3); l,n=nd.label(m); z=nd.sum(m,l,range(1,n+1)); m=np.isin(l,1+np.flatnonzero(z>.12*z.max())); y,x=np.nonzero(m); b=(x.min()-9,x.max()+10,y.min()-9,y.max()+10); num[k]=(b,np.clip((a[b[2]:b[3],b[0]:b[1],0]-70)/120,0,1)*nd.binary_dilation(m,iterations=5)[b[2]:b[3],b[0]:b[1]]); a=inpaint(a,nd.binary_dilation(m,iterations=11),9)
        if K=='wind' and k==2: m=nd.binary_dilation(~blue(a)&(np.abs(X)<52)&(Y>col-20)&(Y<col+95),iterations=9); a=inpaint(a,m,9)   # the scarf hangs there as its own piece
        bl=blue(a)&(np.abs(X)<L['tw'][L['arm']]+4)&(Y>col+8)&(Y<hem+6); t[pan(k)]=flatten(a,bl,28,.15)
    a0=t[pan(0)]; row=np.stack([np.median(a0[:,CX*KK-100:CX*KK+100,j],1) for j in range(3)],-1); row=nd.gaussian_filter1d(row,2.5,axis=0); lo=(col+34)*KK; row[:lo]=row[lo:lo+60].mean(0); A['row']=row[lo:lo+120].mean(0)
    for k in(1,3): # under the arms the drawing shows the sleeve, not the shirt: plain cloth of the same blue
        a=t[pan(k)]; c=np.repeat(row[:,None],W*KK,1)*(1+grain((H*KK,W*KK),.012,k)); w=np.clip((Y-col-20)/14,0,1)[...,None]; t[pan(k)]=a*(1-w)+c*w
    # shorts without the stripes; one plain band is added on the body itself
    s=I['Atlas_shorts_plain'].astype('f4').copy(); sb=L['sb']
    for k in(0,2):
        a=s[pan(k)]; ok=(Y>hem+4)&(Y<sb)&(a.min(-1)>90); s[pan(k)]=flatten(a,ok,16,.45)
        if k==0: z=a[(hem+34)*KK:(hem+62)*KK]; cl=np.median(np.concatenate([z[:,(CX-46)*KK:(CX-26)*KK],z[:,(CX+26)*KK:(CX+46)*KK]],1).reshape(-1,3),0)
    for k in(1,3): s[pan(k)]=np.ones((H*KK,W*KK,3))*cl*(1+grain((H*KK,W*KK),.01,k+5))
    A['cloth']=cl; A['shorts']=s
    # boots: the slanted bars
    b=A['boot']; box={0:((-98,-36),(36,98)),1:((-22,46),),2:((-90,-46),(46,90)),3:((-46,22),)}
    for k,Q in box.items():
        a=b[pan(k)]
        for x0,x1 in Q:
            y0,y1=754,791; m=np.clip(np.minimum(X-x0,x1-X)/3,0,1)*np.clip(np.minimum(Y-y0,y1-Y)/2.5,0,1); z=np.s_[y0*KK-90:y1*KK+90]; c=np.stack([nd.grey_closing(nd.gaussian_filter(a[z][...,j],1.),footprint=np.ones((31,43))) for j in range(3)],-1); c=g3(c,7); d=nd.gaussian_filter((c-a[z]).mean(-1),1.2); q=nd.grey_dilation(np.clip((d-2.)/4,0,1),size=(5,5)); q=nd.gaussian_filter(q,1.5)*m[z]; gr=a[z]-g3(a[z],2.5); a[z]=a[z]*(1-q[...,None])+(c+np.clip(gr,-3,3)-2)*q[...,None]
        b[pan(k)]=a
    # sides of the head: the full side drawings; eye, brow and mouth are filled there because they come from the front
    raw=I['Atlas_head_side'].astype('f4')
    for k,sg in(() if K=='shadow' else ((1,1),(3,-1))): # Shadow's hood hides his eyes from the side: his cleaned drawings stay
        a=raw[pan(k)].copy(); m=np.zeros((H,W),bool)
        for n,q in P.items():
            if n.split('_')[0] in('Eye','Brow','Mouth','Lash','Iris','Wink','Lip') and np.sign(q['v'][:,0].mean())*(-sg)>=-.2: m[np.clip(np.round(812-q['v'][:,2]*100).astype(int),0,H-1),np.clip(np.round(CX+sg*q['v'][:,1]*100).astype(int),0,W-1)]=1
        m=nd.binary_closing(m,iterations=4); core=nd.binary_dilation(m,iterations=8); wide=np.kron(nd.binary_dilation(m,iterations=17),np.ones((KK,KK)))>0; core=np.kron(core,np.ones((KK,KK)))>0; ring=wide&~core; md=np.median(a[ring],0); far=np.abs(a-md).max(-1)>np.maximum(60,1.6*np.percentile(np.abs(a[ring]-md).max(-1),60)); far=nd.binary_dilation(nd.binary_opening(far,iterations=3),iterations=9)&wide
        if K in('ice','fire','water','wind','sand'): lum=nd.gaussian_filter(a.mean(-1),2.); near_=np.kron(nd.binary_dilation(m,iterations=34),np.ones((KK,KK)))>0; core=core|nd.binary_dilation((lum<.52*np.median(lum[ring]))&near_,iterations=8)     # the drawn brow reaches further back than the real one
        if K=='wind': lum=nd.gaussian_filter(a.mean(-1),1.5); core=core|nd.binary_dilation((lum<120)&(Y>240)&(Y<350)&(np.abs(X)<75),iterations=9)   # the wink and its brow in the side drawing
        if K=='iron': core=core|((np.sign(X)==-sg)&(np.abs(X)>34)&(np.abs(X)<90)&(Y>262)&(Y<336))   # eye, brow and mouth of the side drawing
        A['head'][pan(k)]=inpaint(a,core|far if K not in('sand','tree') else core|(far&(a.min(-1)>170))|core,4)
    return A,num
