"""pose.py <scratch> <hero..> : bends the finished pieces of a hero on a skeleton into the pose of his picture -> <hero>_posed.pkl
Every joint turns round its own pivot with a smooth weight (no re-modelling). Joints go from the far end to the hips. Degrees; x- = forward, y+ = to his right, z+ = turns to the viewer's right."""
import sys,pickle,re,numpy as np
from scipy.spatial.transform import Rotation as Ro
def st(x,a,b): t=np.clip((np.asarray(x,'f8')-a)/(b-a),0,1); return t*t*(3-2*t)
A=np.array
RIG=dict(slim=dict(sh=(84,20,368),el=(120,20,314),wr=(143,8,274),hip=(44,12,248),kn=(57,18,160),an=(67,31,68),nk=(0,10,425),wa=(0,8,286),pe=(0,8,258),sl=(56,86,320,340),ch=(270,330),th=(268,214),sd=(-8,10)),
 stone=dict(sh=(92,24,418),el=(112,22,336),wr=(138,14,262),hip=(48,12,246),kn=(66,8,166),an=(82,20,76),nk=(0,0,424),wa=(0,8,300),pe=(0,8,262),sl=(88,108,350,372),ch=(270,340),th=(262,206),sd=(-10,12)),
 iron=dict(sh=(84,20,392),el=(112,18,322),wr=(130,8,262),hip=(48,12,246),kn=(62,14,164),an=(74,24,76),nk=(0,4,430),wa=(0,8,292),pe=(0,8,258),sl=(66,90,330,352),ch=(270,335),th=(262,206),sd=(-8,10)))
RIGID=re.compile('Crystal|Flame|Bubble|Spark|Leaf|Rivet|Shard|Wrap|Knee|Shin|Band|Shoulder|Elbow|Arm_(Out|Front|In|Back|Low)|Thigh|Calf|Ankle|Knuckle')
LIMB=re.compile('^(Vine_)?(Arm|Leg)|^(Palm|Finger|Thumb|Knuckle|Elbow|Thigh|Knee|Calf|Ankle|Shin|Boot|Shoulder)')
CLOTH=re.compile('^(Shirt|Cuff|Number|Collar|Chest|Shorts|Stripe|Scarf)')
def turn(V,N,p,R,w):
    if np.isscalar(w): return (V-p)@R.as_matrix().T+p,N@R.as_matrix().T
    k=w>1e-4
    if not k.any(): return V,N
    q=Ro.from_rotvec(R.as_rotvec()[None]*w[k][:,None]); V=V.copy(); N=N.copy(); V[k]=q.apply(V[k]-p)+p; N[k]=q.apply(N[k]); return V,N
def between(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); n=np.linalg.norm(v); return Ro.identity() if n<1e-6 else Ro.from_rotvec(v/n*np.arctan2(n,a@b))
def aim(d,palm,s=-1):
    """turns the resting hand so the fingers point along d and the palm looks along palm"""
    def fr(d,o): d=A(d,'f8'); d/=np.linalg.norm(d); o=A(o,'f8'); o=o-(o@d)*d; o/=np.linalg.norm(o); return np.stack([d,o,np.cross(d,o)],1)
    return Ro.from_matrix(fr(d,-A(palm,'f8'))@fr((.26*s,-.12,-.95),(.95*s,0,.30)).T)
def reach(H,T,l1,l2,hint):
    """where the knee goes; both bones get longer when the foot is too far"""
    d=T-H; L=np.linalg.norm(d); k=max(1.,L/((l1+l2)*.985)); l1*=k; l2*=k; d/=L; a=(l1*l1-l2*l2+L*L)/(2*L); h=np.sqrt(max(l1*l1-a*a,0)); n=hint-(hint@d)*d; n/=np.linalg.norm(n); return H+d*a+n*h,k
