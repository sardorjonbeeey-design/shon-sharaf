"""hair_parts.py <scratch> <id..> : the hair of a match hero made of single pieces, like in his drawing: every crystal, flame, leaf, cloud puff and wisp of smoke is its own named part.
Reads <scratch>/hb/<id>_web.npz (hero_web.py, kept untouched as <id>_flat.npz), takes the old one-piece hair out and puts the pieces in. Hero units, z up, face to -y, x to his left."""
import sys,os,shutil,json,numpy as np
S=sys.argv[1]; OLD=dict(ice='Crystals',fire='Flames',lightning='Cloud',shadow='Smoke',tree='Leaves'); A=np.array; pi=np.pi
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mixv=lambda a,b,k:A(a)*(1-np.asarray(k)[...,None])+A(b)*np.asarray(k)[...,None]
class Skull: # smooth ball under the hair
    def __init__(s,c,r): s.c,s.r=A(c),A(r)
    def at(s,az,el): a,e=np.radians(az),np.radians(el); d=A([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); return s.c+d*s.r,nz(d/s.r)
def flow(p,n,mid,back,up): # which way the hair grows: away from the face, up and back
    v=nz(A([p[0],0,p[2]-mid]))+A([0,back,up]); t=nz(v-n*(v@n)); return t,np.cross(n,t)
def cap(K,col,front=.30,nu=36,nv=22,lo=-62): # closed cap below the pieces, open at the face
    V=[];F=[]
    for i in range(nv+1):
        for j in range(nu): p,_=K.at(360*j/nu,lo+(90-lo)*i/nv); V.append(p)
    for i in range(nv):
        for j in range(nu): a,b,c,d=i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j; F+=[(a,b,c),(a,c,d)]
    V=A(V); return V,A(F),col(V)
# ---------------------------------------------------------------- the pieces
def crystal(p,ax,sd,L,W,g,tone):
    """cut crystal: five long sides, three cuts, every face with its own blue and a bright edge"""
    th=W*.34; up=np.cross(ax,sd); up=up if up@ax<.99 else up; sec=A([[-.5,0],[-.17,1.],[.20,.92],[.5,0],[0,-.55]]); st=[(-.10,.50),(.40,1.),(.70,.74),(1.,.0)]; R=[[p+ax*L*s+sd*(x*W*k+W*.04*g.normal())+up*(y*th*k) for x,y in sec] for s,k in st]; V=[];F=[];C=[]
    def face(P,c,e):
        P=A(P); m=P.mean(0); q=m+(P-m)*.90; n=len(V); k=len(P); V.extend(P); V.extend(q); C.extend([e]*k); C.extend(c if len(c)==k else [c]*k)
        for i in range(k): j=(i+1)%k; F.extend([(n+i,n+j,n+k+j),(n+i,n+k+j,n+k+i)])
        for i in range(1,k-1): F.append((n+k,n+k+i,n+k+i+1))
    deep,mid,lite,edge=A([.012,.13,.62]),A([.035,.30,.92]),A([.20,.58,1.]),A([.62,.90,1.])
    for i in range(3):
        for j in range(5):
            a,b=R[i][j],R[i][(j+1)%5]; c,d=R[i+1][(j+1)%5],R[i+1][j]; t=np.clip(tone+.16*g.normal()+(.20,-.02,.12,-.22,-.3)[j]+.14*i,0,1); lo=mixv(deep,mid,min(1,t*2)) if t<.5 else mixv(mid,lite,(t-.5)*2); hi=lo*.62+lite*.38
            if i==2: face([b,a,R[3][0]][::-1] if 0 else [a,b,R[3][0]],[lo,lo,hi],edge)
            else: face([a,b,c,d],[lo,lo,hi,hi],edge)
    return A(V),A(F),A(C)
def tongue(p,ax,sd,L,W,g,cols,hook=1.,wave=.5,flat=.52,n=11,m=8,rise=A([0,0,1.])):
    """a flame or a wisp: climbs, swings, thins out and curls at the tip. cols: middle at root, middle at tip, rim at root, rim at tip"""
    q=p.copy(); d=ax.copy(); sg=1 if hook>0 else -1; ph=g.uniform(0,6.28); P=[];D=[]; ds=L/n
    for i in range(n+1): s=i/n; P.append(q.copy()); D.append(d.copy()); d=nz(d+rise*.10+sd*(np.sin(ph+s*5.2)*wave*.34+sg*abs(hook)*.95*ss(.62,1.,s))); q=q+d*ds*(1-.25*s)
    V=[];C=[];F=[]; u0=nz(np.cross(ax,sd))
    for i in range(n+1):
        s=i/n; t=D[i]; w=nz(sd-t*(sd@t)); u=nz(np.cross(t,w)); u=u if u@u0>0 else -u; k=W*.5*(.62+.95*s if s<.40 else np.interp(s,[.40,.62,.82,1.],[1.,.74,.34,.0]))
        for j in range(m): a=2*pi*j/m; x,y=np.cos(a),np.sin(a); V.append(P[i]+w*x*k+u*y*k*flat); r=ss(.45,.98,abs(x)); r=max(r,ss(.62,1.,s)); C.append(mixv(mixv(cols[0],cols[1],s),mixv(cols[2],cols[3],s),r))
    for i in range(n):
        for j in range(m): a,b,c,d_=i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j; F+=[(a,b,c),(a,c,d_)]
    V,F,C=A(V),A(F),A(C); nrm=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); o=V[F].mean(1)-A(P)[np.minimum(F.min(1)//m,n)]; return (V,F[:,::-1],C) if (nrm*o).sum()<0 else (V,F,C)
def leaf(p,ax,sd,L,W,g,tone):
    """broad leaf with a folded middle and a tip that hangs"""
    n=6; up=nz(np.cross(sd,ax)); V=[];C=[];F=[]; dk,md,lt,rib=A([.010,.10,.006]),A([.045,.30,.012]),A([.20,.60,.035]),A([.42,.80,.12]); xs=(-1,-.52,0,.52,1)
    for side in(1,-1):
        for i in range(n+1):
            s=i/n; w=W*.5*np.interp(s,[0,.12,.38,.66,.88,1],[.10,.55,1.,.78,.32,.0])
            for x in xs: h=.16*W*abs(x)*(1-s*.3)-L*.26*s*s+(.010 if side>0 else -.016)-.05*W*x*x; V.append(p+ax*L*(s-.05*s*s)+sd*x*w+up*h); t=np.clip(tone+.25*s+.10*abs(x),0,1); c=mixv(dk,md,t*2) if t<.5 else mixv(md,lt,(t-.5)*2); C.append((rib*.55+c*.45 if x==0 else c)*(1 if side>0 else .5))
    m=5; o=(n+1)*m
    for i in range(n):
        for j in range(m-1): a,b,c,d=i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j; F+=[(a,b,c),(a,c,d),(o+a,o+c,o+b),(o+a,o+d,o+c)]
        for j,q in((0,1),(m-1,-1)): a,b=i*m+j,(i+1)*m+j; F+=[(a,b,o+b),(a,o+b,o+a)][::q]
    V,F,C=A(V),A(F),A(C); f=F[:4*(m-1)*n:4]; nn=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]); return (V,F[:,::-1],C) if (nn@up).sum()<0 else (V,F,C)
