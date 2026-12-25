"""Stone's moves, copied unchanged from game/stone/tools (the shared keys of the other heroes come from here): ten moves, 30 pictures a second, on the hero skeleton's own controls. He faces -Y, his right side is -X. Heavy and slow."""
import math,numpy as np; from scipy.interpolate import PchipInterpolator as PC; from scipy.spatial.transform import Rotation as Ro
s_=lambda t:t*t*(3-2*t); st=lambda x,a,b:s_(np.clip((x-a)/(b-a),0,1))
B0=dict(h=(0,0,-.07),hr=(3,0,0),sp=(2,0,0),ch=(2,0,0),hd=(-3,0,0),R=(-1.48,-.10,2.44),L=(1.48,-.10,2.44),Rr=(0,0,0),Lr=(0,0,0),Rp=(-1.75,1.9,2.9),Lp=(1.75,1.9,2.9),fR=(-.74,.03,0,0,-6),fL=(.74,.03,0,0,6),kR=(-1.0,-3.0,1.37),kL=(1.0,-3.0,1.37),o=0.,fw=0.,hw=0.)
# h hips offset, hr/sp/ch/hd turns (deg), R/L wrists in the chest's own space (or world when hw=1), Rp/Lp elbow direction, f* foot x,y,height of the sole,pitch,yaw; o open hands; fw feet follow the body
def keyed(n,K,base=B0):
    fr=sorted(K); full={}; cur=dict(base)
    for f in fr: cur={**cur,**K[f]}; full[f]=cur
    out=[]
    for k in base: y=np.array([np.atleast_1d(full[f][k]) for f in fr],float); out.append((k,PC(fr,y,axis=0)(np.arange(n+1))))
    return [{k:v[i] for k,v in out} for i in range(n+1)]
def mirror(P):
    m=lambda v:np.array(v)*[-1,1,1]; r=lambda v:np.array(v)*[1,-1,-1]; ft=lambda v:np.array(v)*[-1,1,1,1,-1]; O=[]
    for p in P: O.append(dict(p,h=m(p['h']),hr=r(p['hr']),sp=r(p['sp']),ch=r(p['ch']),hd=r(p['hd']),R=m(p['L']),L=m(p['R']),Rr=r(p['Lr']),Lr=r(p['Rr']),Rp=m(p['Lp']),Lp=m(p['Rp']),fR=ft(p['fL']),fL=ft(p['fR']),kR=m(p['kL']),kL=m(p['kR'])))
    return O
RB=dict(B0)
def stand(n=60):
    o=[]
    for i in range(n+1): a=2*math.pi*i/n; q=dict(B0); b=math.sin(a); c=math.cos(a); q.update(h=(.03*math.sin(a),0,-.085+.025*b),hr=(3,0,1.*c),sp=(2-1.2*b,0,0),ch=(2-1.8*b,0,-1.*c),hd=(-3+1.6*b,0,3*math.sin(a+.6)),R=(-1.48-.02*b,-.10-.03*c,2.44+.035*b),L=(1.48+.02*b,-.10+.03*c,2.44+.035*b)); o.append({k:np.atleast_1d(np.array(v,float)) for k,v in q.items()})
    return o
STEP,DUTY=.54,.56
def run(n=26):
    o=[]
    def foot(u,s):
        u=u%1
        if u<DUTY: t=u/DUTY; y=-STEP+2*STEP*t; pi=-14*(1-st(t,0,.16))+26*st(t,.74,1.); return (s*.55,y,0.,pi,s*5)
        t=(u-DUTY)/(1-DUTY); v=2*STEP*(1-DUTY)/DUTY; y=(2*t**3-3*t*t+1)*STEP+(t**3-2*t*t+t)*v+(-2*t**3+3*t*t)*-STEP+(t**3-t*t)*v; return (s*.55,y,.62*math.sin(math.pi*min(1,t*1.02))**1.3,26+34*math.sin(math.pi*t)*(1-t)-40*st(t,.25,1.),s*5)
    for i in range(n+1):
        u=i/n; a=2*math.pi*u; w=math.cos(a-.35); q=dict(B0); q.update(h=(-.07*math.sin(a+.15),0,-.30+.080*math.cos(2*a-2.6)),hr=(11,-3.5*math.sin(a+.15),-9*w),sp=(4,0,5*w),ch=(4,2*math.sin(a),14*w),hd=(-13,0,-9*w),fR=foot(u,-1),fL=foot(u+.5,1),R=(-1.42+.10*w,-.28+.78*w,2.78-.20*w),L=(1.42+.10*w,-.28-.78*w,2.78+.20*w),Rp=(-2.0,2.2,3.0),Lp=(2.0,2.2,3.0),Rr=(-14,0,0),Lr=(-14,0,0)); o.append({k:np.atleast_1d(np.array(v,float)) for k,v in q.items()})
    return o
