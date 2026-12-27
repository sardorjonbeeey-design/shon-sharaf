"""Pictures used on the stadium: pitch, LED boards, scoreboard. textures.py <out dir>"""
import sys,os,numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../..'); F=lambda s:ImageFont.truetype(R+'/ZAMIN_FK/web/city/assets/fonts/Montserrat_900Black.ttf',s)
def pitch(out,L=34.,W=21.,TX=37.2,TY=24.6,k=80,gw=5.6,D=5.0,SP=3.75,RA=2.65,RC=3.0):
    """grass colour from above, k pixels per metre, TX x TY metres of grass (TURF in stage.js), D depth of the box"""
    w,h=round(TX*k),round(TY*k); g=np.random.default_rng(2); y,x=np.mgrid[0:h,0:w]/k; x=x-TX/2; y=y-TY/2
    n=lambda c:np.asarray(Image.fromarray(g.random((int(h/k*c)+2,int(w/k*c)+2)).astype('f4')).resize((w,h),3)); a=(np.floor((x+L/2)/(L/12))%2); base=np.array([58,126,40])+a[...,None]*np.array([26,38,16]); v=.86+.13*n(.5)+.10*n(3)+.08*n(14); c=base*v[...,None]
    wear=sum(np.exp(-(((x-s*(L/2-.9))/1.5)**2+(y/1.9)**2)) for s in(-1,1))*.55+np.exp(-((x/1.1)**2+(y/1.1)**2))*.22; wear=np.clip(wear*(.4+1.1*n(5)),0,.6)[...,None]; c=c*(1-wear)+np.array([122,112,62])*wear
    d=np.full(x.shape,9.); lw=.055; box=lambda x0,x1,y0,y1:np.minimum(np.where((y>=y0-lw)&(y<=y1+lw),np.minimum(abs(x-x0),abs(x-x1)),9),np.where((x>=x0-lw)&(x<=x1+lw),np.minimum(abs(y-y0),abs(y-y1)),9)); d=np.minimum(d,box(-L/2,L/2,-W/2,W/2)); d=np.minimum(d,np.where(abs(y)<W/2,abs(x),9)); r=np.hypot(x,y); d=np.minimum(d,abs(r-RC)); d=np.minimum(d,np.maximum(r-.10,0))
    for s in(-1,1): X=x*s; d=np.minimum(d,np.where(X>0,np.where((abs(y)<gw/2+1.6+lw)&(X<L/2),abs(X-(L/2-D)),9),9)); d=np.minimum(d,np.where((X>L/2-D)&(X<L/2),abs(abs(y)-gw/2-1.6),9)); q=np.hypot(X-(L/2-SP),y); d=np.minimum(d,np.maximum(q-.09,0)); d=np.minimum(d,np.where(X<L/2-D,abs(q-RA),9)); [None for _ in(0,)]; e=np.hypot(X-L/2,abs(y)-W/2); d=np.minimum(d,np.where((X<L/2)&(abs(y)<W/2),abs(e-.6),9))
    m=np.clip((lw-d)*k*.7+.5,0,1)[...,None]*(.90+.10*n(9)[...,None]); c=c*(1-m)+np.array([244,247,240])*m; Image.fromarray(c.clip(0,255).astype('u1')).save(out+'/pitch.png')
EL=[('ICE',(40,150,255),(190,240,255)),('FIRE',(240,70,10),(255,205,70)),('STONE',(84,104,84),(196,214,150)),('THUNDER',(96,40,190),(255,224,60)),('WATER',(0,110,220),(110,235,255)),('WIND',(30,160,150),(210,255,240)),('SAND',(196,130,40),(255,232,160)),('SHADOW',(48,16,96),(230,110,255)),('TREE',(30,130,50),(190,250,110)),('IRON',(150,20,30),(226,232,240))]
def led(out,H=128,w=1024):
    o=Image.new('RGB',(w*len(EL),H))
    for i,(n,a,b) in enumerate(EL):
        x=np.linspace(0,1,w)[None]; y=np.linspace(0,1,H)[:,None]; s=((x*8+y*.9)%1<.5)*1.; e=np.clip(abs(x-.5)*3.4-.75,0,1); t=(.10+.18*y+s*e*.75)[...,None]; q=Image.fromarray((np.array(a)*(1-t)*.62+np.array(b)*t).clip(0,255).astype('u1')); d=ImageDraw.Draw(q); d.text((w/2,H/2+2),n,font=F(92),fill=tuple(int(.25*255+.75*v) for v in b),anchor='mm'); o.paste(q,(w*i,0))
    o.save(out+'/led.png'); q=Image.new('RGB',(2048,64)); x=np.linspace(0,1,2048)[None]; y=np.linspace(0,1,64)[:,None]; t=(((x*32+y*.8)%1<.45)*(.35+.65*np.sin(x*np.pi*2)**2))[...,None]; Image.fromarray((np.array((8,40,160))*(1-t)+np.array((90,200,255))*t).astype('u1')).save(out+'/ribbon.png')
def score(out):
    w,h=1600,720; o=Image.new('RGB',(w,h),(8,14,44)); d=ImageDraw.Draw(o)
    for i,(f,c,n,s) in enumerate((('element_01_muz',(30,120,240),'ICE','2'),('element_02_olov',(230,80,20),'FIRE','1'))):
        x=np.linspace(0,1,520)[None]; y=np.linspace(0,1,h)[:,None]; g=(np.array(c)*(1.05-.85*y)[...,None]*np.ones((h,520,1))); o.paste(Image.fromarray(g.clip(0,255).astype('u1')),(i*(w-520),0)); a=Image.open(f'{R}/web/beshlik/art/{f}.jpg').convert('RGB'); W,H=a.size; a=a.crop((int(W*.18),int(H*.03),int(W*.86),int(H*.50))); a=a.resize((500,int(500*a.height/a.width)),3); o.paste(a,(i*(w-520)+10,20)); d.rectangle((i*(w-520),h-190,i*(w-520)+520,h),fill=tuple(int(v*.55) for v in c)); d.text((i*(w-520)+260,h-95),n,font=F(120),fill='white',anchor='mm')
    d.text((w/2,250),'2:1',font=F(230),fill='white',anchor='mm'); d.rounded_rectangle((w/2-170,430,w/2+170,570),30,fill=(255,205,40)); d.text((w/2,500),'0:42',font=F(100),fill=(10,18,60),anchor='mm'); d.text((w/2,640),'3 VS 3',font=F(58),fill=(150,190,255),anchor='mm'); o.save(out+'/score.png')
if __name__=='__main__': o=sys.argv[1]; os.makedirs(o,exist_ok=True); pitch(o); led(o); score(o)