def puff(p,r,g,tone,nu=14,nv=10):
    """round ball of cloud, light from above"""
    V=[];F=[]
    for i in range(nv+1):
        for j in range(nu): a,e=2*pi*j/nu,-pi/2+pi*i/nv; V.append([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)])
    for i in range(nv):
        for j in range(nu): a,b,c,d=i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j; F+=[(a,b,c),(a,c,d)]
    D=A(V); lit=np.clip(D@nz(A([-.25,-.45,.85]))*.5+.5+tone,0,1); C=mixv(A([.020,.008,.115]),A([.115,.052,.42]),ss(0,.62,lit)); C=mixv(C,A([.30,.17,.80]),ss(.62,1.05,lit)); return p+D*r*A([1.04,1.,.94]),A(F),C
# ---------------------------------------------------------------- the five heads
def pairs(L): # one side is written down, the other is its mirror
    for q in L:
        yield q,1
        if q[0] not in(0,180): yield (-q[0],*q[1:]),-1
def ice():
    K=Skull((0,.24,4.80),(.70,.76,.86)); g=np.random.default_rng(5); O=[('Cap',cap(K,lambda V:mixv([.02,.20,.75],[.05,.36,.95],ss(4.2,5.6,V[:,2]))))]
    # direction around the head (0 = face, 180 = back), height angle, length, width, lift
    P=[(0,30,1.42,.62,.10),(27,27,.98,.42,.22),(52,17,.78,.33,.30),(66,0,.55,.25,.36),(72,-20,.46,.21,.40),(76,-38,.34,.17,.42),
       (17,58,1.10,.46,.34),(45,44,1.08,.45,.42),(72,28,.98,.42,.46),(88,8,.84,.37,.48),(94,-14,.68,.31,.46),(98,-34,.48,.24,.44),(100,-50,.34,.18,.4),
       (0,72,1.02,.50,.52),(60,66,1.06,.46,.52),(98,48,1.06,.46,.52),(110,26,1.0,.44,.52),(116,3,.86,.39,.50),(120,-20,.66,.32,.48),(124,-40,.46,.25,.42),
       (180,66,1.04,.52,.40),(132,58,1.04,.46,.44),(140,32,1.05,.46,.42),(146,8,.90,.42,.40),(150,-15,.70,.35,.38),(152,-37,.48,.27,.34),(180,34,1.22,.60,.24),(180,-6,.92,.50,.26),(166,-30,.58,.34,.30),(180,-48,.40,.26,.26)]
    for i,((az,el,L,W,lift),m) in enumerate(pairs(P)):
        az+=g.normal()*2.2*(az not in(0,180)); el+=g.normal()*2; p,n=K.at(az,el); t,_=flow(p,n,4.35,.95,.30); ax=nz(t+n*(lift+.16+.05*g.normal())); sd=nz(np.cross(n,ax)); O.append((f'Crystal_{i+1:02d}',crystal(p-n*.05,ax,sd,L*.98,W*1.08,g,.46+.12*g.normal())))
    return O
