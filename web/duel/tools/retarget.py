"""Real recorded motion (CMU library, clips read into rot.pkl by read_clips.py) -> our heroes' skeletons, plus the hand-made dive, slam and slide.
python retarget.py <rot.pkl> <models/game dir> <out.json>   World here: y up, hero faces +z, his left is +x. D = turn of a joint in the world since the T-pose."""
import sys,json,struct,pickle,numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
C=pickle.load(open(sys.argv[1],'rb')); GAME=sys.argv[2]; FPS=30
J='hips spine chest neck head upR foR haR upL foL haL thR shR ftR thL shL ftL'.split()
SRC=dict(hips='hip',spine='abdomen',chest='chest',neck='neck',head='head',upR='rShldr',foR='rForeArm',haR='rHand',upL='lShldr',foL='lForeArm',haL='lHand',thR='rThigh',shR='rShin',ftR='rFoot',thL='lThigh',shL='lShin',ftL='lFoot')
PAR=dict(hips=None,spine='hips',chest='spine',neck='chest',head='neck',upR='chest',foR='upR',haR='foR',upL='chest',foL='upL',haL='foL',thR='hips',shR='thR',ftR='shR',thL='hips',shL='thL',ftL='shL')
BONE=dict(hips='hips',spine='spine',chest='chest',neck='neck',head='head',upR='upper_R',foR='fore_R',haR='hand_R',upL='upper_L',foL='fore_L',haL='hand_L',thR='thigh_R',shR='shin_R',ftR='foot_R',thL='thigh_L',shL='shin_L',ftL='foot_L')
unit=lambda v:np.asarray(v,float)/np.linalg.norm(v); yaw=lambda a:Ro.from_euler('y',a,degrees=True).as_matrix()
def arc(a,b):
    a,b=unit(a),unit(b); v=np.cross(a,b); c=a@b
    if c<-.9999: return Ro.from_rotvec(np.pi*unit(np.cross(a,[.3,.2,1]))).as_matrix()
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
T=dict(upR=[-1,0,0],foR=[-1,0,0],haR=[-1,0,0],upL=[1,0,0],foL=[1,0,0],haL=[1,0,0],thR=[0,-1,0],shR=[0,-1,0],thL=[0,-1,0],shL=[0,-1,0])
# ---------- a clip = list of (D per joint, hip position / human leg length)
LEG=None
def human(name,a,b,turn=0):
    c=C[name]; k=c['K']; Y=yaw(turn); leg=np.linalg.norm(c['rd']['lThigh'])+np.linalg.norm(c['rd']['lShin']); out=[]
    ank=np.minimum(c['P'][:,k.index('rFoot'),1],c['P'][:,k.index('lFoot'),1]); fl=np.percentile(ank[5:],4)
    for t in range(a,b+1):
        D={j:Y@c['R'][t,k.index(SRC[j])]@Y.T@Y for j in J}; p=Y@c['P'][t,0]; p[1]-=fl; out.append((D,p/leg,max(0,(ank[t]-fl)/leg)))
    return out
def mix(a,b,u):
    f=lambda x,y:Slerp([0,1],Ro.from_matrix([x,y]))(u).as_matrix(); return ({j:f(a[0][j],b[0][j]) for j in J},a[1]*(1-u)+b[1]*u,a[2]*(1-u)+b[2]*u)
def loop(F,n):     # the last n frames melt into what comes before the first
    L=len(F)-n; o=[]
    for i in range(L):
        if i<n: u=(i+1)/(n+1); q=F[L+i]; s=F[L][1]-F[0][1]; q=(q[0],q[1]-s,q[2]); o.append(mix(q,F[i],u*u*(3-2*u)))
        else: o.append(F[i])
    return o
def still(F):      # take the travel out, return it apart
    p0=F[0][1].copy(); path=[(f[1]-p0)[[0,2]] for f in F]; return [(f[0],np.array([0,f[1][1],0]),f[2]) for f in F],path