def pose(D,rig,P):
    """P: joint -> (x,y,z) degrees in rest axes, or ('w',(x,y,z)) = where it should point in the world"""
    J=RIG[rig]; E=lambda a:Ro.from_euler('zyx',[a[2],a[1],a[0]],degrees=True); R={}
    pe=E(P.get('pelvis',(0,0,0))); ch=E(P.get('chest',(0,0,0))); get=lambda k,par:par.inv()*aim(*P[k][1:]) if P.get(k,(0,))[0]=='dir' else (par.inv()*E(P[k][1]) if len(P.get(k,(0,0,0)))==2 else E(P.get(k,(0,0,0))))
    R['head']=get('head',pe*ch)
    for s in'RL':
        u=get('arm_'+s,pe*ch); f=get('fore_'+s,pe*ch*u); R['arm_'+s],R['fore_'+s],R['hand_'+s]=u,f,get('hand_'+s,pe*ch*u*f); m=A([-1 if s=='R' else 1,1,1]); h,k,a=[A(J[q],'f8')*m for q in('hip','kn','an')]; up=A([0,0,P.get('rise',0)]); H=pe.apply(h-J['pe'])+J['pe']+up; foot=A(P['foot_'+s],'f8'); K,sc=reach(H,foot[:3],np.linalg.norm(k-h),np.linalg.norm(a-k),A(P['knee_'+s],'f8')); t=pe.inv()*between(pe.apply(k-h),K-H)*pe; sh=(pe*t).inv()*between((pe*t).apply(a-k),foot[:3]-K)*(pe*t); R['thigh_'+s],R['shin_'+s],R['foot_'+s]=t,sh,(pe*t*sh).inv()*E(foot[3:]); R['long_'+s]=sc
    O={}
    for n,e in D.items():
        V0=e['V']; V,N=V0,e['N']; e=dict(e)
        if n.startswith('Chip'): O[n]=e; continue
        limb=bool(LIMB.match(n)); cloth=bool(CLOTH.match(n)); X=np.repeat(V0.mean(0)[None],len(V0),0) if RIGID.search(n) else V0; s='R' if V0[:,0].mean()<0 else 'L'; sg=-1 if s=='R' else 1; m=A([sg,1,1]); j={k:A(v,'f8')*m for k,v in J.items() if len(v)==3}; one=np.ones(len(V0))
        arm=limb and bool(re.match('^(Vine_)?Arm|^(Palm|Finger|Thumb|Knuckle|Elbow)',n)); leg=limb and not arm and not n.startswith('Shoulder')
        if arm:
            d1=j['el']-j['sh']; d2=j['wr']-j['el']; d1/=np.linalg.norm(d1); d2/=np.linalg.norm(d2); b=d1+d2; b/=np.linalg.norm(b); hand=bool(re.match('^(Palm|Finger|Thumb|Knuckle)',n))
            V,N=turn(V,N,j['wr'],R['hand_'+s],one if hand else st((X-j['wr'])@d2,-10,5)); V,N=turn(V,N,j['el'],R['fore_'+s],one if hand else st((X-j['el'])@b,-15,15)); V,N=turn(V,N,j['sh'],R['arm_'+s],one)
        elif n.startswith('Shoulder'): V,N=turn(V,N,j['sh'],R['arm_'+s],one*.55)
        elif leg:
            bo=n.startswith('Boot'); sc=R['long_'+s]; ax=(j['an']-j['hip'])/np.linalg.norm(j['an']-j['hip']); V=V+ax*((sc-1)*np.clip((j['an']-j['hip'])@ax if bo else (X-j['hip'])@ax,0,(j['an']-j['hip'])@ax)*one)[:,None]; mv=lambda q:q+ax*((sc-1)*((q-j['hip'])@ax)); j=dict(j,kn=mv(j['kn']),an=mv(j['an'])); X=X+ax*((sc-1)*np.clip((X-j['hip'])@ax,0,None))[:,None]; V,N=turn(V,N,j['an'],R['foot_'+s],one if bo else st(-X[:,2],-j['an'][2]-14,-j['an'][2]+4)); V,N=turn(V,N,j['kn'],R['shin_'+s],one if bo else st(-X[:,2],-j['kn'][2]-18,-j['kn'][2]+18)); V,N=turn(V,N,j['hip'],R['thigh_'+s],one)
        elif cloth and n.startswith(('Shorts','Stripe')):
            for s2,g in(('R',-1),('L',1)): V,N=turn(V,N,A(J['hip'],'f8')*[g,1,1],R['thigh_'+s2],st(g*X[:,0],*J['sd'])*st(-X[:,2],-J['th'][0],-J['th'][1]))
        elif cloth:
            a0,a1,z0,z1=J['sl']
            for s2,g in(('R',-1),('L',1)): V,N=turn(V,N,A(J['sh'],'f8')*[g,1,1],R['arm_'+s2],(one if g==sg else 0*one) if n.startswith('Cuff') else st(g*X[:,0],a0,a1)*st(X[:,2],z0,z1))
        else: V,N=turn(V,N,A(J['nk'],'f8'),R['head'],st(X[:,2],J['nk'][2]-12,J['nk'][2]+10) if n=='Neck' else one)
        if not leg: V,N=turn(V,N,A(J['wa'],'f8'),ch,st(X[:,2],*J['ch']) if cloth else one)
        V,N=turn(V,N,A(J['pe'],'f8'),pe,one); e['V'],e['N']=V+[0,0,P.get('rise',0)],N; O[n]=e
    z=min(e['V'][:,2].min() for n,e in O.items() if n.startswith('Boot_')); return O,z