def flames(kind):
    fire=kind=='fire'; g=np.random.default_rng(3 if fire else 9); O=[]
    if fire: K=Skull((0,.24,4.88),(.80,.80,.86)); c0=lambda V:mixv([.62,.045,.004],[.95,.17,.010],ss(4.1,5.7,V[:,2])); O.append(('Cap',cap(K,c0)))
    else: K=Skull((0,.26,4.74),(.80,.84,.92)); c0=lambda V:mixv([.012,.004,.075],[.05,.016,.26],ss(4.0,5.7,V[:,2])); O.append(('Cap',cap(K,c0)))
    # root middle, tip middle, root rim, tip rim
    A1=[A(q) for q in(((.80,.060,.004),(1.,.30,.015),(1.,.36,.018),(1.,.70,.10)) if fire else ((.040,.012,.23),(.16,.048,.62),(.17,.055,.66),(.42,.22,1.)))]; A2=[A(q) for q in(((1.,.24,.010),(1.,.62,.07),(1.,.55,.05),(1.,.80,.22)) if fire else ((.13,.042,.55),(.32,.14,.92),(.28,.11,.85),(.55,.34,1.)))]
    P=[(0,34,.95,.42,.10),(20,30,.80,.36,.16),(40,22,.74,.33,.22),(56,10,.62,.29,.28),(66,-6,.52,.25,.32),(72,-24,.46,.22,.34),(76,-42,.36,.18,.34),
       (10,58,1.05,.44,.32),(34,50,.98,.42,.36),(58,38,.94,.40,.38),(76,20,.86,.37,.40),(88,2,.76,.33,.40),(94,-18,.62,.29,.38),(98,-38,.44,.23,.34),
       (0,80,1.0,.46,.50),(48,70,1.0,.44,.48),(82,56,.98,.42,.46),(98,36,.94,.40,.44),(108,15,.86,.38,.42),(114,-6,.74,.34,.40),(120,-27,.56,.28,.36),(124,-46,.38,.22,.32),
       (180,72,1.0,.46,.36),(118,68,.98,.43,.42),(128,46,.98,.42,.38),(136,24,.94,.41,.34),(142,2,.82,.38,.32),(148,-20,.64,.32,.30),(152,-42,.42,.25,.26),
       (180,46,1.08,.48,.22),(158,54,.96,.42,.30),(160,16,.98,.42,.22),(180,10,.98,.46,.18),(166,-12,.76,.36,.20),(180,-24,.66,.36,.18),(166,-40,.46,.27,.20)]
    if not fire: P=[(a,e,L*1.10,W*1.22,h) for a,e,L,W,h in P if not(e in(30,10,2,54,-40) and a>0)]
    for i,((az,el,L,W,lift),m) in enumerate(pairs(P)):
        az+=g.normal()*4*(az not in(0,180)); el+=g.normal()*3; p,n=K.at(az,el); t,_=flow(p,n,4.25,.72,.55); ax=nz(t+n*(lift+(.34 if fire else .30)+.08*g.normal())); sd=nz(np.cross(n,ax))*(-1 if m>0 else 1); lite=g.random()<(.42 if fire else .34); O.append((f"{'Flame' if fire else 'Wisp'}_{i+1:02d}",tongue(p-n*.09,ax,sd,L*g.uniform(1.0,1.28),W*(.74 if lite else .92),g,A2 if lite else A1,hook=(1 if g.random()<.7 else -1)*(.55 if fire else .95),wave=.55 if fire else .75)))
    if not fire: # the hood: a soft rim round the dark face, pointed on top
        Q=A([[0,5.16],[.20,5.02],[.42,4.80],[.60,4.52],[.67,4.24],[.62,4.00],[.46,3.84],[.22,3.76],[0,3.74]]); Q=np.r_[Q,(Q[1:-1]*[-1,1])[::-1]]; N=len(Q); u=np.linspace(0,N,72,endpoint=False); i=u.astype(int); f=(u-i)[:,None]; g4=lambda k:Q[(i+k)%N]; c=.5*((2*g4(0))+(-g4(-1)+g4(1))*f+(2*g4(-1)-5*g4(0)+4*g4(1)-g4(2))*f**2+(-g4(-1)+3*g4(0)-3*g4(1)+g4(2))*f**3); y=-.40+.40*(np.abs(c[:,0])/.70)**2.2+.10*ss(4.2,3.75,c[:,1]); R=np.c_[c[:,0],y,c[:,1]]; T=nz(np.roll(R,-1,0)-np.roll(R,1,0)); m=10; V=[];C=[];F=[]
        for a in range(len(R)):
            o=nz(A([R[a,0],.0,R[a,2]-4.4])); o=nz(o-T[a]*(o@T[a])); b=np.cross(T[a],o); r=.13+.04*ss(4.4,5.1,R[a,2])
            for j in range(m): w=2*pi*j/m; d=o*np.cos(w)+b*np.sin(w); V.append(R[a]+A([0,.06,0])+o*.09+d*r*A([1,1.25,1])); C.append(mixv([.05,.016,.28],[.24,.085,.80],np.clip(.5+.5*np.cos(w),0,1)))
        for a in range(len(R)):
            for j in range(m): p0,p1,p2,p3=a*m+j,a*m+(j+1)%m,((a+1)%len(R))*m+(j+1)%m,((a+1)%len(R))*m+j; F+=[(p0,p1,p2),(p0,p2,p3)]
        V,F,C=A(V),A(F),A(C); nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if (nn*(V[F].mean(1)-np.repeat(R,2*m,0))).sum()>0 else F[:,::-1]; O.append(('Hood',(V,F,C)))
    return O
