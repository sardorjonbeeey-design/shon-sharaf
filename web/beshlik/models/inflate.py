#!/usr/bin/env python3
"""Stone in 3D, built straight from the locked art -> tosh.glb
Every body part is an outline in art pixels (PL). It is inflated into a closed solid along the art camera's rays, so from
that camera the outline is exact; rock relief comes from the drawn cracks; the art is the paint (front, back, sides)."""
import io,json,struct,numpy as np,fast_simplification
from multiprocessing import Pool
from PIL import Image,ImageDraw
from skimage.measure import marching_cubes
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf,binary_erosion,map_coordinates
ART=Image.open('../art/element_03_tosh.jpg').convert('RGB'); AW,AH=ART.size
AZ,TY,CY,DH,TF=-.38,2.33,.71,7.,2.6/7.      # camera: azimuth, target height, camera height, distance, tan(half fov)
E=np.array([np.sin(AZ)*DH,CY,np.cos(AZ)*DH]); fw=np.array([0,TY,0])-E; fw/=np.linalg.norm(fw)
rt=np.cross(fw,[0,1,0]); rt/=np.linalg.norm(rt); up=np.cross(rt,fw); K=AH/2/TF
def proj(v): d=v-E; z=d@fw; return np.c_[AW/2+K*(d@rt)/z,AH/2-K*(d@up)/z],z
def unproj(q,z): return E+z[:,None]*(fw+((q[:,0]-AW/2)/K)[:,None]*rt-((q[:,1]-AH/2)/K)[:,None]*up)
PL=dict(
head=[(469,273),(498,263),(497,233),(501,221),(550,220),(559,203),(581,202),(593,189),(630,205),(650,223),(661,248),(683,260),(713,313),(703,337),(710,373),(703,407),(690,410),(640,390),(553,347),(493,317),(468,295)],
shoulderR=[(169,407),(165,370),(183,330),(170,298),(190,268),(249,235),(280,258),(325,243),(385,227),(418,243),(430,270),(470,310),(500,360),(501,410),(480,434),(455,433),(420,395),(407,372),(340,362),(270,360),(215,375)],
shoulderL=[(712,356),(750,343),(748,322),(762,315),(795,327),(855,317),(893,350),(898,385),(930,415),(952,495),(950,520),(928,545),(893,505),(885,520),(845,470),(790,410),(750,385),(716,372)],
shirt=[(467,297),(497,315),(560,345),(630,380),(690,408),(728,398),(738,378),(752,392),(800,380),(870,400),(930,500),(928,580),(946,612),(943,624),(828,683),(838,740),(834,816),(760,790),(640,750),(540,735),(430,757),(425,742),(434,690),(410,640),(368,625),(385,600),(380,570),(350,520),(300,480),(230,458),(160,465),(110,500),(99,525),(92,500),(105,470),(150,430),(170,405),(215,340),(330,290),(430,285)],
shorts=[(430,745),(540,715),(640,725),(760,760),(832,790),(838,850),(855,955),(853,973),(827,983),(790,958),(740,962),(667,987),(627,1012),(615,1000),(600,993),(567,1001),(585,960),(600,930),(533,892),(467,883),(420,887),(380,903),(395,860)],
fistR=[(110,527),(124,492),(148,470),(205,461),(255,469),(300,491),(336,524),(360,565),(366,600),(363,647),(407,687),(413,723),(400,740),(433,773),(433,820),(407,873),(380,910),(333,933),(313,947),(273,977),(247,977),(207,1000),(160,990),(80,947),(77,923),(50,910),(37,840),(27,780),(27,733),(33,687),(50,647),(33,613),(40,587),(67,570),(70,533),(87,525)],
fistL=[(820,650),(880,620),(925,620),(940,672),(960,680),(1005,720),(1037,780),(1070,880),(1060,920),(1067,960),(1067,1000),(1033,1033),(960,1087),(907,1093),(860,1070),(837,1053),(833,1003),(873,990),(873,950),(860,900),(840,850),(825,760)],
shinR=[(353,923),(357,950),(347,980),(287,1027),(277,1080),(280,1103),(260,1140),(263,1173),(280,1215),(380,1240),(460,1227),(493,1197),(503,1150),(557,1100),(567,1040),(560,1000),(600,960),(600,915),(580,850),(500,820),(400,830),(360,880)],
shinL=[(643,975),(647,1030),(620,1040),(595,1107),(613,1167),(633,1193),(643,1233),(673,1239),(727,1235),(820,1220),(837,1153),(833,1093),(823,1080),(827,1000),(822,930),(740,890),(660,910)],
bootR=[(293,1173),(313,1157),(360,1150),(420,1167),(433,1200),(470,1217),(481,1233),(477,1287),(477,1333),(463,1373),(427,1387),(393,1383),(280,1377),(230,1383),(207,1380),(200,1360),(183,1340),(187,1310),(200,1273),(243,1233),(247,1203),(273,1181)],
bootL=[(608,1200),(630,1195),(643,1230),(673,1239),(727,1207),(733,1187),(767,1172),(810,1173),(823,1193),(843,1210),(893,1257),(953,1287),(967,1327),(960,1350),(943,1377),(873,1383),(813,1383),(787,1380),(693,1372),(617,1367),(595,1333),(593,1313),(603,1287),(610,1247)])
OCC=dict(head=['shirt'],shirt=['shoulderR','shoulderL','fistR','head'],shorts=['shirt','fistR'],fistL=['shirt','shorts'],shinR=['bootR','shorts'],shinL=['bootL','shorts'],fistR=[],shoulderR=['head'],shoulderL=['head'],bootR=[],bootL=[])
# group, depth centre, slope of depth across the body, thickness front/back, roundness radius, faces
B=dict(head=('head',0,0,105,120,125,16000),shoulderR=('armR',-120,.15,150,120,125,14000),shoulderL=('armL',70,.15,125,115,110,12000),shirt=('body',0,.3,175,190,175,16000),shorts=('hips',5,.3,165,185,150,12000),
 fistR=('armR',-165,0,175,165,165,24000),fistL=('armL',85,0,120,125,120,18000),shinR=('legR',-50,0,115,120,115,15000),shinL=('legL',35,0,100,110,100,14000),bootR=('legR',-95,0,190,110,120,12000),bootL=('legL',30,0,105,105,95,12000))
