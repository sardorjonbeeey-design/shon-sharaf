import sys; sys.argv=['hero2.py','/tmp/claude-0/s/568634199091/scratchpad','ice']; sys.path.insert(0,'.')
import numpy as np,hero2 as H,face,pickle,os
from scipy.optimize import least_squares
S='./'
D0=np.load(S+'skull.npz')
class Q: v=D0['v']
m=Q; base=face.field(m.v,2)
# (his right side in the picture, his left side, weight, first guess x,y)
PA=[((605,364),(660,382),1,.10,5.17),((594,372),(653,393),1,.12,5.12),((583,367),(655,392),1,.15,5.12),((514,277),(738,352),1,.52,5.45),((476,295),(746,376),1,.68,5.35),((493,303),(733,379),1,.60,5.33),
 ((562,401),(676,446),.7,.33,4.85),((478,352),(726,408),.4,.70,5.05),((580,388),(653,424),.4,.18,4.93)]
MID=[((622,408),.6,4.86),((612,494),.6,4.46)]
FIX=[((-.80,4.985,-.495),(393,384),.5),((.80,4.985,-.495),(738,482),.25),((.02,4.30,.30),(618,523),.9)]
def rot(a,b,c): ca,sa,cb,sb,cc,sc=np.cos(a),np.sin(a),np.cos(b),np.sin(b),np.cos(c),np.sin(c); return np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])@np.array([[1,0,0],[0,cb,-sb],[0,sb,cb]])@np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]])
C=np.array([0,5.05,0.])
def proj(P,q):
    a,b,c,s,tx,ty,k=q; p=(P-C)@rot(a,b,c).T; w=1/(1-k*p[:,2]); return np.stack([tx+s*p[:,0]*w,ty-s*p[:,1]*w],1)
n=len(PA); R_=np.array([p[0] for p in PA],'f8'); L_=np.array([p[1] for p in PA],'f8'); w=np.array([p[2] for p in PA]); g=np.array([p[3:] for p in PA])*[1.14,1]; Mi=np.array([p[0] for p in MID],'f8'); mw=np.array([p[1] for p in MID]); my=np.array([p[2] for p in MID])
def un(t): q=t[:7]; xy=t[7:7+2*n].reshape(n,2); y=t[7+2*n:]; return q,xy,y
def res(t):
    q,xy,y=un(t); z=base(xy[:,0],xy[:,1]); A=proj(np.c_[-xy[:,0],xy[:,1],z],q)-R_; Bq=proj(np.c_[xy[:,0],xy[:,1],z],q)-L_; D=proj(np.c_[0*y,y,base(0*y,y)],q)-Mi
    return np.r_[(A*w[:,None]).ravel(),(Bq*w[:,None]).ravel(),(D*mw[:,None]).ravel(),((xy-g)*30).ravel(),((proj(np.array([p[0] for p in FIX]),q)-np.array([p[1] for p in FIX]))*np.array([[p[2]] for p in FIX])).ravel(),((y-my)*25),(q[6]-.12)*40]
best=None
for a in(.3,.5,.7):
    for c in(-.2,-.4):
        r=least_squares(res,np.r_[a,.15,c,230,610,390,.1,g.ravel(),my],bounds=(np.r_[-1.2,-.8,-1,80,300,200,0,np.full(2*n+len(MID),-9)],np.r_[1.2,.8,1,600,900,700,.3,np.full(2*n+len(MID),9)]),x_scale=np.r_[.1,.1,.1,50,50,50,.05,np.full(2*n+len(MID),.1)])
        if best is None or r.cost<best.cost: best=r
q,xy,y=un(best.x); z=base(xy[:,0],xy[:,1]); print('pose yaw %.1f pitch %.1f roll %.1f scale %.0f t %.0f %.0f persp %.3f'%(*np.degrees(q[:3]),*q[3:]),'cost',round(best.cost,1))
eR=proj(np.c_[-xy[:,0],xy[:,1],z],q)-R_; eL=proj(np.c_[xy[:,0],xy[:,1],z],q)-L_
for i in range(n): print(PA[i][0],np.round(xy[i],3),'err',np.round(eR[i],1),np.round(eL[i],1))
pickle.dump(q,open(S+'pose.pkl','wb')); print('mid',np.round(y,3))

for P,p,_ in FIX: print('fix',P,p,np.round(proj(np.array([P]),q)[0]-p,1))