def tree():
    K=Skull((0,.28,4.98),(.98,.92,.86)); g=np.random.default_rng(12); O=[('Cap',cap(K,lambda V:mixv([.004,.045,.003],[.02,.16,.008],ss(4.2,5.8,V[:,2])),lo=-50))]; i=0
    for el,n,L,W,lift in((-42,15,.46,.27,.30),(-26,17,.50,.30,.34),(-9,18,.54,.32,.36),(8,18,.56,.33,.38),(25,17,.56,.34,.42),(42,14,.56,.34,.46),(58,10,.54,.34,.52),(74,6,.52,.34,.62)):
        for j in range(n):
            az=360*(j+.5*(i%2))/n+g.normal()*4; a=(az+180)%360-180
            i_=abs(a); 
            if i_<(66 if el<-30 else 60 if el<-15 else 52 if el<0 else 34 if el<15 else 0): continue
            p,nn=K.at(az,el+g.normal()*3); t=A([nn[0]*.9,nn[1]*.9,-.75+.5*(el>50)]); t=nz(t-nn*(t@nn)); ax=nz(t+nn*(lift+.08*g.normal())+np.cross(nn,t)*.22*g.normal()); O.append([None,leaf(p-nn*.02,ax,nz(np.cross(ax,nn)),L*g.uniform(.9,1.12),W*g.uniform(.92,1.1),g,.42+.14*g.normal()+.14*ss(-30,60,el))])
        i+=1
    for a in(-100,-20,60,140): # the little crown on top
        p,nn=K.at(a,86); d=np.radians(a); ax=nz(A([np.sin(d),-np.cos(d),.9])); O.append([None,leaf(p,ax,nz(np.cross(ax,A([0,0,1.]))),.46,.30,g,.66)])
    k=0; R=[O[0]]
    for q in O[1:]: k+=1; R.append((f'Leaf_{k:03d}',q[1]))
    return R
