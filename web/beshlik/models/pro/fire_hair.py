# Fire's flesh and flames: solids cut by the sheet outlines (sheet_hull.py), painted from the sheet, then split into separate parts
import sheet_hull as SH; from skimage import morphology; from PIL import Image as Im_
IMG=np.asarray(Im_.open(HERE+'/../../art/turn/fire.jpg').convert('RGB')).astype('f4'); FG=np.abs(IMG-IMG[5:15,5:15].mean((0,1))).max(-1)>38; FG=nd_.binary_opening(FG,iterations=1); HOT=FG&(IMG[...,0]-IMG[...,2]>70)
def big(m): l,k=nd_.label(m); return l==1+int(np.argmax(nd_.sum(m,l,range(1,k+1))))
def part(name,V,N,C,T,W4,Np):
    if len(T)<8: return
    u,Q=np.unique(T,return_inverse=True); Q=Q.reshape(-1,3); me=bpy.data.meshes.new(name); me.from_pydata((V[u]*U).tolist(),[],Q.tolist()); me.update(); me.materials.append(MT['views']); me.shade_smooth()
    for k,ty,dom,z in(('tone','FLOAT','FACE',np.full(len(Q),.3)),('warm','FLOAT','POINT',np.zeros(len(u)))): me.attributes.new(k,ty,dom).data.foreach_set('value',z.astype('f4'))
    [me.attributes.new(f'view{k}','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[c[u],np.ones(len(u))].astype('f4').ravel()) for k,c in enumerate(W4)]; me.attributes.new('wn','FLOAT_VECTOR','POINT').data.foreach_set('vector',Np[u].astype('f4').ravel()); me.attributes.new('custom_normal','FLOAT_VECTOR','POINT').data.foreach_set('vector',N[u].astype('f4').ravel()); [me.attributes.new(f'bw{j}','FLOAT','POINT').data.foreach_set('value',np.full(len(u),float(j==0),'f4')) for j in(0,1,2)]; o=bpy.data.objects.new(name,me); col.objects.link(o)
    for j in(0,1,2): o[f'ax{j}']=[1.,0.,0.]; o[f'ay{j}']=[0.,1.,0.]
    return o
def colour(V,N,pw,Xb=None):
    c=SHEET(V[:,0],V[:,1]+FY,GR-V[:,2],N,0.,pw,Xb)**1.08*.86; c[:,0]=np.maximum(c[:,0],.66); c[:,1]=np.minimum(c[:,1],.74*c[:,0]); c[:,2]=np.minimum(c[:,2],.10); return c
lin_=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def four(V,Xb=None):
    R=[]
    for c in SHEET.four(V[:,0],V[:,1]+FY,GR-V[:,2],Xb): c=lin_(c)**1.08*.86; c[:,0]=np.maximum(c[:,0],.66); c[:,1]=np.minimum(c[:,1],.74*c[:,0]); c[:,2]=np.minimum(c[:,2],.10); R.append(c)
    return R
def view_material(): # shows, for every point, the drawing that faces both the surface and the camera
    m,n,l,I=mat('Painted_4_Views'); A_=lambda k,o:(lambda a:(setattr(a,'attribute_name',k),a.outputs[o])[1])(n.new('ShaderNodeAttribute')); g=n.new('ShaderNodeNewGeometry')
    def O_(k): a=n.new('ShaderNodeAttribute'); a.attribute_type='OBJECT'; a.attribute_name=k; return a.outputs['Vector']
    def ax_(k): # hero's own axis after the bones moved it (set by ice_rig.follow), blended across the elbow / knee / wrist
        t=None
        for j in(0,1,2):
            q=n.new('ShaderNodeVectorMath'); q.operation='DOT_PRODUCT'; l.new(g.outputs['Incoming'],q.inputs[0]); l.new(O_(f'{k}{j}'),q.inputs[1]); w=M_(n,l,'MULTIPLY',q.outputs['Value'],A_(f'bw{j}','Fac')); t=w if t is None else M_(n,l,'ADD',t,w)
        return t
    class sv: outputs=[ax_('ax'),ax_('ay')]
    sn=n.new('ShaderNodeSeparateXYZ'); l.new(A_('wn','Vector'),sn.inputs[0]); tot=None; acc=None
    for k,(ax,sg) in enumerate(((1,-1),(0,1),(1,1),(0,-1))):
        a=M_(n,l,'ADD',M_(n,l,'MAXIMUM',M_(n,l,'MULTIPLY',sv.outputs[ax],sg),0.),.04); b=M_(n,l,'ADD',M_(n,l,'MAXIMUM',M_(n,l,'MULTIPLY',sn.outputs[ax],sg),0.),.12); w=M_(n,l,'MULTIPLY',M_(n,l,'POWER',a,4.),M_(n,l,'POWER',b,2.)); v=n.new('ShaderNodeVectorMath'); v.operation='SCALE'; l.new(A_(f'view{k}','Color'),v.inputs[0]); l.new(w,v.inputs['Scale'])
        if acc is None: acc,tot=v.outputs[0],w
        else: q=n.new('ShaderNodeVectorMath'); q.operation='ADD'; l.new(acc,q.inputs[0]); l.new(v.outputs[0],q.inputs[1]); acc=q.outputs[0]; tot=M_(n,l,'ADD',tot,w)
    d=n.new('ShaderNodeVectorMath'); d.operation='SCALE'; l.new(acc,d.inputs[0]); l.new(M_(n,l,'DIVIDE',1.,tot),d.inputs['Scale']); l.new(d.outputs[0],I['Base Color']); l.new(d.outputs[0],I['Emission Color']); I['Emission Strength'].default_value=.40; I['Roughness'].default_value=.6; I['Specular IOR Level'].default_value=.22; return m
MT['views']=view_material()
def out(N,T,V): # outward winding
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); return T if (V[T].mean(1)*n).sum()>0 else T[:,::-1]
sst=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
# ---------- head and hair in one field
p0,p1,x0,x1,y0,y1=122,386,-130,130,374,616; pr,xr,yr=np.arange(p0,p1),np.arange(x0,x1),np.arange(y0,y1)
Fm=big(FG[p0:p1,SHEET.cx.__int__()+x0:SHEET.cx.__int__()+x1]&(np.arange(p0,p1)<377)[:,None]); Sm=big(FG[p0:p1,y0:y1]&(np.arange(p0,p1)<377)[:,None]&(np.arange(y0,y1)<613)[None])
h=SH.field(Fm,Sm,70,1.22,lambda P,Y:8*np.sin((P+p0)/13.)*np.clip((Y+y0-520)/50,0,1))
q=fp(pr); hw,fr,bk=q[:,0],q[:,1],q[:,2]; mid=(fr+bk)/2; Xg=xr[None,:,None]; Yg=yr[None,None,:]; Pg=pr[:,None,None]
fy=face_y(xr[None]+CX,np.repeat(pr[:,None],len(xr),1))+FY; e_=(1-np.sqrt((Xg/hw[:,None,None])**2+((Yg-mid[:,None,None])/(bk-mid)[:,None,None])**2))*34; core=np.where(Yg<mid[:,None,None],np.minimum(Yg-fy[:,:,None],e_+34*0+np.where(np.abs(Xg)<hw[:,None,None],99,-99)),e_); core=np.where((Pg>=152)&(Pg<=382),core,-9.)
f=np.minimum(np.maximum(h,core),Yg-fy[:,:,None]+60*sst((302-Pg)/90)); f=nd_.gaussian_filter(np.clip(f,-6,6),.75)
V,T=SH.mesh(f); V=np.stack([V[:,1]+x0,V[:,2]+y0-FY,GR-(V[:,0]+p0)],1); T=out(None,T,V); _q=fp(GR-V[:,2]); _r=np.hypot(V[:,0]/np.maximum(_q[:,0],20),(V[:,1]+FY-(_q[:,1]+_q[:,2])/2)/np.maximum((_q[:,2]-_q[:,1])/2,20)); V=SH.smooth(V,T,8); V=SH.smooth(V,T,70,np.clip((1.5-_r)/.45,.12,1),.6); P_=GR-V[:,2]; q=fp(P_); mdv=(q[:,1]+q[:,2])/2-FY
face=sst((P_-250)/22)*sst((q[:,0]*.97-np.abs(V[:,0]))/9)*(V[:,1]<mdv+2); V[:,1]=np.where(face>0,V[:,1]*(1-face)+face*face_y(V[:,0]+CX,P_),V[:,1]); N=SH.normals(V,T)
D=np.stack([V[:,0]/np.maximum(q[:,0],20),(V[:,1]-mdv)/np.maximum((q[:,2]-q[:,1])/2,20),0*P_],1); r=np.linalg.norm(D,axis=1); D/=r[:,None]+1e-6; k=(sst((1.42-r)/.3)*sst((V[:,1]-mdv-6)/26))[:,None]; Np=N*[1,1.25,1]*(1-k*.75)+D*k*.75; Np/=np.linalg.norm(Np,axis=1,keepdims=True); W4=four(V); C=colour(V,Np,14.)
def rel(C,a,b): t=np.clip((C[:,1]-a)/b,0,1); return t*t*(3-2*t)
def lap(z,T,it): 
    from scipy.sparse import coo_matrix; e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; M=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(z),)*2).tocsr(); d=np.asarray(M.sum(1)).ravel()
    for _ in range(it): z=.5*z+.5*(M@z/d)
    return z