PASS={0:{},7:dict(h=(.24,.05,-.16),hr=(8,3,14),ch=(3,0,-10),hd=(8,0,-4),fR=(-.62,.72,.40,34,-40),R=(-1.52,-.62,2.75),L=(1.62,.42,2.75)),12:dict(h=(.26,-.10,-.14),hr=(4,3,-8),ch=(3,0,8),fR=(-.42,-.62,.20,0,-64),R=(-1.58,.30,2.75),L=(1.5,-.62,2.8)),16:dict(h=(.26,-.16,-.12),hr=(1,3,-16),ch=(3,0,14),fR=(-.30,-1.02,.40,-6,-58),R=(-1.58,.48,2.8),L=(1.4,-.78,2.9)),20:dict(h=(.12,-.06,-.14),hr=(3,0,-6),ch=(2,0,4),hd=(0,0,0),fR=(-.58,-.42,.16,0,-28)),26:dict(B0)}
SHOT={0:{},6:dict(h=(.10,.08,-.20),hr=(6,2,6),fR=(-.72,.35,.10,14,-6),R=(-1.5,-.4,2.6),L=(1.6,.1,2.7)),13:dict(h=(.30,.02,-.24),hr=(10,5,22),sp=(-4,0,0),ch=(-6,0,-20),hd=(6,0,-4),fR=(-.62,1.12,.86,66,-8),R=(-1.52,-.85,3.1),L=(1.75,.80,3.4),Lp=(2.2,1.6,2.8)),18:dict(h=(.30,-.12,-.20),hr=(4,4,-8),sp=(4,0,0),ch=(6,0,8),hd=(6,0,2),fR=(-.46,-.66,.16,24,-8),R=(-1.66,.35,3.0),L=(1.5,-.62,3.1)),23:dict(h=(.28,-.16,-.10),hr=(-9,3,-24),sp=(4,0,2),ch=(8,0,20),hd=(3,0,4),fR=(-.28,-1.42,1.02,-34,-4),R=(-1.62,.78,3.05),L=(1.30,-.95,3.2)),30:dict(h=(.12,-.14,-.24),hr=(4,1,-10),sp=(3,0,0),ch=(3,0,6),hd=(-2,0,0),fR=(-.62,-.60,.06,-6,-6),R=(-1.55,.1,2.6),L=(1.5,-.3,2.6),Lp=(1.75,1.9,2.9)),40:dict(B0)}
TACKLE={0:{},8:dict(h=(.12,.22,-.34),hr=(12,2,10),ch=(5,0,-8),hd=(-10,0,0),fR=(-.70,.10,.12,0,-6),R=(-1.5,.30,2.7),L=(1.55,-.35,2.7)),15:dict(h=(.02,-.42,-.86),hr=(18,0,-10),sp=(6,0,0),ch=(6,0,-10),hd=(-20,0,8),fR=(-.62,-1.42,0,-4,-14),fL=(.80,.42,0,34,10),R=(-1.45,-1.0,2.9),L=(1.75,.35,3.0),kL=(1.4,-3.,.6)),22:dict(h=(.02,-.46,-.90),fR=(-.62,-1.42,0,0,-14)),30:dict(h=(.10,-.20,-.42),hr=(10,0,-4),sp=(3,0,0),ch=(3,0,-3),hd=(-8,0,2),fR=(-.70,-.62,.14,4,-8),fL=(.76,.12,0,10,7),R=(-1.5,-.3,2.6),L=(1.55,0,2.6)),42:dict(B0)}
POWER={0:{},8:dict(h=(0,.10,-.34),hr=(12,0,0),sp=(6,0,0),ch=(6,0,0),hd=(-12,0,0),R=(-1.5,.25,2.55),L=(1.5,.25,2.55)),20:dict(h=(0,.12,-.10),hr=(-8,0,0),sp=(-7,0,0),ch=(-9,0,0),hd=(4,0,0),R=(-.98,-.30,5.18),L=(.98,-.30,5.18),Rp=(-2.6,.6,4.4),Lp=(2.6,.6,4.4),Rr=(-6,0,0),Lr=(-6,0,0)),25:dict(h=(0,.12,-.10)),31:dict(h=(0,.30,-.90),hr=(38,0,0),sp=(14,0,0),ch=(12,0,0),hd=(-34,0,0),R=(-.78,-.92,2.70),L=(.78,-.92,2.70),Rp=(-2.8,.9,3.0),Lp=(2.8,.9,3.0)),33:dict(h=(0,.28,-.94),hr=(41,0,0)),43:dict(h=(0,.28,-.93),hr=(40,0,0)),54:dict(h=(0,.10,-.30),hr=(10,0,0),sp=(5,0,0),ch=(4,0,0),hd=(-8,0,0),R=(-1.42,-.35,2.6),L=(1.42,-.35,2.6),Rp=(-2.0,1.9,2.9),Lp=(2.0,1.9,2.9)),64:dict(B0)}
DIVE={0:{},4:dict(o=0.),6:dict(o=1.),9:dict(h=(-.40,-.04,-.62),hr=(12,-16,0),sp=(3,-5,0),ch=(3,-6,0),hd=(-8,6,0),fR=(-.92,.03,0,0,-26),R=(-1.72,-.62,3.2),L=(1.10,-1.0,3.3),fw=0.),12:dict(h=(-.86,-.05,-.40),hr=(9,-32,0),fw=.30),15:dict(h=(-1.35,-.06,-.32),hr=(6,-50,0),sp=(0,-8,0),ch=(0,-8,0),hd=(-2,10,0),R=(-1.18,-.32,5.12),L=(.70,-.75,5.02),Rp=(-2.6,1.2,4.3),Lp=(2.6,1.2,4.3),fR=(-.70,.05,0,16,-8),fL=(.80,.25,0,34,8),fw=.9),21:dict(h=(-2.45,-.06,-.60),hr=(2,-82,0),hd=(0,14,0),R=(-.98,-.26,5.24),L=(.55,-.62,5.12),fw=1.),27:dict(h=(-3.05,-.06,-1.55),hr=(0,-90,0),sp=(0,-3,0),ch=(0,-3,0)),31:dict(h=(-3.22,-.06,-1.62),R=(-1.05,-.45,5.10),L=(.40,-.85,4.95)),45:dict(h=(-3.30,-.06,-1.62))}
HOLD=dict(h=(0,.02,-.16),hr=(6,0,0),sp=(4,0,0),ch=(4,0,0),hd=(4,0,0),R=(-.78,-1.02,3.02),L=(.78,-1.02,3.02),Rp=(-2.6,.8,2.4),Lp=(2.6,.8,2.4),Rr=(0,0,16),Lr=(0,0,-16),o=1.)
CATCH={0:{},4:dict(o=0.),6:dict(o=1.),12:dict(h=(0,-.12,-.22),hr=(7,0,0),sp=(3,0,0),ch=(3,0,0),hd=(-4,0,0),R=(-.62,-1.18,3.62),L=(.62,-1.18,3.62),Rp=(-2.6,.8,2.8),Lp=(2.6,.8,2.8)),16:dict(h=(0,-.12,-.20)),23:dict(HOLD,h=(0,.10,-.24)),30:dict(HOLD),40:dict(HOLD)}
THROW={0:dict(HOLD),12:dict(h=(-.10,.24,-.20),hr=(-3,-2,-20),sp=(-3,0,-6),ch=(-5,0,-20),hd=(0,0,30),R=(-1.42,1.02,4.30),L=(1.10,-1.05,3.3),Rp=(-2.6,1.8,3.6),Rr=(0,0,0),fL=(.74,-.20,.18,-6,6)),18:dict(h=(.06,-.06,-.22),hr=(3,0,-6),sp=(0,0,-2),ch=(0,0,-8),hd=(0,0,12),R=(-1.36,.45,4.85),fL=(.74,-.78,0,0,6),fR=(-.74,.10,0,6,-8)),22:dict(h=(.16,-.34,-.24),hr=(9,0,10),sp=(4,0,4),ch=(6,0,12),hd=(-6,0,-14),R=(-.95,-.86,4.62),L=(1.45,-.10,2.9),Rp=(-2.8,.8,3.6),Lp=(1.9,1.9,2.9),Lr=(0,0,0),fR=(-.72,.16,0,22,-8)),28:dict(h=(.16,-.42,-.32),hr=(14,0,18),sp=(6,0,5),ch=(8,0,16),hd=(-14,0,-22),R=(-.55,-1.12,2.95),L=(1.55,.35,2.75),Rp=(-2.6,.8,2.4)),36:dict(h=(.04,-.16,-.22),hr=(6,0,5),sp=(3,0,0),ch=(3,0,4),hd=(-5,0,-6),R=(-1.40,-.40,2.6),L=(1.5,0,2.5),fL=(.74,-.30,.12,0,6),fR=(-.74,.05,0,6,-7),o=1.),38:dict(o=0.),46:dict(B0)}
# after Dive_R: rolls to his knees, plants both feet, stands up GETUP_X to the side of where the dive began (the game then moves him there)
GETUP_X=2.7; GETUP_PLANTED=26; at=lambda x,y=0:(-GETUP_X+x,y)
END=dict(B0,h=(-GETUP_X,0,-.07),fR=(-GETUP_X-.74,.03,0,0,-6),fL=(-GETUP_X+.74,.03,0,0,6),kR=(-GETUP_X-1.0,-3.0,1.37),kL=(-GETUP_X+1.0,-3.0,1.37),o=0.,fw=0.)
FEET={k:END[k] for k in('fR','fL','kR','kL')}
GETUP={0:{},10:dict(h=(-3.16,.02,-1.46),hr=(16,-66,0),sp=(8,4,0),ch=(8,4,0),hd=(-8,10,0),R=(-1.35,-1.05,3.6),L=(.85,-1.25,3.7),Rp=(-2.4,1.2,3.2),Lp=(2.4,1.2,3.2),fw=1.),18:dict(h=(-2.98,.10,-1.20),hr=(30,-34,0),sp=(12,4,0),ch=(10,4,0),hd=(-22,6,0),R=(-1.35,-1.0,2.7),L=(1.15,-1.1,3.0),fw=.45,**FEET),26:dict(h=(-GETUP_X-.06,.30,-1.02),hr=(36,-6,0),sp=(12,0,0),ch=(10,0,0),hd=(-32,0,0),R=(-1.15,-.95,2.65),L=(1.15,-.95,2.65),fw=0.),32:dict(h=(-GETUP_X,.26,-.86),hr=(32,0,0),o=1.),34:dict(o=0.),44:dict(h=(-GETUP_X,.06,-.30),hr=(12,0,0),sp=(5,0,0),ch=(4,0,0),hd=(-10,0,0),R=(-1.42,-.35,2.6),L=(1.42,-.35,2.6),Rp=(-1.9,1.9,2.9),Lp=(1.9,1.9,2.9)),54:END}
def all_moves():
    d=keyed(45,DIVE); gu=keyed(54,GETUP,d[-1]); return dict(GetUp_L=mirror(gu),GetUp_R=gu,Stand=stand(),Run=run(),Pass=keyed(26,PASS),Shot=keyed(40,SHOT),Tackle=keyed(42,TACKLE),Power=keyed(64,POWER),Dive_L=mirror(d),Dive_R=d,Catch=keyed(40,CATCH),Throw=keyed(46,THROW,{**B0,**HOLD}))
