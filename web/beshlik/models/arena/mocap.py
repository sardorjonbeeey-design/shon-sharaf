"""mocap.py <work dir> <hero>[,hero] : real recorded running, kicking and stopping for a hero (data: CMU Motion Capture Database, mocap.cs.cmu.edu, see MOCAP.md).
The recorded turn of every bone is laid on the hero's own skeleton, so his body and size stay. Writes Run, Jog, Shot, Pass, Stop into hb/<hero>_web.npz; the handmade ones are kept as hb/<hero>_hand.npz."""
import sys,json,os,shutil,numpy as np
from mocap_read import sample,qm,rot,inv
S=sys.argv[1]; SK=os.path.dirname(os.path.abspath(__file__))+'/mocap/'
MAP=dict(hips='root',spine='upperback',chest='thorax',neck='lowerneck',head='head',**{f'{a}_{b}':f'{b.lower()}{c}' for b in 'LR' for a,c in dict(sho='clavicle',upper='humerus',fore='radius',hand='hand',thigh='femur',shin='tibia',foot='foot').items()})
NEXT={'upper':'fore','fore':'hand','thigh':'shin','shin':'foot'}; SRC={'upper':('humerus','radius'),'fore':('radius','wrist'),'thigh':('femur','tibia'),'shin':('tibia','foot')}
WIDE=dict(stone=24,tree=20,iron=17); unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def between(a,b): a,b=unit(a),unit(b); q=np.r_[np.cross(a,b),1+a@b]; return q/np.linalg.norm(q)
def axis(v,a): return np.r_[np.array(v,float)*np.sin(a/2),np.cos(a/2)]
def slerp(a,b,u):
    d=(a*b).sum(-1,keepdims=True); b=np.where(d<0,-b,b); q=a*(1-u)+b*u; return unit(q)
Y2Z=axis([1,0,0],np.pi/2) # y up, facing z  ->  z up, facing -y
def world(f,fps=30):
    W,R,t=sample(SK+f+'.glb',fps); c=lambda q:qm(qm(Y2Z,q),inv(Y2Z)); return {k:(c(q),rot(np.broadcast_to(Y2Z,q.shape),p)) for k,(q,p) in W.items()},{k:(c(q)[0],rot(Y2Z[None],p)[0]) for k,(q,p) in R.items()}