def pose(hips=(0,0,0),spine=(0,0,0),chest=(0,0,0),head=(0,0,0),aR=((-.5,-.9,0),(-.3,-.8,.5)),aL=((.5,-.9,0),(.3,-.8,.5)),lR=((-.05,-1,.1),(-.05,-1,-.1)),lL=((.05,-1,.1),(.05,-1,-.1)),fR=0,fL=0,y=.95,order='ZYX',off=None):
    """turns in degrees (x nods forward, y turns to his left, z tips to his right); limbs as directions, arms in the chest's space, legs in the hips' space; f = toe down"""
    E=lambda r:Ro.from_euler(order,[r[2],r[1],r[0]],degrees=True).as_matrix(); D={'hips':E(hips)}; D['spine']=D['hips']@E(spine); D['chest']=D['spine']@E(chest); D['head']=D['chest']@E(head); D['neck']=D['chest']@E([v*.5 for v in head])
    for s,a in(('R',aR),('L',aL)):
        U=arc(T['up'+s],a[0]); D['up'+s]=D['chest']@U; W=arc(U@np.array(T['up'+s],float),a[1]); D['fo'+s]=D['chest']@W@U; D['ha'+s]=D['fo'+s]
    for s,l,f in(('R',lR,fR),('L',lL,fL)):
        U=arc(T['th'+s],l[0]); D['th'+s]=D['hips']@U; W=arc(U@np.array([0,-1.,0]),l[1]); D['sh'+s]=D['hips']@W@U; D['ft'+s]=D['sh'+s]@Ro.from_euler('x',f,degrees=True).as_matrix()
    return (D,np.array([0,y,0.]),off)
def keys(K,n):     # K: (seconds, pose, ease) ; ease 'in' speeds up, 'out' slows down, else both
    o=[]
    for i in range(n):
        t=i/FPS; k=0
        while k<len(K)-2 and t>K[k+1][0]: k+=1
        a,b=K[k],K[k+1]; u=min(1,max(0,(t-a[0])/(b[0]-a[0]))); e=b[2] if len(b)>2 else ''; u=u*u if e=='in' else 1-(1-u)**2 if e=='out' else u if e=='lin' else u*u*(3-2*u); A=(a[1][0],a[1][1],a[1][2] or 0); B=(b[1][0],b[1][1],b[1][2] or 0); q=mix(A,B,u); o.append((q[0],q[1],q[2]))
    return o
def mirror(F):
    M=np.diag([-1.,1,1]); sw=lambda j:j[:-1]+{'R':'L','L':'R'}[j[-1]] if j[-1] in'RL' else j
    return [({j:M@f[0][sw(j)]@M for j in J},f[1]*[-1,1,1],f[2]) for f in F]

