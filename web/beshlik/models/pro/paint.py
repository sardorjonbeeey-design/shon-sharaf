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
# eye + brow and mouth in the side drawing, read off the sheet: rows and how far back they reach. Only this is painted over with skin.
FACE=dict(ice=((280,338,-3),(338,372,-14)),fire=((267,329,-15),(329,362,-23)),water=((276,331,-17),(331,364,-24)),stone=((337,366,-30),(366,378,-38)),lightning=((269,340,-16),(340,378,-23)),wind=((270,315,-11),(321,348,-25)),sand=((267,333,-14),(334,368,-18)),tree=((278,333,-6),(333,352,-8)),iron=((278,320,-31),(323,333,-38)))
def atlas(d,g,ks,k=3,raw=False):
    A=[]; Z=shapes(d,g)
    for i in range(4):
        v_=d['v'][i]; kp=ks[g][i]
        cut=None
        if g=='torso': # no white of the shorts at the hem
            c_=nd.gaussian_filter(v_,(.6,.6,0)); wh_=(c_.min(2)>120)&(np.arange(H)[:,None]>d['lm']['hem']-22); kp=kp&~nd.binary_dilation(wh_,iterations=2)
        if g=='head' and i in(1,3) and not raw: # face features come from the front drawing only
            X=np.arange(W)-CX; E=np.zeros((H,W),bool)
            if d['k'] in FACE:
                for p0,p1,x_ in FACE[d['k']]: E[p0:p1]=((X if i==1 else -X)<x_)
            elif d['k']=='iron': f0=np.flatnonzero(kp[258:330].any(0)); E=((X<f0[0]-CX+44) if i==1 else (X>f0[-1]-CX-44))[None]&(np.arange(H)[:,None]>258)&(np.arange(H)[:,None]<338)
            elif d['lm'].get('ff'):
                ps,hw,lo=d['lm']['ff']; e_=d['lm']['erase']+dict(shadow=22,tree=10).get(d['k'],7)
                for p,l_ in zip(ps,lo): E[p]=((X if i==1 else -X)<l_+e_)
            cut=E
        if cut is not None and d['k']=='shadow': cut=None; eyes=E
        else: eyes=None
        mx,mn=v_.max(2),v_.min(2)
        if d['k']=='wind' and g=='torso': kp=kp&~nd.binary_dilation((v_[...,1]>v_[...,2]*.62)&(mx-mn>22)&(mx>60)&(np.arange(H)[:,None]<430)&((np.abs(np.arange(W)-CX)>28)|(i in(1,3))),iterations=5) # scarf
        if d['k']=='wind' and g=='head': kp=kp&~nd.binary_dilation((mx-mn<28)&(np.arange(H)[:,None]>346),iterations=3)
        a,q=fit(v_,kp,Z[i],g in('arm','leg','boot') and i in(0,2),dict(head=9.,tail=9.).get(g,2.),g!='knot' and not(g=='head' and d['k']=='sand') and not(i==1 or (i==0 and g in('head','torso','shorts','scarf','bolt','tail','knot')))); q=nd.binary_erosion(q,iterations=3 if g in('arm','leg') else 2); q=q if cut is None else q&~cut
        if eyes is not None: # only the glowing eye and the smile go, the dark hood stays
            mx,mn=a.max(-1),a.min(-1); g_=(((a[...,0]>a[...,2]*.86)&(mx>95))|((mx-mn<60)&(mx>85)))&eyes; g_=nd.binary_dilation(nd.binary_opening(g_,iterations=1),iterations=6)&eyes; q=q&~g_
        idx=nd.distance_transform_edt(~q,sampling=(1,5) if g=='shorts' and i in(1,3) else (1,1),return_distances=False,return_indices=True); 
        if g=='shorts' and i in(1,3): # what the hand hides is continued upwards from below it
            L=d['lm']; low=q&(np.arange(H)[:,None]>L['a1']+7); j2=nd.distance_transform_edt(~low,sampling=(1,9),return_distances=False,return_indices=True); hid=(np.arange(H)[:,None]<=L['a1']+7); idx=np.where((hid&~q)[None],j2,idx)
        if g not in('shorts','torso'): # outside the outline the drawing goes on mirrored, never as stretched lines
            P_,X_=np.mgrid[0:H,0:W]; mp,mx_=np.clip(2*idx[0]-P_,0,H-1),np.clip(2*idx[1]-X_,0,W-1); ok_=q[mp,mx_]&~((a[mp,mx_,0]>a[mp,mx_,1]*1.6)&(d['k'] in('tree','iron')))&((P_-idx[0])**2+(X_-idx[1])**2<40**2); idx=np.stack([np.where(ok_,mp,idx[0]),np.where(ok_,mx_,idx[1])])
        if g=='torso' and d['k']=='stone' and i in(0,2): # neck: real rock instead of stretched lines
            t=d['v'][0][378:412,88:122]; t=np.concatenate([t,t[::-1]],0); t=np.concatenate([t,t[:,::-1]],1); P_,X_=np.mgrid[0:H,0:W]; f_=a[idx[0],idx[1]]; nk=(np.abs(X_-CX)<44)&(P_<(378 if i==0 else 371))&(f_[...,2]<f_[...,0]+45)&(f_.max(2)<205); a=np.where(nd.binary_dilation(nk,iterations=1)[...,None],t[P_%68,X_%68],f_); idx=np.stack([P_,X_]); q=np.ones_like(q)
        a=a[idx[0],idx[1]]; a=np.where(q[...,None],a,nd.gaussian_filter(a,(1.,1.,0))); im=Image.fromarray(np.clip(a,0,255).astype('u1')).resize((W*k,H*k),Image.LANCZOS); b=np.asarray(im).astype('f4'); b=b+.75*(b-nd.gaussian_filter(b,(3.,3.,0)))+.5*(b-nd.gaussian_filter(b,(1.3,1.3,0))); A.append(np.clip(b,0,255).astype('u1'))
    if g=='shorts' and d['k']=='stone': # his arms hide the sides on the sheet: plain cloth with the same two stripes
        f=A[0]; r0,r1=(d['lm']['hem']+8)*k,(d['lm']['sb']-3)*k; s_=(d['lm']['hem']+40)*k; w_=f[s_:s_+60,(CX-34)*k:(CX-10)*k].reshape(-1,3).mean(0); bl_=np.array([30,70,190.]); y0=float(np.mean(d['parts']['shorts'][0][:,1]))
        for i,sg in((1,1),(3,-1)):
            z=np.tile(w_,(H*k,W*k,1)); sh=np.linspace(1.02,.90,r1-r0)[:,None,None]; z[r0:r1]*=sh; X=np.arange(W*k)/k-CX-sg*y0; m=nd.gaussian_filter1d(((np.abs(np.abs(X)-10)<4.5)).astype('f4'),1.5)[None,:,None]; z=z*(1-m)+bl_*m; e=(d['lm']['sb']-9)*k; z[e:e+2]*=.8; A[i]=np.clip(z,0,255).astype('u1')
    return np.concatenate(A,1)