# hidden continuation, so cut edges (hems, cuffs, ankles) stay thick instead of tapering
EXT=dict(shirt=[[(430,740),(425,930),(840,950),(834,800)],[(92,500),(60,680),(260,780),(400,700),(400,600),(230,440)],[(828,683),(860,800),(1000,720),(943,600)]],shorts=[[(380,890),(330,1050),(560,1150),(627,1012),(600,900)],[(620,1000),(610,1130),(890,1110),(855,955)],[(430,760),(425,600),(840,640),(835,800)]],
 shoulderR=[[(165,390),(150,540),(470,580),(490,420)]],shoulderL=[[(745,385),(800,600),(900,660),(935,530)]],fistR=[[(120,540),(90,340),(340,320),(367,600)]],fistL=[[(822,660),(810,520),(930,500),(935,640)]],
 shinR=[[(353,923),(350,740),(600,740),(600,915)],[(280,1200),(270,1330),(490,1330),(495,1190)]],shinL=[[(650,985),(640,800),(830,800),(822,940)],[(640,1220),(630,1340),(830,1340),(822,1210)]],head=[[(480,310),(470,480),(710,520),(708,380)]],
 bootR=[[(195,1370),(195,1470),(470,1470),(470,1360)],[(300,1180),(300,1080),(430,1080),(440,1200)]],bootL=[[(605,1360),(605,1460),(955,1460),(955,1360)],[(625,1210),(630,1110),(820,1110),(825,1200)]])
