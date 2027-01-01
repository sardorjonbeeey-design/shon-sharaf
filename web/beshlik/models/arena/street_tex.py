"""Pictures of the street court: asphalt with worn lines, graffiti wall. street_tex.py <out dir> [L W]"""
import sys,os,numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../..'); F=lambda s:ImageFont.truetype(R+'/ZAMIN_FK/web/city/assets/fonts/Montserrat_900Black.ttf',s); g=np.random.default_rng(4)
def noise(h,w,c): return np.asarray(Image.fromarray(g.random((max(2,int(h/c)+2),max(2,int(w/c)+2))).astype('f4')).resize((w,h),3))
def asphalt(out,L,W,gw,k=90,M=.62):
    """M metres of ground outside the lines; the centre: blue circle with the gold star of the approved picture"""
    TX,TY=L+2*M,W+2*M; w,h=round(TX*k),round(TY*k); y,x=np.mgrid[0:h,0:w]/k; x=x-TX/2; y=y-TY/2
    v=.80+.16*noise(h,w,260)+.12*noise(h,w,60)+.10*noise(h,w,3)+.10*noise(h,w,1.4); c=np.array([64,68,90])*v[...,None]; r=np.hypot(x,y)
    for _ in range(7): # repaired places, a little darker
        a,b=g.uniform(-L/2,L/2),g.uniform(-W/2,W/2); p,q=g.uniform(.5,1.5),g.uniform(.4,1.1); m=np.clip((1-np.maximum(abs(x-a)/p,abs(y-b)/q))*14,0,1)[...,None]; c=c*(1-.09*m)
    crack=np.ones((h,w)); im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im)
    for _ in range(16):
        px,py,an=g.uniform(0,w),g.uniform(0,h),g.uniform(0,6.28); P=[(px,py)]
        for _ in range(26): an+=g.normal(0,.45); px+=np.cos(an)*k*.14; py+=np.sin(an)*k*.14; P.append((px,py))
        d.line(P,fill=150,width=2)
    c=c*(1-.55*np.asarray(im.filter(ImageFilter.GaussianBlur(.8)))[...,None]/255)
    wear=np.clip(.30+1.0*noise(h,w,26)*.8+.5*noise(h,w,5)-.25,0,1) # paint is worn by the boots
    def put(m,col,a=1.): nonlocal c; q=(np.clip(m,0,1)*np.clip(wear*1.25,.35,1)*a)[...,None]; c=c*(1-q)+np.array(col)*q*(.86+.14*noise(h,w,2)[...,None])
    e=lambda dist,lw=.055:np.clip((lw-dist)*k*.7+.5,0,1); RC=2.6
    c=c*(1-.16*np.clip((RC-r)*k*.5,0,1)[...,None])
    for s in(-1,1): X=L/2-x*s; z=np.hypot(X,y); put(np.clip((gw/2+1.5-z)*k*.5,0,1)*(X>0),(28,74,190) if s<0 else (196,40,52),.50)
    put(e(abs(r-RC)),(236,238,232)); ins=(abs(x)<=L/2+.055)&(abs(y)<=W/2+.055); put(e(np.minimum(abs(abs(x)-L/2),abs(abs(y)-W/2)))*ins,(236,238,232)); put(e(abs(x))*(abs(y)<W/2)*(r>RC),(236,238,232))
    for s in(-1,1): X=L/2-x*s; put(e(abs(np.hypot(X,y)-(gw/2+1.5)))*(X>0),(236,238,232))
    # the logo of the game on the centre, 60% see-through (user, 2027-01-01)
    lg=Image.open(R+'/web/beshlik/brand/logo.png').convert('RGBA'); lg=lg.crop(lg.getchannel('A').getbbox()); lw_=round(4.3*k); lg=np.asarray(lg.resize((lw_,round(lw_*lg.height/lg.width)),3)).astype(float); H_,W_=lg.shape[:2]; y0,x0=h//2-H_//2,w//2-W_//2; q=c[y0:y0+H_,x0:x0+W_]; al=lg[...,3:]/255*.40; c[y0:y0+H_,x0:x0+W_]=q*(1-al)+lg[...,:3]*al
    Image.fromarray(c.clip(0,255).astype('u1')).save(out+'/street_ground.png')
def graffiti(out,w=4096,h=512):
    b=np.array([92,86,104])*(.82+.2*noise(h,w,200)+.10*noise(h,w,3))[...,None]; o=Image.fromarray(b.clip(0,255).astype('u1')).convert('RGB'); d=ImageDraw.Draw(o)
    for yy in range(0,h,43): d.line((0,yy,w,yy),fill=(66,61,76),width=3); [d.line((xx,yy,xx,yy+43),fill=(66,61,76),width=3) for xx in range((yy//43%2)*60,w,120)]
    def spot(x,y,r,c):
        l=Image.new('L',(w,h),0); q=ImageDraw.Draw(l); q.ellipse((x-r,y-r*.62,x+r,y+r*.62),fill=210); [q.ellipse((x+r*a*np.cos(t)-s,y+r*.7*a*np.sin(t)-s,x+r*a*np.cos(t)+s,y+r*.7*a*np.sin(t)+s),fill=210) for a,t,s in zip(g.uniform(.8,1.35,26),g.uniform(0,6.28,26),g.uniform(4,20,26))]; o.paste(c,(0,0),l.filter(ImageFilter.GaussianBlur(5)))
    def tag(t,x,s,c1,c2,an=-4):
        f=F(s); n=ImageDraw.Draw(o).textlength(t,font=f); q=Image.new('RGBA',(int(n+s),int(s*1.7)),(0,0,0,0)); e=ImageDraw.Draw(q); e.text((s*.5+12,s*.85+12),t,font=f,anchor='lm',fill=(20,14,40,255),stroke_width=20,stroke_fill=(20,14,40,255)); e.text((s*.5,s*.85),t,font=f,anchor='lm',fill=(255,255,255,255),stroke_width=15,stroke_fill=(255,255,255,255)); m=Image.new('L',q.size,0); ImageDraw.Draw(m).text((s*.5,s*.85),t,font=f,anchor='lm',fill=255); yy=np.linspace(0,1,q.size[1])[:,None,None]; a=(np.array(c1)*(1-yy)+np.array(c2)*yy)*np.ones((1,q.size[0],1)); q.paste(Image.fromarray(a.astype('u1')).convert('RGBA'),(0,0),m); q=q.transform(q.size,Image.AFFINE,(1,.22,-s*.15,0,1,0),3).rotate(an,3,expand=True); o.paste(q,(int(x),int(h/2-q.size[1]/2)),q)
    for x,r,c in((330,300,(30,120,235)),(1240,330,(240,86,30)),(2040,340,(120,50,210)),(2920,330,(24,170,150)),(3750,300,(245,180,40))): spot(x,h*.5,r,c)
    tag('RIVAL',60,290,(255,222,70),(255,110,30)); tag('BALL',1070,290,(90,225,255),(30,90,240),3); tag('GOAL!',1985,225,(255,120,210),(130,60,235)); tag('STREET',2930,225,(170,255,120),(20,160,120),3); o.save(out+'/street_wall.png')
if __name__=='__main__': o=sys.argv[1]; L,W=(float(v) for v in(sys.argv[2:4] or (22,14))); asphalt(o,L,W,float((sys.argv[4:] or [1.6])[0])); graffiti(o)
