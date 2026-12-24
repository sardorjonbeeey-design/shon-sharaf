"""sheet -> 5 view masks/crops; front (and head) as white-background inputs"""
import sys,json,numpy as np
from PIL import Image
from scipy import ndimage as nd
S='/tmp/claude-0/s/568634199091/scratchpad/'
for k in sys.argv[1:]:
    A=np.array(Image.open(S+f'turn/{k}.png').convert('RGB')).astype('f4'); H,W=A.shape[:2]; bg=np.median(np.r_[A[:40].reshape(-1,3),A[-40:].reshape(-1,3)],0); d=np.abs(A-bg).max(-1); m=nd.binary_opening(d>14); m=nd.binary_closing(np.pad(m,9),iterations=3)[9:-9,9:-9]; m=nd.binary_fill_holes(m); l,n=nd.label(m); a=nd.sum(m,l,range(1,n+1)); big=[i+1 for i in range(n) if a[i]>9000]; o=nd.find_objects(l); big.sort(key=lambda i:o[i-1][1].start); print(k,bg,[(o[i-1][1].start,o[i-1][1].stop,o[i-1][0].start,o[i-1][0].stop) for i in big])
    if len(big)!=5: print('  !!',len(big))
    M=np.isin(l,big); np.save(S+f'turn/{k}_mask.npy',np.where(M,l,0).astype('u1')); json.dump([[int(v) for v in(i,o[i-1][1].start,o[i-1][1].stop,o[i-1][0].start,o[i-1][0].stop)] for i in big],open(S+f'turn/{k}.json','w'))
    i=big[0]; s=o[i-1]; mm=nd.gaussian_filter((l==i).astype('f4'),.7)[...,None]; B=(A*mm+255*(1-mm))[s]; h,w=B.shape[:2]; N=int(max(h,w)/.9); P=np.full((N,N,3),255,'f4'); y,x=(N-h)//2,(N-w)//2; P[y:y+h,x:x+w]=B; Image.fromarray(P.astype('u1')).resize((1024,1024),3).save(S+f'tsg/in/{k}.png')