ADD=dict(shirt=[[(99,525),(120,600),(250,640),(345,600),(350,520),(300,480),(230,458),(160,465),(110,500)]])
PX=DH/K; PAD=60
def mask(ps,s=1,pad=0):
    im=Image.new('L',(AW//s+2*pad,AH//s+2*pad)); d=ImageDraw.Draw(im)
    for p in ps: d.polygon([(x/s+pad,y/s+pad) for x,y in p],fill=255)
    return np.array(im)>0
RGB=np.array(ART).astype(float); LUM=RGB.mean(-1)
def thick(L):
    """front and back thickness over the art, in px"""
    g,d0,sl,tf,tb,R,nf=B[L]; e=mask([PL[L]]+EXT.get(L,[])+ADD.get(L,[]),1,120); D=gf(edt(e),5)[120:-120,120:-120]; u=np.clip(D/R,0,1); r=np.sqrt(1-(1-u)**2)
    rel=0
    if L in('head','shoulderR','shoulderL','fistR','fistL','shinR','shinL'):
        a,b=gf(LUM,2.2),gf(LUM,17); rel=gf(np.clip((b-a)/42,0,1),1.2)*20-gf(np.clip((gf(LUM,6)-gf(LUM,24))/40,0,1),2)*12
        if L=='head': m=gf(mask([[(548,275),(640,290),(705,305),(705,355),(640,350),(548,335)]]).astype(float),5); rel=rel*(1-m)
        rel=rel*np.clip(r*1.6-.3,0,1)
    elif L[:4]=='boot': rel=gf(np.clip((gf(LUM,9)-gf(LUM,1.6))/25,0,1),1)*6*np.clip(r*1.6-.4,0,1)
    x=np.arange(AW)[None]; c=d0+sl*(x-np.mean([p[0] for p in PL[L]])); return c+0*r,tf*r-rel,tb*r-rel*.8
def tex(L):
    m=mask([PL[L]]+ADD.get(L,[])); im=Image.fromarray(m); d=ImageDraw.Draw(im)
    for o in OCC[L]: d.polygon(PL[o],fill=0); d.line(PL[o]+[PL[o][0]],fill=0,width=3)
    m=binary_erosion(np.array(im),iterations=1); a=RGB.copy()
    rim=~binary_erosion(mask([PL[L]]+ADD.get(L,[])),iterations=16); m&=~(rim&((a[...,0]<38)&(a[...,2]<48) if L=='shirt' else ((a[...,0]<38)&(a[...,2]-a[...,0]>22))|((a[...,0]<85)&(a[...,2]-a[...,0]>58)&(a[...,1]<a[...,2]-30))) if L!='shorts' else rim&(a[...,0]<38)&(a[...,2]<95)); m=binary_erosion(m,iterations=1)
    blue=(a[...,2]-a[...,0]>75)&(a[...,2]>95)
    def fill(a,m):
        D,_=edt(~m,return_indices=True); src=m&binary_erosion(blue,iterations=3) if L=='shirt' else m; ix=edt(~src,return_indices=True)[1]; f=a[ix[0],ix[1]]; b=np.stack([gf(f[...,i],9) for i in range(3)],-1); w=np.clip(D/14,0,1)[...,None]; f=np.where(m[...,None],a,f); return f*(1-w)+b*w
    q=np.array(PL[L]); lo=np.maximum(q.min(0)-70,0); hi=np.minimum(q.max(0)+70,[AW,AH]); crop=lambda f: Image.fromarray(f.clip(0,255).astype(np.uint8)).crop((*map(int,lo),*map(int,hi)))
    f=fill(a,m); f2=None
    if L=='shirt': # back: no collar V, number the right way round
        n=mask([[(668,460),(722,460),(748,640),(676,636)]]); v=mask([[(455,310),(560,372),(640,412),(700,436),(748,425),(765,370),(740,330),(700,430),(560,340),(490,290)],[(470,290),(760,380),(740,440),(690,440),(560,380),(470,325)]])
        g=fill(a,m&~n&~v); al=np.clip((a.min(-1)-70)/90,0,1)*n; al=al[:,::-1]; col=np.array([225,228,245.]); sh=(707-(AW-1-707)); al=np.roll(al,sh-120,1)[...,None]; f2=g*(1-al)+col*al
    if L=='head': # back of the head: plain rock from the fist
        x0,y0=map(int,lo); w,h=(int(hi[i]-lo[i]) for i in(0,1)); r=np.array(ART.crop((95,590,405,960)).resize((w,h),3)).astype(float); f2=f.copy(); f2[y0:y0+h,x0:x0+w]=r*np.array([.95,.96,1.])
        top=np.clip((270-np.arange(AH))/25,0,1)[:,None,None]; f2=f2*(1-top)+f*top
    return crop(f),(crop(f2) if f2 is not None else None),lo,hi
def solid(a):
    L,c,tf,tb=a; g,*_,nf=B[L]; s=4; q=np.array(PL[L]); lo=q.min(0)-16; hi=q.max(0)+16
    m=mask([PL[L]]+ADD.get(L,[]),1,PAD); sd=gf((edt(~m)-edt(m)).astype(float),1.4)
    xs=np.arange(lo[0],hi[0],s); ys=np.arange(lo[1],hi[1],s); X,Y=np.meshgrid(xs,ys); at=lambda f,pad=0: map_coordinates(f,[Y+pad,X+pad],order=1,mode='nearest')
    C,TF_,TB_,SD=at(c),at(tf),at(tb),at(sd,PAD); d=np.arange((C-TF_).min()-14,(C+TB_).max()+14,s)[:,None,None]
    f=np.maximum(C-TF_-d,d-C-TB_); k=9.; F=np.where(True,np.maximum(f,SD)+np.maximum(k-np.abs(f-SD),0)**2/(4*k),0).astype(np.float32); F=np.clip(F,-30,30)
    v,t,_,_=marching_cubes(gf(F,.55),0,spacing=(s,s,s)); v=v.astype(np.float32); t=t.astype(np.uint32)
    if len(t)>nf: v,t=fast_simplification.simplify(v,t,target_count=nf,agg=7)
    S_=gf(F,2.2); gr=np.stack(np.gradient(S_),0); n=np.stack([map_coordinates(gr[i],(v/s).T,order=1) for i in range(3)],-1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    dd=v[:,0]+float(d.flat[0]); x=v[:,2]+lo[0]; y=v[:,1]+lo[1]; cc=map_coordinates(c,[y,x],order=1,mode='nearest')
    return L,np.c_[x,y],dd,t,np.c_[n[:,2],-n[:,1],-n[:,0]],dd-cc   # normal as right, up, towards the viewer
def vnorm(v,t):
    f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); n=np.zeros_like(v)
    for k in range(3):
        for a in range(3): n[:,a]+=np.bincount(t[:,k],f[:,a],len(v))
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def glb(parts,texs,path):
    J=dict(asset=dict(version='2.0'),extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[],textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]); B=bytearray()
    def bv(b,t=None,st=None):
        while len(B)%4: B.append(0)
        v=dict(buffer=0,byteOffset=len(B),byteLength=len(b)); t and v.update(target=t); st and v.update(byteStride=st); B.extend(b); J['bufferViews'].append(v); return len(J['bufferViews'])-1
    def acc(a,ct,ty,norm=False,**k): J['accessors'].append(dict(bufferView=bv(a.tobytes(),34963 if ty=='SCALAR' else 34962,None if ty=='SCALAR' else a.strides[0]),componentType=ct,count=len(a),type=ty,**({'normalized':True} if norm else {}),**k)); return len(J['accessors'])-1
    ti={}
    def img(im):
        o=io.BytesIO(); im.save(o,'JPEG',quality=91,subsampling=0); J['images'].append(dict(bufferView=bv(o.getvalue()),mimeType='image/jpeg')); J['textures'].append(dict(source=len(J['images'])-1,sampler=0)); return dict(index=len(J['textures'])-1)
    for L,(im,im2,_,_) in texs.items():
        m=dict(name=L,pbrMetallicRoughness=dict(baseColorTexture=img(im)))
        if im2: m.update(emissiveTexture=img(im2))
        ti[L]=len(J['materials']); J['materials'].append(m)
    for name,L,v,t,n,c,uv,uv2 in parts:
        v=v.astype('<f4'); n=np.c_[(n*127).round().astype('i1'),np.zeros(len(n),'i1')]; c=(np.clip(c,0,1)*255).round().astype('u1'); uv,uv2=((np.clip(u,0,1)*65535).round().astype('<u2') for u in(uv,uv2))
        at=dict(POSITION=acc(v,5126,'VEC3',min=v.min(0).tolist(),max=v.max(0).tolist()),NORMAL=acc(n,5120,'VEC3',True),COLOR_0=acc(c,5121,'VEC4',True),TEXCOORD_0=acc(uv,5123,'VEC2',True),TEXCOORD_1=acc(uv2,5123,'VEC2',True))
        J['meshes'].append(dict(primitives=[dict(attributes=at,indices=acc(t.astype('<u4').reshape(-1),5125,'SCALAR'),material=ti[L])])); J['nodes'].append(dict(name=name,mesh=len(J['meshes'])-1)); J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    while len(B)%4: B.append(0)
    J['buffers']=[dict(byteLength=len(B))]; j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(B))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(B),b'BIN\0')+B)

