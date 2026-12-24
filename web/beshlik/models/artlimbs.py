#!/usr/bin/env python3
"""Forearms with fists and shins cut from the locked art: artlimbs.py <id> -> <id>_limbs.bin (gz) + .jpg + .json
Each outline becomes a round closed tube (half as deep as it is wide); the art is the paint in front and folds round to the back."""
import sys,json,gzip,struct,numpy as np
from PIL import Image,ImageDraw
from arthead import solid,gf,edt,nd,C,PXU
A={ # name: outline in art px (loose: cloth and background are cut away by colour), joint px (sleeve opening / boot opening)
'ice':dict(armR=([(275,622),(340,640),(395,672),(425,712),(440,780),(425,850),(320,890),(245,870),(220,700)],(350,650)),armL=([(722,750),(778,690),(830,740),(870,900),(840,955),(750,930),(715,800)],(750,720)),shin=([(575,1020),(735,1020),(735,1180),(690,1190),(660,1240),(590,1240),(575,1130)],(650,1225))),
'fire':dict(armR=([(318,590),(370,612),(420,650),(440,700),(445,780),(400,860),(300,860),(230,720),(230,500),(310,520)],(385,640)),armL=([(722,745),(775,712),(860,720),(880,940),(820,975),(740,900),(715,800)],(748,730)),shin=([(590,1018),(760,1018),(780,1120),(745,1180),(690,1180),(660,1240),(600,1250),(570,1120)],(655,1225))),
'lightning':dict(armR=([(372,628),(418,690),(375,752),(335,795),(245,805),(172,745),(172,640),(225,600),(315,600)],(395,680)),armL=([(722,770),(760,745),(800,790),(870,800),(905,860),(880,930),(820,945),(780,905),(760,840)],(740,755)),shin=([(650,1060),(775,1035),(795,1110),(790,1160),(742,1205),(718,1245),(690,1235),(668,1160)],(715,1240))),
'water':dict(armR=([(350,625),(400,640),(450,680),(455,720),(400,760),(390,830),(300,850),(180,830),(180,650),(240,630),(310,690)],(405,660)),shin=([(605,1015),(742,1008),(738,1080),(728,1180),(695,1185),(650,1225),(600,1235),(598,1160),(590,1080)],(660,1225))),
'wind':dict(armR=([(385,610),(430,640),(480,680),(470,705),(400,705),(330,680),(190,715),(120,570),(230,490),(330,560)],(440,650)),shin=([(585,980),(725,970),(735,1120),(690,1190),(640,1250),(590,1240),(580,1100)],(650,1225))),
'sand':dict(armR=([(350,610),(400,640),(450,690),(470,740),(440,800),(330,815),(240,790),(170,650),(170,590),(240,600),(320,650)],(405,645)),armL=([(715,740),(765,695),(830,790),(890,900),(850,965),(770,940),(740,850)],(740,718)),shin=([(610,1015),(740,1010),(745,1180),(690,1190),(640,1240),(610,1240)],(665,1225))),
'shadow':dict(armR=([(345,590),(400,610),(450,660),(460,700),(420,800),(270,850),(130,830),(100,640),(200,560),(270,500),(330,560)],(405,640)),armL=([(722,725),(775,680),(850,760),(920,880),(900,960),(820,970),(750,860)],(748,705)),shin=([(598,1018),(745,1012),(752,1100),(740,1170),(700,1185),(655,1225),(620,1235),(612,1160),(575,1110),(592,1070)],(655,1225))),
'tree':dict(armR=([(300,615),(360,640),(410,690),(430,750),(435,850),(380,890),(280,880),(240,700),(270,620)],(360,645)),armL=([(720,735),(775,700),(830,780),(870,900),(840,950),(780,930),(740,830)],(748,715)),shin=([(595,1015),(730,1010),(760,1100),(740,1180),(690,1190),(640,1250),(600,1240),(580,1100)],(655,1225))),
'iron':dict(armR=([(195,628),(330,645),(400,705),(470,715),(482,800),(440,905),(370,955),(300,930),(215,870),(140,790),(128,690),(150,640)],(315,635)),armL=([(790,762),(830,747),(880,775),(945,810),(935,850),(1000,960),(985,1040),(920,1065),(860,1020),(800,920),(790,850),(815,800)],(812,735)),shin=([(625,1055),(810,1035),(812,1100),(828,1110),(822,1190),(790,1200),(775,1235),(640,1250),(622,1180),(605,1110)],(715,1235)))}
THR=dict(ice=112,fire=80,lightning=58,water=100,wind=112,sand=92,shadow=56,tree=52,iron=62)
def piece(k,name,I,poly,H,W):
    im=Image.new('L',(W,H)); ImageDraw.Draw(im).polygon(poly,fill=1); m=np.array(im)>0; r,g,b=I[...,0],I[...,1],I[...,2]; mn=I.min(-1); mx=I.max(-1)
    white=(mn>(150 if k!='iron' else 188))&(mx-mn<(75 if k not in('ice','water','wind') else 45)); blue=(b>95)&(r<62)&(g<(95 if k not in('water','ice') else 72))&(b>g*1.7) if k!='shadow' else (b>120)&(r<50)
    if k=='iron': white&=False
    cloth=nd.binary_opening(white|blue,iterations=2 if k!='iron' else 4); cloth=nd.binary_dilation(cloth,iterations=3) if k not in('iron',) else cloth
    tight=k=='iron' or (k,name) in(('water','shin'),('shadow','shin'),('lightning','shin'),('lightning','armL')); key=np.maximum(r,np.where(g>b*1.35,g,0)) if k=='tree' else I.mean(-1); m=m&(key>(45 if k=='iron' else 0)) if tight else m&~cloth&(key>THR[k]); m=nd.binary_opening(m,iterations=3); lb,n=nd.label(m); m=lb==np.argmax(np.bincount(lb.flat)[1:])+1; return nd.binary_fill_holes(nd.binary_closing(np.pad(m,20),iterations=8)[20:-20,20:-20]&(np.array(im)>0))
