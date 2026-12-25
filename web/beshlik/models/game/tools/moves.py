"""the moves of the nine heroes, 30 pictures a second. Keys are written in Stone's proportions and fitted to each hero (fit). Stand, Run, Shot and Power are each hero's own; Pass and Tackle are shared with his own tempo and posture."""
import math,numpy as np; import stone_moves as SM; from stone_moves import keyed,mirror,B0,st
SJ=dict(sh=(-.76,.29,3.78),el=(-1.39,.31,3.05),wr=(-1.48,.12,2.36),hip=(-.62,-.05,2.44),an=(-.72,.03,.71)); SJ={k:np.array(v) for k,v in SJ.items()}; ln=lambda v:float(np.linalg.norm(v))
A_=lambda J:ln(J['el']-J['sh'])+ln(J['wr']-J['el'])
def fit(P,J):
    """Stone's proportions -> this hero's: arms from the shoulder, feet by the width and length of the legs; no arm is pulled longer than it is"""
    ra=A_(J)/A_(SJ); rl=(J['hip'][2]-J['an'][2])/(SJ['hip'][2]-SJ['an'][2]); rx=abs(J['an'][0]/SJ['an'][0]); O=[]; mx=A_(J)*.985
    for p in P:
        q=dict(p); q['h']=np.array(p['h'])*[1,1,rl]
        for s,m in(('R',np.array([1,1,1.])),('L',np.array([-1,1,1.]))):
            d=(np.array(p[s])-SJ['sh']*m)*ra; n=ln(d); q[s]=J['sh']*m+(d if n<mx else d*mx/n); q[s+'p']=J['sh']*m+(np.array(p[s+'p'])-SJ['sh']*m)*ra
            f=np.array(p['f'+s],float).copy(); f[0]*=rx if abs(f[0])<1.4 else 1; f[1]=J['an'][1]+(f[1]-.03)*rl; f[2]*=rl; q['f'+s]=f; k=np.array(p['k'+s],float).copy(); k[0]*=rx if abs(k[0])<1.5 else 1; q['k'+s]=k
        O.append(q)
    return O
