from skimage import color
# face controls (runs inside hero_full.py after hero_split.py): eyelids, lips, mouth inside, and one shape key per movement
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,'f8')-a)/(b-a),0,1)); HV,HN=d['parts']['head'][:2]
q_=(HN[:,1]<-.12)&(HV[:,2]<GR-200); gy=np.full((H,W),np.nan); pr=np.clip(np.round(GR-HV[q_,2]).astype(int),0,H-1); xr=np.clip(np.round(CX+HV[q_,0]).astype(int),0,W-1); t_=np.full((H,W),1e3); np.minimum.at(t_,(pr,xr),HV[q_,1]); ok_=t_<900; ix_=nd.distance_transform_edt(~ok_,return_distances=False,return_indices=True); YF=nd.gaussian_filter(t_[ix_[0],ix_[1]],.8)
def Y(x,p): return nd.map_coordinates(YF,[np.asarray(p,'f8').ravel(),np.asarray(x,'f8').ravel()+CX],order=1,mode='nearest').reshape(np.shape(x))
YP,YX=np.gradient(nd.gaussian_filter(YF,1.5))
def nrm(x,p): a=lambda z:nd.map_coordinates(z,[p.ravel(),x.ravel()+CX],order=1,mode='nearest'); n=np.stack([a(YX),-np.ones(x.size),-a(YP)],1); return n/np.linalg.norm(n,axis=1,keepdims=True)
def sheet(name,X,P,off,RX,RP,nv,mat=None,down=True): # a grid skin lying on the face; RX,RP = the place in the drawing it takes its colour from
    n=nrm(X,P); V_=np.stack([X.ravel(),(Y(X,P)-off).ravel(),GR-P.ravel()],1); R_=np.stack([RX.ravel(),Y(RX,RP).ravel(),GR-RP.ravel()],1); a,b=X.shape; I=np.arange(a*b).reshape(a,b); T_=np.r_[np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)]
    if down: T_=T_[:,::-1]
    part(name,mat or MA['head'],V_,n,T_,n*[1,1,.5]/np.linalg.norm(n*[1,1,.5],axis=1,keepdims=True),np.ones(a*b),R_,cn=False); return bpy.data.objects[name]
def plain(n_,rgb_,rough): m=bpy.data.materials.new(n_); m.use_nodes=True; B=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs; B['Base Color'].default_value=(*rgb_,1); B['Roughness'].default_value=rough; return m
SHAPES={}; big_=1. if A.k!='stone' else .5
def shape(o,k,D): # D in canvas px (x right, y back, z up)
    if np.abs(D).max()<.03: return
    if not o.data.shape_keys: o.shape_key_add(name='Basis',from_mix=False)
    co=np.empty(len(D)*3,'f4'); o.data.vertices.foreach_get('co',co); s_=o.shape_key_add(name=k,from_mix=False); s_.data.foreach_set('co',(co.reshape(-1,3)+D*U).astype('f4').ravel()); s_.slider_min=-1.; SHAPES.setdefault(k,[]).append(o.name)
def pts(o): v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)/U; return v[:,0],GR-v[:,2],v
def slide(x,p,dx,dp,push=0.): return np.stack([dx,Y(x+dx,p+dp)-Y(x,p)+push,-dp],1)
from PIL import Image
def pic(nm,a_,box,up_=8,rough=.35,sh_=.7):
    y0,y1,x0,x1=box; z=np.asarray(Image.fromarray(np.clip(a_[y0:y1,x0:x1],0,255).astype('u1')).resize(((x1-x0)*up_,(y1-y0)*up_),3)).astype('f4'); z=np.clip(z+sh_*(z-nd.gaussian_filter(z,(6,6,0))),0,255)/255; h_,w_=z.shape[:2]; I=bpy.data.images.new(nm,w_,h_); I.pixels.foreach_set(np.concatenate([z[::-1],np.ones((h_,w_,1),'f4')],-1).astype('f4').ravel()); I.pack(); m=bpy.data.materials.new(nm); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; B=next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs; t=n.new('ShaderNodeTexImage'); t.image=I; t.interpolation='Cubic'; t.extension='EXTEND'; uv=n.new('ShaderNodeUVMap'); uv.uv_map='UV'; l.new(uv.outputs[0],t.inputs[0]); gm=n.new('ShaderNodeGamma'); gm.inputs[1].default_value=1.05; l.new(t.outputs[0],gm.inputs[0]); g_=n.new('ShaderNodeVectorMath'); g_.operation='SCALE'; g_.inputs['Scale'].default_value=.88; l.new(gm.outputs[0],g_.inputs[0]); l.new(g_.outputs[0],B['Base Color']); l.new(g_.outputs[0],B['Emission Color']); B['Emission Strength'].default_value=.40; B['Roughness'].default_value=rough; B['Specular IOR Level'].default_value=.25; return m
