"""stage.py in.png out.(png|jpg) r g b [ring r g b] : lays a transparent beauty render on a dark stage: mist, glowing ring on the ground, soft outline in the hero's colour"""
import sys,os,json,numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage as nd
def fbm(h,w,seed,s=6):
    r=np.random.default_rng(seed); o=np.zeros((h,w)); 
    for k in range(5): n=s*2**k; g=r.normal(size=(int(n*h/w)+3,n+3)); o+=nd.zoom(g,(h/(g.shape[0]-2),w/(g.shape[1]-2)),order=3)[:h,:w]*.55**k
    return (o-o.mean())/o.std()
def stage(p,col,ring=None):
    a=np.asarray(Image.open(p).convert('RGBA'),'f4')/255; h,w=a.shape[:2]; k=h/1350; y,x=np.mgrid[0:h,0:w]; c=np.array(col,'f4')/255; rc=np.array(ring or col,'f4')/255; al=a[...,3:]; o=a[...,:3]; G=nd.gaussian_filter
    d=np.hypot((x-w/2)/(w*.70),(y-h*.55)/(h*.62)); g=np.exp(-d**2*1.5)[...,None]; b=np.array([.006,.026,.115])*(1-g)+np.array([.010,.060,.250])*g
    body=al[...,0]*np.clip((h*.90-y)/(h*.04),0,1); f1=os.path.splitext(p)[0]+'.json'
    n=fbm(h,w,7); n2=fbm(h,w,11,3); near=G(body,(70*k,62*k)); mist=np.clip(.30+.42*n+.35*n2,0,1.4)**2*np.clip(near*1.7,0,1)*np.clip((y-h*.22)/(h*.35),0.12,1); b=b+(c*.75+np.array([.05,.09,.18]))*mist[...,None]*.34
    if os.path.exists(f1):
        P=[(q[0]*w*2,(1-q[1])*h*2) for q in json.load(open(f1))]; im=Image.new('L',(w*2,h*2)); D=ImageDraw.Draw(im); D.polygon(P,fill=70); fl=np.asarray(im.resize((w,h),1),'f4')/255; D.line(P+P[:2],fill=255,width=int(15*k),joint='curve'); ln=np.asarray(im.resize((w,h),1),'f4')/255-fl; ln=np.clip(ln,0,1); b=b*(1-.25*fl[...,None]); cy=np.mean([q[1] for q in P])/2; pool=np.exp(-(((x-w/2)/(w*.50))**2+((y-cy)/(h*.055))**2))
        b=b+rc*(G(ln,5*k)*1.0+G(ln,16*k)*1.4+G(ln,46*k)*1.6)[...,None]+rc*pool[...,None]*.13; core=np.clip(ln*1.2,0,1)[...,None]; b=b*(1-core)+core*np.clip(rc*1.05+.22,0,1)
    lo=al[...,0]*np.clip((y-h*.80)/(h*.06),0,1); sh=np.clip(np.roll(G(lo,(9*k,26*k)),int(10*k),0)*1.5,0,1)[...,None]; b=b*(1-.72*sh)
    b=b+c*(G(body,4*k)*.95+G(body,18*k)*.30+G(body,50*k)*.20)[...,None]
    o=np.clip(o,0,1); m=o.mean(2,keepdims=True); o=np.clip(m+(o-m)*1.16,0,1); o=o*.62+.38*(o*o*(3-2*o)); o=np.clip(o*1.10,0,1)
    r=o*al+b*(1-al); br=np.clip(r-.74,0,1); r=r+G(br,(12*k,12*k,0))*.22+G(br,(38*k,38*k,0))*.16; return Image.fromarray((np.clip(r,0,1)*255+np.random.default_rng(1).uniform(0,1,r.shape)).clip(0,255).astype('u1'))
if __name__=='__main__': v=[float(q) for q in sys.argv[3:]]; stage(sys.argv[1],v[:3],v[3:6] or None).save(sys.argv[2],**({'quality':95} if sys.argv[2].endswith('jpg') else {}))