def lightning():
    K=Skull((0,.24,4.70),(.78,.72,.66)); g=np.random.default_rng(21); O=[('Cap',cap(K,lambda V:mixv([.012,.005,.08],[.05,.02,.22],ss(4.0,5.4,V[:,2]))))]
    P=[(0,42,.27),(24,38,.27),(47,26,.28),(62,6,.28),(70,-17,.25),(76,-40,.21),(14,68,.30),(48,54,.31),(76,38,.33),(90,14,.34),(98,-12,.31),(104,-36,.26),(0,88,.33),(80,68,.32),(108,48,.33),(120,24,.35),(126,-3,.34),(132,-28,.29),(136,-50,.22),(180,64,.33),(140,58,.31),(150,32,.36),(156,4,.36),(162,-24,.31),(180,18,.38),(180,-12,.33),(180,-42,.27)]
    for i,((az,el,r),m) in enumerate(pairs(P)): p,n=K.at(az+g.normal()*2.5*(az not in(0,180)),el+g.normal()*2.5); O.append((f'Puff_{i+1:02d}',puff(p+n*r*.18,r*g.uniform(.94,1.08),g,.05*g.normal())))
    return O
BUILD=dict(ice=ice,fire=lambda:flames('fire'),shadow=lambda:flames('shadow'),tree=tree,lightning=lightning)
if __name__=='__main__':
    for k in sys.argv[2:]:
        f=f'{S}/hb/{k}_web.npz'; q=f'{S}/hb/{k}_flat.npz'; os.path.exists(q) or shutil.copy(f,q); z=dict(np.load(q)); M=json.loads(str(z['meta'])); N=M['parts']; hd=M['names'].index('head'); old=N.index(OLD[k]) if OLD[k] in N else -1; keep=z['PT'][z['F'][:,0]]!=old; F=z['F'][keep]; u,inv=np.unique(F,return_inverse=True); F=inv.reshape(F.shape)
        for a in('V','C','I','W','K','PT'): z[a]=z[a][u]
        z['PT']=z['PT'].astype('u2'); V,C,I,W,Kt,PT=[[z[a]] for a in('V','C','I','W','K','PT')]; FF=[F]; n=len(z['V']); O=BUILD[k]()
        for name,(v,t,c) in O:
            m=len(v); V.append(v.astype('f4')); C.append(np.clip(c,0,1).astype('f4')); I.append(np.tile(A([hd,0,0,0],'u1'),(m,1))); W.append(np.tile(A([255,0,0,0],'u1'),(m,1))); Kt.append(np.zeros(m,'u1')); PT.append(np.full(m,len(N),'u2')); N.append(name); FF.append(t+n); n+=m
        for a,b in(('V',V),('C',C),('I',I),('W',W),('K',Kt),('PT',PT)): z[a]=np.concatenate(b)
        z['F']=np.concatenate(FF).astype('i4'); z['meta']=json.dumps(M); np.savez(f,**z); hv=np.concatenate(V[1:]); print(k,'hair pieces',len(O),'triangles',sum(len(t) for _,(_,t,_) in O),'hero',len(z['F']),hv.min(0).round(2),hv.max(0).round(2))