# posture of each hero: base = changes to the standing pose; tempo > 1 = slower
Z=lambda **k:k
STY=dict(
 ice      =Z(tempo=.95,base=dict(h=(.05,0,-.06),hr=(1,2,8),ch=(-3,0,-4),hd=(0,0,-6),R=(-1.42,.22,2.42),L=(1.50,.02,2.46),fL=(.66,-.20,0,0,14)),stand=dict(n=72,sway=.05,br=.018,twist=2.),run=dict(n=24,STEP=.74,DUTY=.42,z=-.24,bob=.05,lean=15,sw=.62,lift=.44,roll=5,arm=2.70,out=.22)),
 fire     =Z(tempo=.88,base=dict(h=(0,-.06,-.16),hr=(9,0,0),sp=(4,0,0),ch=(5,0,0),hd=(-15,0,0),R=(-1.42,-.42,2.72),L=(1.42,-.42,2.72),fR=(-.80,.16,0,0,-10),fL=(.80,-.14,0,0,8)),stand=dict(n=40,sway=.035,br=.045,twist=3.),run=dict(n=20,STEP=.72,DUTY=.40,z=-.26,bob=.085,lean=22,sw=.92,lift=.70,roll=3,arm=2.95,out=0)),
 water    =Z(tempo=1.,base=dict(h=(-.04,0,-.08),hr=(2,-2,0),ch=(0,2,0),hd=(-2,0,0),R=(-1.52,-.22,2.52),L=(1.52,-.10,2.60)),stand=dict(n=80,sway=.09,br=.03,twist=5.),run=dict(n=24,STEP=.66,DUTY=.46,z=-.24,bob=.10,lean=11,sw=.70,lift=.56,roll=7,arm=2.72,out=.12)),
 lightning=Z(tempo=.78,base=dict(h=(0,-.05,-.20),hr=(10,0,0),sp=(3,0,0),ch=(3,0,0),hd=(-13,0,0),R=(-1.40,-.50,2.85),L=(1.45,-.18,2.62),fR=(-.82,.22,0,8,-10),fL=(.78,-.18,0,0,6)),stand=dict(n=30,sway=.03,br=.03,twist=2.,hop=.05),run=dict(n=16,STEP=.70,DUTY=.36,z=-.28,bob=.06,lean=26,sw=1.0,lift=.78,roll=2,arm=3.05,out=-.03)),
 wind     =Z(tempo=.92,base=dict(h=(.08,0,-.02),hr=(-1,4,-6),ch=(-2,-3,4),hd=(0,5,6),R=(-1.30,.10,2.35),L=(1.18,-.18,2.62),Lp=(2.6,1.0,2.7),fR=(-.62,-.18,0,0,-10),fL=(.70,.06,0,0,16)),stand=dict(n=76,sway=.07,br=.035,twist=4.),run=dict(n=24,STEP=.92,DUTY=.30,z=-.16,bob=.17,lean=9,sw=.66,lift=.60,roll=3,arm=2.80,out=.20)),
 sand     =Z(tempo=1.02,base=dict(h=(0,.04,-.30),hr=(12,0,0),sp=(4,0,0),ch=(4,0,0),hd=(-18,0,0),R=(-1.58,-.40,2.62),L=(1.58,-.40,2.62),fR=(-.90,.06,0,0,-16),fL=(.90,.06,0,0,16)),stand=dict(n=64,sway=.08,br=.025,twist=4.),run=dict(n=22,STEP=.64,DUTY=.50,z=-.42,bob=.04,lean=20,sw=.62,lift=.34,roll=5,arm=2.66,out=.18)),
 tree     =Z(tempo=1.12,base=dict(h=(0,0,-.05),hr=(1,0,0),ch=(0,0,0),hd=(-1,0,0),R=(-1.62,-.12,2.52),L=(1.62,-.12,2.52),fR=(-.80,.03,0,0,-10),fL=(.80,.03,0,0,10)),stand=dict(n=84,sway=.07,br=.03,twist=2.),run=dict(n=30,STEP=.62,DUTY=.56,z=-.24,bob=.07,lean=8,sw=.70,lift=.52,roll=6,arm=2.62,out=.16)),
 shadow   =Z(tempo=.9,base=dict(h=(0,-.02,-.14),hr=(8,0,-5),sp=(6,0,0),ch=(7,0,0),hd=(-14,0,5),R=(-1.30,-.30,2.42),L=(1.30,-.22,2.42),fR=(-.62,.20,0,0,-8),fL=(.64,-.16,0,0,4)),stand=dict(n=90,sway=.03,br=.022,twist=1.5),run=dict(n=22,STEP=.70,DUTY=.44,z=-.34,bob=.025,lean=26,sw=.30,lift=.42,roll=2,arm=2.60,out=.05,back=.55)),
 iron     =Z(tempo=1.08,base=dict(h=(0,0,-.04),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),R=(-1.52,-.16,2.50),L=(1.52,-.16,2.50),fR=(-.80,.03,0,0,-3),fL=(.80,.03,0,0,3)),stand=dict(n=60,sway=.012,br=.012,twist=.0,stiff=1),run=dict(n=26,STEP=.52,DUTY=.58,z=-.20,bob=.075,lean=6,sw=.66,lift=.60,roll=5,arm=2.80,out=.08)))
arr=lambda q:{k:np.atleast_1d(np.array(v,float)) for k,v in q.items()}
def stand(b,n,sway,br,twist,hop=0,stiff=0):
    o=[]; g=lambda k:np.array(b[k],float)
    for i in range(n+1):
        a=2*math.pi*i/n; s,c=math.sin(a),math.cos(a); q=dict(b); u=abs(math.sin(a)) if hop else 0
        if stiff: s=math.tanh(3.*s)/math.tanh(3.); c=math.tanh(3.*c)/math.tanh(3.)
        q.update(h=g('h')+[sway*s,0,br*(c if not hop else 0)+hop*(u-.5)],hr=g('hr')+[0,-twist*.35*s,twist*.3*c],sp=g('sp')+[-br*36*s,twist*.3*s,0],ch=g('ch')+[-br*50*s,twist*.4*s,-twist*.5*c],hd=g('hd')+[br*46*s,-twist*.2*s,twist*1.1*math.sin(a+.6)+(9*s if stiff else 0)],R=g('R')+[-.02*s,-.03*c*(1-stiff),br*1.5*s],L=g('L')+[.02*s,.03*c*(1-stiff),br*1.5*math.sin(a-.5)]); o.append(arr(q))
    o[-1]=o[0]; return o