def ball(c,R,kind,rot=(20,-14,25)):
    """a real football: 12 five-sided patches between white ones, with seams"""
    t=np.linspace(0,np.pi,420)[:,None]; f=np.linspace(0,2*np.pi,841)[None]; d=np.stack([np.sin(t)*np.cos(f),np.sin(t)*np.sin(f),np.cos(t)+0*f],-1); sh=d.shape[:2]; d=d.reshape(-1,3); g=(1+5**.5)/2
    I=[q for a in(1,-1) for b in(g,-g) for q in((0,a,b),(a,b,0),(b,0,a))]; H=[q for q in __import__('itertools').product((1,-1),repeat=3)]+[q for a in(1/g,-1/g) for b in(g,-g) for q in((0,a,b),(a,b,0),(b,0,a))]; I=A(I,'f8'); H=A([(x,y,z) for x,y,z in H],'f8'); I/=np.linalg.norm(I,axis=1,keepdims=True); H/=np.linalg.norm(H,axis=1,keepdims=True)
    if min(np.degrees(np.arccos(np.clip((H@I.T).max(1),-1,1))))<30: H=H[:,[1,0,2]]
    q=Ro.from_euler('xyz',rot,degrees=True); I,H=q.apply(I),q.apply(H); c5=(d@I.T)*1.0; c6=d@H.T; val=np.c_[c5-.0285+.0,c6]; o=np.sort(val,1); pent=val.argmax(1)<12; seam=1-st(o[:,-1]-o[:,-2],.002,.020); V=d*(R*(1-.028*seam))[:,None]+c
    nu,nv=sh; i=(np.arange(nu-1)[:,None]*nv+np.arange(nv-1)[None]).ravel(); T=np.r_[np.c_[i,i+nv,i+nv+1],np.c_[i,i+nv+1,i+1]]; import face_kit as _; import wind_face as F; T=F.orient(V,T,lambda m:m-c); h=lambda *k:A(k,'f8')/255; import styles as ST; w=ST.noise(V,9.,3,3)
    lo,hi,p0,p1,sm,mt=dict(std=(h(226,230,242),h(250,251,255),h(24,62,196),h(52,96,232),h(120,132,170),'boot'),fire=(h(255,128,18),h(255,206,84),h(96,22,10),h(150,40,12),h(255,232,130),'lava'),wind=(h(150,240,214),h(214,255,240),h(20,170,120),h(60,205,150),h(232,255,248),'air'),ice=(h(176,216,250),h(226,244,255),h(20,96,214),h(70,150,240),h(242,250,255),'ice'))[kind]
    k=np.clip(.5+.5*w,0,1)[:,None]; C=np.where(pent[:,None],p0+(p1-p0)*k,lo+(hi-lo)*k); C=C+(sm-C)*(seam*.85)[:,None]; return dict(V=V,N=F.normals(V,T),T=T,C=C,mat=mt)
