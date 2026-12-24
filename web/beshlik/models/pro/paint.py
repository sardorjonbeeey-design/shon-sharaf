"""Atlases: the four drawings cleaned per body part (what hides a part is filled in), upsampled and sharpened."""
import numpy as np; from scipy import ndimage as nd; from PIL import Image; import canon as C; from canon import W,H,CX,GR
def keeps(d): return {g:[d['keep'][i][g] for i in range(4)] for g in d['parts']}
def shapes(d,g):
    """outline of the finished solid in the four views"""
    V,N,T=d['parts'][g]; Q=[V] if g in('head','torso','shorts','scarf','bolt','tail','knot') else [V,V*[-1,1,1]]; O=[]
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
def atlas(d,g,ks,k=3,raw=False):
    A=[]; Z=shapes(d,g)
    for i in range(4):
        v_=d['v'][i]; kp=ks[g][i]
        if g=='head' and d['k']=='iron' and i in(1,3) and not raw: X=np.arange(W); f0=np.flatnonzero(kp[212:290].any(0)); edge=f0[0]+26 if i==1 else f0[-1]-26; kp=kp&~((X<edge if i==1 else X>edge)[None]&(np.arange(H)[:,None]>205)&(np.arange(H)[:,None]<300))
        if g=='head' and d['lm'].get('ff') and i in(1,3) and not raw: # face features come from the front drawing only
            ps,hw,lo=d['lm']['ff']; E=np.zeros((H,W),bool); X=np.arange(W)-CX
            for p,l_ in zip(ps,lo): E[p]=(X<l_+d['lm']['erase']) if i==1 else (-X<l_+d['lm']['erase'])
            kp=kp&~E
        a,q=fit(v_,kp,Z[i],g in('arm','leg','boot') and i in(0,2),dict(head=9.,tail=9.).get(g,2.),g!='knot' and not(g=='head' and d['k']=='sand') and not(i==1 or (i==0 and g in('head','torso','shorts','scarf','bolt','tail','knot')))); q=nd.binary_erosion(q,iterations=2); idx=nd.distance_transform_edt(~q,sampling=(1,5) if g=='shorts' and i in(1,3) else (1,1),return_distances=False,return_indices=True); 
        if g=='shorts' and i in(1,3): # what the hand hides is continued upwards from below it
            L=d['lm']; low=q&(np.arange(H)[:,None]>L['a1']+7); j2=nd.distance_transform_edt(~low,sampling=(1,9),return_distances=False,return_indices=True); hid=(np.arange(H)[:,None]<=L['a1']+7); idx=np.where((hid&~q)[None],j2,idx)
        a=a[idx[0],idx[1]]; a=np.where(q[...,None],a,nd.gaussian_filter(a,(1.,1.,0))); im=Image.fromarray(np.clip(a,0,255).astype('u1')).resize((W*k,H*k),Image.LANCZOS); b=np.asarray(im).astype('f4'); b=b+.75*(b-nd.gaussian_filter(b,(3.,3.,0)))+.5*(b-nd.gaussian_filter(b,(1.3,1.3,0))); A.append(np.clip(b,0,255).astype('u1'))
    return np.concatenate(A,1)
def views(d):
    v=[]
    for a,c,dy in d['views']: P,X=np.mgrid[0:H,0:W]; v.append(np.stack([nd.map_coordinates(a[...,j],[P-dy,X-CX+c],order=1,mode='nearest') for j in range(3)],-1))
    d['v']=v; return d
if __name__=='__main__':
    import sys,pickle
    S,k=sys.argv[1:3]; d=views(pickle.load(open(f'{S}/hull_{k}.pkl','rb'))); ks=keeps(d); o=Image.new('RGB',(4*W,H*3)); [o.paste(Image.fromarray(atlas(d,g,ks,1)).resize((4*W//2,H//2*1)),((i%2)*2*W,i//2*(H//2))) for i,g in enumerate(ks)]; o.crop((0,0,4*W,H//2*3)).save(S+'/z.jpg',quality=88)
