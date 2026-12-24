# Fire's hair: a lava mass with the sheet's own streams raised as relief, and separate flame tips cut from the sheet outlines
from skimage import measure, morphology
from PIL import Image as Im_
IMG=np.asarray(Im_.open(HERE+'/../../art/turn/fire.jpg').convert('RGB')).astype('f4'); FG=np.abs(IMG-IMG[5:15,5:15].mean((0,1))).max(-1)>38; FG=nd_.binary_opening(FG,iterations=1); HOT=FG&(IMG[...,0]-IMG[...,2]>70)
def tips(name,mask,inner,place,axis,rad=9,W=10.,k=1.15,small=22,grow=3):
    """each flame tip of an outline -> its own rounded solid; place(u,p,dist)->centre of the third axis"""
    R=mask&~inner; op=morphology.opening(mask,morphology.disk(rad)); lb,nl=nd_.label(mask&~op,np.ones((3,3))); sz=nd_.sum(mask,lb,range(1,nl+1)); keep=[a+1 for a in range(nl) if sz[a]>=small]; mk=np.isin(lb,keep)&~nd_.binary_dilation(inner,iterations=1); lb=lb*mk; idx=nd_.distance_transform_edt(lb==0,return_distances=False,return_indices=True); near=lb[idx[0],idx[1]]; dI=nd_.distance_transform_edt(~inner); cnt=0
    for a in keep:
        z=(near==a)&R
        if z.sum()<small: continue
        z=nd_.binary_dilation(z,iterations=grow)&mask; ys,xs=np.nonzero(z); y0,y1,x0,x1=ys.min()-4,ys.max()+5,xs.min()-4,xs.max()+5; z=z[y0:y1,x0:x1]; z=nd_.zoom(z.astype('f4'),2,order=1); z=nd_.gaussian_filter(z,1.3)>.47; sd_=(nd_.distance_transform_edt(z)-nd_.distance_transform_edt(~z))/2; sd_=nd_.gaussian_filter(sd_,1.2); t=np.arange(-17,17.5,.6); F=np.minimum(sd_,W)[...,None]*W-(t/k)**2
        V,T,_,_=measure.marching_cubes(np.pad(F,((1,1),(1,1),(1,1)),constant_values=-50),0); p=(V[:,0]-1)/2+y0; u=(V[:,1]-1)/2+x0; w=(V[:,2]-1)*.6-17; d=nd_.map_coordinates(dI,[p,u],order=1,mode='nearest'); cnt+=1; o,N_=place(u,p,d,w); paint(soft(f'{name}_{cnt:02d}',o,T.tolist(),'flame'),None,pw=3,dy=FY-CY)
    return cnt
P_y,P_x=np.mgrid[0:1024,0:1536]; hr=P_y<374; prof=fp(P_y[:,0].astype(float)); lim=((P_y>=158)&(P_y<=380))
def pl_front(u,p,d,w): e=fp(p); y=(e[:,1]*.47+e[:,2]*.53)-FY+np.clip(d,0,60)*.75+w*(.55+.45*np.clip(1-d/30,0,1)); return np.stack([u-SHEET.cx,y,GR-p],1),np.stack([0*w,np.sign(w)+.0,0*w],1)
def pl_side(u,p,d,w): return np.stack([w,u-FY,GR-p],1),np.stack([np.sign(w),0*w,0*w],1)
nf=tips('Flame_Front',FG&hr&(P_x<360)&(P_x>20),lim&(np.abs(P_x-SHEET.cx)<prof[:,0][:,None]-9),pl_front,0)
ns=tips('Flame_Side',FG&hr&(P_x>=372)&(P_x<614),((P_x<425)&(P_y>172))|(lim&(P_x>prof[:,1][:,None]+0)&(P_x<prof[:,2][:,None]-9))|((P_x<440)&(P_y>205)),pl_side,1)
# a second pair of the side flames, turned outwards, so the crest is full from every angle
def turned(a,s): 
    def f(u,p,d,w): r=((u-FY)-46)*(1-.10*abs(s*a)); X=w; return np.stack([X*math.cos(a)+s*r*math.sin(a),46+r*math.cos(a)-s*X*math.sin(a),GR-p-3-abs(s)*2],1),np.stack([np.sign(w)*math.cos(a),0*w-.25*np.sign(w)*s,0*w],1)
    return f
for s,N in((1,'L'),(-1,'R')):
    for k,a in enumerate((.62,)): tips(f'Flame_Back{k+1}_{N}',FG&hr&(P_x>=470)&(P_x<614),(lim&(P_x<prof[:,2][:,None]-12)),turned(a,s),1,k=.75)
# arms and legs: tips from the front outline and from the back outline
def limb(y0,face): return lambda u,p,d,w:(np.stack([(u-SHEET.cx) if face<0 else (SHEET.bk-u),y0+w*.8+(0 if face<0 else 5),GR-p],1),np.stack([0*w,0*w+np.sign(w),0*w],1))
no=np.zeros_like(FG)
for f,(xa,xb,cx) in((-1,(15,350,183)),(1,(617,900,775))):
    arm=HOT&(P_y>452)&(P_y<545)&(P_x>xa)&(P_x<xb)&(np.abs(P_x-cx)>66); leg=HOT&(P_y>640)&(P_y<748)&(P_x>xa)&(P_x<xb)
    for nm,m_,y0 in(('Arm',arm,0.),('Leg',leg,14.)): core=nd_.binary_erosion(morphology.opening(m_,morphology.disk(9)),iterations=6); tips(f'Flame{nm}_{"F" if f<0 else "B"}',m_,core,limb(y0,f),0,rad=6,W=6.,k=1.,small=9,grow=2)
print('TIPS',nf,ns)
