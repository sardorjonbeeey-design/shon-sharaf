import cv2,numpy as np
S='/tmp/claude-0/s/263859103369/scratchpad/';O='/workspace/shon-sharaf/web/duel/assets/'
def poly(m,p,g=0): cv2.fillPoly(m,[np.array(p,np.int32)],255)
def fill(I,m,seed,amp):
    small=cv2.resize(I,(256,256),interpolation=cv2.INTER_AREA); ms=cv2.dilate(cv2.resize(m,(256,256)),np.ones((3,3)));
    lo=cv2.inpaint(small,ms,9,cv2.INPAINT_TELEA); lo=cv2.GaussianBlur(lo,(0,0),5); lo=cv2.resize(lo,(1024,1024),interpolation=cv2.INTER_CUBIC).astype(float)
    n=np.random.RandomState(seed); d=sum(cv2.resize(n.randn(k,k).astype(np.float32),(1024,1024),interpolation=cv2.INTER_CUBIC)*w for k,w in((12,1),(30,.6),(90,.35),(260,.2)))[...,None]*amp
    a=cv2.GaussianBlur(m,(0,0),5).astype(float)[...,None]/255; a=np.clip(a*1.6,0,1); return (I*(1-a)+(lo+d)*a).clip(0,255).astype(np.uint8)
I=cv2.imread(S+'f_ibox.png')[:1024,:1024]; m=np.zeros((1024,1024),np.uint8)
hsv=cv2.cvtColor(I,cv2.COLOR_BGR2HSV); cv2.imwrite(S+'ibox.jpg',I)
poly(m,[(85,380),(170,350),(490,600),(470,690),(420,790),(200,780),(110,640)]); poly(m,[(985,380),(900,350),(570,600),(570,690),(640,790),(860,790),(960,640)]); poly(m,[(180,740),(300,760),(520,800),(760,760),(860,740),(850,860),(700,985),(520,1010),(350,985),(210,870)])
s=fill(I,m,1,5).copy()
r=np.random.RandomState(4)                                    # a few ice cracks across the clean skin
L=[[(120,430),(230,520),(300,640),(280,770)],[(230,520),(380,560),(470,640)],[(300,640),(430,700),(530,720)],[(940,430),(830,530),(760,650),(790,770)],[(830,530),(690,570),(590,640)],[(760,650),(640,710),(530,720)],[(280,770),(400,860),(520,960)],[(790,770),(660,860),(520,960)]]
ov=s.copy()
for q in L: cv2.polylines(ov,[np.array(q,np.int32)],False,(250,238,205),4,cv2.LINE_AA)
a=cv2.GaussianBlur(m,(0,0),8).astype(float)[...,None]/255; s=(s*(1-.55*a)+ov*.55*a).astype(np.uint8)
cv2.imwrite(O+'ice_skin.webp',cv2.resize(s,(768,768),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,88])
J=cv2.imread(S+'f_sbox.png')[:1024,:1024]; cv2.imwrite(S+'sbox.jpg',J)
W=np.hstack([I,s,J]); cv2.imwrite(S+'look.jpg',W)
# ---- alpha: only the part of the head that moves is replaced
def save(name,img,al): 
    a=cv2.GaussianBlur(al,(0,0),9); cv2.imwrite(O+name,cv2.resize(np.dstack([img,a]),(768,768),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,90])
al=cv2.dilate(m,np.ones((25,25),np.uint8)); poly(al,[(120,330),(904,330),(985,640),(860,900),(700,1000),(340,1000),(180,900),(80,640)]); al[1000:]=0; save('ice_skin.webp',s,al)
sm=np.zeros((1024,1024),np.uint8); poly(sm,[(40,262),(200,262),(480,262),(560,262),(820,262),(985,290),(1000,520),(950,560),(870,690),(560,690),(150,690),(60,520),(30,400)]); poly(sm,[(120,730),(900,730),(900,860),(780,975),(250,975),(120,860)]); poly(sm,[(140,860),(880,860),(850,970),(180,970)])
hole=cv2.dilate(sm,np.ones((9,9),np.uint8)); rock=cv2.resize(J[330:400,120:480],(900,180))   # rock grain from his own brow
r=np.random.RandomState(11); pts=np.array([(90,340),(330,300),(560,330),(800,300),(960,380),(80,560),(210,700),(400,690),(520,600),(650,700),(850,690),(960,600),(150,840),(330,900),(520,880),(700,900),(880,840),(520,980),(520,420)],float)
yy,xx=np.mgrid[:1024,:1024].astype(np.float32); wob=lambda k,a:cv2.resize(r.randn(k,k).astype(np.float32),(1024,1024),interpolation=cv2.INTER_CUBIC)*a
xw=xx+wob(14,14)+wob(50,4); yw=yy+wob(14,14)+wob(50,4); D=np.stack([np.hypot(xw-p[0],yw-p[1]) for p in pts]); o=np.argsort(D,0); d1=np.take_along_axis(D,o[:1],0)[0]; d2=np.take_along_axis(D,o[1:2],0)[0]; ed=d2-d1; lv=r.uniform(-13,13,len(pts))[o[0]]
grain=wob(400,5)+wob(130,6)+wob(40,6); lum=lv+grain-34*np.exp(-(ed/7)**2)+10*np.exp(-((ed-16)/9)**2); base=np.array([138,124,117.])*(1.02-.20*(yy[...,None]/1024))
t=(base+lum[...,None]).clip(0,255); h=cv2.GaussianBlur(hole,(0,0),14).astype(float)[...,None]/255; al=np.zeros_like(m); poly(al,[(30,275),(995,275),(1000,560),(930,720),(890,830),(780,892),(250,892),(130,830),(80,720),(20,560)]); h=cv2.GaussianBlur(al,(0,0),16).astype(float)[...,None]/255; t=(J*(1-h)+t*h).astype(np.uint8)
al=np.zeros_like(m); poly(al,[(30,275),(995,275),(1000,560),(930,720),(890,830),(780,892),(250,892),(130,830),(80,720),(20,560)]); save('stone_skin.webp',t,al)
# moving stones: two brows and the lower lip, cut from the original drawing
sp=np.zeros((512,1024,4),np.uint8)
def cut(p,x0,y0,w,h,X,Y):
    k=np.zeros_like(m); poly(k,p); k=cv2.GaussianBlur(k,(0,0),2); sp[Y:Y+h,X:X+w,:3]=J[y0:y0+h,x0:x0+w]; sp[Y:Y+h,X:X+w,3]=k[y0:y0+h,x0:x0+w]
cut([(82,385),(95,325),(165,300),(425,300),(480,318),(500,390),(492,465),(440,494),(150,490),(100,460)],70,290,450,215,0,0)
cut([(532,390),(545,320),(585,300),(850,298),(925,335),(945,400),(945,470),(880,488),(600,492),(545,470)],520,290,450,215,512,0)
cut([(165,838),(320,772),(700,772),(870,838),(800,925),(235,925)],140,760,750,180,0,256)
cv2.imwrite(O+'stone_parts.webp',sp,[cv2.IMWRITE_WEBP_QUALITY,92])
b=np.full((512,1024,3),200,np.uint8); aa=sp[...,3:]/255.; b=(b*(1-aa)+sp[...,:3]*aa).astype(np.uint8); cv2.imwrite(S+'look.jpg',np.hstack([t,cv2.resize(b,(1024,512)).repeat(1,0) if False else np.vstack([b,b])]))
