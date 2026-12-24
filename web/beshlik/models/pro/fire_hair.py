# Fire's hair: a lava mass with the sheet's own streams raised as relief, and separate flame tips cut from the sheet outlines
from skimage import measure, morphology
from PIL import Image as Im_
nd_=sheet_paint.nd; IMG=np.asarray(Im_.open(HERE+'/../../art/turn/fire.jpg').convert('RGB')).astype('f4'); FG=np.abs(IMG-IMG[5:15,5:15].mean((0,1))).max(-1)>38; FG=nd_.binary_opening(FG,iterations=1); HOT=FG&(IMG[...,0]-IMG[...,2]>70)
MS=np.array([(150,10,470,512),(160,34,440,530),(180,56,416,548),(200,72,404,562),(225,84,397,574),(250,90,395,580),(272,92,396,580),(292,92,400,576),(312,90,424,570),(335,82,440,556),(355,66,448,536),(370,42,456,514),(379,20,466,504)],'f8'); NP,NT=260,560
fp=lambda p:PchipInterpolator(MS[:,0],MS[:,1:])(np.clip(p,150,379)); pp=np.linspace(150,379,NP); q=fp(pp); th=np.linspace(0,2*np.pi,NT,endpoint=False); C_,S_=np.cos(th),np.sin(th); sg=lambda a,e:np.sign(a)*np.abs(a)**e
v=np.stack([q[:,:1]*sg(C_,.92),(q[:,1:2]+q[:,2:3])/2-CY+(q[:,2:3]-q[:,1:2])/2*sg(S_,.92),np.repeat((GR-pp)[:,None],NT,1)],-1); i=np.arange(NP*NT).reshape(NP,NT); j=np.roll(i,-1,1)
def nrm(v): a=np.roll(v,-1,1)-np.roll(v,1,1); b=np.gradient(v,axis=0); n=np.cross(a,b); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; return n*np.sign((n*(v-v.mean((0,1)))).sum(-1,keepdims=True)+1e-9)
n=nrm(v); c=SHEET(*(lambda w:(w[:,0],w[:,1]+CY,GR-w[:,2]))(v.reshape(-1,3)),n.reshape(-1,3),pw=7).reshape(NP,NT,3); g=nd_.gaussian_filter(c[...,1],(1.6,2.0),mode=('nearest','wrap')); r_=np.clip((g-.13)/.42,0,1); r_=r_*r_*(3-2*r_); fade=np.clip((pp-150)/14,0,1)*np.clip((379-pp)/12,0,1); face=np.clip((pp-262)/22,0,1)[:,None]*np.clip((-S_-.35)/.3,0,1); v2=v+n*(10*r_*fade[:,None]*(1-face)-1.5)[...,None]
paint(soft('Hair_Mass',v2.reshape(-1,3),np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4).tolist()+[tuple(i[0]),tuple(i[-1])],'hair'),n.reshape(-1,3),pw=7)
def tips(name,mask,inner,place,axis,rad=9,W=10.,k=1.45,small=22,grow=3):
    """each flame tip of an outline -> its own rounded solid; place(u,p,dist)->centre of the third axis"""
    R=mask&~inner; op=morphology.opening(mask,morphology.disk(rad)); lb,nl=nd_.label(mask&~op,np.ones((3,3))); sz=nd_.sum(mask,lb,range(1,nl+1)); keep=[a+1 for a in range(nl) if sz[a]>=small]; mk=np.isin(lb,keep)&~nd_.binary_dilation(inner,iterations=1); lb=lb*mk; idx=nd_.distance_transform_edt(lb==0,return_distances=False,return_indices=True); near=lb[idx[0],idx[1]]; dI=nd_.distance_transform_edt(~inner); cnt=0
    for a in keep:
        z=(near==a)&R
        if z.sum()<small: continue
        z=nd_.binary_dilation(z,iterations=grow)&mask; ys,xs=np.nonzero(z); y0,y1,x0,x1=ys.min()-4,ys.max()+5,xs.min()-4,xs.max()+5; z=z[y0:y1,x0:x1]; z=nd_.zoom(z.astype('f4'),2,order=1); z=nd_.gaussian_filter(z,1.3)>.47; sd_=(nd_.distance_transform_edt(z)-nd_.distance_transform_edt(~z))/2; sd_=nd_.gaussian_filter(sd_,1.2); t=np.arange(-17,17.5,.6); F=np.minimum(sd_,W)[...,None]*W-(t/k)**2
        V,T,_,_=measure.marching_cubes(np.pad(F,((1,1),(1,1),(1,1)),constant_values=-50),0); p=(V[:,0]-1)/2+y0; u=(V[:,1]-1)/2+x0; w=(V[:,2]-1)*.6-17; d=nd_.map_coordinates(dI,[p,u],order=1,mode='nearest'); cnt+=1; o,N_=place(u,p,d,w); paint(soft(f'{name}_{cnt:02d}',o,T.tolist(),'flame'),None,pw=3)
    return cnt
