"""gp_post.py <in dir> <out dir> <k> <n> : glow, haze, vignette, hit flash, grain; upscale to 1080x1920"""
import sys,glob,os,numpy as np; from PIL import Image; from scipy import ndimage as nd
from PIL import ImageDraw,ImageFont,ImageFilter
FT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../ZAMIN_FK/web/city/assets/fonts/Montserrat_%s.ttf')
def title(Z,q):
    if q<106: return Z
    t=min(1,(q-106)/7); e=1-(1-t)**3; L=Image.new('RGBA',Z.size,(0,0,0,0)); g=np.zeros((1920,1080,4),'u1'); g[...,2]=20; g[...,3]=(np.clip((np.arange(1920)-1230)/420,0,1)**1.2*225*e).astype('u1')[:,None]; Z=Image.alpha_composite(Z.convert('RGBA'),Image.fromarray(g)); d=ImageDraw.Draw(L); F=ImageFont.truetype(FT%'900Black',int(250*(1.25-.25*e))); d.text((540,1500),'ICE',font=F,fill=(255,255,255,int(255*e)),anchor='mm')
    t2=min(1,max(0,(q-112)/7)); e2=1-(1-t2)**3; f2=ImageFont.truetype(FT%'800ExtraBold',62); s_='GLASS PITCH'; w=[f2.getlength(c)+13 for c in s_]; x=540-sum(w)/2+6-60*(1-e2)
    for c,k in zip(s_,w): d.text((x,1655),c,font=f2,fill=(125,215,255,int(255*e2)),anchor='lm'); x+=k
    gl=L.filter(ImageFilter.GaussianBlur(26)); gl=Image.fromarray((np.asarray(gl)*np.array([.35,.75,1,.8])).astype('u1')); return Image.alpha_composite(Image.alpha_composite(Z,gl),L).convert('RGB')
a,b,k,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs(b,exist_ok=True)
for f in sorted(glob.glob(a+'/f_*.png'))[k::n]:
    q=int(f[-8:-4]); I=np.asarray(Image.open(f).convert('RGB')).astype('f4')/255; H,W=I.shape[:2]; I=I**1.06; lum=I@np.array([.35,.5,.15],'f4'); m=np.clip((lum-.74)/.24,0,1)[...,None]*I; s=m[::4,::4]; g=sum(nd.gaussian_filter(s,(x*H/1280/4,x*H/1280/4,0))*w for x,w in((5,.14),(20,.13),(75,.20))); g=np.stack([nd.zoom(g[...,c],(H/g.shape[0],W/g.shape[1]),order=1)[:H,:W] for c in range(3)],-1)
    y,x=np.mgrid[0:H,0:W]; hz=np.exp(-((y/H-.50)/.16)**2)[...,None]*np.array([.010,.030,.065]); o=I+g*np.array([.6,.9,1.15])+hz*(1-lum[...,None]); v=1-.42*np.clip(np.hypot((x/W-.5)*.95,(y/H-.5)*1.05)/.62-.45,0,1)**1.6; o*=v[...,None]
    fl={39:.85,40:.42,41:.18,42:.07}.get(q,0); o=o*(1-fl*.75)+fl*np.array([.80,.95,1.]); o=o*(1.03)+(o-o.mean(-1,keepdims=True))*.06; o+=np.random.default_rng(q).normal(0,.007,(H,W,1)); Z=title(Image.fromarray((np.clip(o,0,1)*255).astype('u1')).resize((1080,1920),3),q); Z.save(f'{b}/{q:04d}.jpg',quality=95)
