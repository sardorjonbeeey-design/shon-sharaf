"""finish.py <in.png> <out.jpg> : soft glow round the lamps, a little contrast"""
import sys,numpy as np; from PIL import Image,ImageFilter
a=Image.open(sys.argv[1]).convert('RGB'); w=a.width; x=np.asarray(a,'f4')/255; l=x.max(2); m=np.clip((l-.80)/.2,0,1)[...,None]*x; g=0
for r,k in((w*.004,.30),(w*.014,.22),(w*.045,.20)): g=g+k*np.asarray(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.GaussianBlur(r)),'f4')/255
y=1-(1-x)*(1-np.clip(g*np.array([.86,.95,1.12]),0,1)); y=np.clip(y,0,1); y=y*.72+(y*y*(3-2*y))*.28; h,w=y.shape[:2]; Y,X=np.mgrid[0:h,0:w]; v=1-.20*np.clip(np.hypot((X/w-.5)*1.1,(Y/h-.5)*1.1)*1.45-.35,0,1)**1.5; Image.fromarray((y*v[...,None]*255).clip(0,255).astype('u1')).save(sys.argv[2],quality=94)
