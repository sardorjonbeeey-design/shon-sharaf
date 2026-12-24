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
part('Head',MA['head'],V,N,T,Np,ff)
if 'scarf' in d['parts']: V,N,T=d['parts']['scarf']; part('Scarf',MA['scarf'],V,N,T,paintn(N,T,.4))