def uvs(o_,X_,P_,box):
    y0,y1,x0,x1=box; me=o_.data; vi=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',vi); u_=np.stack([(X_.ravel()+CX+.5-x0)/(x1-x0),1-(P_.ravel()+.5-y0)/(y1-y0)],1)[vi]; me.uv_layers.new(name='UV').data.foreach_set('uv',u_.astype('f4').ravel())
# his face without eyes, brows and mouth: soft colour carried in from around, plus the grain of his own skin
holes=nd.binary_dilation(TR['eye'][0]|TR['eye'][1]|TR['brow'][0]|TR['brow'][1]|TR['mouth'],iterations=3 if A.k!='shadow' else 6); Pq,Xq=np.mgrid[0:H,0:W]; Xq=Xq-CX
fc_=(Pq>262)&(Pq<337)&(np.abs(Xq)<50) if A.k=='iron' else (Pq>L['ff'][0][0]+4)&(Pq<chin-3)&(np.abs(Xq)<np.interp(Pq,L['ff'][0],L['ff'][1],left=0,right=0)*.93); good=fc_&~holes; SKN=d['v'][0].copy(); fil=np.zeros_like(SKN); got=np.zeros((H,W))
for sg_ in(2.,4.,8.,16.,32.): w_=nd.gaussian_filter(good.astype('f4'),sg_); q_=nd.gaussian_filter(SKN*good[...,None],(sg_,sg_,0))/np.maximum(w_,1e-6)[...,None]; a_=np.clip(w_/.12,0,1)*(1-got); fil+=q_*a_[...,None]; got+=a_
fil=nd.gaussian_filter(fil/np.maximum(got,1e-3)[...,None],(1.5,1.5,0)); hp=SKN-nd.gaussian_filter(SKN,(4,4,0)); ne=nd.distance_transform_edt(~nd.binary_erosion(good,iterations=2),return_distances=False,return_indices=True); mp,mx_=np.clip(2*ne[0]-Pq,0,H-1),np.clip(2*ne[1]-(Xq+CX),0,W-1); gr_=np.where(good[mp,mx_][...,None],hp[mp,mx_],0.)*dict(sand=1.,stone=1.,iron=1.,tree=.0).get(A.k,.3); al=nd.gaussian_filter(nd.binary_dilation(holes,iterations=1).astype('f4'),1.)[...,None]; SKN=SKN*(1-al)+(fil+gr_)*al
SBOX=(int(min(np.flatnonzero(holes.any(1))[0],TOPF if False else 400))-20,int(np.flatnonzero(holes.any(1))[-1])+20,int(np.flatnonzero(holes.any(0))[0])-14,int(np.flatnonzero(holes.any(0))[-1])+14); SKM=pic('Skin',SKN,SBOX,6,.55 if A.k!='iron' else .36,.5); TGT={}
def skin(name,X,P,off,XT,PT_,down=True): o=sheet(name,X,P,off,XT,PT_,X.shape[1],SKM,down); uvs(o,XT,PT_,SBOX); TGT[name]=(XT.ravel(),PT_.ravel()); return o
EY=[]; darkm=plain('Lash',tuple((np.percentile(d['v'][0][TR['brow'][0]],25,0)/255)**2.2) if TR['brow'][0].any() else (.01,0,.04),.6)
for sd,(Nm,em) in enumerate((('R',TR['eye'][0]),('L',TR['eye'][1]))):
    x,a,b=FP.curves(em); xs=np.linspace(x[0]-.6,x[-1]+.6,64); up=np.interp(xs,x,a)-.6; lo=np.interp(xs,x,b)+.6; EY.append((x,a,b)); nv=26; t=np.linspace(0,1,nv)[None]; X=np.repeat(xs[:,None],nv,1); wink=A.k=='wind' and Nm=='L'
    if wink: continue
    # upper lid: rests rolled up behind the brow, comes down over the eye; its skin is the skin of the cheek mirrored upwards
    end=lo-(lo-up)*.10; P1=up[:,None]+(end-up)[:,None]*t
    for nm,P_1,m_ in(('Lid',P1,None),('Lash',end[:,None]-1.1*big_+2.4*big_*t,darkm)):
        P_0=np.repeat(up[:,None],nv,1); o=sheet(f'{nm}_{Nm}',X,P_0,-2.2,X,P_1,nv,m_) if m_ else skin(f'{nm}_{Nm}',X,P_0,-2.2,X,P_1); y0=Y(X,P_0)+2.2; of=1.5 if nm=='Lid' else 2.0; D=np.stack([0*X,Y(X,P_1)-of-y0,-(P_1-P_0)],-1).reshape(-1,3); shape(o,f'Blink_{Nm}',D)
        for q in(.5,): Pm=P_0+(P_1-P_0)*q; dy=Y(X,Pm)-of-(y0+(Y(X,P_1)-of-y0)*q); shape(o,f'BlinkMid_{Nm}',np.stack([0*X,dy,0*X],-1).reshape(-1,3))
    P1=lo[:,None]-(lo-up)[:,None]*.42*t; P0=np.repeat(lo[:,None],nv,1); o=skin(f'LidLow_{Nm}',X,P0,-2.2,X,P1,False); D=np.stack([0*X,Y(X,P1)-1.2-(Y(X,P0)+2.2),-(P1-P0)],-1).reshape(-1,3); shape(o,f'Squint_{Nm}',D); Pm=P0+(P1-P0)*.5; shape(o,f'SquintMid_{Nm}',np.stack([0*X,Y(X,Pm)-1.2-(Y(X,P0)+2.2+(Y(X,P1)-1.2-(Y(X,P0)+2.2))*.5),0*X],-1).reshape(-1,3))
    # a real eye: the white lies behind the skin, the iris slides on it, the opening of the skin cuts both
    if TR['iris'][sd] is None or FP.IRIS[A.k][sd] is None: continue
    ic,ip_,rx,ry=FP.IRIS[A.k][sd]; old=bpy.data.objects[f'Eye_{Nm}']; Pg,Xg=np.mgrid[0:H,0:W]; Xg=Xg-CX; ell=((Xg-ic)/(rx+1.2))**2+((Pg-ip_)/(ry+1.2))**2<1; lab=color.rgb2lab(np.clip(d['v'][0],0,255)/255); ref=lab[em&~ell&(lab[...,0]>np.percentile(lab[em&~ell][:,0],45))].mean(0); wh_=em&((np.linalg.norm((lab-ref)*[.7,1,1],axis=-1)<26)|ell); wh_=nd.binary_opening(nd.binary_fill_holes(nd.binary_closing(wh_,iterations=2)),iterations=1)&em; l_,n_=nd.label(wh_); wh_=l_==1+int(np.argmax(nd.sum(wh_,l_,range(1,n_+1))))
    # rim = what is left of the painted eye around the opening
    vx,vp,v=pts(old); me=old.data; tri=np.empty(len(me.polygons)*3,'i4'); me.polygons.foreach_get('vertices',tri); tri=tri.reshape(-1,3); tx,tp=vx[tri].mean(1),vp[tri].mean(1); ins=nd.map_coordinates(nd.gaussian_filter(wh_.astype('f4'),.7),[tp,tx+CX],order=1)>.5
    if (~ins).sum()>8:
        import bmesh; bm_=bmesh.new(); bm_.from_mesh(me); bm_.faces.ensure_lookup_table(); bmesh.ops.delete(bm_,geom=[bm_.faces[i_] for i_ in np.flatnonzero(ins)],context='FACES'); nr=bpy.data.objects.new(f'Eye_Rim_{Nm}',old.data.copy()); bm_.to_mesh(nr.data); bm_.free(); nr.data.materials.clear(); nr.data.materials.append(MA['head']); col.objects.link(nr); [nr.__setitem__(k_,list(old[k_])) for k_ in old.keys() if k_[:2] in('ax','ay')]
    bpy.data.objects.remove(old); src=d['v'][0]; good=nd.binary_erosion(wh_&~ell,iterations=1); good=good if good.sum()>20 else wh_&~ell; ix2=nd.distance_transform_edt(~good,return_distances=False,return_indices=True); white=nd.gaussian_filter(src[ix2[0],ix2[1]],(1.6,1.6,0)); vis=wh_&ell; ix3=nd.distance_transform_edt(~nd.binary_erosion(vis,iterations=1),sampling=(1,3),return_distances=False,return_indices=True); irp=np.where(nd.binary_erosion(vis)[...,None],src,src[ix3[0],ix3[1]])
    y0,y1,x0,x1=int(np.flatnonzero(em.any(1))[0])-22,int(np.flatnonzero(em.any(1))[-1])+12,int(np.flatnonzero(em.any(0))[0])-12,int(np.flatnonzero(em.any(0))[-1])+12; box=(y0,y1,x0,x1)
    xw=np.linspace(x[0]-4,x[-1]+4,50); t=np.linspace(0,1,40)[None]; X=np.repeat(xw[:,None],40,1); a0,b0=np.interp(xw,xs,up)-14*big_,np.interp(xw,xs,lo)+3; P=a0[:,None]+(b0-a0)[:,None]*t; o=sheet(f'Eye_{Nm}',X,P,-2.6*big_-.6,X,P,40,pic(f'EyeWhite_{Nm}',white,box)); uvs(o,X,P,box)
    rr,th=np.meshgrid(np.linspace(0.,1,16),np.linspace(0,2*np.pi,49),indexing='ij'); X=ic+rx*rr*np.cos(th); P=ip_+ry*rr*np.sin(th); o=sheet(f'Iris_{Nm}',X,P,-1.7*big_-.4,X,P,49,pic(f'Iris_{Nm}',irp,box),down=False); uvs(o,X,P,box); vx,vp,_=pts(o); g0,g1=max(ic-rx*.55-x[0],2),max(x[-1]-ic-rx*.55,2); A_=min(9.*big_,(g0+g1)*.5)
    shape(o,'Look_Right',slide(vx,vp,0*vx-min(A_,g0),0*vp)); shape(o,'Look_Left',slide(vx,vp,0*vx+min(A_,g1),0*vp)); shape(o,'Look_Down',slide(vx,vp,0*vp,0*vp+4.5*big_)); shape(o,'Look_Up',slide(vx,vp,0*vp,0*vp-5.*big_))
