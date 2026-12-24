"""headprep.py <scratch>/tsg/in id... : front head from the turnaround sheet -> centred on white for the shape tool; prints the crop so the shape can be put back at the exact place"""
import sys,json,numpy as np
from PIL import Image
from scipy import ndimage as nd
O=sys.argv[1]; J={}
for k in sys.argv[2:]:
    im=Image.open(f'../art/turn/{k}.jpg').convert('RGB'); a=np.asarray(im,'f4')[:1000]; bg=np.median(a[:14].reshape(-1,3),0); d=np.abs(a-bg).max(-1); m=nd.binary_opening(d>16); m=nd.binary_closing(m,iterations=2); l,n=nd.label(m); 
    c=np.flatnonzero(m[:,:380].any(0)); lab=np.bincount(l[:,:380][l[:,:380]>0]).argmax(); m=l==lab; m=nd.binary_fill_holes(m); y,x=np.where(m); top=y.min(); w=m[:,x.min():x.max()].sum(1); H=y.max()-top
    r=np.arange(int(top+.22*H),int(top+.45*H)); neck=r[np.argmin(nd.gaussian_filter1d(w.astype('f4'),1.5)[r])]; q=m.copy(); q[neck+4:]=False; l,n=nd.label(q); q=l==np.bincount(l[l>0]).argmax()
    y,x=np.where(q); y0,y1,x0,x1=y.min(),y.max()+1,x.min(),x.max()+1; f=4; N=int(max(y1-y0,x1-x0)/.88); cy,cx=(y0+y1)/2,(x0+x1)/2
    A=im.resize((im.width*f,im.height*f),3); M=nd.zoom(q.astype('f4'),f,order=1)[:A.height]; A=np.asarray(A,'f4')[:M.shape[0]]; M=nd.gaussian_filter(M,1.6)[...,None]; M=np.clip((M-.35)/.4,0,1); B=A*M+255*(1-M); X0,Y0=int((cx-N/2)*f),int((cy-N/2)*f); P=np.full((N*f,N*f,3),255,'f4'); ys,xs=max(0,Y0),max(0,X0); s=B[ys:Y0+N*f,xs:X0+N*f]; P[ys-Y0:ys-Y0+s.shape[0],xs-X0:xs-X0+s.shape[1]]=s
    Image.fromarray(P.astype('u1')).resize((1024,1024),3).save(f'{O}/{k}_head.png'); J[k]=dict(cx=float(cx),cy=float(cy),N=N,neck=int(neck)); print(k,J[k],(x1-x0,y1-y0))
json.dump(J,open(f'{O}/heads.json','w'))