V=V+N*(4.*lap(rel(C,.24,.34),T,14)*(1-face)*sst((1.22-r)/.3)*np.clip((382-P_)/14,0,1)-1.1*(1-face))[:,None]; N=SH.normals(V,T); NS=np.stack([lap(N[:,a],T,10) for a in range(3)],1); n2=NS*.6+D*k*.4; N=n2/np.linalg.norm(n2,axis=1,keepdims=True)
cT=V[T].mean(1); pT=GR-cT[:,2]; isf=(face[T].min(1)>.02)&(pT>262)&(np.abs(cT[:,0])<74); head=part('Head',V,N,C,T[isf],W4,Np)
def lab(m,rad,small): t=m&~morphology.opening(m,morphology.disk(rad)); l,k=nd_.label(t,np.ones((3,3))); z=nd_.sum(t,l,range(1,k+1)); l=np.where(np.isin(l,1+np.flatnonzero(z>=small)),l,0); return nd_.grey_dilation(l,size=(5,5))
l1=lab(Fm,9,22); l2=lab(Sm,9,22); L=np.zeros(len(T),int); pi=np.clip(pT-p0,0,p1-p0-1).astype(int); a1=l1[pi,np.clip(cT[:,0]-x0,0,x1-x0-1).astype(int)]; a2=l2[pi,np.clip(cT[:,1]+FY-y0,0,y1-y0-1).astype(int)]; L=np.where(a1>0,a1,np.where(a2>0,100+a2,0)); L[(r[T].min(1)<1.04)&(pT>186)]=0; L[isf]=-1
for a in np.unique(L[L>=0]): part('Hair_Mass' if a==0 else f'Flame_{"Side" if a<100 else "Crest"}_{a%100:02d}',V,N,C,T[L==a],W4,Np)
# ---------- arms with fists, and legs
from skimage.draw import polygon as poly_
def outl(SEC,pa,pb,xa,ya,shF,shS,keep):
    F,Sd=np.zeros(shF,bool),np.zeros(shS,bool); L_=[k[0] for k in SEC]; R_=[k[1] for k in SEC]; Q=np.array(L_+R_[::-1],'f8'); a,b=poly_(Q[:,1]-pa,Q[:,0]-4.5-xa,shF); F[a,b]=1; pm=[(k[0][1]+k[1][1])/2 for k in SEC]; Q=np.array([(k[2],p) for k,p in zip(SEC,pm)]+[(k[3],p) for k,p in zip(SEC,pm)][::-1],'f8'); a,b=poly_(Q[:,1]-pa,Q[:,0]-6-ya,shS); Sd[a,b]=1; w=np.array([keep(p) for p in range(pa,pb)])[:,None]; return F&w,Sd&w