if A.k=='wind': # his left eye winks in the drawing; the open eye waits underneath (the right one mirrored), the wink rolls up over it
    XM=18; fl_=lambda z:z[:,np.clip(2*(CX+XM)-np.arange(W),0,W-1)]; dm=fl_(d['v'][0]); em,lm_=fl_(TR['eye'][0]),fl_(TR['brow'][0]); ic,ip_,rx,ry=FP.IRIS['wind'][0]; ic=2*XM-ic; Pg,Xg=np.mgrid[0:H,0:W]; Xg=Xg-CX; box=(258,326,CX+18,CX+92); un=em|lm_|TR['eye'][1]
    x,a,b=FP.curves(nd.binary_dilation(un,iterations=2)); xs=np.linspace(x[0],x[-1],70); ua,ub=np.interp(xs,x,a),np.interp(xs,x,b); t=np.linspace(0,1,34)[None]; X=np.repeat(xs[:,None],34,1); P=ua[:,None]+(ub-ua)[:,None]*t; skin('EyeSkin_L',X,P,.6,X,P)
    ell=((Xg-ic)/(rx+1.2))**2+((Pg-ip_)/(ry+1.2))**2<1; good=nd.binary_erosion(em&~ell,iterations=1); lab=color.rgb2lab(np.clip(dm,0,255)/255); good&=lab[...,0]>70; ix2=nd.distance_transform_edt(~good,return_distances=False,return_indices=True); vis=nd.binary_erosion(em&ell); ix3=nd.distance_transform_edt(~vis,sampling=(1,3),return_distances=False,return_indices=True)
    x,a,b=FP.curves(em); xe=np.linspace(x[0],x[-1],60); ea,eb=np.interp(xe,x,a)-3,np.interp(xe,x,b); t=np.linspace(0,1,24)[None]; Xe=np.repeat(xe[:,None],24,1); Pe=ea[:,None]+(eb-ea)[:,None]*t; o=sheet('Eye_White_L',Xe,Pe,.9,Xe,Pe,24,pic('EyeWhite_L',nd.gaussian_filter(dm[ix2[0],ix2[1]],(1.4,1.4,0)),box)); uvs(o,Xe,Pe,box)
    rr,th=np.meshgrid(np.linspace(0.,1,16),np.linspace(0,2*np.pi,49),indexing='ij'); Xi=ic+rx*rr*np.cos(th); Pi=ip_+ry*rr*np.sin(th); o=sheet('Iris_L',Xi,Pi,1.2,Xi,Pi,49,pic('Iris_L',np.where(vis[...,None],dm,dm[ix3[0],ix3[1]]),box),down=False); uvs(o,Xi,Pi,box); vx,vp,_=pts(o); [shape(o,n_,slide(vx,vp,0*vx+q_,0*vp+w_)) for n_,q_,w_ in(('Look_Right',-6.,0.),('Look_Left',6.,0.),('Look_Down',0.,3.),('Look_Up',0.,-3.))]
    x,a,b=FP.curves(lm_); xl=np.linspace(x[0]+.5,x[-1]-.5,80); la,lb_=np.interp(xl,x,a)+1.2,np.interp(xl,x,b)+.4; t=np.linspace(0,1,14)[None]; Xl=np.repeat(xl[:,None],14,1); Pl=la[:,None]+np.maximum(lb_-la,.3)[:,None]*t; o=sheet('Lash_Open_L',Xl,Pl,1.5,Xl,Pl,14,pic('Lash_L',dm,box)); uvs(o,Xl,Pl,box)
    o=sheet('Wink_L',X,P,1.95,X,P,34); P1=ua[:,None]+3+0*P; D=np.stack([0*X,Y(X,P1)+2.-(Y(X,P)-1.95),-(P1-P)],-1).reshape(-1,3); shape(o,'Open_L',D); Pm=(P+P1)/2; shape(o,'OpenMid_L',np.stack([0*X,Y(X,Pm)-2.-((Y(X,P)-1.95)+(Y(X,P1)+2.))/2,0*X],-1).reshape(-1,3))
