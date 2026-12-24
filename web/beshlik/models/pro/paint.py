"""Atlases: the four drawings cleaned per body part (what hides a part is filled in), upsampled and sharpened."""
import numpy as np; from scipy import ndimage as nd; from PIL import Image; import canon as C; from canon import W,H,CX,GR
def keeps(d):
    L=d['lm']; X=np.arange(W)-CX; X0=np.arange(W); P=np.arange(H)[:,None]; tw=L['tw'][:,None]; out={g:[] for g in('head','torso','arm','shorts','leg','boot')}; cuff=(P>L['a0']-20)&(P<L['a0']+4)
    for i in range(4):
        m=d['m'][i]; bl,wh=C.classes(d['v'][i]); kit=nd.binary_closing(bl|wh,iterations=2)
        out['head'].append(m&(P<L['col']+6)&((P<L['col']-4)|~nd.binary_dilation(kit,iterations=2)))
        if i in(1,3):
            arm=d['arm_side'] if i==1 else d['arm_side3']; ad=nd.binary_dilation(arm,iterations=3); ps,t=d['band']; b=np.zeros((H,W),bool); sh=0.; rr=range(L['a0']+6,L['a0']+22)
            if i==3: t=2*CX-t[:,::-1]; sh=np.mean([np.flatnonzero(arm[p])[[0,-1]].mean()-t[p-ps[0]].mean() for p in rr if arm[p].any()])
            for p,(l_,r_) in zip(ps,t):
                if p<L['a0']+8: b[p]=(X0>=l_+sh)&(X0<=r_+sh)
            out['torso'].append(m&(P>=L['col']-2)&(P<=L['hem']+1)&(bl|(wh&(P<L['col']+16)))&~ad&~(cuff&wh)); out['arm'].append(m&(arm|b)); out['shorts'].append(m&(P>L['hem']+3)&(P<L['sb']+3)&kit&~ad)
        else:
            out['torso'].append(m&(P>=L['col']-2)&(P<=L['hem']+1)&(np.abs(X)[None]<tw+1)&((P>=L['arm'])|kit)); sm=nd.binary_dilation(d['shorts'],iterations=2)&(P>L['hem'])
            out['arm'].append(m&(P>=L['sh']-2)&(P<=L['a1']+3)&(np.abs(X)[None]>tw+np.where(P>L['arm']+1,2,-6))&~sm); out['shorts'].append(m&(P>L['hem']+3)&(P<L['sb']+3)&(np.abs(X)[None]<tw+22)&nd.binary_closing(kit,iterations=4))
        out['leg'].append(m&(P>L['sb']+3)&(P<L['bt']-1)); out['boot'].append(m&(P>=L['bt']-3))
    return out
def shapes(d,g):
    """outline of the finished solid in the four views"""
    V,N,T=d['parts'][g]; Q=[V] if g in('head','torso','shorts') else [V,V*[-1,1,1]]; O=[]
    for a,s in((0,1),(1,1),(0,-1),(1,-1)):
        m=np.zeros((H,W),bool)
        for q in Q: m[np.clip(np.round(GR-q[:,2]).astype(int),0,H-1),np.clip(np.round(CX+s*q[:,a]).astype(int),0,W-1)]=1
        O.append(nd.binary_fill_holes(nd.binary_closing(m,iterations=1)))
    return O
def fit(a,src,dst,halves,sg,on=True):
    """slides every row of a drawing so that its outline lands on the outline of the solid"""
    if not on: return a,src
    ex=lambda m:np.array([(np.flatnonzero(r)[[0,-1]] if r.any() else (np.nan,np.nan)) for r in m],'f8'); X=np.arange(W); xs=np.repeat(X[None].astype('f8'),H,0)
    for z in((X<CX,X>=CX) if halves else (X>=0,)):
        e,f=ex(src&z),ex(dst&z); ok=np.isfinite(e[:,0])&np.isfinite(f[:,0])&(e[:,1]-e[:,0]>5)&(f[:,1]-f[:,0]>5); p=np.flatnonzero(ok)
        if len(p)<4: continue
        D=[nd.gaussian_filter1d(nd.median_filter(np.interp(np.arange(H),p,(e-f)[p,j]),5),sg) for j in(0,1)]; F=[nd.gaussian_filter1d(np.interp(np.arange(H),p,f[p,j]),1.) for j in(0,1)]; t=np.clip((X[None]-F[0][:,None])/np.maximum(F[1]-F[0],6)[:,None],0,1); s=X[None]+D[0][:,None]*(1-t)+D[1][:,None]*t; xs[:,z]=s[:,z]
    P=np.repeat(np.arange(H)[:,None],W,1); return np.stack([nd.map_coordinates(a[...,j],[P,xs],order=1,mode='nearest') for j in range(3)],-1),nd.map_coordinates(src.astype('f4'),[P,xs],order=1)>.6
def atlas(d,g,ks,k=3):
    A=[]; Z=shapes(d,g)
    for i in range(4):
        a,q=fit(d['v'][i],ks[g][i],Z[i],g in('arm','leg','boot') and i in(0,2),dict(head=9.).get(g,2.),not(i==1 or (i==0 and g in('head','torso','shorts')))); q=nd.binary_erosion(q,iterations=2); idx=nd.distance_transform_edt(~q,sampling=(1,5) if g=='shorts' and i in(1,3) else (1,1),return_distances=False,return_indices=True); a=a[idx[0],idx[1]]; a=np.where(q[...,None],a,nd.gaussian_filter(a,(1.,1.,0))); im=Image.fromarray(np.clip(a,0,255).astype('u1')).resize((W*k,H*k),Image.LANCZOS); b=np.asarray(im).astype('f4'); b=b+.75*(b-nd.gaussian_filter(b,(3.,3.,0)))+.5*(b-nd.gaussian_filter(b,(1.3,1.3,0))); A.append(np.clip(b,0,255).astype('u1'))
    return np.concatenate(A,1)
def views(d):
    v=[]
    for a,c,dy in d['views']: P,X=np.mgrid[0:H,0:W]; v.append(np.stack([nd.map_coordinates(a[...,j],[P-dy,X-CX+c],order=1,mode='nearest') for j in range(3)],-1))
    d['v']=v; return d
if __name__=='__main__':
    import sys,pickle
    S,k=sys.argv[1:3]; d=views(pickle.load(open(f'{S}/hull_{k}.pkl','rb'))); ks=keeps(d); o=Image.new('RGB',(4*W,H*3)); [o.paste(Image.fromarray(atlas(d,g,ks,1)).resize((4*W//2,H//2*1)),((i%2)*2*W,i//2*(H//2))) for i,g in enumerate(ks)]; o.crop((0,0,4*W,H//2*3)).save(S+'/z.jpg',quality=88)