TOP=dict(ice=(1257,324,1493,566),fire=(1248,322,1496,569),water=(1262,333,1487,573),shadow=(1260,296,1503,589),wind=(1240,308,1507,591),lightning=(1262,383,1480,578),sand=(1257,357,1487,599),tree=(1238,331,1508,578),stone=(1307,398,1415,537),iron=(1282,364,1437,563))
def top(d,k=3):
    """the drawing from above, laid over the head: column = x, row = 220 - y (back of the head on top)"""
    a=np.asarray(Image.open(f"{C.HERE}/../../art/turn/{d['k']}.jpg").convert('RGB')).astype('f4'); x0,y0,x1,y1=TOP[d['k']]; V=d['parts']['head'][0]; X0,X1,Y0,Y1=V[:,0].min(),V[:,0].max(),V[:,1].min(),V[:,1].max(); P,X=np.mgrid[0:a.shape[0],0:a.shape[1]]; m=C.fg(a,250)&(P>=y0)&(P<=y1)&(X>=x0)&(X<=x1)
    if d['k']!='iron': m&=((X-(x0+x1)/2)/((x1-x0)/2+3))**2+((P-(y0+y1)/2)/((y1-y0)/2+3))**2<1.02
    m&=~nd.binary_dilation(C.classes(a)[0]&(d['k'] not in('shadow','ice','water')),iterations=2)
    if d['k'] in('shadow','ice','water'): m&=~((P>y0+.62*(y1-y0))&nd.binary_dilation(C.classes(a)[0]&(a[...,0]<45),iterations=2)&(((X-(x0+x1)/2)/((x1-x0)/2))**2+((P-(y0+y1)/2)/((y1-y0)/2))**2>.72))
    if d['k']=='lightning': m&=~nd.binary_dilation((a[...,0]>150)&(a[...,2]<140),iterations=4)
    red=(a[...,0]>a[...,1]*1.5)&(a[...,0]>90)
    if d['k']=='tree': m&=~nd.binary_dilation(nd.binary_opening(red&(a[...,0]>150),iterations=2),iterations=6) # cut apples
    if d['k']=='iron': m&=~(nd.binary_dilation(red,iterations=3)&(np.abs((X-(x0+x1)/2)/(x1-x0)*(X1-X0))>54))
    m=m&(a[...,2]>a[...,0]+8) if d['k']=='lightning' else m; m=nd.binary_erosion(m,iterations=4); ix=nd.distance_transform_edt(~m,return_distances=False,return_indices=True)
    if d['k']=='iron': i2=nd.distance_transform_edt(~(m&~nd.binary_dilation(red,iterations=3)),return_distances=False,return_indices=True); ix=np.where((np.abs((X-(x0+x1)/2)/(x1-x0)*(X1-X0))>54)[None],i2,ix)
    a=a[ix[0],ix[1]]; n=440*k; R,Q=np.mgrid[0:n,0:n]; xx=(Q+.5)/k-220; yy=220-(R+.5)/k; sx=x0+(xx-X0)/(X1-X0)*(x1-x0); sy=y0+(Y1-yy)/(Y1-Y0)*(y1-y0); b=np.stack([nd.map_coordinates(a[...,j],[sy,sx],order=3,mode='nearest') for j in range(3)],-1); b=b+.6*(b-nd.gaussian_filter(b,(3.,3.,0))); return np.clip(b,0,255).astype('u1')
def views(d):
    v=[]
    for a,c,dy in d['views']: P,X=np.mgrid[0:H,0:W]; v.append(np.stack([nd.map_coordinates(a[...,j],[P-dy,X-CX+c],order=1,mode='nearest') for j in range(3)],-1))
    d['v']=v; return d
if __name__=='__main__':
    import sys,pickle
    S,k=sys.argv[1:3]; d=views(pickle.load(open(f'{S}/hull_{k}.pkl','rb'))); ks=keeps(d); o=Image.new('RGB',(4*W,H*3)); [o.paste(Image.fromarray(atlas(d,g,ks,1)).resize((4*W//2,H//2*1)),((i%2)*2*W,i//2*(H//2))) for i,g in enumerate(ks)]; o.crop((0,0,4*W,H//2*3)).save(S+'/z.jpg',quality=88)
