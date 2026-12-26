"""acting.py <work dir> <hero>[,hero] : hand-made moves with weight and real ground contact (user, 2026-12-26: "believable movement"). Writes Tackle, Fall and the landing and getting up of Dive_L / Dive_R into hb/<hero>_web.npz.
Run after mocap.py, then rebuild the match file. CMU has no goalkeeper dive and no slide tackle, so nobody else's data is in here.
A move = keys {time: {bone: (x, y, z) degrees}}. x + leans or swings back, x - forward (legs, arms); L is mirrored from R when a key says so. Between keys the turns flow, they never stop dead.
The height is not written by hand: in every picture the lowest point of the drawn body is put on the grass ('air' lifts it). Length and end of every move stay as they were, the rules count on them."""
import sys,json,os,shutil,numpy as np
S=sys.argv[1]; R_=np.radians
def qx(a,b):
    ax,ay,az,aw=np.moveaxis(a,-1,0); bx,by,bz,bw=np.moveaxis(b,-1,0); return np.stack([aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz],-1)
def eu(x,y,z): # like three.js 'YXZ'
    x,y,z=[R_(np.asarray(v,float))/2 for v in(x,y,z)]; o=np.zeros_like(x); return qx(qx(np.stack([o,np.sin(y),o,np.cos(y)],-1),np.stack([np.sin(x),o,o,np.cos(x)],-1)),np.stack([o,o,np.sin(z),np.cos(z)],-1))
def rot(q,v): t=2*np.cross(q[...,:3],v); return v+q[...,3:]*t+np.cross(q[...,:3],t)
def flow(T,Y,t): # monotone cubic through the keys: no overshoot, no hard stop in the middle
    T=np.array(T,float); Y=np.array(Y,float); h=np.diff(T); d=np.diff(Y)/h; m=np.zeros(len(T))
    for i in range(1,len(T)-1):
        if d[i-1]*d[i]>0: w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    i=np.clip(np.searchsorted(T,t,'right')-1,0,len(h)-1); u=np.clip((t-T[i])/h[i],0,1); return (2*u**3-3*u**2+1)*Y[i]+(u**3-2*u**2+u)*h[i]*m[i]+(3*u**2-2*u**3)*Y[i+1]+(u**3-u**2)*h[i]*m[i+1]
class Hero:
    def __init__(s,k):
        s.f=f'{S}/hb/{k}_web.npz'; keep=f'{S}/hb/{k}_before_acting.npz'
        if not os.path.exists(keep): shutil.copy(s.f,keep)
        s.z=dict(np.load(keep)); s.m=json.loads(str(s.z['meta'])); s.n=s.m['names']; s.i={n:i for i,n in enumerate(s.n)}; s.J=s.z['J'].astype(float); s.par=s.m['par']
        g=np.random.default_rng(1).permutation(len(s.z['V']))[:5000]; low=np.concatenate([np.argsort(s.z['V'][:,2])[:300],g]); s.V=s.z['V'][low].astype(float); s.W=s.z['W'][low]/np.maximum(s.z['W'][low].sum(1,keepdims=True),1); s.I=s.z['I'][low]
    def world(s,q):
        G=np.zeros_like(q); P=np.zeros(q.shape[:2]+(3,))
        for j,a in enumerate(s.par):
            if a<0: G[:,j]=q[:,j]; P[:,j]=s.J[j]
            else: G[:,j]=qx(G[:,a],q[:,j]); P[:,j]=P[:,a]+rot(G[:,a],np.broadcast_to(s.J[j]-s.J[a],(len(q),3)))
        return G,P
    def low(s,q): # lowest drawn point of every picture, root at 0
        G,P=s.world(q); o=np.zeros(len(q))
        for f in range(len(q)):
            v=0
            for c in range(s.I.shape[1]): j=s.I[:,c]; v=v+s.W[:,c:c+1]*(rot(G[f][j],s.V-s.J[j])+P[f][j])
            o[f]=v[:,2].min()
        return o
    def old(s,m): q=s.z['q_'+m].astype(float); q=q.reshape(-1,len(s.n),4); return q/np.linalg.norm(q,axis=-1,keepdims=True),s.z['p_'+m].astype(float)
    def play(s,keys,n,fps=30):
        t=np.arange(n)/fps; T=sorted(keys); q=np.zeros((n,len(s.n),4)); q[...,3]=1; B={b for k in keys.values() for b in k if b in s.i}
        base=s.old('Stand')[0][0]
        for j,b in enumerate(s.n): q[:,j]=base[j] if b.startswith(('Finger','Thumb','hand')) else q[:,j]
        for b in B:
            last=(0,0,0); Y=[]
            for k in T: last=keys[k].get(b,last); Y.append(last)
            q[:,s.i[b]]=eu(*[flow(T,[y[c] for y in Y],t) for c in range(3)])
        air=flow(T,[keys[k].get('air',0) for k in T],t); p=np.zeros((n,3)); p[:,2]=air*3.704-s.low(q); k=np.array([1,2,1])/4; e=np.r_[p[:1,2],p[:,2],p[-1:,2]]; p[:,2]=np.maximum(p[:,2],np.convolve(e,k,'valid')); return q,p
    def join(s,a,b,at,w): # flows from move a into b around picture `at`
        (qa,pa),(qb,pb)=a,b; n=len(qa); u=np.clip((np.arange(n)-at+w/2)/w,0,1); u=u*u*(3-2*u); d=(qa*qb).sum(-1,keepdims=True); q=qa*(1-u[:,None,None])+np.where(d<0,-qb,qb)*u[:,None,None]; q/=np.linalg.norm(q,axis=-1,keepdims=True); return q,pa*(1-u[:,None])+pb*u[:,None]
    def put(s,m,q,p): s.z['q_'+m]=np.round(q*32767).astype('i2'); s.z['p_'+m]=p.astype('f4')
    def save(s): np.savez(s.f,**s.z)
