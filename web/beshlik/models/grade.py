#!/usr/bin/env python3
"""grade.py <id> <render.png> : compare the element colours (skin + hair) of the locked picture with an ungraded render, write gain/power per channel to grade.json. --show only prints."""
import sys,json,numpy as np
from PIL import Image
def rgb_to_hsv(a):
    M,m=a.max(-1),a.min(-1); d=np.where(M>m,M-m,1); r,g,b=a[...,0],a[...,1],a[...,2]; h=np.where(M==r,((g-b)/d)%6,np.where(M==g,(b-r)/d+2,(r-g)/d+4))/6; return np.stack([h,(M-m)/np.maximum(M,1e-6),M],-1)
ART=dict(ice='01_muz',fire='02_olov',lightning='04_chaqmoq',water='05_suv',shadow='08_soya'); HUE=dict(ice=(195,222,.25,.35),fire=(8,56,.55,.45),lightning=(236,272,.25,.16),water=(182,212,.35,.35),shadow=(246,288,.40,.16))
k,f=sys.argv[1:3]; show='--show' in sys.argv
def px(im,box):
    a=np.asarray(im.convert('RGB'),'f8')/255; h,w=a.shape[:2]; a=a[int(box[1]*h):int(box[3]*h),int(box[0]*w):int(box[2]*w)]; hs=rgb_to_hsv(a); lo,hi,s,v=HUE[k]; H=hs[...,0]*360; m=(H>lo)&(H<hi)&(hs[...,1]>s)&(hs[...,2]>v); return a[m]
A=px(Image.open(f'../art/element_{ART[k]}.jpg'),(.22,.05,.80,.37)); B=px(Image.open(f),(.18,.0,.82,.46)); Q=np.arange(5,96,5); a,b=np.percentile(A,Q,axis=0),np.percentile(B,Q,axis=0)
print(k,len(A),len(B),'picture',(np.median(A,0)*255).astype(int),'ours',(np.median(B,0)*255).astype(int),'mean gap',round(np.abs(a-b).mean()*255,1))
if not show:
    # tone ramp: the same share of dark, middle and light pixels gets the picture's own colour
    L=np.array([.3,.55,.15]); la,lb=A@L,B@L; q=[2,12,28,45,62,78,90,98]; T=[float(np.percentile(lb,x)) for x in q]; C=[]
    for x in q: lo,hi=np.percentile(la,[max(x-6,0),min(x+6,100)]); C.append([float(v) for v in A[(la>=lo)&(la<=hi)].mean(0)])
    for n in range(1,8): T[n]=max(T[n],T[n-1]+.012)
    G=json.load(open('grade.json')); G[k]=dict(t=T,c=C); json.dump(G,open('grade.json','w'),indent=1)