def turned(W,yaw): z=axis([0,0,1],yaw); return {k:(qm(np.broadcast_to(z,q.shape),q),rot(np.broadcast_to(z,q.shape),p)) for k,(q,p) in W.items()}
def cut(W,a,b): return {k:(q[a:b],p[a:b]) for k,(q,p) in W.items()}
class Hero:
    def __init__(s,k):
        s.k=k; s.f=f'{S}/hb/{k}_web.npz'; keep=f'{S}/hb/{k}_hand.npz'
        if not os.path.exists(keep): shutil.copy(s.f,keep)
        s.z=dict(np.load(keep)); s.m=json.loads(str(s.z['meta'])); s.n=s.m['names']; s.i={n:i for i,n in enumerate(s.n)}; s.J=s.z['J'].astype(float)
        J,i=s.J,s.i; s.leg=np.linalg.norm(J[i['thigh_L']]-J[i['shin_L']])+J[i['shin_L']][2]; W,I=s.z['W'],s.z['I']; s.sole={}
        for b in 'LR':
            v=s.z['V'][((W*(I==i['foot_'+b])).sum(1)>127)]; s.sole[b]=v[v[:,2]<np.percentile(v[:,2],25)][::7]; q=v[v[:,1]<np.percentile(v[:,1],8)]; s.sole['t'+b]=q.mean(0)
    def lay(s,W,R,swing=1.):
        """recorded world turns -> the hero's own local turns and hip travel"""
        N=len(W['root'][0]); L=(R['lfemur'][1][2]-R['ltoes'][1][2]); r=s.leg/L; q=np.zeros((N,len(s.n),4)); q[...,3]=1; G={}; base=s.z['q_Run'][0]/32767.
        for j,n in enumerate(s.n):
            pa=s.m['par'][j]
            if n in MAP:
                w,R0=W[MAP[n]][0],R[MAP[n]][0]; D=qm(w,np.broadcast_to(inv(R0),w.shape)); b=n.split('_')[0]; sd=n[-1]
                if b in NEXT or b=='hand':
                    e='fore' if b=='hand' else b; a=s.J[s.i[NEXT[e]+'_'+sd]]-s.J[s.i[e+'_'+sd]]; x=[R[sd.lower()+c][1] for c in SRC[e]]; D=qm(D,np.broadcast_to(between(a,x[1]-x[0]),D.shape))
                if b in('upper','fore','hand'): D=qm(qm(np.broadcast_to(np.eye(4)[3],D.shape),qm(G['chest'],np.broadcast_to(axis([0,-1 if sd=='L' else 1,0],np.radians(WIDE.get(s.k,9))),D.shape))),qm(inv(G['chest']),D))
                G[n]=D
            else: G[n]=qm(G[s.n[pa]],np.broadcast_to(base[j]/np.linalg.norm(base[j]),(N,4))) if pa>=0 else np.tile([0,0,0,1.],(N,1))
            q[:,j]=unit(qm(inv(G[s.n[pa]]),G[n]) if pa>=0 else G[n])
        if swing!=1: # short legs: the same recorded step, a little wider
            for n in('thigh_L','thigh_R','upper_L','upper_R','shin_L','shin_R'):
                a=q[:,s.i[n]]; a=np.where((a*a[:1]).sum(1,keepdims=True)<0,-a,a); c=unit(a.mean(0)); d=qm(np.broadcast_to(inv(c),a.shape),a); d=np.where(d[:,3:]<0,-d,d); w=np.arccos(np.clip(d[:,3:],-1,1)); g=swing if n[0]!='s' else 1+(swing-1)*.6; d=np.concatenate([d[:,:3]/np.maximum(np.sin(w),1e-6)*np.sin(w*g),np.cos(w*g)],1); q[:,s.i[n]]=qm(np.broadcast_to(c,a.shape),d)
        p=W['root'][1]*r; p=p-p[0]*[1,1,0]; low=np.min([W[a+b][1][:,2] for a in 'lr' for b in('toes','toes_end','foot')],0); fl=np.percentile(low,4); air=np.maximum(0,low-fl)*r; air[air<.02*r]=0
        P=s.pos(q); g=np.min([np.min(P['foot_'+b][:,None,2]+rot(P['q'+b][:,None],(s.sole[b]-s.J[s.i['foot_'+b]])[None])[...,2],1) for b in 'LR'],0); p[:,2]=air-g; k=np.array([.25,.5,.25]); p[1:-1,2]=np.convolve(p[:,2],k,'valid'); return q,p
    def pos(s,q):
        G,P={},{}
        for j,n in enumerate(s.n):
            a=s.m['par'][j]
            if a<0: G[j],P[j]=q[:,j],np.tile(s.J[j],(len(q),1))
            else: G[j]=qm(G[a],q[:,j]); P[j]=P[a]+rot(G[a],np.broadcast_to(s.J[j]-s.J[a],P[a].shape))
        return {**{n:P[j] for j,n in enumerate(s.n)},'qL':G[s.i['foot_L']],'qR':G[s.i['foot_R']]}
    def put(s,name,q,p,**kw): s.z['q_'+name]=np.round(q*32767).astype('i2'); s.z['p_'+name]=p.astype('f4'); s.m['moves'][name]=kw
    def save(s): s.z['meta']=np.array(json.dumps(s.m)); np.savez(s.f,**s.z)
def strides(W): # (first,last) frame of one full step cycle: the place where the pose repeats best
    n=len(W['root'][0]); B=[W[a+b][1]-W['root'][1] for a in 'lr' for b in('toes','tibia','radius','wrist','foot')]; X=np.concatenate(B,1); V=np.gradient(X,axis=0)*4; F=np.concatenate([X,V],1); return min(((np.linalg.norm(F[a]-F[b]),a,b) for a in range(4,n-34) for b in range(a+32,min(n-4,a+54))))[1:]
