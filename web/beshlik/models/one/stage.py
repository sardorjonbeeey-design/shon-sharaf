"""stage.py in.png out.(png|jpg) r g b : lays a transparent beauty render on a dark stage with a soft glow in the hero's colour"""
import sys,numpy as np; from PIL import Image; from scipy import ndimage as nd
def stage(p,col):
    a=np.asarray(Image.open(p).convert('RGBA'),'f4')/255; h,w=a.shape[:2]; k=h/1350; y,x=np.mgrid[0:h,0:w]; c=np.array(col,'f4')/255; d=np.hypot((x-w/2)/(w*.62),(y-h*.40)/(h*.52)); g=np.exp(-d**2*1.6)[...,None]; b=np.array([.012,.022,.085])*(1-g)+(np.array([.05,.11,.34])+c*.07)*g; b=b+c*np.exp(-(((x-w/2)/(w*.42))**2+((y-h*.93)/(h*.07))**2))[...,None]*.13
    al=a[...,3:]; o=a[...,:3]; gl=nd.gaussian_filter(al[...,0]*np.clip(o[...,1]-o[...,2]*.35,0,1),(46*k,46*k))[...,None]; b=b+c*gl*.36; r=o*al+b*(1-al); br=np.clip(r-.72,0,1); r=r+nd.gaussian_filter(br,(14*k,14*k,0))*.22+nd.gaussian_filter(br,(40*k,40*k,0))*.16; return Image.fromarray((np.clip(r,0,1)*255+np.random.default_rng(1).uniform(0,1,r.shape)).clip(0,255).astype('u1'))
if __name__=='__main__': stage(sys.argv[1],[float(v) for v in sys.argv[3:6]]).save(sys.argv[2],**({'quality':95} if sys.argv[2].endswith('jpg') else {}))