P_y,P_x=np.mgrid[0:1024,0:1536]; hr=P_y<386; prof=fp(P_y[:,0].astype(float)); lim=((P_y>=158)&(P_y<=376))
def pl_front(u,p,d,w): e=fp(p); y=(e[:,1]*.38+e[:,2]*.62)-CY+np.clip(d,0,60)*.75+w*(.55+.45*np.clip(1-d/30,0,1)); return np.stack([u-SHEET.cx,y,GR-p],1),np.stack([0*w,np.sign(w)+.0,0*w],1)
def pl_side(u,p,d,w): return np.stack([w,u-CY,GR-p],1),np.stack([np.sign(w),0*w,0*w],1)
nf=tips('Flame_Front',FG&hr&(P_x<360)&(P_x>20),lim&(np.abs(P_x-SHEET.cx)<prof[:,0][:,None]-9),pl_front,0)
ns=tips('Flame_Side',FG&hr&(P_x>=372)&(P_x<614),(lim&(P_x>prof[:,1][:,None]+0)&(P_x<prof[:,2][:,None]-9))|((P_x<440)&(P_y>205)),pl_side,1)
# a second pair of the side flames, turned outwards, so the crest is full from every angle
def turned(a,s): 
    def f(u,p,d,w): r=(u-CY)-46; X=w; return np.stack([X*math.cos(a)+s*r*math.sin(a),46+r*math.cos(a)-s*X*math.sin(a),GR-p-3-abs(s)*2],1),np.stack([np.sign(w)*math.cos(a),0*w-.25*np.sign(w)*s,0*w],1)
    return f
for s,N in((1,'L'),(-1,'R')):
    for k,a in enumerate((.42,.84)): tips(f'Flame_Back{k+1}_{N}',FG&hr&(P_x>=470)&(P_x<614),(lim&(P_x<prof[:,2][:,None]-12)),turned(a,s),1)
# arms and legs: tips from the front outline and from the back outline
def limb(y0,face): return lambda u,p,d,w:(np.stack([(u-SHEET.cx) if face<0 else (SHEET.bk-u),y0+w*.8+(0 if face<0 else 5),GR-p],1),np.stack([0*w,0*w+np.sign(w),0*w],1))
no=np.zeros_like(FG)
for f,(xa,xb,cx) in((-1,(15,350,183)),(1,(617,900,775))):
    arm=HOT&(P_y>452)&(P_y<545)&(P_x>xa)&(P_x<xb)&(np.abs(P_x-cx)>66); leg=HOT&(P_y>640)&(P_y<748)&(P_x>xa)&(P_x<xb)
    for nm,m_,y0 in(('Arm',arm,0.),('Leg',leg,14.)): core=nd_.binary_erosion(morphology.opening(m_,morphology.disk(9)),iterations=6); tips(f'Flame{nm}_{"F" if f<0 else "B"}',m_,core,limb(y0,f),0,rad=6,W=6.,k=1.,small=9,grow=2)
print('TIPS',nf,ns)