def mir(k): # the same move to the other side
    o={}
    for b,v in k.items():
        if isinstance(v,(int,float)): o[b]=v; continue
        c=b[:-1]+{'L':'R','R':'L'}[b[-1]] if b[-2:] in('_L','_R') else b; o[c]=(v[0],-v[1],-v[2])
    return o
RUN=dict(hips=(8,0,0),spine=(6,0,0),chest=(4,0,0),head=(-8,0,0),upper_L=(45,28,0),upper_R=(-40,-28,0),fore_L=(-70,0,0),fore_R=(-75,0,0),thigh_L=(-48,0,0),shin_L=(35,0,0),foot_L=(0,0,0),thigh_R=(22,0,0),shin_R=(40,0,0),foot_R=(18,0,0))
UP=dict(hips=(6,0,0),spine=(5,0,0),chest=(3,0,0),neck=(0,0,0),head=(-6,0,0),upper_L=(10,28,0),upper_R=(-10,-28,0),fore_L=(-45,0,0),fore_R=(-45,0,0),thigh_L=(-22,4,0),shin_L=(30,0,0),foot_L=(-10,0,0),thigh_R=(-6,-4,0),shin_R=(22,0,0),foot_R=(-14,0,0))
# ---- slide tackle: he sits down into it, one leg folded under him, the other reaches with the sole, one hand on the grass; then he comes up over the folded leg
TACKLE={0:RUN,
 .10:dict(hips=(-14,0,0),spine=(12,0,0),chest=(8,0,10),head=(-6,0,0),upper_L=(38,4,0),fore_L=(-30,0,0),upper_R=(-35,-6,0),fore_R=(-40,0,0),thigh_L=(-62,10,0),shin_L=(92,0,0),foot_L=(20,0,0),thigh_R=(-52,0,0),shin_R=(34,0,0),foot_R=(-10,0,0)),
 .19:dict(hips=(-56,8,0),spine=(18,-4,0),chest=(18,-2,14),head=(16,-2,-8),upper_L=(58,2,0),fore_L=(-10,0,0),upper_R=(-46,22,0),fore_R=(-26,0,0),thigh_L=(-52,26,0),shin_L=(76,0,0),foot_L=(-6,0,0),thigh_R=(-30,-4,0),shin_R=(8,0,0),foot_R=(-14,0,0)),
 .34:dict(hips=(-68,12,0),spine=(22,-5,0),chest=(22,-4,18),head=(22,-3,-10),upper_L=(66,-4,0),fore_L=(-6,0,0),upper_R=(-62,34,0),fore_R=(-18,0,0),thigh_L=(-46,30,0),shin_L=(88,0,0),foot_L=(-10,0,0),thigh_R=(-24,-5,0),shin_R=(3,0,0),foot_R=(-26,0,0)),
 .50:dict(hips=(-54,12,0),spine=(28,-5,0),chest=(26,-4,8),head=(12,-3,-4),upper_L=(60,-2,0),fore_L=(-16,0,0),upper_R=(-54,18,0),fore_R=(-32,0,0),thigh_L=(-64,24,0),shin_L=(104,0,0),foot_L=(4,0,0),thigh_R=(-36,-4,0),shin_R=(16,0,0),foot_R=(-14,0,0)),
 .70:dict(hips=(8,10,0),spine=(22,-3,0),chest=(14,-3,0),head=(-16,-3,0),upper_L=(30,14,0),fore_L=(-34,0,0),upper_R=(-46,-10,0),fore_R=(-60,0,0),thigh_L=(-22,18,0),shin_L=(104,0,0),foot_L=(30,0,0),thigh_R=(-92,-4,0),shin_R=(84,0,0),foot_R=(0,0,0)),
 .88:dict(hips=(20,3,0),spine=(12,0,0),chest=(6,0,0),head=(-18,0,0),upper_L=(-30,24,0),fore_L=(-62,0,0),upper_R=(30,-24,0),fore_R=(-60,0,0),thigh_L=(-34,6,0),shin_L=(70,0,0),foot_L=(6,0,0),thigh_R=(-44,0,0),shin_R=(48,0,0),foot_R=(-8,0,0)),
 1.10:UP}