def make(k):
    I=np.array(Image.open(f"../art/element_{C[k]['a']}.jpg").convert('RGB')).astype(np.float32); H,W=I.shape[:2]; Y0,Y1=470,1290; out=[]; body=b''; M=np.zeros((H,W),bool); L=I.mean(-1)
    for name,(poly,jt) in A[k].items():
        m=piece(k,name,I,poly,H,W); M|=m; D=edt(np.pad(m,1))[1:-1,1:-1]; D=gf(D,2.5); R=min(D.max(),78); r=np.sqrt(np.clip(1-(1-np.clip(D/R,0,1))**2,0,1)); rel=np.clip(gf(L,2.2)-gf(L,14),-35,35)/35*np.clip(D/14,0,1)*7
        x,y,z,t,n=solid(m,r*R*.95+rel,r*R*.95,np.zeros((H,W)),3.,14000 if name!='shin' else 8000); ro=m.sum(1); xc=gf(np.where(ro>0,(m*np.arange(W)).sum(1)/np.maximum(ro,1),np.nan_to_num((m*np.arange(W)).sum()/m.sum())),6); hw=gf(ro/2.,6)*.8; Y=np.clip(y,0,H-1); a=np.interp(Y,np.arange(H),xc); w=np.maximum(np.interp(Y,np.arange(H),hw),8); o_=.8*z+.4*(x-a); u2=np.stack([a+np.clip(o_,-w,w),y],1); fr=np.clip((z/np.maximum(R*nd.map_coordinates(r+.05,[y,x],order=1,mode='nearest'),6)-.18)/.3,0,1); uv=lambda q:np.clip((q-[0,Y0])/[W,Y1-Y0],0,1)
        for nm,sx in((('shinL',1),('shinR',-1)) if name=='shin' else ((name,1),)):
            v=np.stack([(x-jt[0])/PXU*sx,(jt[1]-y)/PXU,z/PXU],1); nn=n*[sx,1,1]; tt=t if np.einsum('ij,ij->i',np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),nn[t[:,0]]).mean()>0 else t[:,::-1]
            out.append(dict(n=nm,top=float(v[:,1].max()),bot=float(v[:,1].min()))); body+=struct.pack('<II',len(v),len(tt)*3)+v.astype('<f4').tobytes()+tt.astype('<u4').tobytes()+(np.c_[uv(np.stack([x,y],1)),uv(u2)]*65535).astype('<u2').tobytes()+np.c_[nn*127,np.zeros(len(v))].astype('i1').tobytes()+np.c_[fr*255,0*x,0*x+255,0*x].astype('u1').tobytes()
    core=nd.binary_erosion(M,iterations=3); ix=edt(~core,return_indices=True)[1]; T1=I[ix[0],ix[1]]; Image.fromarray(T1[Y0:Y1].clip(0,255).astype('u1')).save(k+'_limbs.jpg',quality=88,subsampling=0); Image.fromarray(np.where(M[...,None],I,[255,0,255])[Y0:Y1].astype('u1')).save(f'/tmp/claude-0/s/568634199091/scratchpad/lm_{k}.png')
    open(k+'_limbs.bin','wb').write(gzip.compress(body,9)); json.dump(out,open(k+'_limbs.json','w')); print(k,[(o['n'],round(o['top'],2),round(o['bot'],2)) for o in out])
if __name__=='__main__':
    for k in sys.argv[1:]: make(k)