for sd,Nm in enumerate('RL'):
    bm=TR['brow'][sd]
    if not bm.any(): continue
    # skin under the brow, so that nothing opens when it lifts
    x,a,b=FP.curves(bm); xs=np.linspace(x[0]-1.2,x[-1]+1.2,70); up=np.interp(xs,x,a)-1.2; lo=np.interp(xs,x,b)+1.2; t=np.linspace(0,1,16)[None]; X=np.repeat(xs[:,None],16,1); skin(f'BrowSkin_{Nm}',X,up[:,None]+(lo-up)[:,None]*t,-.5,X,up[:,None]+(lo-up)[:,None]*t)
    bpy.data.objects.remove(bpy.data.objects[f'Brow_{Nm}']); xs=np.linspace(x[0]+.3,x[-1]-.3,90); a2,b2=np.interp(xs,x,a)+1.3,np.interp(xs,x,b)-2.1; t=np.linspace(0,1,20)[None]; X=np.repeat(xs[:,None],20,1); P=a2[:,None]+(np.maximum(b2-a2,.2))[:,None]*t; bul=1.1*np.sin(np.pi*np.clip(t,0.02,.98))**.5; o=sheet(f'Brow_{Nm}',X,P,1.+bul,X,P,20); vx,vp,v=pts(o);
    ex,ea,eb=EY[sd]; xe=np.linspace(ex[0],ex[-1],60); e_=np.interp(xe,ex,ea); t=np.linspace(0,1,6)[None]; X=np.repeat(xe[:,None],6,1); sheet(f'LidLine_{Nm}',X,e_[:,None]-3.4*big_+4.2*big_*t,.45,X,e_[:,None]+0*t,6,darkm); inn=x[-1] if Nm=='R' else x[0]; out=x[0] if Nm=='R' else x[-1]; f_=(vx-out)/(inn-out); lift=(7. if A.k not in('stone','iron') else 4.); shape(o,f'Brow_Up_{Nm}',slide(vx,vp,0*vp,0*vp-lift,-1.)); (shape(o,'Open_L',slide(vx,vp,0*vp,0*vp-9.,-1.)) if A.k=='wind' and Nm=='L' else None); shape(o,f'Brow_Sad_{Nm}',slide(vx,vp,0*vp,lift*(.7-2.9*f_),-1.)); shape(o,f'Brow_Angry_{Nm}',slide(vx,vp,0*vp,lift*(-.35+.95*f_),-1.4))