def run(b,n,STEP,DUTY,z,bob,lean,sw,lift,roll,arm,out,back=0):
    o=[]; H_=lambda t,a,b_,v:(2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*v+(-2*t**3+3*t*t)*b_+(t**3-t*t)*v
    def foot(u,s):
        u%=1
        if u<DUTY: t=u/DUTY; return (s*.50,-STEP+2*STEP*t,0.,-12*(1-st(t,0,.2))+30*st(t,.60,1.),s*4)
        t=(u-DUTY)/(1-DUTY); return (s*.50,H_(t,STEP,-STEP,2*STEP*(1-DUTY)/DUTY*.8),lift*math.sin(math.pi*min(1,t*1.02))**1.2,30+36*math.sin(math.pi*t)*(1-t)-42*st(t,.25,1.),s*4)
    for i in range(n+1):
        u=i/n; a=2*math.pi*u; w=math.cos(a-.35); q=dict(b); q.update(h=(-.05*math.sin(a+.15),0,z+bob*math.cos(2*a-2.6-(.5 if DUTY<.45 else 0))),hr=(lean*.55,-roll*.6*math.sin(a+.15),-9*w),sp=(lean*.22,0,5*w),ch=(lean*.23,roll*.3*math.sin(a),14*w),hd=(-lean*.85,0,-9*w),fR=foot(u,-1),fL=foot(u+.5,1),R=(-1.40-out+.08*w,-.24+back+sw*w,arm-.18*w),L=(1.40+out+.08*w,-.24+back-sw*w,arm+.18*w),Rp=(-2.0-out,2.2,3.0),Lp=(2.0+out,2.2,3.0),Rr=(-14,0,0),Lr=(-14,0,0)); o.append(arr(q))
    o[-1]=o[0]; return o
def table(K,b,t):
    """a shared table in this hero's tempo; it starts and ends in his own standing pose"""
    out={}; last=max(K)
    for f,v in K.items(): out[int(round(f*t))]=dict(b) if f in(0,last) else {k:(np.array(x)+(np.array(b[k])-np.array(B0[k]))*.6 if k in('hr','sp','ch','hd') else x) for k,x in v.items()}
    return out,int(round(last*t))
def shot(wind=1.,follow=1.,lean=0,twist=1.,knee=1.12,arms=1.,jump=0.,n=(6,13,18,23,30,40),side=0):
    a,b,c,d,e,z=n
    return {0:{},a:dict(h=(.10,.08,-.20),hr=(6+lean*.4,2,6),fR=(-.72,.35,.10,14,-6),R=(-1.5,-.4,2.6),L=(1.6,.1,2.7)),
     b:dict(h=(.30,.02,-.24+jump*.4),hr=(10+lean,5+side,22*twist),sp=(-4*wind,0,0),ch=(-6*wind,0,-20*twist),hd=(6-lean,0,-4),fR=(-.62,knee,.86*wind,66*min(1.15,wind),-8),fL=(.74,.03,jump*.5,0,6),R=(-1.52,-.85*arms,3.1),L=(1.75,.80*arms,3.4+.2*(arms-1)),Lp=(2.2,1.6,2.8)),
     c:dict(h=(.30,-.12,-.20+jump),hr=(4+lean*.5,4,-8*twist),sp=(4,0,0),ch=(6,0,8*twist),hd=(6-lean*.6,0,2),fR=(-.46,-.66,.16+jump*.7,24,-8),fL=(.74,.03,jump,0,6),R=(-1.66,.35*arms,3.0),L=(1.5,-.62,3.1)),
     d:dict(h=(.28,-.16,-.10+jump*.5),hr=(-9*follow,3,-24*twist),sp=(4,0,2),ch=(8,0,20*twist),hd=(3+4*follow,0,4),fR=(-.28,-1.42 if follow>.9 else -1.25,1.02*follow,-34*follow,-4),fL=(.74,.03,jump*.4,0,6),R=(-1.62,.78*arms,3.05),L=(1.30,-.95,3.2)),
     e:dict(h=(.12,-.14,-.24),hr=(4+lean*.5,1,-10),sp=(3,0,0),ch=(3,0,6),hd=(-2-lean*.4,0,0),fR=(-.62,-.60,.06,-6,-6),fL=(.74,.03,0,0,6),R=(-1.55,.1,2.6),L=(1.5,-.3,2.6),Lp=(1.75,1.9,2.9)),z:{}}
SHOT=dict(ice=shot(.95,1.15,-2,.8,1.10,1.25,n=(6,13,18,23,33,42)),fire=shot(1.18,1.15,10,1.25,1.2,1.2,.16,n=(5,12,16,20,27,36)),water=shot(1.,1.1,-6,1.1,1.1,1.15,0,n=(6,14,19,25,33,43),side=8),lightning=shot(.72,.9,8,.8,.95,.8,0,n=(3,7,10,13,19,26)),wind=shot(1.05,1.25,-6,1.,1.1,1.3,.26,n=(6,13,18,23,32,42)),sand=shot(.8,.75,12,1.35,1.1,1.1,-.08,n=(6,13,18,23,31,40)),tree=shot(1.05,.9,2,.8,1.15,1.35,0,n=(8,18,24,30,39,50)),shadow=shot(.8,1.05,14,1.,1.1,.6,0,n=(8,15,18,22,29,38)),iron=shot(1.05,.72,0,.45,1.2,.9,0,n=(8,18,22,26,36,46)))
UP=dict(Rp=(-2.6,.6,4.4),Lp=(2.6,.6,4.4)); DN=dict(Rp=(-1.9,1.9,2.9),Lp=(1.9,1.9,2.9)); OUT=dict(Rp=(-2.6,1.2,3.4),Lp=(2.6,1.2,3.4))
PW=dict(
 # Glass Pitch: winds up on the heel, drops and strikes the grass with the right fist
 ice={0:{},9:dict(h=(.10,.06,-.24),hr=(4,0,38),ch=(0,0,26),hd=(0,0,-34),R=(-1.42,.75,3.5),L=(1.35,-.7,3.0)),18:dict(h=(.04,.06,.0),hr=(-6,0,-14),sp=(-6,0,0),ch=(-8,0,-12),hd=(6,0,10),R=(-1.10,-.10,5.15),L=(1.7,-.2,3.5),Rp=(-2.6,.8,4.4)),22:{},28:dict(h=(0,.24,-.92),hr=(36,0,8),sp=(14,0,4),ch=(14,0,8),hd=(-34,0,-6),R=(-.62,-.98,2.42),L=(1.75,.85,3.2),Rp=(-2.6,.8,3.0),fL=(.86,-.42,0,0,12),fR=(-.74,.62,0,34,-10)),40:dict(h=(0,.24,-.92)),52:dict(h=(0,.08,-.30),hr=(10,0,2),sp=(4,0,0),ch=(3,0,0),hd=(-9,0,0),R=(-1.42,-.35,2.6),L=(1.5,-.1,2.6),fL=(.74,.03,0,0,6),fR=(-.74,.03,0,0,-6),**DN),62:{}},
 # Comet Shot: drags the foot back, flares up, volleys
 fire={0:{},12:dict(h=(.20,.02,-.34),hr=(18,0,14),sp=(6,0,0),ch=(6,0,-14),hd=(-24,0,0),fR=(-.70,.95,0,38,-8),R=(-1.5,-.7,3.0),L=(1.7,.6,3.0)),20:dict(h=(.24,.04,-.40),hr=(20,0,20),R=(-1.4,-.95,3.4),L=(1.75,.85,3.5)),26:dict(h=(.30,-.02,.06),hr=(2,6,26),sp=(-8,0,0),ch=(-8,0,-24),hd=(8,0,0),fR=(-.60,1.22,1.12,74,-8),fL=(.74,.03,.24,14,6),R=(-1.5,-.95,3.6),L=(1.8,.85,3.9),Lp=(2.4,1.4,3.)),30:dict(h=(.30,-.14,.10),hr=(0,4,-10),fR=(-.44,-.70,.42,20,-8),fL=(.74,.0,.26,10,6)),34:dict(h=(.28,-.18,-.02),hr=(-14,3,-30),sp=(4,0,2),ch=(8,0,24),hd=(8,0,6),fR=(-.26,-1.42,1.28,-44,-4),fL=(.74,.03,.08,0,6),R=(-1.62,.85,3.3),L=(1.25,-.95,3.5)),42:dict(h=(.12,-.12,-.30),hr=(8,1,-10),sp=(3,0,0),ch=(3,0,6),hd=(-9,0,0),fR=(-.64,-.55,.05,-6,-6),fL=(.74,.03,0,0,6),R=(-1.5,.0,2.6),L=(1.5,-.4,2.6),**DN),54:{}},
 # Tidal Ride: dives into the wave and rises, surfing sideways on the ball
 water={0:{},9:dict(h=(0,.10,-.46),hr=(26,0,0),sp=(10,0,0),ch=(8,0,0),hd=(-26,0,0),R=(-1.45,.7,2.7),L=(1.45,.7,2.7)),17:dict(h=(0,-.10,.30),hr=(14,0,30),sp=(-4,0,0),ch=(-6,0,10),hd=(-8,0,-30),R=(-1.15,-.6,4.9),L=(1.15,-.6,4.9),fR=(-.62,.30,.52,30,-20),fL=(.66,.05,.46,20,30),**UP),25:dict(h=(0,.02,-.42),hr=(8,0,52),sp=(6,4,0),ch=(4,4,6),hd=(-8,0,-46),R=(-1.75,-.1,3.7),L=(1.75,.0,3.4),fR=(-.62,.52,0,0,34),fL=(.62,-.46,0,0,44),**OUT),34:dict(h=(.05,.0,-.52),hr=(10,6,52),ch=(4,8,6),R=(-1.75,-.1,3.3),L=(1.72,.0,3.9)),43:dict(h=(-.05,.02,-.42),hr=(8,-6,52),ch=(4,-6,6),R=(-1.72,-.1,3.9),L=(1.75,.0,3.3)),54:dict(h=(0,.04,-.22),hr=(6,0,14),sp=(3,0,0),ch=(2,0,0),hd=(-6,0,-10),R=(-1.5,-.2,2.7),L=(1.5,-.2,2.7),fR=(-.74,.10,0,0,0),fL=(.74,-.03,0,0,14),**DN),64:{}},
 # Three Places: crouch, two zigzag bursts, a sideways skid
 lightning={0:{},7:dict(h=(0,.05,-.62),hr=(30,0,0),sp=(8,0,0),ch=(6,0,0),hd=(-34,0,0),R=(-1.4,.75,2.8),L=(1.4,.75,2.8)),13:dict(h=(-.55,-.10,-.42),hr=(20,-16,-28),ch=(4,0,10),hd=(-22,8,18),R=(-1.45,.55,3.1),L=(1.35,-.95,3.2),fR=(-1.05,-.20,0,0,-30),fL=(.45,.45,.22,36,-10)),19:dict(h=(.55,-.10,-.42),hr=(20,16,28),ch=(4,0,-10),hd=(-22,-8,-18),R=(-1.35,-.95,3.2),L=(1.45,.55,3.1),fR=(-.45,.45,.22,36,10),fL=(1.05,-.20,0,0,30)),27:dict(h=(0,.06,-.66),hr=(16,-10,-58),sp=(6,0,0),ch=(4,0,-6),hd=(-18,6,52),R=(-1.5,-.9,2.9),L=(1.75,.5,3.6),fR=(-.92,-.30,0,0,-60),fL=(.80,.34,0,0,-50),Lp=(2.6,1.2,3.4)),35:dict(h=(0,.06,-.62)),44:dict(h=(0,0,-.26),hr=(10,0,-8),sp=(3,0,0),ch=(3,0,0),hd=(-12,0,8),R=(-1.42,-.45,2.8),L=(1.45,-.2,2.65),fR=(-.80,.10,0,0,-14),fL=(.78,-.05,0,0,0),**DN),50:{}},
 # Paper Ball: lifts the palm, blows over it, twirls and points the ball away
 wind={0:{},10:dict(h=(.06,0,-.04),hr=(2,0,-8),ch=(2,0,-8),hd=(8,0,8),R=(-.42,-1.12,3.72),Rp=(-2.2,.6,2.6),L=(1.3,.35,2.5)),18:dict(h=(.06,.05,.0),hr=(-3,0,-8),sp=(-3,0,0),ch=(-5,0,-6),hd=(-3,0,8)),25:dict(h=(.04,-.10,-.10),hr=(8,0,-4),sp=(5,0,0),ch=(5,0,-6),hd=(4,0,4),R=(-.48,-1.25,3.70)),34:dict(h=(.02,0,.05),hr=(-4,0,22),sp=(-3,0,0),ch=(-5,0,18),hd=(-6,0,-30),R=(-1.05,-.75,4.95),L=(1.75,.45,3.6),fR=(-.62,.05,.05,24,-6),**UP),42:dict(h=(.02,-.04,.02),hr=(0,0,-18),ch=(-2,0,-18),hd=(-6,0,22),R=(-1.3,-1.0,4.4),L=(1.7,.3,3.2)),54:dict(h=(.04,0,-.12),hr=(2,0,0),sp=(1,0,0),ch=(1,0,0),hd=(-2,0,0),R=(-1.4,-.2,2.6),L=(1.4,-.2,2.6),**DN),64:{}},
 # Quicksand: whips one arm round overhead, then sinks low with both palms over the ground
 sand={0:{},9:dict(h=(0,.04,-.20),hr=(2,0,-24),ch=(-2,0,-18),hd=(0,0,30),R=(-1.35,.85,4.3),L=(1.55,-.4,3.0),Rp=(-2.6,1.2,4.2)),15:dict(hr=(2,0,10),ch=(-4,0,10),R=(-.85,-.55,5.2),hd=(0,0,-6)),21:dict(hr=(4,0,26),ch=(0,0,20),R=(-.55,-1.1,4.3),hd=(-6,0,-30)),32:dict(h=(0,.22,-1.02),hr=(30,0,0),sp=(10,0,0),ch=(8,0,0),hd=(-36,0,0),R=(-1.72,-.72,2.86),L=(1.72,-.72,2.86),fR=(-1.02,.05,0,0,-26),fL=(1.02,.05,0,0,26),kR=(-1.9,-3,1.3),kL=(1.9,-3,1.3),Rp=(-2.8,1.,3.4),Lp=(2.8,1.,3.4)),38:dict(hr=(30,0,-14),R=(-1.72,-.95,2.80),L=(1.72,-.40,2.95)),45:dict(hr=(30,0,14),R=(-1.72,-.40,2.95),L=(1.72,-.95,2.80)),58:dict(h=(0,.08,-.42),hr=(14,0,0),sp=(4,0,0),ch=(4,0,0),hd=(-18,0,0),R=(-1.55,-.4,2.65),L=(1.55,-.4,2.65),fR=(-.90,.06,0,0,-16),fL=(.90,.06,0,0,16),kR=(-1.2,-3,1.37),kL=(1.2,-3,1.37),**DN),68:{}},
 # Living Net: stamps, then lifts both arms wide and holds the net
 tree={0:{},10:dict(h=(.16,.04,-.08),hr=(-4,5,0),ch=(-3,0,0),hd=(4,0,0),fR=(-.80,-.30,.78,-4,-10),R=(-1.7,-.3,3.0),L=(1.7,-.1,2.9)),16:dict(h=(0,.06,-.42),hr=(16,0,0),sp=(6,0,0),ch=(6,0,0),hd=(-18,0,0),fR=(-.84,-.22,0,0,-12),R=(-1.5,-.75,2.55),L=(1.5,-.75,2.55)),22:dict(h=(0,.06,-.40)),36:dict(h=(0,.02,-.02),hr=(-6,0,0),sp=(-6,0,0),ch=(-8,0,0),hd=(-4,0,0),R=(-1.52,-.35,5.15),L=(1.52,-.35,5.15),Rp=(-2.8,.8,4.2),Lp=(2.8,.8,4.2)),52:dict(h=(0,.02,-.04),R=(-1.62,-.35,5.05),L=(1.62,-.35,5.05)),66:dict(h=(0,.02,-.18),hr=(4,0,0),sp=(2,0,0),ch=(2,0,0),hd=(-4,0,0),R=(-1.6,-.25,2.7),L=(1.6,-.25,2.7),fR=(-.80,.03,0,0,-10),**DN),78:{}},
 # Swap: leans back over his own shadow, then reaches up out of the other one
 shadow={0:{},12:dict(h=(0,.10,-.10),hr=(-14,0,0),sp=(-6,0,0),ch=(-8,0,0),hd=(10,0,0),R=(-1.75,.1,3.75),L=(1.75,.1,3.75),fR=(-.62,-.10,0,-8,-8),fL=(.64,-.16,0,-8,6),**OUT),20:dict(h=(0,.42,-.62),hr=(-24,0,0),sp=(-6,0,0),ch=(-8,0,0),hd=(24,0,0),R=(-1.78,.0,3.9),L=(1.78,.0,3.9),fR=(-.64,-.30,0,-14,-8),fL=(.66,-.34,0,-14,6)),25:dict(h=(0,.40,-.70)),34:dict(h=(0,.16,-1.0),hr=(42,0,0),sp=(16,0,0),ch=(14,0,0),hd=(-20,0,0),R=(-.80,-.95,2.7),L=(.80,-.95,2.7),fR=(-.68,.12,0,16,-8),fL=(.68,-.10,0,0,6),Rp=(-2.6,.9,3.0),Lp=(2.6,.9,3.0)),46:dict(h=(0,.04,-.22),hr=(10,0,-10),sp=(6,0,0),ch=(6,0,-6),hd=(-18,0,12),R=(-.95,-1.15,4.0),L=(1.45,.25,2.7),Rp=(-2.4,.8,3.0)),54:dict(R=(-1.0,-1.12,3.9)),66:{}},
 # Polarity: claps the fists, pulls, claps again and blasts the arms open
 iron={0:{},9:dict(h=(0,.04,-.12),ch=(-4,0,0),hd=(2,0,0),R=(-2.05,.15,3.7),L=(2.05,.15,3.7),**OUT),14:dict(h=(0,-.02,-.16),hr=(4,0,0),ch=(6,0,0),hd=(-4,0,0),R=(-.38,-1.25,3.75),L=(.38,-1.25,3.75),Rp=(-2.8,.4,3.2),Lp=(2.8,.4,3.2)),24:dict(h=(0,.10,-.30),hr=(-4,0,0),sp=(-2,0,0),ch=(-2,0,0),hd=(4,0,0),R=(-1.20,-.70,3.5),L=(1.20,-.70,3.5)),32:dict(h=(0,.12,-.34),R=(-1.55,-.45,3.6),L=(1.55,-.45,3.6)),37:dict(h=(0,-.02,-.18),hr=(6,0,0),ch=(8,0,0),hd=(-8,0,0),R=(-.38,-1.25,3.75),L=(.38,-1.25,3.75)),42:dict(h=(0,.02,-.06),hr=(-4,0,0),sp=(-4,0,0),ch=(-10,0,0),hd=(8,0,0),R=(-2.2,-.35,4.1),L=(2.2,-.35,4.1),Rp=(-2.8,1.,3.8),Lp=(2.8,1.,3.8)),54:dict(h=(0,.02,-.08),R=(-2.2,-.30,4.0),L=(2.2,-.30,4.0)),66:{}})
def all_moves(k,J):
    y=STY[k]; b={**B0,**y['base']}; t=y['tempo']; M={}
    M['Stand']=stand(b,**y['stand']); M['Run']=run(b,**y['run'])
    for n,T in(('Pass',SM.PASS),('Tackle',SM.TACKLE)): K,l=table(T,b,t); M[n]=keyed(l,K,b)
    for n,T in(('Shot',SHOT[k]),('Power',PW[k])): l=max(T); T={**T,l:dict(b)}; M[n]=keyed(l,T,b)
    if k=='tree':
        SM.B0=b; D={**SM.DIVE}; d=keyed(45,D,b); gu=keyed(54,{**SM.GETUP,54:{**b,**{q:np.array(b[q],float)+([-SM.GETUP_X,0,0]+[0,0])[:len(b[q])] for q in('h','fR','fL','kR','kL')}}},d[-1]); M.update(GetUp_L=mirror(gu),GetUp_R=gu,Dive_L=mirror(d),Dive_R=d,Catch=keyed(44,{int(f*1.1):v for f,v in SM.CATCH.items()},b),Throw=keyed(46,{**SM.THROW,46:dict(b)},{**b,**SM.HOLD}))
    return {n:fit(v,J) for n,v in M.items()}
def run_speed(k): r=STY[k]['run']; return r['STEP'],r['DUTY']