R_=loop(human('09_01',7,33),4); run,rp=still(R_); f9=human('09_01',7,33); RUN=float(np.linalg.norm((f9[22][1]-f9[0][1])[[0,2]])/(22/FPS))
f11=human('11_01',0,149); k=C['11_01']['K'].index('rFoot'); P=C['11_01']['P'][:,k]; v=np.diff(P,axis=0); q=90+int(np.argmax(np.linalg.norm(v[90:115],axis=1))); d=v[q-1]+v[q]; ang=-np.degrees(np.arctan2(d[0],d[2]))
shot,sp=still(human('11_01',72,136,ang)); HIT=(q-72)/FPS
ready0=human('140_06',104,214); fy=ready0[30][0]['hips']@np.array([0,0,1.]); ang2=-np.degrees(np.arctan2(fy[0],fy[2])); ready,_=still(loop(human('140_06',104,214,ang2),22)); ready=[(f[0],f[1],0) for f in ready]
idle0=human('140_06',26,62); fy=idle0[5][0]['hips']@np.array([0,0,1.]); idle,_=still(loop(human('140_06',26,62,-np.degrees(np.arctan2(fy[0],fy[2]))),8)); idle=[(f[0],f[1],0) for f in idle]
# keeper's dive to his left (+x): real crouch -> load -> push off the near leg -> long flight -> lands on his side, slides, props himself up
r0=ready[0]
load=pose((26,8,-20),(12,0,-4),(10,0,-4),(-34,0,12),((-.7,-.5,.55),(-.2,-.1,1)),((.8,-.45,.5),(.5,.1,1)),((-.45,-.8,.45),(.0,-.95,-.4)),((.30,-.62,.75),(.05,-.75,-.75)),-6,18,.60)
push=pose((14,12,-50),(4,0,-10),(0,0,-10),(-18,14,22),((-.25,.75,.65),(.25,.8,.55)),((.45,.85,.40),(.25,.95,.25)),((-.35,-.9,.10),(-.2,-.95,-.25)),((.10,-.95,.12),(.05,-.98,-.12)),55,45,.86)
fly=pose((4,16,-82),(-4,0,-6),(-6,0,-8),(-8,20,26),((-.05,.97,.32),(.25,.96,.18)),((.16,.98,.18),(.08,.99,.10)),((-.30,-.90,-.15),(-.12,-.75,-.65)),((.12,-.98,.10),(.06,-.95,-.32)),50,55,1.02)
fall=pose((2,14,-96),(-4,0,-2),(-6,0,-4),(-6,20,20),((-.05,.95,.35),(.25,.95,.22)),((.12,.98,.18),(.05,.99,.12)),((-.35,-.85,.35),(-.15,-.80,-.55)),((.10,-.95,.20),(.04,-.90,-.40)),45,50,.46)
lie=pose((6,18,-92),(0,0,8),(4,0,10),(-10,16,16),((-.25,.75,.60),(.45,.55,.70)),((.40,.80,.42),(.10,.90,.40)),((-.35,-.72,.60),(-.10,-.80,-.55)),((.10,-.88,.45),(.02,-.75,-.65)),35,40,.36)
prop=pose((8,24,-70),(4,0,18),(8,0,20),(4,30,14),((-.45,-.55,.70),(.25,-.45,.85)),((.85,-.45,.25),(.55,-.15,.80)),((-.35,-.55,.75),(-.05,-.85,-.52)),((.12,-.70,.70),(.0,-.60,-.80)),25,35,.38)
F0=lambda p,o:(p[0],p[1],o)
dive=keys([(0,F0(r0,0)),(.20,F0(load,0)),(.40,F0(push,0),'in'),(.62,F0(fly,-1),'out'),(.86,F0(fall,-1),'in'),(1.08,F0(lie,-1),'out'),(1.55,F0(lie,-1)),(2.2,F0(prop,-1)),(2.6,F0(prop,-1))],78)
dive=[(f[0],f[1],-1 if i>=13 else 0) for i,f in enumerate(dive)]
# slip on the ice: his feet run away under him, he lands on his seat
slipA=pose((-14,0,8),(10,0,0),(16,0,0),(-16,0,0),((-.95,.25,.2),(-.7,.6,.4)),((.95,.35,.1),(.6,.75,.3)),((-.15,-.75,.65),(-.1,-.98,.2)),((.35,-.9,.05),(.2,-.9,-.35)),-10,20,.78)
slipB=pose((-52,0,0),(24,0,0),(26,0,0),(6,0,0),((-.8,.45,-.4),(-.6,.7,.3)),((.8,.40,-.4),(.65,.7,.3)),((-.3,-.45,.85),(-.15,-.55,.82)),((.3,-.35,.9),(.15,-.70,.70)),-25,-20,.52)
slipC=pose((-24,0,0),(22,0,0),(20,0,0),(-22,0,0),((-.65,-.70,-.42),(-.35,-.90,.10)),((.65,-.70,-.42),(.35,-.90,.10)),((-.35,-.12,.95),(-.15,-.75,.62)),((.35,-.05,.95),(.15,-.62,.75)),-15,-15,.27)
slip=keys([(0,F0(r0,0)),(.22,F0(slipA,0)),(.46,F0(slipB,-1),'lin'),(.64,F0(slipC,-1),'in'),(.80,F0(slipC,-1)),(2.4,F0(slipC,-1))],72); slip=[(f[0],f[1],-1 if i>=8 else 0) for i,f in enumerate(slip)]
# Glass Pitch: coil, leap with a full turn, fist into the ground, look up
i0=idle[0]; tr=lambda p,a:({j:yaw(a)@p[0][j] for j in J},p[1],p[2])
coil=pose((22,-50,0),(10,-14,0),(12,-18,0),(-26,40,0),((-.75,-.45,-.45),(-.55,.15,.5)),((.55,-.6,.6),(-.2,-.2,.95)),((-.25,-.72,.65),(.0,-.85,-.55)),((.3,-.75,.55),(.05,-.85,-.55)),-5,-5,.62)
leap=pose((6,130,0),(-8,10,0),(-12,14,0),(6,0,0),((-.45,.88,-.1),(-.1,.98,.2)),((.9,-.1,.4),(.7,-.4,.6)),((-.15,-.80,.55),(-.05,-.5,-.85)),((.12,-.92,.35),(.05,-.8,-.6)),45,40,1.62)
over=pose((10,300,0),(-6,0,0),(-10,-14,0),(10,8,0),((-.40,.90,-.25),(-.25,.95,.0)),((.7,-.3,.65),(.3,-.1,.95)),((-.2,-.70,.68),(-.05,-.7,-.7)),((.2,-.6,.78),(.05,-.95,-.25)),30,10,1.34)
slam=pose((16,372,0),(18,4,0),(22,8,0),(-44,-6,0),((-.10,-.62,.78),(.06,-.52,.85)),((.80,.35,-.45),(.55,.65,-.50)),((-.30,-.92,-.18),(-.12,-.22,-.97)),((.30,-.22,.93),(.06,-.97,-.24)),50,0,.50)
rise=pose((14,360,0),(6,0,0),(6,0,0),(-14,0,0),((-.55,-.8,.2),(-.3,-.75,.6)),((.55,-.8,.2),(.3,-.75,.6)),((-.15,-.88,.42),(-.05,-.90,-.42)),((.15,-.88,.42),(.05,-.90,-.42)),0,0,.84)
power=keys([(0,F0(i0,0)),(.24,F0(coil,0)),(.44,F0(leap,-1),'out'),(.60,F0(over,-1),'lin'),(.76,F0(slam,0),'in'),(1.14,F0(slam,0)),(1.42,F0(rise,0)),(1.50,F0(tr(i0,0),0))],46); power=[(f[0],f[1],-1 if 9<=i<=21 else 0) for i,f in enumerate(power)]
# goal: he drops into a knee slide with open arms
kn0=pose((-6,0,0),(-4,0,0),(-6,0,0),(-10,0,0),((-.75,-.55,.3),(-.6,.1,.8)),((.75,-.55,.3),(.6,.1,.8)),((-.15,-.85,.5),(-.05,-.5,-.86)),((.15,-.85,.5),(.05,-.5,-.86)),30,30,.72)
kn1=pose((-22,0,0),(-8,0,0),(-12,0,0),(-14,0,0),((-.86,.42,.2),(-.70,.70,.15)),((.86,.42,.2),(.70,.70,.15)),((-.30,-.80,.52),(-.10,.05,-1)),((.30,-.80,.52),(.10,.05,-1)),60,60,.60)
kn2=pose((-16,0,0),(-4,0,0),(-8,0,0),(-20,0,0),((-.75,.64,.1),(-.35,.92,.15)),((.75,.64,.1),(.35,.92,.15)),((-.30,-.82,.48),(-.10,.05,-1)),((.30,-.82,.48),(.10,.05,-1)),60,60,.60)
slide=keys([(0,F0(run[4],0)),(.22,F0(kn0,-1)),(.40,F0(kn1,-1),'out'),(1.0,F0(kn1,-1)),(1.35,F0(kn2,-1)),(1.7,F0(kn1,-1)),(2.05,F0(kn2,-1)),(2.4,F0(kn1,-1)),(3.2,F0(kn1,-1))],96); slide=[(f[0],f[1],-1 if i>2 else 0) for i,f in enumerate(slide)]
CL=dict(Idle=(idle,None),Run=(run,None),Shot=(shot,sp),Ready=(ready,None),Dive_L=(dive,None),Dive_R=(mirror(dive),None),Slip=(slip,None),Power=(power,None),Slide=(slide,None))