UP=dict(pelvis=(0,-4,26),chest=(4,-5,2),head=('w',(3,-13,13)),arm_R=(10,2,0),fore_R=(-46,-20,0),arm_L=(12,2,0),fore_L=(-24,2,0))
BALL=dict(UP,rise=13,foot_R=(-94,-66,190,10,0,0),knee_R=(-.35,-1,.25),foot_L=(62,6,68,0,0,42),knee_L=(.4,-1,0))
STAND=dict(UP,rise=0,foot_R=(-84,-22,68,0,0,2),knee_R=(-.3,-1,0),foot_L=(72,16,68,0,0,40),knee_L=(.4,-1,0))
OPEN=dict(arm_R=(-14,12,0),fore_R=(-52,10,0),hand_R=('dir',(-.62,-.62,-.30),(.35,-.75,.62)))
SANDY=dict(OPEN,hand_R=('dir',(-.60,-.70,-.10),(.25,-.45,.9))); CLAW=dict(OPEN,hand_R=('dir',(-.45,-.55,-.70),(.5,-.8,.15)))
HERO=dict(ice=('slim',BALL,'ice'),fire=('slim',BALL,'fire'),tree=('slim',BALL,'std'),sand=('slim',dict(BALL,**SANDY),'std'),shadow=('slim',dict(BALL,**CLAW),'std'),wind=('slim',dict(BALL,**OPEN),'wind'),water=('slim',dict(STAND,**OPEN),None),lightning=('slim',dict(STAND,arm_R=(-26,36,0),fore_R=(-62,6,0),arm_L=(-4,-12,0),fore_L=(-46,2,0)),None),
 stone=('stone',dict(pelvis=(0,-2,24),chest=(4,-3,2),head=('w',(3,-8,13)),arm_R=(-4,-16,0),fore_R=(-12,14,0),arm_L=(6,16,0),fore_L=(-12,-12,0),foot_R=(-90,-24,76,0,0,2),knee_R=(-.3,-1,0),foot_L=(88,18,76,0,0,38),knee_L=(.4,-1,0)),None),
 iron=('iron',dict(pelvis=(0,-2,24),chest=(4,-3,2),head=('w',(3,-8,13)),arm_R=(4,8,0),fore_R=(-44,-18,0),arm_L=(8,-8,0),fore_L=(-30,8,0),foot_R=(-86,-24,76,0,0,2),knee_R=(-.3,-1,0),foot_L=(82,18,76,0,0,38),knee_L=(.4,-1,0)),None))
