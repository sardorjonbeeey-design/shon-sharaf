# splits the solids into named parts (runs inside hero_full.py)
MA={g:material(g) for g in d['parts']}
def closed(nm,m,V,N,T,Np,skip=None):
    """a piece cut out of a solid gets its own walls, so it stays whole when it moves"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; k=np.sort(e,1); u,i,c=np.unique(k,axis=0,return_index=True,return_counts=True); b=e[i[c==1]]
    if len(b): _,l=connected_components(coo_matrix((np.ones(len(b)),(b[:,0],b[:,1])),shape=(len(V),)*2),directed=False)
    else: l=None
    AV,AN,AP,AT=[V],[N],[Np],[T]; n=len(V)
    for q in(np.unique(l[b[:,0]]) if l is not None else []):
        w=b[l[b[:,0]]==q]
        if len(w)<6: continue
        r=V[w[:,0]]; ce=r.mean(0); ce=ce if skip is None else ce*.45+skip*.55; AV.append(ce[None]); AN.append(-N[w[:,0]].mean(0)[None]); AP.append(Np[w[:,0]].mean(0)[None]); AT.append(np.stack([w[:,1],w[:,0],np.full(len(w),n)],1)); n+=1
    part(nm,m,np.concatenate(AV),np.concatenate(AN),np.concatenate(AT),np.concatenate(AP))
FIST={}
def fist(V,N,T,Np,hd,s,Nm):
    """four curled fingers and a thumb, each its own closed piece"""
    big=A.k in('stone','iron'); f=1.3 if big else 1.; c=V[T].mean(1)*[s,1,1]; n=N[T].mean(1)*[s,1,1]; h=c[:,2]-V[:,2].min(); lo=hd&(h<30*f); q=c[lo]; x0,x1,y0,y1=q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(); wx,wy=x1-x0,y1-y0; u=(c[:,0]-x0)/wx; v=(c[:,1]-y0)/wy
    th=(u>.60)&(v<.40)&(h>15*f)&(h<54*f)&(n[:,1]<.75); fi=((h<23*f)|((n[:,0]>.15)&(u>.5)&(h<38*f))|((n[:,1]<-.35)&(v<.45)&(h<42*f)&(u>.16)))&~th; j=np.digitize(v,[.29,.53,.77]); lb=np.where(th,5,np.where(fi,1+j,0)); lb[~hd]=-1
    # no crumbs: every label keeps one patch
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    ed_=np.sort(np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]],1); id_=np.tile(np.arange(len(T)),3); o_=np.lexsort(ed_.T); a_,b_=o_[:-1],o_[1:]; ok=(ed_[a_]==ed_[b_]).all(1); a_,b_=id_[a_[ok]],id_[b_[ok]]
    for _ in range(3):
        same=lb[a_]==lb[b_]; _,l=connected_components(coo_matrix((np.ones(same.sum()),(a_[same],b_[same])),shape=(len(T),)*2),directed=False); cnt=np.bincount(l); best={g:max((cnt[z],z) for z in np.unique(l[lb==g]))[1] for g in range(6) if (lb==g).any()}; bad=(lb>=0)&np.array([best.get(g,-1) for g in range(6)]+[-1])[lb]
        bad=(lb>=0)&(l!=np.array([best.get(g,-1) for g in range(6)])[np.maximum(lb,0)])
        if not bad.any(): break
        for _ in range(60):
            m=bad[a_]&~bad[b_]&(lb[b_]>=0); lb[a_[m]]=lb[b_[m]]; bad[a_[m]]=False; m=bad[b_]&~bad[a_]&(lb[a_]>=0); lb[b_[m]]=lb[a_[m]]; bad[b_[m]]=False
            if not bad.any(): break
    for g,nm in enumerate(('Palm','Finger_1','Finger_2','Finger_3','Finger_4','Thumb')):
        z=lb==g
        if not z.any(): print('NO',nm); continue
        closed(f'{nm}_{Nm}',MA['arm'],V,N,T[z],Np,c[hd].mean(0)*[s,1,1]); r=c[z]
        if g: top=r[r[:,2]>r[:,2].max()-6*f] if g==5 else (lambda o_:o_[o_[:,2]>o_[:,2].max()-4*f])(r[r[:,0]<np.percentile(r[:,0],30)]); FIST[nm]=top.mean(0)*U
V,N,T=d['parts']['torso']; Np=paintn(N,T); bl,wh,b,p,x,c=seen(V,Np,T); col_=wh&(p<L['col']+(34 if A.k in('stone','iron') else 24)); num=wh&~col_&(b%2==0)&(np.abs(c[:,0])<40)&(p<L['hem']-20); num=num&(b==0)|(num&(b==2)&(A.k in('stone','shadow')))
for nm,m in(('Shirt',~col_&~num),('Collar',col_),('Number',num&(b==0)),('Number_Back',num&(b==2))): part(nm,MA['torso'],V,N,T[m],Np)
V,N,T=d['parts']['shorts']; Np=paintn(N,T); bl,wh,b,p,x,c=seen(V,Np,T); st=bl&(p>L['hem']+2)
for nm,m in(('Shorts',~st),('Stripe_R',st&(c[:,0]<0)),('Stripe_L',st&(c[:,0]>0))): part(nm,MA['shorts'],V,N,T[m],Np)
import boot_master as BM # the same boot for everyone
bs_,bc_,LEG_=BM.fit(d['parts']['leg'][0],d['parts']['boot'][0]); print('BOOT fit',A.k,round(bs_,3),np.round(bc_,1))
def bootmat(k):
    c=np.array([((q/255+.055)/1.055)**2.4 for q in BM.COL[k]]); m=bpy.data.materials.new('Boot_'+k); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; B=next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs; a=n.new('ShaderNodeAttribute'); a.attribute_name='ff'; x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*(c*[.36,.45,.72]),1); x.inputs[7].default_value=(*c,1); l.new(a.outputs['Fac'],x.inputs[0]); l.new(x.outputs[2],B['Base Color']); B['Base Color'].default_value=(*c,1); B['Roughness'].default_value=.5; return m
for k_,(V0,N0,T0,ao_) in BM.pieces().items():
    m_=bootmat(k_); V1,N1=BM.place(V0,N0,bs_,bc_)
    for s,Nm in((1,'R'),(-1,'L')): part(f'Boot_{k_}_{Nm}',m_,V1*[s,1,1],N1*[s,1,1],T0 if s>0 else T0[:,::-1],N1*[s,1,1],ao_)
for g in('arm','leg'):
    V0,N0,T0=d['parts'][g]
    for s,Nm in((1,'R'),(-1,'L')):
        V,N,T=V0*[s,1,1],N0*[s,1,1],T0 if s>0 else T0[:,::-1]; Np=paintn(N,T,.3)
        if g=='arm':
            bl,wh,b,p,x,c=seen(V,Np,T); cu=wh&(p>L['a0']-24)&(p<L['a0']+14); sl=(p<L['a0']-2)&~cu&(bl|(p<L['a0']-14)); hd=~cu&~sl&(p>L['a1']-(46 if A.k not in('stone','iron') else 58))
            for nm,m in(('Sleeve',sl),('Cuff',cu),('Arm',~sl&~cu&~hd)): part(f'{nm}_{Nm}',MA[g],V,N,T[m],Np)
            fist(V,N,T,Np,hd,s,Nm)
        else: V_=LEG_*[s,1,1]; zb=GR-L['bt']+(24 if A.k=='iron' else 9); V=np.c_[V[:,:2],np.abs(V[:,2]-zb)+zb]; part(f'{g.title()}_{Nm}',MA[g],V_,SH.normals(V_,T),T,Np,rest=V)
V,N,T=d['parts']['head']; Np=paintn(N,T,.5,16); ff=None
if L.get('ff'):
    ps,hw,lo_=L['ff']; p_=GR-V[:,2]; h_=np.interp(p_,ps,hw,left=0,right=0); s_=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1)); ff=s_((h_*1.02-np.abs(V[:,0]))/7)*(N[:,1]<.45)*s_((ps[-1]+4-p_)/6); ff=ff*(V[:,1]<np.interp(p_,ps,lo_)+62); ff=lap(ff,T,6)
# face pieces, hair, neck, apples, magnet: all their own objects
# face pieces, hair, neck, apples, magnet: all their own objects
import faceparts as FP; TR=FP.trace(A.k); front=ff if ff is not None else np.clip((-N[:,1]-.5)*8,0,1)
HAIR=dict(ice='Crystals',fire='Flames',lightning='Cloud',water='Waves',wind='Hair',sand='Turban',shadow='Smoke',tree='Leaves',stone='Crown',iron='Helmet')[A.k]
c=V[T].mean(1); ip=np.clip(np.round(GR-c[:,2]),0,H-1).astype(int); ix=np.clip(np.round(CX+c[:,0]),0,W-1).astype(int); chin=float(L['ff'][0][-1]) if L.get('ff') else 344.
ys_=np.full((H,W),1e3); fm=N[:,1]<-.05; np.minimum.at(ys_,(np.clip(np.round(GR-V[fm,2]).astype(int),0,H-1),np.clip(np.round(CX+V[fm,0]).astype(int),0,W-1)),V[fm,1]); near_=(c[:,1]-ys_[ip,ix])<9 # only the outer front skin
fr=near_&(N[T].mean(1)[:,1]<-.05)
_,_,b_,p2,x2,_=seen(V,Np,T); rgb=np.zeros((len(T),3))
for k_ in range(4): z_=b_==k_; rgb[z_]=nd.gaussian_filter(d['v'][k_],(1,1,0))[p2[z_],x2[z_]]
lb=np.zeros(len(T),int); ffT=front[T].mean(1); lb[(ffT<.25)&(ip<L['col']-10)]=7; nk=(ip>=L['col']-(16 if A.k!='iron' else 8))&(np.abs(c[:,0])<34)&(ip>chin-4)&(ffT<.6); lb[nk]=8
if A.k=='tree': lb[(rgb[:,0]>125)&(rgb[:,1]<95)&(rgb[:,0]-rgb[:,1]>62)&(rgb[:,2]<95)&(lb==7)]=9
if A.k=='iron': lb[(lb==7)&(ip<256)]=9; lb[(lb==7)&(np.abs(c[:,0])>61)&(ip>262)]=10
for n_,z_ in((1,TR['eye'][0]),(2,TR['eye'][1]),(3,nd.binary_dilation(TR['brow'][0],iterations=1)&~TR['eye'][0]),(4,nd.binary_dilation(TR['brow'][1],iterations=1)&~TR['eye'][1]),(5,TR['mouth'])): lb[fr&z_[ip,ix]]=n_
SPL=TR['line'] is not None
if SPL: lx=np.interp(c[:,0],TR['line'][:,0],TR['line'][:,1]); lb[(lb==5)&(GR-c[:,2]>lx)]=6
for q_,nm in enumerate(['Head','Eye_R','Eye_L','Brow_R','Brow_L','Mouth_Upper' if SPL else 'Mouth','Mouth_Lower',HAIR,'Neck','Apples' if A.k=='tree' else 'Magnet','Ears']): part(nm,MA['head'],V,N,T[lb==q_],Np,ff)
if 'bolt' in d['parts']:
    V,N,T=d['parts']['bolt']; Np=paintn(N,T,.3,8); r_=V[T].mean(1)[:,0]<0; part('Bolt_R',MA['bolt'],V,N,T[r_],Np); part('Bolt_L',MA['bolt'],V,N,T[~r_],Np)
if 'scarf' in d['parts']: V,N,T=d['parts']['scarf']; part('Scarf',MA['scarf'],V,N,T,paintn(N,T,.4))

if 'tail' in d['parts']: V,N,T=d['parts']['tail']; part('Turban_Tail',MA['tail'],V,N,T,paintn(N,T,.4))
if 'knot' in d['parts']: V,N,T=d['parts']['knot']; part('Turban_Knot',MA['knot'],V,N,T,paintn(N,T,.4))
