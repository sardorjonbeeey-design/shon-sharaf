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
lb=np.zeros(len(T),int); NMS=['Head']
if L.get('ff'): # eyes, brows and mouth are their own objects
    from skimage import color; Lb=color.rgb2lab(np.clip(nd.gaussian_filter(d['v'][0],(.6,.6,0)),0,255)/255); P0,X0=np.mgrid[0:H,0:W]; reg=(P0>ps[0]+2)&(P0<ps[-1]-2)&(np.abs(X0-CX)<np.interp(P0,ps,hw,left=0,right=0)*.98); sk=np.median(Lb[reg&(P0>np.mean(ps)-6)],0); dist=np.linalg.norm((Lb-sk)*[.8,1,1],axis=-1); m=nd.binary_opening(reg&(dist>30),iterations=1); drk=Lb[...,0]<34; mr=dict(stone=378,wind=350,water=355,sand=352,shadow=362,tree=355,lightning=346)[A.k]; top_=dict(stone=350,wind=276,water=282,sand=280,shadow=296,tree=284,lightning=268)[A.k]
    if A.k=='shadow': drk=drk&False; m=reg&(Lb[...,0]>38)&(np.linalg.norm(Lb[...,1:],axis=-1)>-1)&(P0>top_+14)
    c=V[T].mean(1); ip=np.clip(np.round(GR-c[:,2]),0,H-1).astype(int); ix=np.clip(np.round(CX+c[:,0]),0,W-1).astype(int); on=m[ip,ix]&(ff[T].min(1)>.5)&(ip>top_); r_=c[:,0]<0; mo=ip>mr; bw=drk[ip,ix]&(np.abs(c[:,0])>6)
    eyes=nd.binary_dilation(m&~drk,iterations=2); iris_top=np.array([np.flatnonzero(eyes[:,x][:mr])[0] if eyes[:mr,x].any() else mr for x in range(W)]); bw&=ip<iris_top[ix]+7
    NMS+=['Eye_R','Eye_L','Brow_R','Brow_L','Mouth']; lb=np.where(on&mo,5,np.where(on&bw,np.where(r_,3,4),np.where(on,np.where(r_,1,2),0)))
for q_,nm in enumerate(NMS): part(nm,MA['head'],V,N,T[lb==q_],Np,ff)
if 'bolt' in d['parts']:
    V,N,T=d['parts']['bolt']; Np=paintn(N,T,.3,8); r_=V[T].mean(1)[:,0]<0; part('Bolt_R',MA['bolt'],V,N,T[r_],Np); part('Bolt_L',MA['bolt'],V,N,T[~r_],Np)
if 'scarf' in d['parts']: V,N,T=d['parts']['scarf']; part('Scarf',MA['scarf'],V,N,T,paintn(N,T,.4))
