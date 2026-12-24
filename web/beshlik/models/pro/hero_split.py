# splits the solids into named parts (runs inside hero_full.py)
MA={g:material(g) for g in d['parts']}
V,N,T=d['parts']['torso']; Np=paintn(N,T); bl,wh,b,p,x,c=seen(V,Np,T); col_=wh&(p<L['col']+(34 if A.k in('stone','iron') else 24)); num=wh&~col_&(b%2==0)&(np.abs(c[:,0])<40)&(p<L['hem']-20); num=num&(b==0)|(num&(b==2)&(A.k in('stone','shadow')))
for nm,m in(('Shirt',~col_&~num),('Collar',col_),('Number',num&(b==0)),('Number_Back',num&(b==2))): part(nm,MA['torso'],V,N,T[m],Np)
V,N,T=d['parts']['shorts']; Np=paintn(N,T); bl,wh,b,p,x,c=seen(V,Np,T); st=bl&(p>L['hem']+2)
for nm,m in(('Shorts',~st),('Stripe_R',st&(c[:,0]<0)),('Stripe_L',st&(c[:,0]>0))): part(nm,MA['shorts'],V,N,T[m],Np)
for g in('arm','leg','boot'):
    V0,N0,T0=d['parts'][g]
    for s,Nm in((1,'R'),(-1,'L')):
        V,N,T=V0*[s,1,1],N0*[s,1,1],T0 if s>0 else T0[:,::-1]; Np=paintn(N,T,.3); 
        if g=='arm':
            bl,wh,b,p,x,c=seen(V,Np,T); cu=wh&(p>L['a0']-24)&(p<L['a0']+14); sl=(p<L['a0']-2)&~cu&(bl|(p<L['a0']-14)); hd=~cu&~sl&(p>L['a1']-(46 if A.k not in('stone','iron') else 58))
            for nm,m in(('Sleeve',sl),('Cuff',cu),('Palm',hd),('Arm',~sl&~cu&~hd)): part(f'{nm}_{Nm}',MA[g],V,N,T[m],Np)
        else: part(f'{g.title()}_{Nm}',MA[g],V,N,T,Np)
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