SIDE=dict(shirt=560,shorts=610,head=600,fistR=230,fistL=950,shoulderR=330,shoulderL=850,shinR=425,shinL=725,bootR=335,bootL=780)
if __name__=='__main__':
    with Pool(4) as pool: TH=dict(zip(PL,pool.map(thick,PL))); TX=dict(zip(PL,pool.map(tex,PL)))
    # whatever the art hides stays behind what hides it
    for L in ['fistR','bootR','bootL','head','shoulderR','shoulderL','shirt','shorts','fistL','shinR','shinL']:
        c,tf,tb=TH[L]; need=np.zeros_like(tf); me=mask([PL[L]]+ADD.get(L,[]))
        for o in OCC[L]:
            m=mask([PL[o]])&me; c2,f2,_=TH[o]; need=np.where(m,np.maximum(need,(c-tf)*-1+(c2-f2)+7),need)
        need=np.maximum(need,0); need=np.maximum(gf(need,7),need); lim=tf+tb-24; print(L,'pushed',int(need.max()),'over limit px',int((need>lim)[me].sum())); TH[L]=(c,tf-np.minimum(need,np.maximum(lim,0)),tb)
    with Pool(4) as pool: R=pool.map(solid,[(L,*TH[L]) for L in PL],chunksize=1)
    out=[]
    for L,q,d,t,n,dc in R:
        w=unproj(q,DH+d*PX); nn=vnorm(w,t); world=n[:,:1]*rt+n[:,1:2]*up-n[:,2:]*fw
        if (nn*world).sum(1).mean()<0: t=t[:,::-1]; nn=-nn
        im,_,lo,hi=TX[L]; mat='boot' if L[:4]=='boot' else 'cloth' if L in('shirt','shorts') else 'rock'
        out.append((f'{B[L][0]}__{L}__{mat}',L,w,t,nn,np.c_[n*.5+.5,np.ones(len(n))],(q-lo)/(hi-lo),(np.c_[SIDE[L]+dc*(.5 if L in('shirt','shorts') else 1),q[:,1]]-lo)/(hi-lo)))
    glb(out,TX,'tosh.glb'); print('faces',sum(len(o[3]) for o in out))
