"""hero_grade.py <in.exr> <out.png> : lens glow, film curve, vignette, fine grain"""
import sys,numpy as np,bpy; from PIL import Image; from scipy import ndimage as nd
im=bpy.data.images.load(sys.argv[1]); W,H=im.size; a=np.empty(W*H*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(H,W,4)[::-1,:,:3].astype('f8')
g=lambda x,s:nd.gaussian_filter(x,(s*H/1000,s*H/1000,0)); hi=np.clip(a-.75,0,6); a=a+.16*g(hi,4)+.15*g(hi,16)+.10*g(hi,55)*[1.1,.8,.6]+.035*g(hi,130)*[1.1,.6,.5]
r_=np.random.default_rng(5); fb=0
for i,q in enumerate((5,11,23,47,90)): fb=fb+nd.zoom(r_.random((q+3,q+3)),(H/q,W/q),order=3)[:H,:W]*.55**i
fb=(fb-fb.min())/np.ptp(fb); up=nd.shift(np.clip(hi[...,0]-hi[...,2]*1.5,0,1.2),(-.03*H,0)); ms=np.clip((fb-.40)/.35,0,1)**1.4*(np.clip(nd.gaussian_filter(up,(.075*H,.05*H)),0,None)**.9); dark=1-np.clip(nd.gaussian_filter(a.max(-1),.003*H)*3,0,1)
a=a+(ms*dark)[...,None]*np.array([.42,.095,.012])*1.3 # warm mist only on the dark behind him
a=a+(dark**2)[...,None]*np.array([-.002,.0,.012]); x=np.clip(a,0,None)*1.08; x=np.where(x>.72,.72+.28*(1-np.exp(-(x-.72)/.62)),x); x=np.clip(x,0,1)**(1/2.2); x=x+.05*np.sin((x-.5)*np.pi)*np.cos((x-.5)*np.pi)*1.2; l=x.mean(-1,keepdims=True); x=l+(x-l)*1.07
Y,X=np.mgrid[0:H,0:W]; x=x*(1-.34*np.clip(np.hypot((X/W-.5)*1.45,(Y/H-.48)*1.35)-.42,0,1))[...,None]+np.random.default_rng(int(sys.argv[3]) if len(sys.argv)>3 else 1).normal(0,.0055,(H,W,1)); Image.fromarray((np.clip(x,0,1)*255+.5).astype('u1')).save(sys.argv[2])
