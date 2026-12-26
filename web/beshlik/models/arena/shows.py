"""shows.py <work dir> <hero>[,hero] : every hero's OWN moves for his page (user, 2026-12-26: "hero's movement all the same and bad quality, the card is the face of the hero").
Recorded people (CMU, see MOCAP.md), two for each hero: Show1 is his signature, Show2 his second one. Writes q_/p_ of Show1, Show2 into hb/<hero>_web.npz. Order: mocap.py, acting.py, shows.py, mb.sh, clips.mjs.
He stays on his spot: the way the recorded person walked is taken out, only his swaying stays. He looks at us at the start and at the end."""
import sys,os,json,numpy as np
from mocap import Hero,world,turned,cut,qm,rot,inv,slerp,unit,axis,SK
from acting import Hero as Body
S=sys.argv[1]
# recording, from, to (s), speed
SHOW=dict(ice=[('05_13',2.9,8.7,1.15),('05_11',.2,4.6,1.1)],fire=[('90_05',.9,3.7,1),('14_01',5,9,1)],lightning=[('88_01',0,2.9,1),('88_06',0,3.0,1)],water=[('55_01',1.6,6.4,1),('60_08',40.2,44.8,1.05)],wind=[('90_08',.9,2.7,1),('83_61',1.2,3.1,1)],
 sand=[('90_30',3.8,10.2,1.1),('15_04',98,102.5,1)],shadow=[('142_22',3,7.6,1),('87_01',2.4,6.3,1)],iron=[('120_21',10,14.6,1),('120_21',15.2,20,1)],tree=[('12_04',28,34.5,1.25),('12_04',117,123,1.25)],stone=[('79_94',3.6,10.6,1.25),('120_02',2.6,7.2,1.1)])
def show(h,b,f,a,z,sp):
    W,R=world('shows/'+f,60); W=cut(W,int(a*60),min(int(z*60),len(W['root'][0]))); n=len(W['root'][0])
    def yaw(i): d=W['lfemur'][1][i]-W['rfemur'][1][i]; return np.arctan2(d[1],d[0]) # his left side points to +x when he faces -y
    y0=np.mean([np.exp(1j*yaw(i)) for i in range(6)]); y1=np.mean([np.exp(1j*yaw(i)) for i in range(n-6,n)]); y0,y1=np.angle(y0),np.angle(y1); W=turned(W,-y0)
    q,p=h.lay(W,R); d=np.angle(np.exp(1j*(y1-y0))); u=np.arange(n)/(n-1); e=u*u*(3-2*u); r=np.stack([0*u,0*u,np.sin(-d*e/2),np.cos(-d*e/2)],-1)
    k=np.ones(61)/61; sm=np.stack([np.convolve(np.pad(p[:,i],30,'edge'),k,'valid') for i in(0,1)],-1); p[:,:2]=(p[:,:2]-sm)*.75
    q[:,0]=unit(qm(r,q[:,0])); p=rot(r,p) # he ends facing us
    t=np.arange(0,n-1,2*sp); i=t.astype(int); w=(t-i)[:,None]; q=slerp(q[i],q[i+1],w[...,None]); p=p[i]*(1-w)+p[i+1]*w
    low=b.low(q); p[:,2]=np.maximum(p[:,2]*.55,-low) # nothing of the drawn body goes into the floor
    k=np.array([.25,.5,.25]); p[1:-1]=np.stack([np.convolve(p[:,i],k,'valid') for i in range(3)],-1); return q,p
if __name__=='__main__':
    for k in sys.argv[2].split(','):
        h=Hero(k); w=f'{S}/hb/{k}_web.npz'; h.z=dict(np.load(w)); h.m=json.loads(str(h.z['meta'])); b=Body(k); # Hero() reads the oldest file: his newest moves must stay
        assert h.n==b.n
        for i,x in enumerate(SHOW[k]): q,p=show(h,b,*x); h.put(f'Show{i+1}',q,p,loop=False); print(k,x[0],len(q),'high',(p[:,2].max()/3.704).round(2),end=' | ')
        h.save(); print()