# ---- fall: the foot stays behind, arms go out, knees and hands meet the grass, he slides on the chest, pushes up, one knee, stands
FALL={0:RUN,
 .12:dict(hips=(24,0,0),spine=(12,0,0),chest=(6,0,0),head=(-20,0,0),upper_L=(-50,-10,0),fore_L=(-30,0,0),upper_R=(-62,10,0),fore_R=(-30,0,0),thigh_L=(-34,0,0),shin_L=(62,0,0),foot_L=(20,0,0),thigh_R=(28,0,0),shin_R=(58,0,0),foot_R=(34,0,0)),
 .28:dict(hips=(58,5,0),spine=(8,0,0),chest=(-6,0,0),head=(-38,0,8),upper_L=(-112,-14,0),fore_L=(-20,0,0),upper_R=(-120,16,0),fore_R=(-24,0,0),thigh_L=(-10,5,0),shin_L=(62,0,0),foot_L=(36,0,0),thigh_R=(14,-5,0),shin_R=(44,0,0),foot_R=(38,0,0),air=.03),
 .42:dict(hips=(84,7,0),spine=(-6,0,0),chest=(-12,0,0),head=(-44,0,14),upper_L=(-138,-10,0),fore_L=(-34,0,0),upper_R=(-146,12,0),fore_R=(-30,0,0),thigh_L=(6,8,0),shin_L=(58,0,0),foot_L=(36,0,0),thigh_R=(10,-8,0),shin_R=(74,0,0),foot_R=(38,0,0)),
 .62:dict(hips=(88,5,0),spine=(-8,0,0),chest=(-8,0,0),head=(-34,0,26),upper_L=(-130,-14,0),fore_L=(-52,0,0),upper_R=(-134,16,0),fore_R=(-48,0,0),thigh_L=(4,12,0),shin_L=(22,0,0),foot_L=(34,0,0),thigh_R=(4,-12,0),shin_R=(30,0,0),foot_R=(34,0,0)),
 .84:dict(hips=(84,3,0),spine=(-10,0,0),chest=(-12,0,0),head=(-30,0,8),upper_L=(-70,-8,0),fore_L=(-78,0,0),upper_R=(-72,8,0),fore_R=(-78,0,0),thigh_L=(-14,14,0),shin_L=(38,0,0),foot_L=(28,0,0),thigh_R=(4,-10,0),shin_R=(20,0,0),foot_R=(30,0,0)),
 1.10:dict(hips=(60,0,0),spine=(4,0,0),chest=(0,0,0),head=(-34,0,0),upper_L=(-62,2,0),fore_L=(-14,0,0),upper_R=(-64,-2,0),fore_R=(-14,0,0),thigh_L=(-108,12,0),shin_L=(118,0,0),foot_L=(-6,0,0),thigh_R=(-30,-6,0),shin_R=(76,0,0),foot_R=(34,0,0)),
 1.36:dict(hips=(28,0,0),spine=(14,0,0),chest=(8,0,0),head=(-24,0,0),upper_L=(-34,16,0),fore_L=(-52,0,0),upper_R=(-8,-20,0),fore_R=(-34,0,0),thigh_L=(-86,8,0),shin_L=(92,0,0),foot_L=(-8,0,0),thigh_R=(-6,-4,0),shin_R=(84,0,0),foot_R=(30,0,0)),
 1.58:dict(hips=(16,0,0),spine=(10,0,0),chest=(5,0,0),head=(-14,0,0),upper_L=(-6,24,0),fore_L=(-50,0,0),upper_R=(-2,-24,0),fore_R=(-46,0,0),thigh_L=(-46,5,0),shin_L=(56,0,0),foot_L=(-8,0,0),thigh_R=(-20,-4,0),shin_R=(54,0,0),foot_R=(6,0,0)),
 1.82:UP}