# mouth
x,a,b=FP.curves(TR['mouth']); mc,mh=(x[0]+x[-1])/2,(x[-1]-x[0])/2; xs=np.linspace(x[0]-.8,x[-1]+.8,90); up=np.interp(xs,x,a)-.8; lo=np.interp(xs,x,b)+.8; ml=np.interp(xs,TR['line'][:,0],TR['line'][:,1]) if SPL else (up*.55+lo*.45); JAW=(15. if A.k not in('stone','iron','lightning') else 9. if A.k=='stone' else 10. if A.k=='iron' else 6.)
if SPL: # behind the teeth: dark mouth and tongue
    cold=A.k in('ice','water','shadow','iron','stone','wind'); t=np.linspace(0,1,24)[None]; X=np.repeat(xs[:,None],24,1); P=ml[:,None]-1.5+3*t; sheet('Mouth_Inside',X,P,-3.,X,P,24,plain('Mouth_Dark',(.006,.008,.03) if cold else (.035,.005,.01),.7)); xt=np.linspace(mc-mh*.62,mc+mh*.62,50); X=np.repeat(xt[:,None],24,1); u_=np.sqrt(np.clip(1-((xt-mc)/(mh*.62))**2,0,1)); mt=np.interp(xt,xs,ml); P=(mt+1.5)[:,None]-u_[:,None]*1.2*(1-t); sheet('Tongue',X,P,-2.,X,P,24,plain('Tongue',dict(ice=(.10,.30,.80),water=(.05,.35,.75),wind=(.85,.35,.45),shadow=(.55,.03,.75),iron=(.25,.28,.35),stone=(.22,.12,.10)).get(A.k,(.70,.13,.17)),.35))
    for nm,Pa,sg in(('Lip_Upper',up,1),('Lip_Lower',lo,-1)): # lips that close over the teeth
        t=np.linspace(0,1,20)[None]; X=np.repeat(xs[:,None],20,1); P0=np.repeat(Pa[:,None],20,1); P1=Pa[:,None]+(ml-Pa)[:,None]*t; o=skin(nm,X,P0,-1.8,X,P1,sg>0); shape(o,'Lips_Close',np.stack([0*X,Y(X,P1)-1.2-(Y(X,P0)+1.8),-(P1-P0)],-1).reshape(-1,3))
    t=np.linspace(-1,1,8)[None]; X=np.repeat(xs[:,None],8,1); P1=ml[:,None]+t*.9*big_*np.sqrt(np.clip(1.02-((xs-mc)/(mh+.8))**2,0,1))[:,None]; o=sheet('Lip_Line',X,np.repeat(ml[:,None],8,1),-3.2,X,P1,8,darkm); TGT['Lip_Line']=(X.ravel(),P1.ravel()); shape(o,'Lips_Close',np.stack([0*X,Y(X,P1)-1.7-(Y(X,np.repeat(ml[:,None],8,1))+3.2),-(P1-ml[:,None])],-1).reshape(-1,3))