def loop(h,f,n,**k):
    W,R=world(f,60); d=W['root'][1]; W=turned(W,-np.pi/2-np.arctan2(*(d[-8]-d[8])[[1,0]])); a,b=strides(W); q,p=h.lay(W,R,**k)
    v=(p[b]-p[a])/(b-a)*60; q0,p0=q[a:b+1].copy(),p[a:b+1].copy(); u=np.arange(b-a+1)/(b-a); y=-(W['ltoes'][1]-W['root'][1])[a:b,1]; lead=int(np.argmax(y))
    e=qm(inv(q0[-1]),q0[0]); e=np.where(e[...,3:]<0,-e,e); E=slerp(np.tile([0,0,0,1.],(len(u),len(h.n),1)),np.broadcast_to(e,(len(u),)+e.shape),u[:,None,None]); q0=unit(qm(q0,E)); p0=p0-u[:,None]*(p[b]-p[a])
    p0[:,:2]-=p0[:,:2].mean(0); t=(np.arange(n)/n*(b-a)+lead)%(b-a); i=t.astype(int); w=(t-i)[:,None]; return slerp(q0[i],q0[i+1],w[...,None]),p0[i]*(1-w)+p0[i+1]*w,-v[1]*k.get('swing',1)*(b-a)/60/(n/30),(a,b)
def kick(h,f,pre,post,**k):
    W,R=world(f,60); v=np.linalg.norm(np.diff(W['rtoes'][1],axis=0),axis=1); c=int(np.argmax(v)); d=W['rtoes'][1][c+2]-W['rtoes'][1][c-3]; u=unit(d); c=next((i for i in range(c,c+9) if ((W['rtoes'][1][i]-W['ltoes'][1][i])@u)>.12),c+4); r=W['root'][1]; d=d*.5+unit(r[c]-r[c-15])*np.linalg.norm(d)*.5; W=turned(W,-np.pi/2-np.arctan2(d[1],d[0])); W=cut(W,c-2*pre,c+2*post+1); q,p=h.lay(W,R,**k); return q[::2],p[::2],pre
def stop(h,f,vs,n):
    W,R=world(f,60); r=W['root'][1]; v=np.convolve(np.linalg.norm(np.diff(r[:,:2],axis=0),axis=1)*60,np.ones(7)/7,'same'); a=[i for i in range(8,len(v)) if v[i]<vs][0]; d=r[a]-r[a-8]; W=turned(W,-np.pi/2-np.arctan2(d[1],d[0])); W=cut(W,a,a+n*2+1); q,p=h.lay(W,R); t=np.linspace(0,len(q)-1,19).round().astype(int); p=p-p[0]*[1,1,0]; return q[t],p[t]
if __name__=='__main__':
    for k in sys.argv[2].split(','):
        h=Hero(k); a=np.array([1.])
        q,p,v,c=loop(h,'16_45',17,swing=1.28); h.put('Run',q,p,loop=True,speed=float(v)); print(k,'run',c,round(v/3.704,2),end=' ')
        q,p,v,c=loop(h,'16_35',20,swing=1.2); h.put('Jog',q,p,loop=True,speed=float(v)); print('jog',c,round(v/3.704,2),end=' ')
        for nm,f,pre,post in(('Shot','11_01',20,25),('Pass','10_01',11,17)):
            q,p,c=kick(h,f,pre,post); P=h.pos(q[c:c+1]); toe=P['foot_R'][0]+rot(P['qR'],(h.sole['tR']-h.J[h.i['foot_R']])[None])[0]+p[c]; h.put(nm,q,p,loop=False,hit=c,toe=[round(float(x),4) for x in toe]); print(nm,(toe/3.704).round(2),end=' ')
        q,p=stop(h,'16_57',2.5,38); h.put('Stop',q,p,loop=False); h.save(); print()