# ---- after the dive: legs come down, he pulls the knees in, elbow, knee, up into the ready stance. The flight before it is the old one, the saves count on it
GETUP={0:dict(hips=(4,84,0),spine=(4,0,0),chest=(4,0,0),head=(0,-12,0),upper_L=(-150,-20,0),fore_L=(-20,0,0),upper_R=(-140,30,0),fore_R=(-30,0,0),thigh_L=(-6,0,0),shin_L=(18,0,0),foot_L=(16,0,0),thigh_R=(-10,8,0),shin_R=(14,0,0),foot_R=(16,0,0)),
 1.02:dict(hips=(4,86,0),spine=(4,0,0),chest=(4,0,0),head=(0,-12,0),upper_L=(-150,-20,0),fore_L=(-20,0,0),upper_R=(-128,24,0),fore_R=(-46,0,0),thigh_L=(-10,0,0),shin_L=(26,0,0),foot_L=(16,0,0),thigh_R=(-24,4,0),shin_R=(34,0,0),foot_R=(14,0,0)),
 1.32:dict(hips=(18,78,0),spine=(14,-6,0),chest=(12,-10,0),head=(-8,-26,0),upper_L=(-84,-10,0),fore_L=(-88,0,0),upper_R=(-84,10,0),fore_R=(-60,0,0),thigh_L=(-58,4,0),shin_L=(84,0,0),foot_L=(8,0,0),thigh_R=(-74,-4,0),shin_R=(88,0,0),foot_R=(6,0,0)),
 1.62:dict(hips=(42,40,0),spine=(12,-12,0),chest=(8,-14,0),head=(-30,-10,0),upper_L=(-64,2,0),fore_L=(-16,0,0),upper_R=(-46,-6,0),fore_R=(-50,0,0),thigh_L=(-48,10,0),shin_L=(108,0,0),foot_L=(24,0,0),thigh_R=(-104,-14,0),shin_R=(104,0,0),foot_R=(-4,0,0)),
 1.90:dict(hips=(30,10,0),spine=(14,-3,0),chest=(8,-3,0),head=(-28,0,0),upper_L=(-30,14,0),fore_L=(-52,0,0),upper_R=(-30,-16,0),fore_R=(-52,0,0),thigh_L=(-52,10,0),shin_L=(82,0,0),foot_L=(4,0,0),thigh_R=(-70,-10,0),shin_R=(74,0,0),foot_R=(-6,0,0)),
 2.7:dict(hips=(14,0,0),spine=(8,0,0),chest=(4,0,0),head=(-16,0,0),upper_L=(-26,20,0),fore_L=(-50,0,0),upper_R=(-26,-20,0),fore_R=(-50,0,0),thigh_L=(-34,8,0),shin_L=(44,0,0),foot_L=(-10,0,0),thigh_R=(-34,-8,0),shin_R=(44,0,0),foot_R=(-10,0,0))}
def dive(h,m,K,a=27,b=64):
    q0,p0=h.old(m); n=len(q0); G,P=h.world(q0); H=h.i['hips']; q0=q0.copy(); q0[:,H]=G[:,H]; q0[:,0]=[0,0,0,1]; p0=p0+P[:,H]-h.J[H] # the turn sits in the hips now, the drawn pose is the same
    q1,p1=h.play(K,n); u=np.clip((np.arange(n)-a)/(b-a),0,1)[:,None]; u=u*u*(3-2*u); p1[:,:2]=p0[a,:2]*(1-u)+p0[-1,:2]*u; q,p=h.join((q0,p0),(q1,p1),a+5,11); q,p=h.join((q,p),(q0,p0),b+5,12); l=-h.low(q); w=np.clip((np.arange(n)-a-4)/8,0,1); p[:,2]=np.where(w>0,p[:,2]*(1-w)+l*w,p[:,2]); return q,p