EDT=nd.distance_transform_edt(~(TR['eye'][0]|TR['eye'][1]))
def mouthkeys(o):
    vx,vp,v=pts(o); n=o.name
    if n in TGT: vx,vp=TGT[n]
    fe=st(nd.map_coordinates(EDT,[vp,vx+CX],order=1,mode='nearest'),.8,9*big_); robot=A.k in('iron','stone'); fx=1-st(np.abs(vx),42,55) if A.k=='iron' else 1.; u=(vx-mc)/mh; ar=np.sqrt(np.clip(1-u*u,0,1)); br=1-st(np.abs(u),.55,2.1); L_=np.interp(vx,xs,lo); M_=np.interp(vx,xs,ml); U_=np.interp(vx,xs,up); fw=1-st(v[:,1]-Y(vx,np.minimum(vp,chin-6)),26,60)
    if n in('Mouth_Lower','Tongue'): w=ar*(1. if n=='Mouth_Lower' else np.clip((vp-M_+1)/2.5,0,1)*.98)
    elif n=='Mouth_Inside': w=ar*np.clip((vp-(M_-1.5))/3,0,1)
    elif n=='Mouth': w=ar*np.clip((vp-U_-2)/(L_-U_-2),0,1)
    elif n in('Lip_Lower',): w=ar
    elif n in('Mouth_Upper','Lip_Upper'): w=0*vx
    elif n=='Lip_Line': w=ar*.5
    else: w=np.where(vp>M_,ar+(br-ar)*st(vp-L_,0,12*big_+2),0)*fw*fx*(1-st(vp,chin+4,chin+26))
    D=np.stack([0*vx,w*JAW*.12,-w*JAW],1); shape(o,'Jaw_Open',D)
    for s_,Nm in((-1,'R'),(1,'L')):
        cx_,cp=(x[0],a[0]*.5+b[0]*.5) if s_<0 else (x[-1],a[-1]*.5+b[-1]*.5); r=np.hypot(vx-cx_,(vp-cp)*1.1); g=np.exp(-(r/(mh*(.62 if not robot else .42)))**2)*fw*fe*fx; shape(o,f'Smile_{Nm}',slide(vx,vp,g*s_*4.*big_,-g*6.*big_))
        kx,kp=mc+s_*(mh+13*big_),cp-2; r=np.hypot(vx-kx,vp-kp); g=np.exp(-(r/(15*big_))**2)*fw*fe*(1. if not robot else .25); nn=nrm(vx,np.clip(vp,0,H-1)); shape(o,f'Cheek_Puff_{Nm}',nn*g[:,None]*6.*big_)
        ex,ea,eb=EY[0 if s_<0 else 1]; kx,kp=ex.mean(),eb.max()+7*big_; g=np.exp(-((vx-kx)/(17*big_))**2-((vp-kp)/(8*big_))**2)*fw*(vp>np.interp(vx,ex,eb)); g=g*fe*fx; shape(o,f'Cheek_Up_{Nm}',slide(vx,vp,0*vx,-g*3.5*big_)+nn*g[:,None]*3.*big_)
    g=(1-st(np.abs(u),1.,1.9 if not robot else 1.35))*fe*st(vp,up.min()-10*big_,up.min())*(1-st(vp,lo.max()+2,lo.max()+10*big_))*fw; shape(o,'Mouth_Narrow',slide(vx,vp,-(vx-mc)*(.42 if not robot else .26)*g,0*vx,-1.2*g))
for o in list(col.objects):
    if o.name=='Head' or o.name.startswith(('Mouth','Tongue','Lip_')) or (o.name in(HAIR,'Neck') and A.k not in('iron',)): mouthkeys(o)
print('FACE',{k:len(v) for k,v in SHAPES.items()})
