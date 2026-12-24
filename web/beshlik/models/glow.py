"""glow.py <base> <out.png>: painted light of the locked pictures on a marketing render: halo around the outline, drifting mist, soft bloom, vignette"""
import sys,json,numpy as np
from PIL import Image
from scipy import ndimage as nd
b,out=sys.argv[1:3]; rd=lambda f:np.asarray(Image.open(f).convert('RGB'),'f8')/255; a=rd(b+'_raw.png')**2.2; m=rd(b+'_mask.png')[...,0]**1; H,W=m.shape; J=json.load(open(b+'.json')); c=np.array(J['light']); g=lambda x,s:nd.gaussian_filter(x,s*H/1000)
Y0,X0=np.mgrid[0:H,0:W]; a=a+(np.exp(-(((X0/W-.5)/.42)**2+((Y0/H-.45)/.45)**2))*(1-np.clip(nd.gaussian_filter((m>.02).astype('f8'),1.2),0,1)))[...,None]*(c*.012+np.array([.0,.004,.020]))
inside=np.clip(g((m>.02).astype('f8'),1.6),0,1); n,w,ww=g(m,5),g(m,17),g(m,60)
r=np.random.default_rng(5); fb=0
for i,q in enumerate((5,11,23,47)): fb=fb+nd.zoom(r.random((q+3,q+3)),(H/(q),W/(q)),order=3)[:H,:W]*.5**i
fb=(fb-fb.min())/np.ptp(fb); mist=np.clip((fb-.42)/.34,0,1)**1.3; white=c*.6+.4
w,n=(w*.6,n*.6) if J['k']=='lightning' else (w,n)
halo=n[...,None]**2*white*.42+w[...,None]**1.5*c*.75+(w*.35+ww*.75)[...,None]*mist[...,None]*(c*.6+c.mean()*.4)*.55; x=a+halo*(1-inside[...,None]*.94)
l=np.clip(x-.62,0,None); x=x+.35*np.stack([g(l[...,k],6) for k in range(3)],-1)+.22*np.stack([g(l[...,k],24) for k in range(3)],-1)
Y,X=np.mgrid[0:H,0:W]; x*=(1-.30*np.clip(np.hypot((X/W-.5)*1.5,(Y/H-.5)*1.5)-.45,0,1))[...,None]; x=np.where(x>.8,.8+.2*(1-np.exp(-(x-.8)/.2)),x)
Image.fromarray((np.clip(x,0,1)**(1/2.2)*255+.5).astype('u1')).save(out)