def fit(D,k):
    """proportions of the pictures: broader shoulders and chest, bigger fists and boots, smaller head"""
    for n,e in D.items(): # one kit colour for all; short studs; quieter lines round eyes and mouth
        C=e['C']; b=C[:,2]-C[:,0]
        if e['mat']=='cloth': C=np.where((b>.18)[:,None],C*[.10,.95,.90],C)
        if n=='Shorts': m_=C.mean(1,keepdims=True); C=np.clip(m_+(C-m_)*.25,0,1)
        if e['mat']=='sand': C=np.clip(C*[1.17,1.05,1.0],0,1)
        if k in('fire','shadow') and re.match('^(Arm|Leg|Palm|Finger|Thumb)_[RL1-4]|^Head$',n) and not(k=='shadow' and n=='Head'): # calmer skin: streams instead of a net
            import styles as ST; w=np.clip(.5+.75*ST.noise(e['V']*[1,1,.42],13.,4,3),0,1)[:,None]; a_,b_=((A([232,74,12]),A([255,190,52])) if k=='fire' else (A([14,6,34]),A([72,30,150]))); g_=(a_+(b_-a_)*w**(1.2 if k=='fire' else 2.2))/255; C=C*(.36 if k=='fire' else .22)+g_*(.64 if k=='fire' else .78)
        if n.startswith('Boot_Studs'): V=e['V'].copy(); V[:,2]=17-(17-V[:,2])*.62; e['V']=V
        if n.startswith(('Lip_','Eye_Line')) and 'Head' in D and k not in('stone','iron','shadow'):
            sk=np.median(D['Head']['C'],0)*[.42,.42,.55]; V=e['V']; z=V[:,2]; up=st(z,z.min()+(z.max()-z.min())*.45,z.min()+(z.max()-z.min())*.75) if n.startswith('Eye_Line') else 0*z; C=sk+(C-sk)*up[:,None]
        e['C']=C
    if 'Head' in D and k not in('stone','iron','shadow','wind'): # a smaller grin that still lies on the face
        from scipy.interpolate import LinearNDInterpolator as LI
        H=D['Head']['V']; H=H[(H[:,1]<H[:,1].mean()-8)]; M=[n for n in D if n.startswith(('Lip_','Teeth','Mouth','Tongue'))]; q=np.concatenate([D[n]['V'] for n in M]); cx,cz=0.,(q[:,2].min()+q[:,2].max())/2; H=H[(np.abs(H[:,2]-cz)<34)&(np.abs(H[:,0])<62)&(H[:,1]<np.percentile(H[:,1],60))]; B_=lambda P:(lambda a,b:np.stack([a**i*b**j for i in range(0,7) for j in range(0,4) if i%2==0 and i+j<8],1))(P[:,0]/60,(P[:,1]-cz)/34); w_=np.linalg.lstsq(B_(H[:,[0,2]]),H[:,1],rcond=None)[0]; y=lambda P:B_(P)@w_
        for n in M: V=D[n]['V']; W=V.copy(); W[:,0]=cx+(V[:,0]-cx)*.86; W[:,2]=cz+(V[:,2]-cz)*.88+1.; dy=y(W[:,[0,2]])-y(V[:,[0,2]]); W[:,1]+=np.where(np.isfinite(dy),dy,0); D[n]['V']=W
    if k in('stone','iron'):
        g=1.13 if k=='stone' else 1.10
        for n,e in D.items():
            V=e['V'].copy(); s=np.sign(V[:,0].mean())
            if n.startswith(('Chip','Boot')) or re.match('^(Thigh|Knee|Calf|Ankle|Shin|Leg)',n): pass
            elif re.match('^(Palm|Finger|Thumb|Knuckle)',n): c=A([(138 if k=='stone' else 130)*s,14 if k=='stone' else 8,262]); V=(V-c)*(1.24 if k=='stone' else 1.42)+c+[s*(20 if k=='stone' else 12),0,30 if k=='stone' else 0]
            elif re.match('^(Arm|Elbow)',n): c=A([120*s,14,300]); V=(V-c)*(1.10 if k=='stone' else 1.22)+c+[s*(14 if k=='stone' else 12),0,24 if k=='stone' else 0]
            elif k=='stone' and n.startswith('Shoulder'): c=A([96*s,26,392]); V=(V-c)*.86+c+[-12*s,2,20]
            elif CLOTH.match(n) or n.startswith('Shoulder'): w=st(V[:,2],250,345)*(1-.55*st(V[:,2],400,440)); V[:,0]*=1+(g-1)*w+.03; V[:,1]=(V[:,1]-10)*(1+.10*w)+10
            if n.startswith(('Shirt','Cuff')): # fuller sleeves round the arm
                for t in(-1,1): a_=A([112*t,24,372.]); ax=A([36*t,0,-70.]); ax/=np.linalg.norm(ax); q=V-a_; l=(q@ax)[:,None]*ax; f=(st(t*V[:,0],84,116)*(1 if n.startswith('Cuff') else st(V[:,2],322,350)))[:,None]*(.16 if k=='stone' else .18); V=V+(q-l)*f+f*A([16*t,0,-14])
            if n.startswith('Magnet') or n.startswith('Clamp'): V=(V-A([0,0,560]))*1.22+A([0,0,560])
            e['V']=V
        return D
    if k=='ice': # longer, bolder crystals; fewer crumbs
        for n in [n for n in D if n.startswith('Shard') and int(re.sub('\\D','',n) or 0)%3]: D.pop(n)
        for n,e in D.items():
            if n.startswith(('Crystal','Shard')): c=A([0,14,440]); q=e['V']-c; r_=np.linalg.norm(q,axis=1,keepdims=True); e['V']=c+q*(1+.36*np.clip(r_-84,0,None)/r_)
    if k in('fire','shadow','wind','sand'): # the hair streams up and to his right, as in the pictures
        lean,r0,wv=dict(fire=((-.34,.10,.44),86,.26),shadow=((-.62,.10,.34),84,.30),wind=((-.40,.10,.20),90,.10),sand=((-.20,.05,.10),108,0.))[k]
        for n,e in D.items():
            if n.startswith(('Flame','Hair_','Turban')): c=A([0,14,440]); q=e['V']-c; r_=np.linalg.norm(q,axis=1); h=np.clip(r_-r0,0,None)*st(q[:,2],-60,30); h=110*np.tanh(h/110) if k!='wind' else 55*np.tanh(h/55); ph=(sum(map(ord,n))%63)/10; e['V']=e['V']+h[:,None]*A(lean)+(np.sin(h*.075+ph)*h*wv)[:,None]*A([.75,.3,-.6])
    if k=='sand':
        for n,e in D.items():
            if n.startswith('Turban') and 'Tail' not in n and 'Knot' not in n: V=e['V'].copy(); h=np.clip(V[:,2]-490,0,None); V[:,2]-=h*.10; V[:,0]=V[:,0]*1.05-h*.13-7*np.sin(h*.05); e['V']=V
        for n in('Turban_Tail','Turban_Knot'): t=D['Turban_Tail']['V']; p=t[t[:,2].argmax()].copy(); 
        q=Ro.from_euler('y',78,degrees=True); D['Turban_Tail']['V']=q.apply(D['Turban_Tail']['V']-p)*[.72,.8,.8]+p; D['Turban_Tail']['N']=q.apply(D['Turban_Tail']['N'])
    if k=='lightning':
        for n in('Bolt_R','Bolt_L'): V=D[n]['V']; p=V[V[:,2]<V[:,2].min()+10].mean(0); q=Ro.from_euler('y',-16 if n=='Bolt_R' else 4,degrees=True); D[n]['V']=q.apply(V-p)*[1.25,1.3,1.62]+p+[-10 if n=='Bolt_R' else 6,-26,16]; D[n]['N']=q.apply(D[n]['N'])
    if k=='water':
        for n,e in D.items():
            if n in('Wave','Foam'): V=e['V'].copy(); z0=520; V[:,2]=np.where(V[:,2]>z0,z0+(V[:,2]-z0)*.97,V[:,2]); V[:,0]*=1.06; e['V']=V
    for n,e in D.items():
        V=e['V'].copy()
        if n.startswith('Chip'): pass
        elif LIMB.match(n) and re.match('^(Palm|Finger|Thumb)',n): c=A([(-131 if V[:,0].mean()<0 else 131),8,276]); V=(V-c)*1.12+c+[np.sign(c[0])*12,0,0]
        elif LIMB.match(n) and re.match('^(Vine_)?Arm',n): V[:,0]+=np.sign(V[:,0].mean())*12
        elif n.startswith('Leg_') and len(n)==5: sg=np.sign(V[:,0].mean()); c=np.stack([sg*(48+0*V[:,2]),14+0*V[:,2]],1); f=.24*st(V[:,2],165,200); V[:,:2]+=(V[:,:2]-c)*f[:,None]
        elif n.startswith('Boot'): c=A([(-67 if V[:,0].mean()<0 else 67),31,0]); V=(V-c)*1.08+c
        elif CLOTH.match(n) and not n.startswith('Scarf'): w=st(V[:,2],250,350); V[:,0]*=1.04+.13*w*(1-st(V[:,2],385,425)); V[:,1]=(V[:,1]-6)*(1.06+.06*w*(1-st(V[:,2],385,425)))+6
        if n.startswith(('Shorts','Stripe')): sg=np.where(V[:,0]<0,-1,1); f=.17*(1-st(V[:,2],186,232))*st(np.abs(V[:,0]),4,20); V[:,0]+=(sg*50-V[:,0])*f; V[:,1]+=(14-V[:,1])*f
        elif not LIMB.match(n) and n!='Neck' and not n.startswith('Scarf'): V=(V-[0,8,425])*.93+[0,8,424]
        e['V']=V
    return D