def limb(names,pa,pb,F,Sd,xo,yo,e,cap,groove,split,bx):
    """F, Sd: outlines of rows pa..pb; up/dn rows are continued straight into the sleeve / boot"""
    F,Sd=big(F),big(Sd); f=SH.field(F,Sd,cap,e); f=np.clip(f,-6,8)
    p00=pa; P,X,Y=np.mgrid[0:f.shape[0],0:f.shape[1],0:f.shape[2]]; f=f-groove(X+xo,P+p00,Y+yo); f=nd_.gaussian_filter(f,.8); V,T=SH.mesh(f); V=np.stack([V[:,1]+xo,V[:,2]+yo-FY,GR-(V[:,0]+p00)],1); c0=V.mean(0); T=out(None,T,V-c0); V=SH.smooth(V,T,16); N=SH.normals(V,T); Np=N*[1,.85,.3]; Np/=np.linalg.norm(Np,axis=1,keepdims=True)+1e-9; pv=GR-V[:,2]
    R=np.arange(pa,pb); ex=lambda m,o:np.array([(np.flatnonzero(r)[[0,-1]]+o) if r.any() else (np.nan,np.nan) for r in m],'f8'); fe=ex(F,xo); be=ex(HOT[pa:pb,bx[0]:bx[1]],bx[0]); be=SHEET.bk-be[:,::-1]; ok=np.isfinite(fe).all(1)&np.isfinite(be).all(1)&(R>bx[2])&(R<bx[3]); ip=lambda a:nd_.gaussian_filter1d(np.interp(R,R[ok],a[ok]),1.5); f0,f1,b0,b1=[np.interp(pv,R,ip(a)) for a in(fe[:,0],fe[:,1],be[:,0],be[:,1])]; u=np.clip((V[:,0]-f0)/np.maximum(f1-f0,4),0.03,.97); Xb=np.where(pv>494 if bx[0]>830 else pv>0,b0+u*(b1-b0),V[:,0]+(b1-f1)); W4=four(V,Xb); W4[3]=W4[1]; C=colour(V,np.stack([np.abs(Np[:,0]),Np[:,1],Np[:,2]],1),8.,b0+u*(b1-b0))
    V=V+N*(1.6*lap(rel(C,.18,.38),T,9)-.4)[:,None]; N=SH.normals(V,T); N=np.stack([lap(N[:,a],T,5) for a in range(3)],1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; c=V[T].mean(1); L=split(c[:,0],GR-c[:,2],c[:,1]+FY)
    for s,Nm in((1,'R'),(-1,'L')):
        for k,nm in enumerate(names): t=T[L==k]; part(f'{nm}_{Nm}',V*[s,1,1],N*[s,1,1],C,t if s>0 else t[:,::-1],W4 if s>0 else [W4[0],W4[3],W4[2],W4[1]],Np*[s,1,1])
c_=int(SHEET.cx)
def g_arm(x,p,y):
    w=sst((p-556)/7); return sum(7*w*np.exp(-((y-k)/1.7)**2) for k in(459.5,471.5,483.5))+4.*sst((p-546)/7)*np.exp(-((y-440.5-(p-560)*.05)/1.5)**2)
def s_arm(x,p,y): r=np.where(p<541,0,1); r=np.where((p>=556)&(y>=440.5),2+np.digitize(y,[459.5,471.5,483.5]),r); return np.where((p>=546)&(y<440.5),6,r)
A1,A2=HOT[425:590,c_-168:c_-40].copy(),HOT[425:590,428:516].copy(); A1[:32]=0; A2[:40]=0; a,b=outl(ARM,425,590,c_-168,428,A1.shape,A2.shape,lambda p:p<490); limb(['Arm','Palm','Finger_1','Finger_2','Finger_3','Finger_4','Thumb'],425,590,nd_.gaussian_filter((A1|a).astype(float),2.)>.5,A2|b,-168,428,1.9,30,g_arm,s_arm,(845,936,494,584))
A1,A2=HOT[610:765,c_-108:c_-4].copy(),HOT[610:765,430:535].copy(); A1[:26]=0; A2[:26]=0; A1[136:]=0; A2[136:]=0; a,b=outl(LEG,610,765,c_-108,430,A1.shape,A2.shape,lambda p:p<650 or p>712); limb(['Leg'],610,765,A1|a,A2|b,-108,430,1.75,30,lambda x,p,y:0.,lambda x,p,y:0*p.astype(int),(779,882,644,738))
