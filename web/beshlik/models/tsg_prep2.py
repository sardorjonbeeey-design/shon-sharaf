"""single-object picture (or the top-left quarter of a 2x2 sheet: name ends in _hair/_head) -> centred white-background input"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
S='/tmp/claude-0/s/568634199091/scratchpad/'
for k in sys.argv[1:]:
    A=np.array(Image.open(S+f'turn/{k}.png').convert('RGB')).astype('f4'); q=k.endswith(('_hair','_head'))
    if q: A=A[:A.shape[0]//2,:A.shape[1]//2]
    bg=np.median(np.r_[A[:12].reshape(-1,3),A[:,:8].reshape(-1,3)],0); d=np.abs(A-bg).max(-1); m=nd.binary_opening(d>(14 if q else 9)); l,n=nd.label(m); a=nd.sum(m,l,range(1,n+1)); m=l==1+int(np.argmax(a)); 
    if q: m=nd.binary_closing(np.pad(m,6),iterations=2)[6:-6,6:-6]
    else: m=nd.binary_fill_holes(m)
    y,x=np.where(m); s=(slice(y.min(),y.max()+1),slice(x.min(),x.max()+1)); w=nd.gaussian_filter(m.astype('f4'),.7)[...,None]; B=(A*w+255*(1-w))[s]; h,wd=B.shape[:2]; N=int(max(h,wd)/.9); P=np.full((N,N,3),255,'f4'); P[(N-h)//2:(N-h)//2+h,(N-wd)//2:(N-wd)//2+wd]=B; Image.fromarray(P.astype('u1')).resize((1024,1024),3).save(S+f'tsg/in/{k}.png'); print(k,s,m.mean().round(3))
