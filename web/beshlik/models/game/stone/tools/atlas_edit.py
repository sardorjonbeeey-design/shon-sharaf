"""the painted pictures of the original, cleaned for a game file (arrays in memory only): no number on the cloth, no stripes, no boot bars, no eye drawn on the side of the head"""
import numpy as np; from scipy import ndimage as nd
K=3; W=440; H=860; CX=220; g3=lambda a,s:nd.gaussian_filter(a,(s,s,0))
def inpaint(a,m,blur=6):
    ix=nd.distance_transform_edt(m,return_distances=False,return_indices=True); q=a[tuple(ix)]; f=g3(q,blur); w=nd.gaussian_filter(m.astype('f4'),1.5)[...,None]; w=np.clip(w*1.6,0,1); grain=a-g3(a,3); r=np.where(m[...,None],f,a); return r*w+a*(1-w)
def masked_blur(a,m,s): w=nd.gaussian_filter(m.astype('f4'),s)[...,None]; return g3(a*m[...,None],s)/np.maximum(w,1e-4),w[...,0]
def grain(shape,amp,seed=3): r=np.random.default_rng(seed).normal(0,1,shape); return ((nd.gaussian_filter(r,1.2)*3.+nd.gaussian_filter(r,3)*5)*amp)[...,None]
def blue(a): return (a[...,2]-a[...,0]>60)&(a[...,2]-a[...,1]>45)&(a[...,1]<150)
def flatten(a,m,s,k,lim=.45):
    """takes the big painted shadows out of cloth: every place is moved towards the usual brightness"""
    f,_=masked_blur(a,m,s); L=f.mean(-1); md=np.median(a[m].mean(-1)); q=np.clip((md/np.maximum(L,8))**k,1-lim,1+lim*1.6); return np.where(m[...,None],a*q[...,None],a)
def edit(I):
    A={g:I['Atlas_'+g].astype('f4').copy() for g in('arm','boot','head','leg','shorts','torso')}; raw=I['Atlas_head_side'].astype('f4'); P=np.arange(H*K)[:,None]/K; X=np.arange(W*K)[None]/K-CX; pan=lambda k:np.s_[:,k*W*K:(k+1)*W*K]; num={}
    # shirt
    t=A['torso']
    for k in(0,2):
        a=t[pan(k)]; m=(a.min(-1)>120)&(np.ptp(a,-1)<90)&(np.abs(X)<30)&(P>418)&(P<500); l,n=nd.label(m); z=nd.sum(m,l,range(1,n+1)); m=l==1+np.argmax(z); y,x=np.nonzero(m); b=(x.min()-9,x.max()+10,y.min()-9,y.max()+10); num[k]=(b,np.clip((a[b[2]:b[3],b[0]:b[1],0]-70)/120,0,1)); a=inpaint(a,nd.binary_dilation(m,iterations=13),9); bl=blue(a)&(np.abs(X)<78)&(P>395)&(P<545); t[pan(k)]=flatten(a,bl,28,.65)
    a0=t[pan(0)]; row=np.stack([np.median(a0[:,CX*K-120:CX*K+120,j],1) for j in range(3)],-1); row=nd.gaussian_filter1d(row,2.5,axis=0); lo=420*K; row[:lo]=row[lo:lo+60].mean(0)
    for k in(1,3): # under the arms the drawing shows the sleeve, not the shirt: plain cloth of the same blue; the collar keeps its drawing
        a=t[pan(k)]; c=np.repeat(row[:,None],W*K,1)*(1+grain((H*K,W*K),.012,k)); w=np.clip((P-408)/14,0,1)[...,None]; t[pan(k)]=a*(1-w)+c*w
    # shorts: both stripes out of the drawings, one plain band is added on the body itself
    s=A['shorts']; cl=None
    for k in(0,2):
        a=s[pan(k)]; wh=(a.min(-1)>150)&(np.ptp(a,-1)<42); y0,y1=538,632; inner=np.interp(P[:,0],[520,560,632],[60,64,74]); m=(np.abs(X)>inner[:,None]); a=np.where(m[...,None],0,a)
        ix=nd.distance_transform_edt(m,sampling=(4,1),return_distances=False,return_indices=True); q=a[tuple(ix)]; a=np.where(m[...,None],g3(q,8),a); ok=(P>y0)&(P<y1)&(a.min(-1)>90); s[pan(k)]=flatten(a,ok,16,.55); 
        if k==0: cl=np.median(s[pan(0)][560*K:600*K,(CX-40)*K:(CX+40)*K].reshape(-1,3),0)
    for k in(1,3): a=np.ones((H*K,W*K,3))*cl*(1+grain((H*K,W*K),.01,k+5)); hem=np.exp(-((P-627)/1.1)**2)*.0; s[pan(k)]=a*(1-hem[...,None])
    A['cloth']=cl
    # boots: the three slanted bars
    b=A['boot']; box={0:((-94,-44),(26,96)),1:((-12,42),),2:((-84,-46),(40,84)),3:((-12,42),)}
    for k,L in box.items():
        a=b[pan(k)]
        for x0,x1 in L:
            y0,y1=757,789; m=np.clip(np.minimum(X-x0,x1-X)/3,0,1)*np.clip(np.minimum(P-y0,y1-P)/2.5,0,1); c=np.stack([nd.grey_closing(nd.gaussian_filter(a[y0*K-90:y1*K+90,:,j],1.),footprint=np.ones((31,43))) for j in range(3)],-1); c=g3(c,7); z=np.s_[y0*K-90:y1*K+90]; d=nd.gaussian_filter((c-a[z]).mean(-1),1.2); q=nd.grey_dilation(np.clip((d-2.)/4,0,1),size=(5,5)); q=nd.gaussian_filter(q,1.5)*m[z]; gr=a[z]-g3(a[z],2.5); a[z]=a[z]*(1-q[...,None])+(c+np.clip(gr,-3,3)-2)*q[...,None]
        b[pan(k)]=a
    # side of the head: its own drawing, without the eye and the mouth line (they come from the front)
    for k in(1,3):
        a=raw[pan(k)].copy(); y=(a[...,0]>150)&(a[...,2]<120)&(a[...,0]>a[...,1]*1.12)&(P>330)&(P<385); l,n=nd.label(nd.binary_dilation(y,iterations=3)); 
        if n: z=nd.sum(y,l,range(1,n+1)); m=l==1+np.argmax(z); m=nd.binary_dilation(m,iterations=15); q=a.copy(); a=inpaint(a,m,5)
        A['head'][pan(k)]=a
    for k in(1,3): # single white specks left from the paper around the head
        a=A['head'][pan(k)]; m=(a.min(-1)>192)&(np.ptp(a,-1)<40)&(P>300)&(P<392)&(np.abs(X)<62); A['head'][pan(k)]=inpaint(a,nd.binary_dilation(m,iterations=3),2)
    return A,num