# ---- goal: a real leap with the fist thrown up, lands soft in the knees, second fist. First and last key are the same, it loops
LAND=dict(hips=(14,0,0),spine=(12,0,0),chest=(8,0,0),head=(-20,0,0),upper_R=(-36,-14,0),fore_R=(-112,0,0),upper_L=(-20,20,0),fore_L=(-100,0,0),thigh_L=(-52,8,0),shin_L=(78,0,0),foot_L=(-20,0,0),thigh_R=(-52,-8,0),shin_R=(78,0,0),foot_R=(-20,0,0))
CHEER={0:LAND,
 .24:dict(hips=(-6,8,0),spine=(-6,4,0),chest=(-8,4,0),head=(-10,0,0),upper_R=(-172,-6,0),fore_R=(-14,0,0),upper_L=(24,28,0),fore_L=(-84,0,0),thigh_L=(-6,6,0),shin_L=(34,0,0),foot_L=(30,0,0),thigh_R=(-46,-4,0),shin_R=(88,0,0),foot_R=(24,0,0),air=.26),
 .42:dict(hips=(-6,8,0),spine=(-8,4,0),chest=(-10,4,0),head=(-12,0,0),upper_R=(-176,-6,0),fore_R=(-8,0,0),upper_L=(28,30,0),fore_L=(-88,0,0),thigh_L=(-4,6,0),shin_L=(48,0,0),foot_L=(32,0,0),thigh_R=(-34,-4,0),shin_R=(86,0,0),foot_R=(28,0,0),air=.34),
 .74:dict(LAND,air=0),
 1.0:dict(hips=(0,-10,0),spine=(-4,-6,0),chest=(-6,-6,0),head=(-8,6,0),upper_R=(-146,-24,0),fore_R=(-58,0,0),upper_L=(-150,24,0),fore_L=(-54,0,0),thigh_L=(-14,8,0),shin_L=(22,0,0),foot_L=(-8,0,0),thigh_R=(-14,-8,0),shin_R=(22,0,0),foot_R=(-8,0,0)),
 1.22:dict(hips=(6,-4,0),spine=(2,-2,0),chest=(0,-2,0),head=(-12,2,0),upper_R=(-112,-22,0),fore_R=(-104,0,0),upper_L=(-112,22,0),fore_L=(-100,0,0),thigh_L=(-26,8,0),shin_L=(40,0,0),foot_L=(-12,0,0),thigh_R=(-26,-8,0),shin_R=(40,0,0),foot_R=(-12,0,0)),
 'end':LAND}
# ---- goal against: hands on the knees, breathes, shakes the head, slowly. Loops too
S0=dict(hips=(22,0,0),spine=(18,0,0),chest=(14,0,0),neck=(8,0,0),head=(10,0,0),upper_L=(-40,10,0),fore_L=(-22,0,0),upper_R=(-40,-10,0),fore_R=(-22,0,0),thigh_L=(-42,8,0),shin_L=(38,0,0),foot_L=(-18,0,0),thigh_R=(-42,-8,0),shin_R=(38,0,0),foot_R=(-18,0,0))
GRIEF={0:S0,.8:dict(S0,spine=(14,0,0),chest=(10,0,0),head=(6,14,0)),1.6:dict(S0,spine=(19,0,0),chest=(15,0,0),head=(12,-14,0)),2.4:dict(S0,spine=(15,0,0),chest=(11,0,0),head=(8,6,0)),'end':S0}
def loop(h,m,K): n=len(h.old(m)[0]); K={(n/30 if t=='end' else t):v for t,v in K.items()}; return h.play(K,n)
if __name__=='__main__':
    for k in sys.argv[2].split(','):
        h=Hero(k)
        for m,K in(('Tackle',TACKLE),('Fall',FALL)): n=len(h.old(m)[0]); q,p=h.play(K,n); h.put(m,q,p)
        h.put('Dive_L',*dive(h,'Dive_L',GETUP)); h.put('Dive_R',*dive(h,'Dive_R',{t:mir(v) for t,v in GETUP.items()}))
        h.put('Celebrate',*loop(h,'Celebrate',CHEER)); h.put('Sad',*loop(h,'Sad',GRIEF)); h.save(); print(k,'ok',end=' ',flush=True)
    print()