def hero(h,ab=0):
    b=open(f'{GAME}/{h}/{h}_game.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); B=b[28+n:]; N=g['nodes']; ID={x.get('name'):i for i,x in enumerate(N)}; up={c:i for i,x in enumerate(N) for c in x.get('children',[])}
    def G(i):
        x=N[i]; R=Ro.from_quat(x.get('rotation',[0,0,0,1])).as_matrix(); t=np.array(x.get('translation',[0,0,0]),float)
        if i in up: Rp,tp=G(up[i]); return Rp@R,tp+Rp@t
        return R,t
    W={j:G(ID[b_]) for j,b_ in BONE.items()}; root=G(ID['root'])[0]
    acc=lambda a:(lambda A,V:np.frombuffer(B,{5126:'f4',5121:'u1',5123:'u2'}[A['componentType']],A['count']*{'VEC3':3,'VEC4':4,'SCALAR':1}[A['type']],V.get('byteOffset',0)+A.get('byteOffset',0)).reshape(A['count'],-1))(g['accessors'][a],g['bufferViews'][g['accessors'][a]['bufferView']])
    m=[m for m in g['meshes'] if m['name'].lower().endswith('_body')][0]['primitives'][0]['attributes']; V=acc(m['POSITION']).astype(float); JT=acc(m['JOINTS_0']); WT=acc(m['WEIGHTS_0']).astype(float); WT/=WT.sum(1,keepdims=True); sk=g['skins'][0]['joints']; top=np.array(sk)[JT[np.arange(len(V)),WT.argmax(1)]]
    if h=='ice' or h=='stone': pass
    cloud={}      # a few outside points of every part, to keep it out of the ground
    for j,b_ in BONE.items():
        p=V[top==ID[b_]]
        if len(p): 
            dirs=Ro.random(40,random_state=1).as_matrix()[:,0]; I=np.unique((p@dirs.T).argmax(0)); cloud[j]=(p[I]-W[j][1])@W[j][0]
    th=lambda s:np.linalg.norm(W['sh'+s][1]-W['th'+s][1]); end={}
    for s in'RL': kn=W['sh'+s]; end[s]=kn[0].T@(W['ft'+s][1]-kn[1])
    leg=th('L')+np.linalg.norm(end['L']); d0={}
    for s in'RL':
        d0['up'+s]=W['fo'+s][1]-W['up'+s][1]; d0['fo'+s]=W['ha'+s][1]-W['fo'+s][1]; d0['ha'+s]=d0['fo'+s]; d0['th'+s]=W['sh'+s][1]-W['th'+s][1]; d0['sh'+s]=W['ft'+s][1]-W['sh'+s][1]
    al={j:(arc(d0[j],T[j]) if j in d0 else np.eye(3)) for j in J}; rel={j:(W[PAR[j]][0].T@(W[j][1]-W[PAR[j]][1]) if PAR[j] else None) for j in J}
    sh={s:G(ID['shoulder_'+s]) for s in'RL'}; clips={}; hy=W['hips'][1][1]; hipJ=(W['thL'][1][1]-hy)
    for name,(F,path) in CL.items():
        Q={b_:[] for b_ in [*BONE.values(),'shoulder_R','shoulder_L']}; PH=[];PF={'R':[],'L':[]}
        for D,p,air in F:
            g_={}
            for j in J:
                Dj=D[j]
                if j[:2] in('up','fo','ha') and ab:          # wide bodies: arms a little further out
                    cz=D['chest']@np.array([0,0,1.]); Dj=Ro.from_rotvec(np.radians(ab if j[-1]=='L' else -ab)*cz*max(0,1-abs((Dj@np.array(T[j],float))@(D['chest']@[0,1.,0])) if False else 1)).as_matrix()@Dj
                g_[j]=Dj@al[j]@W[j][0]
            pos={'hips':np.array([0,p[1]*leg-hipJ,0])}
            for j in J[1:]:
                if j[:2]=='ft': s=j[-1]; pos[j]=pos['sh'+s]+g_['sh'+s]@end[s]
                else: pos[j]=pos[PAR[j]]+g_[PAR[j]]@rel[j]
            low=min(((c@g_[j].T)[:,1]+pos[j][1]).min() for j,c in cloud.items()); lf=min(((cloud[j]@g_[j].T)[:,1]+pos[j][1]).min() for j in('ftR','ftL'))
            dy=(-lf+air*leg) if air>=0 else max(0,-low)          # on his feet: boots exactly on the ground; otherwise only keep him above it
            for j in pos: pos[j]=pos[j]+[0,dy,0]
            loc={j:(g_[PAR[j]].T@g_[j] if PAR[j] and j[:2]!='ft' else root.T@g_[j]) for j in J}
            for j in J: Q[BONE[j]].append(Ro.from_matrix(loc[j]).as_quat())
            for s in'RL':
                r=W['chest'][0].T@W['up'+s][0]; dl=Ro.from_matrix(r.T@loc['up'+s]).as_rotvec()*.42; Q['shoulder_'+s].append(Ro.from_matrix(W['chest'][0].T@sh[s][0]@Ro.from_rotvec(dl).as_matrix()).as_quat())
            PH.append(root.T@pos['hips']); [PF[s].append(root.T@pos['ft'+s]) for s in'RL']
        for q in Q.values():
            for i in range(1,len(q)):
                if q[i]@q[i-1]<0: q[i]=-q[i]
        r=lambda a:np.round(np.array(a).ravel(),4).tolist(); clips[name]=dict(n=len(F),q={k:r(v) for k,v in Q.items()},p=dict(hips=r(PH),foot_R=r(PF['R']),foot_L=r(PF['L'])),path=r(np.array(path)*leg) if path else None)
    print(h,'leg',round(leg,2),'height',round(V[:,1].max(),2),'run speed',round(RUN*leg,2),'hit',round(HIT,3)); return dict(clips=clips,run=RUN*leg,hit=HIT,height=float(V[:,1].max()),leg=leg)
json.dump(dict(fps=FPS,ice=hero('ice',6),stone=hero('stone',14)),open(sys.argv[3],'w'),separators=(',',':')); print('shot turn',round(ang),'hit frame',q)