def mix3(V,N): import styles as ST; w=np.clip(.5+.6*ST.noise(V,14.,2,2)+.25*N[:,2],0,1)[:,None]; return A([122,229,216])/255*(1-w)+A([206,255,243])/255*w
OPENH=('water','wind','sand','shadow')
def load(S,k):
    D={}
    for p in((f'{k}_face',f'{k}_hair',f'{k}_body') if k!='wind' else('wf','wh','wb')):
        try: D.update(pickle.load(open(f'{S}/{p}.pkl','rb')))
        except FileNotFoundError: pass
    if k=='iron':
        import os,heavy_kit as H; f=f'{S}/iron_fist.pkl'
        if not os.path.exists(f):
            B={}
            for nm,s in(('R',-1),('L',1)):
                H.bar(B,'Palm_'+nm,(135*s,8,546),(18,19,20),rr=5.,tone=.02); H.bar(B,'Thumb_'+nm,(123*s,-15,550),(10,6.5,12),rr=3.,tone=.10)
                for j,y in enumerate((-15,-5,5,15)): H.bar(B,f'Finger_{j+1}_{nm}',(136*s,8+y,569),(17.5,4.7,8.5),rr=2.4,tone=.12-.04*(j%2)); H.bar(B,f'Knuckle_{j+1}_{nm}',(116*s,8+y,562),(5,4.6,10),rr=2.2,tone=.06)
            pickle.dump(B,open(f,'wb'))
        D={n:e for n,e in D.items() if not re.match('^(Palm|Finger|Thumb)',n)}; D.update(pickle.load(open(f,'rb')))
    if k in OPENH:
        import os,body_kit as K,styles as ST; f=f'{S}/{k}_open.pkl'
        if not os.path.exists(f): H={}; K.openhand(H,'R',(-128,9,281),(-.26,-.12,-.95),(-.95,0,.30),1.42 if k!='wind' else 1.2,ST.STYLE[k] if k!='wind' else (lambda V,N,T,p:(V,N,mix3(V,N))),ST.MAT.get(k,'air'),1. if k=='shadow' else 0.); pickle.dump(H,open(f,'wb'))
        D.update(pickle.load(open(f,'rb')))
    return D
def make(S,k):
    rig,P,b=HERO[k]; D,z=pose(fit(load(S,k),k),rig,P)
    for n,e in D.items():
        if not n.startswith('Chip'): e['V']=e['V']-[0,0,z]
    if b:
        q=np.concatenate([e['V'] for n,e in D.items() if n.startswith('Boot_') and n.endswith('_R')]); h=q[:,2].min(); R=h/2+2.5; c=A([q[:,0].mean(),q[:,1].mean()-2,R-.3]); D['Ball']=ball(c,R,b); print(k,'ball radius',round(R,1))
    import fx; D={n:e for n,e in D.items() if not n.startswith('Chip')}; D.update(fx.make(k,D))
    pickle.dump(D,open(f'{S}/{k}_posed.pkl','wb')); return D
if __name__=='__main__':
    for k in sys.argv[2:]: make(sys.argv[1],k)
