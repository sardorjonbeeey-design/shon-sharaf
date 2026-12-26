"""Moves of all ten heroes. One source for Blender and the web page: turns per bone [x,y,z] seen from the front (x right, y up, z towards you), sampled at 30 frames a second.
sample(k,J,P) -> {move: dict(q=(frames,bones,4) quaternions xyzw, p=(frames,3) body offset, loop, ...)} in Blender axes and hero units. J joints, P outline points per bone (used to keep him on the ground)."""
import numpy as np; from scipy.spatial.transform import Rotation as R
FPS=30; C=np.array([[1.,0,0],[0,0,-1],[0,1,0]]); pi=np.pi; s,c=np.sin,np.cos
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
EASE=dict(ss=lambda x:x*x*(3-2*x),inn=lambda x:x*x,out=lambda x:1-(1-x)**2,lin=lambda x:x)
# own character of each hero: tempo, bounce, how wide the arms hang, how far he leans
STYLE=dict(stone=dict(t=.72,b=.55,w=.20,l=.6),iron=dict(t=.84,b=.6,w=.16,l=.8),ice=dict(t=1.0,b=1.,w=.0,l=1.),fire=dict(t=1.14,b=1.25,w=.03,l=1.25),lightning=dict(t=1.24,b=1.1,w=.03,l=1.35),water=dict(t=.95,b=1.2,w=.05,l=.9),wind=dict(t=1.18,b=1.4,w=.06,l=1.1),sand=dict(t=.98,b=.9,w=.05,l=1.),shadow=dict(t=1.08,b=.5,w=.04,l=1.5),tree=dict(t=.88,b=.8,w=.08,l=.8))
def sym(**k):
    o={}
    for n,v in k.items():
        if n in('arm','fore','hand','leg','shin','boot'): o[n+'R']=list(v); o[n+'L']=[v[0],-v[1],-v[2]]
        else: o[n]=v
    return o
def mix(a,b,k):
    o={}
    for n in set(a)|set(b): x,y=np.asarray(a.get(n,0.),'f8'),np.asarray(b.get(n,0.),'f8'); o[n]=x+(y-x)*k
    return o
def line(keys): # [(time, pose, ease)]
    def f(t):
        if t<=keys[0][0]: return keys[0][1]
        for (t0,a,_),(t1,b,e) in zip(keys,keys[1:]):
            if t<=t1: return mix(a,b,EASE[e]((t-t0)/(t1-t0)))
        return keys[-1][1]
    return f
def mirror(o):
    q={}
    for n,v in o.items():
        m=n[:-1]+('L' if n[-1]=='R' else 'R') if n[-1] in 'RL' and n[:-1] in('arm','fore','hand','leg','shin','boot') else n; v=np.asarray(v,'f8'); q[m]=-v if n in('roll','x','yaw') else v if v.ndim==0 else v*[1,-1,-1]
    return q
def moves(k):
    Y=STYLE[k]; T,B,w,l=Y['t'],Y['b'],Y['w'],Y['l']; big=k in('stone','iron')
    REST=sym(arm=[.05,0,-w],fore=[-.42,0,.05],leg=[-.05,-.08,-.05],shin=[.10,0,0],boot=[-.05,0,.05],chest=[.03,0,0],head=[-.03,0,0])
    def stand(t): a=2*pi*t/(2.4/T); b=s(a); return mix(REST,{},0)|dict(chest=[.03+.022*b,.05*s(a),0],head=[-.03-.02*b,.10*s(a+.6),0],hips=[0,0,.018*s(a)],armR=[.05+.03*b,0,-w-.03],armL=[.05+.03*b,0,w+.03],legR=[-.07-.01*b,-.10,-.06-.018*s(a)],legL=[-.07-.01*b,.10,.06-.018*s(a)],shinR=[.14+.02*b,0,0],shinL=[.14+.02*b,0,0],bootR=[-.07-.01*b,0,.06],bootL=[-.07-.01*b,0,-.06])
    def ready(t): a=2*pi*t/(1.1/T); b=.5-.5*c(a); return sym(hips=[.28,0,0],chest=[.16,.06*s(a/1),0],head=[-.36,0,0],arm=[-.42-.1*b,0,-.42-w],fore=[-.95,0,.12],hand=[-.25,0,0],leg=[-.92-.12*b,-.16,-.30],shin=[1.02+.2*b,0,0],boot=[-.38-.08*b,0,.28])
    def run(t):
        a=2*pi*t/(.64/T); o=dict(hips=[.13*l,.16*s(a),0],chest=[.13*l,-.36*s(a),0],head=[-.20*l,.2*s(a),0],lift=.10*B*(.5+.5*c(2*a+pi*.35)))
        for N,q,g in(('R',0,-1),('L',pi,1)):
            u,v=s(a+q),c(a+q); up=max(0,v); o['leg'+N]=[(-.85*u-.16)*(.8 if big else 1),0,g*(.05 if big else 0)]; o['shin'+N]=[.22+1.30*up*(.8 if big else 1)+.25*max(0,-u),0,0]; o['boot'+N]=[-.1+.42*max(0,-u)*(1-up),0,0]; o['arm'+N]=[.9*u,0,g*(.12+w)]; o['fore'+N]=[-1.3-.25*u,0,0]
        return o
    A=dict(hips=[.10,.12,0],chest=[.14,-.25,0],head=[-.2,.1,0],legR=[-.75,0,0],shinR=[.55,0,0],bootR=[-.05,0,0],legL=[.65,0,0],shinL=[.65,0,0],bootL=[.35,0,0],armR=[.8,0,-.15-w],foreR=[-1.2,0,0],armL=[-.8,0,.15+w],foreL=[-1.2,0,0])
    Bp=dict(hips=[.12,.2,0],chest=[.10,.25,0],head=[-.2,-.2,0],legR=[.55,0,-.05],shinR=[.9,0,0],bootR=[.4,0,0],legL=[-.80,0,.08],shinL=[.45,0,0],bootL=[.1,0,0],armR=[.2,0,-.5-w],foreR=[-.7,0,0],armL=[-.6,0,.7],foreL=[-.4,0,0])
    BK=dict(hips=[-.06,.40,.06],chest=[-.12,.45,0],head=[.10,-.60,0],legR=[.85,0,-.16],shinR=[1.25,0,0],bootR=[.6,0,0],legL=[-.42,0,.10],shinL=[.42,0,0],bootL=[.06,0,0],armR=[.85,0,-.6],foreR=[-.4,0,0],armL=[-1.0,0,1.0],foreL=[-.2,0,0])
    HIT=dict(hips=[-.04,-.05,.08],chest=[.20,-.05,0],head=[.10,.05,0],legR=[-.38,0,.02],shinR=[.22,0,0],bootR=[.62,0,0],legL=[-.10,0,.10],shinL=[.38,0,0],bootL=[-.24,0,0],armR=[-.3,0,-.7],foreR=[-.4,0,0],armL=[.3,0,.8],foreL=[-.3,0,0])
    TH=dict(hips=[-.20,-.35,.10],chest=[.24,-.42,0],head=[-.02,.45,0],legR=[-1.50,0,.18],shinR=[.10,0,0],bootR=[.80,0,0],legL=[.12,0,.08],shinL=[.12,0,0],bootL=[.10,0,0],armR=[-1.0,0,-.7],foreR=[-.5,0,0],armL=[1.0,0,.6],foreL=[-.3,0,0])
    shot=line([(0,A,'ss'),(.26,Bp,'ss'),(.50,BK,'ss'),(.70,HIT,'inn'),(.90,TH,'out'),(1.12,TH,'ss'),(1.6,REST,'ss')])
    RD=ready(0); # goalkeeper's dive to his left (+x): crouch, push, stretch, land, get up
    push=dict(hips=[.18,0,0],chest=[.10,.10,-.20],head=[-.2,.1,.1],armR=[-1.2,0,-.9],foreR=[-.6,0,0],armL=[-.9,0,1.4],foreL=[-.4,0,0],legR=[-.25,0,-.55],shinR=[.45,0,0],bootR=[-.1,0,.35],legL=[-1.35,0,.35],shinL=[1.45,0,0],bootL=[-.1,0,0],roll=-.45,x=.7)
    fly=dict(hips=[0,0,-.05],chest=[-.08,.12,-.14],head=[-.05,.15,.38],armR=[-.55,0,-2.75],foreR=[-.18,0,0],armL=[-.45,0,2.65],foreL=[-.12,0,0],handR=[-.2,0,0],handL=[-.2,0,0],legR=[.10,0,-.32],shinR=[.35,0,0],bootR=[.5,0,0],legL=[-.75,0,.02],shinL=[1.05,0,0],bootL=[.4,0,0],roll=-1.28,x=2.2,lift=.75)
    land=dict(fly,roll=-1.50,x=2.85,lift=0.,armR=[-.75,0,-2.45],armL=[-.40,0,2.55],chest=[.05,.10,-.05],legR=[-.25,0,-.16],shinR=[.55,0,0])
    kneel=dict(hips=[.45,0,0],chest=[.35,-.1,0],head=[-.45,0,0],armR=[-1.0,0,-.35],foreR=[-.5,0,0],armL=[-1.05,0,.45],foreL=[-.35,0,0],legR=[-1.45,0,-.25],shinR=[1.75,0,0],bootR=[-.3,0,.2],legL=[-.65,0,.15],shinL=[1.95,0,0],bootL=[.75,0,0],roll=-.22,x=2.55,lift=0.)
    end=dict(ready(0),x=2.5)
    dive=line([(0,dict(RD),'ss'),(.14,mix(RD,sym(hips=[.42,0,0],chest=[.22,0,0],head=[-.45,0,0],arm=[-.3,0,-.5],fore=[-1.0,0,0],leg=[-1.2,-.1,-.3],shin=[1.45,0,0],boot=[-.55,0,.28]),1),'ss'),(.34,push,'inn'),(.62,fly,'lin'),(.92,land,'out'),(1.30,land,'ss'),(1.85,kneel,'ss'),(2.35,end,'ss'),(2.6,end,'ss')])
    def joy(t):
        u=t%.8/.8; j=np.clip((u-.22)/.56,0,1); up=ss(.12,.36,u)*(1-ss(.70,.95,u)); g=1 if int(t/.8)%2 else -1; lo=sym(hips=[.22,0,0],chest=[.10,0,0],head=[-.25,0,0],arm=[-.3,0,-.7],fore=[-1.5,0,0],leg=[-.75,-.05,-.12],shin=[1.35,0,0],boot=[-.6,0,.1]); hi=sym(hips=[-.05,.12*g,0],chest=[-.16,.18*g,0],head=[.06,-.1*g,0],arm=[-.75,0,-2.05-w] if big else [-.30,0,-1.50],fore=[-.75,0,.30] if big else [-.25,0,-.75],leg=[-.12,0,-.12],shin=[.35,0,0],boot=[.45,0,0]); o=mix(lo,hi,up); o['lift']=1.15*B**.5*4*j*(1-j)*(.55 if big else 1); return o
    # match moves: side-foot pass, sliding tackle, slip on ice, keeper's side steps, sad
    PB=dict(hips=[.04,.25,.03],chest=[.02,.22,0],head=[.12,-.25,0],legR=[.55,0,-.10],shinR=[.80,0,0],bootR=[.2,-.5,0],legL=[-.30,0,.08],shinL=[.35,0,0],bootL=[-.02,0,0],armR=[.5,0,-.45-w],foreR=[-.5,0,0],armL=[-.6,0,.7],foreL=[-.4,0,0])
    PH=dict(hips=[.02,-.05,.05],chest=[.14,-.10,0],head=[.10,.05,0],legR=[-.45,-.75,-.04],shinR=[.18,0,0],bootR=[-.10,-.35,0],legL=[-.12,0,.08],shinL=[.34,0,0],bootL=[-.20,0,0],armR=[-.2,0,-.6-w],foreR=[-.5,0,0],armL=[.25,0,.6],foreL=[-.4,0,0])
    PF=dict(PH,hips=[-.08,-.18,.05],chest=[.12,-.22,0],head=[-.05,.2,0],legR=[-.95,-.55,.04],shinR=[.12,0,0],legL=[.05,0,.08],shinL=[.18,0,0],bootL=[.05,0,0])
    pas=line([(0,A,'ss'),(.18,PB,'ss'),(.36,PH,'inn'),(.52,PF,'out'),(.62,PF,'ss'),(.95,REST,'ss')])
    SL=dict(hips=[-1.22,.25,.05],chest=[.50,-.15,0],head=[.55,-.15,0],legR=[-.30,0,-.10],shinR=[.04,0,0],bootR=[.10,0,0],legL=[-.95,0,.34],shinL=[1.45,0,0],bootL=[.25,0,0],armR=[-.4,0,-.9],foreR=[-.7,0,0],armL=[.9,0,.75],foreL=[-.35,0,0])
    tac=line([(0,A,'ss'),(.16,mix(A,SL,.7),'ss'),(.26,SL,'out'),(.62,dict(SL,hips=[-1.14,.25,.05]),'ss'),(.84,sym(hips=[.40,0,0],chest=[.25,0,0],head=[-.45,0,0],arm=[-.4,0,-.5],fore=[-.7,0,0],leg=[-1.25,0,-.15],shin=[1.6,0,0],boot=[-.5,0,.1]),'ss'),(1.1,REST,'ss')])
    S1=dict(hips=[-.35,.1,.08],chest=[-.10,0,0],head=[.25,0,0],armR=[-.9,0,-1.7],foreR=[-.4,0,0],armL=[-.7,0,1.9],foreL=[-.3,0,0],legR=[-1.05,0,-.12],shinR=[.30,0,0],bootR=[.2,0,0],legL=[-.55,0,.25],shinL=[.85,0,0],bootL=[.1,0,0],lift=.35)
    S2=dict(hips=[-1.28,.1,.04],chest=[.50,0,0],head=[.55,0,0],armR=[.55,0,-.85],foreR=[-.4,0,0],armL=[.55,0,.85],foreL=[-.4,0,0],legR=[-.34,0,-.26],shinR=[.25,0,0],bootR=[.05,0,0],legL=[-.62,0,.30],shinL=[.95,0,0],bootL=[.0,0,0],lift=0.)
    fal=line([(0,ready(0),'ss'),(.22,S1,'out'),(.46,S2,'inn'),(1.1,S2,'ss'),(1.45,sym(hips=[.45,0,0],chest=[.3,0,0],head=[-.5,0,0],arm=[-.7,0,-.4],fore=[-.6,0,0],leg=[-1.4,0,-.2],shin=[1.8,0,0],boot=[-.55,0,.1]),'ss'),(1.8,ready(0),'ss')])
    def side(t): a=2*pi*t/(.52/T); return ready(0)|dict(legR=[-.80,-.12,-.30-.26*s(a)],legL=[-.80,.12,.30-.26*s(a)],bootR=[-.36,0,.28+.2*s(a)],bootL=[-.36,0,-.28+.2*s(a)],shinR=[.95+.35*max(0,c(a)),0,0],shinL=[.95+.35*max(0,-c(a)),0,0],hips=[.26,0,.05*s(a)],lift=.05*(.5-.5*c(2*a)))
    def sad(t): a=2*pi*t/(3.2/T); b=s(a); return sym(hips=[.05,0,0],chest=[.34+.03*b,.04*s(a),0],head=[.42+.03*b,.12*s(a),0],arm=[-.18+.02*b,0,-.02-w],fore=[-.15,0,0],leg=[-.12,-.06,-.07],shin=[.18,0,0],boot=[-.10,0,.07])
    tk=.70/T**.5; sc=T**.5
    out={'Stand':(stand,2.4/T,True,{}),'Run':(run,.64/T,True,dict(speed=1)),'Shot':(lambda t:shot(t*sc),1.6/sc,False,dict(plant=(.40/sc,1.2/sc,'L'),hit=tk)),'Ready':(ready,1.1/T,True,{}),'Dive_L':(dive,2.6,False,dict(flat=1)),'Dive_R':(lambda t:mirror(dive(t)),2.6,False,dict(flat=1)),'Celebrate':(joy,1.6,True,{}),'Pass':(lambda t:pas(t*sc),.95/sc,False,dict(plant=(.22/sc,.62/sc,'L'),hit=.36/sc)),'Tackle':(tac,1.1,False,{}),'Fall':(fal,1.8,False,{}),'Side':(side,.52/T,True,{}),'Sad':(sad,3.2/T,True,{})}
    if k in OWN: out.update(OWN[k](REST,A,Bp,HIT))
    return out
# ---- second pass, hero by hero (user, 2026-12-26: movement, Ice first). Ice = smooth and quick: long strides, deep back-swing, low slide
def own(REST,A,Bp,HIT,D={}): # the numbers are Ice; D changes them for the others
    g_=D.get; hx,cx,nx=g_('lean',(.19,.15,-.30)); hy,cy=g_('twist',(.24,.55)); sw=g_('sway',.05); st,kn=g_('step',(1.08,1.72)); am,ow,el=g_('arms',(1.15,.14,-1.50)); up=g_('lift',.17); per=g_('per',.56); back=g_('trail')
    def run(t):
        a=2*pi*t/per; o=dict(hips=[hx,hy*s(a),sw*c(a)],chest=[cx,-cy*s(a),-.8*sw*c(a)],head=[nx,.55*cy*s(a),0],lift=up*(.5+.5*c(2*a+pi*.35)))
        for N,q,g in(('R',0,-1),('L',pi,1)):
            u=s(a+q); o['leg'+N]=[-st*u-.24,0,g*g_('wide',0)]; o['shin'+N]=[.16+kn*max(0,c(a+q-.30))**1.2+.22*max(0,-u),0,0]; o['boot'+N]=[-.12+.62*max(0,-u),0,0]; o['arm'+N]=[1.05+.10*s(2*a),0,g*.38] if back else [am*u,0,g*ow]; o['fore'+N]=[-.22,0,0] if back else [el-(0 if g_('piston') else .30)*u,0,0]; o['hand'+N]=[-.1,0,0]
        return o
    BK=dict(hips=[-.04,.55,.08],chest=[-.24,.60,0],head=[.16,-.80,0],legR=[1.15,0,-.24],shinR=[1.75,0,0],bootR=[.7,0,0],legL=[-.52,0,.14],shinL=[.56,0,0],bootL=[.02,0,0],armR=[1.0,0,-.95],foreR=[-.5,0,0],armL=[-1.15,0,1.30],foreL=[-.15,0,0])|g_('BK',{})
    HT=dict(HIT,hips=[-.04,-.10,.10],chest=[.26,-.12,0],armR=[-.45,0,-.9],armL=[.5,0,1.05])|g_('HT',{})
    TH=dict(hips=[-.22,-.50,.12],chest=[.32,-.60,0],head=[-.05,.65,0],legR=[-1.80,0,.26],shinR=[.06,0,0],bootR=[.85,0,0],legL=[.30,0,.08],shinL=[.30,0,0],bootL=[.55,0,0],armR=[-1.25,0,-.8],foreR=[-.45,0,0],armL=[1.25,0,.75],foreL=[-.3,0,0],lift=.24)|g_('TH',{})
    LD=dict(hips=[.16,-.25,0],chest=[.22,-.2,0],head=[-.25,.2,0],legR=[-.75,0,0],shinR=[.85,0,0],bootR=[-.1,0,0],legL=[-.15,0,.06],shinL=[.60,0,0],bootL=[-.35,0,0],armR=[-.3,0,-.5],foreR=[-.8,0,0],armL=[.4,0,.5],foreL=[-.8,0,0],lift=0.)|g_('LD',{})
    shot=line([(0,A,'ss'),(.22,Bp,'ss'),(g_('snap',.48),BK,'ss'),(.66,HT,'inn'),(.86,TH,'out'),(1.14,LD,'ss'),(1.5,REST,'ss')])
    DR=dict(hips=[-.55,.2,.05],chest=[.40,-.1,0],head=[.10,0,0],legR=[-.95,0,-.06],shinR=[.55,0,0],bootR=[-.2,0,0],legL=[-.85,.6,.25],shinL=[1.75,0,0],bootL=[.2,0,0],armR=[-.7,0,-.8],foreR=[-.6,0,0],armL=[.9,0,.7],foreL=[-.3,0,0])|g_('DR',{})
    SL=dict(hips=[-1.36,.32,.10],chest=[.58,-.25,.06],head=[.66,-.10,0],legR=[-.20,0,-.06],shinR=[.02,0,0],bootR=[-.05,0,0],legL=[-1.10,1.2,.25],shinL=[1.90,0,0],bootL=[.4,0,0],armR=[-.85,0,-1.15],foreR=[-.4,0,0],armL=[.75,0,.80],foreL=[-.10,0,0])|g_('SL',{}) # hip on the grass
    KN=dict(hips=[.30,.1,0],chest=[.34,-.1,0],head=[-.42,0,0],legR=[-1.50,0,-.10],shinR=[1.45,0,0],bootR=[-.1,0,0],legL=[.20,0,.10],shinL=[1.60,0,0],bootL=[.75,0,0],armR=[-.9,0,-.3],foreR=[-.8,0,0],armL=[-.2,0,.6],foreL=[-.4,0,0])|g_('KN',{})
    tac=line([(0,A,'ss'),(.13,DR,'ss'),(.24,SL,'out'),(.60,dict(SL,hips=g_('SLh',[-1.30,.26,.08]),armR=SL['armR'] if D else [-1.0,0,-1.3]),'ss'),(.80,KN,'ss'),(1.02,LD,'ss'),(1.1,REST,'ss')])
    ST=dict(hips=[-.36,.30,0],chest=[.10,-.25,0],head=[.12,-.05,0],legR=[-.92,0,-.16],shinR=[.40,0,0],bootR=[.0,0,0],legL=[-.38,0,.26],shinL=[1.10,0,0],bootL=[-.25,0,0],armR=[-.6,0,-1.05],foreR=[-.5,0,0],armL=[.35,0,1.1],foreL=[-.5,0,0])|g_('ST',{})
    stop=line([(0,mix(A,ST,.35),'ss'),(.11,ST,'out'),(.26,dict(ST,hips=[-.24,.25,0],shinR=[.62,0,0],shinL=[1.25,0,0]),'ss'),(.60,REST,'ss')])
    U1=dict(hips=[.48,.20,.05],chest=[.36,-.25,0],head=[-.50,0,0],legR=[-.95,0,-.05],shinR=[.65,0,0],bootR=[.1,0,0],legL=[.85,0,.05],shinL=[.60,0,0],bootL=[.45,0,0],armR=[-1.4,0,-1.2],foreR=[-.3,0,0],armL=[.9,0,1.4],foreL=[-.3,0,0])|g_('U1',{})
    U2=dict(hips=[.80,-.20,-.05],chest=[.48,.25,0],head=[-.75,0,0],legR=[.35,0,-.12],shinR=[1.05,0,0],bootR=[.55,0,0],legL=[-1.65,0,.14],shinL=[1.30,0,0],bootL=[-.1,0,0],armR=[.7,0,-1.3],foreR=[-.3,0,0],armL=[-1.5,0,.45],foreL=[-.1,0,0])|g_('U2',{})
    U3=dict(hips=[.35,.1,0],chest=[.25,0,0],head=[-.45,0,0],legR=[-1.05,0,-.05],shinR=[.95,0,0],bootR=[-.1,0,0],legL=[.40,0,.05],shinL=[.75,0,0],bootL=[.4,0,0],armR=[-.5,0,-.8],foreR=[-.8,0,0],armL=[.5,0,.8],foreL=[-.8,0,0])|g_('U3',{})
    stu=line([(0,A,'ss'),(.13,U1,'out'),(.33,U2,'ss'),(.55,U3,'ss'),(.75,REST,'ss')])
    return {'Run':(run,per,True,dict(speed=g_('quick',1))),'Shot':(shot,1.5,False,dict(plant=(.38,.80,'L'),hit=.66)),'Tackle':(tac,1.1,False,{}),'Stop':(stop,.6,False,{}),'Stumble':(stu,.75,False,{})}
OWN_=dict(ice={},
 # wild: high knees, arms everywhere, jumps into the shot
 fire=dict(quick=.92,per=.50,lean=(.26,.16,-.38),twist=(.32,.72),sway=-.09,step=(1.15,1.85),arms=(1.35,.36,-1.20),lift=.24,
  BK=dict(chest=[-.34,.75,0],armR=[1.2,0,-1.25],armL=[-1.3,0,1.6],legR=[1.25,0,-.30]),TH=dict(legR=[-1.95,0,.30],legL=[.55,0,.10],shinL=[.75,0,0],armR=[-1.4,0,-1.3],armL=[1.4,0,1.3],lift=.46),SL=dict(armR=[-1.7,0,-1.5]),ST=dict(armR=[-1.2,0,-1.6],armL=[.9,0,1.6],chest=[.18,-.45,0]),U1=dict(armR=[-1.9,0,-1.3],armL=[1.3,0,1.6])),
 # sharp: very low, quick feet, elbows tight, the leg snaps late
 lightning=dict(quick=.83,per=.42,lean=(.34,.20,-.50),twist=(.18,.36),sway=.03,step=(1.12,1.95),arms=(1.25,.08,-1.75),lift=.08,snap=.53,
  BK=dict(armR=[.8,0,-.45],armL=[-1.0,0,.7]),TH=dict(legR=[-2.0,0,.12],chest=[.24,-.45,0],lift=.14),ST=dict(hips=[-.50,.45,0],legR=[-1.15,0,-.12],shinR=[.35,0,0],legL=[-.45,0,.30],shinL=[1.45,0,0],armR=[-.4,0,-.6],armL=[.5,0,.6])),
 # gliding: leans far forward, arms trail behind, hardly leaves the grass, slides on both legs
 shadow=dict(quick=1.9,per=.62,lean=(.40,.24,-.58),twist=(.10,.16),sway=.02,step=(1.08,1.30),lift=.02,trail=1,
  BK=dict(hips=[.10,.60,.08],shinL=[.80,0,0],legL=[-.70,0,.14],armR=[1.2,0,-.5],armL=[.9,0,.6]),TH=dict(hips=[-.10,-1.0,.10],chest=[.30,-.7,0],legR=[-1.40,0,.50],armR=[.6,0,-.9],armL=[1.2,0,.9],lift=.04),SL=dict(legL=[-.25,0,.16],shinL=[.10,0,0],bootL=[.10,0,0],armR=[.75,0,-.80]),ST=dict(hips=[-.20,.55,0],chest=[.05,-.4,0],armR=[.7,0,-.6],foreR=[-.2,0,0],armL=[.7,0,.6],foreL=[-.2,0,0])),
 # swinging: loose shoulders and hips, curls the ball with a round leg
 sand=dict(per=.62,lean=(.14,.10,-.20),twist=(.36,.64),sway=-.16,step=(1.02,1.45),arms=(.95,.32,-.85),lift=.12,
  BK=dict(hips=[-.02,.80,.12],legR=[1.05,0,-.45],armL=[-.9,0,1.6]),TH=dict(hips=[-.18,-.85,.14],chest=[.22,-.85,0],head=[-.05,.95,0],legR=[-1.45,0,.58],armR=[-.9,0,-1.2],armL=[1.1,0,1.3],lift=.12),ST=dict(hips=[-.28,.60,.08],chest=[.08,-.70,0],head=[.05,.25,0])),
 # a machine: stiff back, elbows locked, straight leg like a hammer, tackles on one knee
 iron=dict(per=.66,lean=(.08,.05,-.10),twist=(.08,.14),sway=-.07,step=(.88,1.05),arms=(.78,.30,-1.57),lift=.03,piston=1,wide=.05,snap=.50,
  BK=dict(hips=[.02,.25,.05],chest=[-.02,.20,0],head=[.02,-.30,0],legR=[1.20,0,-.12],shinR=[.45,0,0],armR=[.5,0,-.7],foreR=[-1.3,0,0],armL=[-.8,0,.8],foreL=[-1.3,0,0]),TH=dict(hips=[-.06,-.15,.06],chest=[.12,-.15,0],head=[-.05,.2,0],legR=[-1.35,0,.10],shinR=[.0,0,0],legL=[-.05,0,.08],shinL=[.20,0,0],bootL=[-.1,0,0],armR=[-.8,0,-.7],foreR=[-1.3,0,0],armL=[.6,0,.7],foreL=[-1.3,0,0],lift=0.),
  DR=dict(hips=[.10,.1,0],chest=[.22,0,0],head=[-.25,0,0],legR=[-1.1,0,-.05],shinR=[.9,0,0],legL=[.15,0,.1],shinL=[1.2,0,0]),SL=dict(hips=[.02,.15,0],chest=[.30,-.10,0],head=[-.30,0,0],legR=[-1.42,0,-.05],shinR=[.92,0,0],bootR=[.42,0,0],legL=[.12,0,.12],shinL=[1.62,0,0],bootL=[.9,0,0],armR=[-.5,0,-.7],foreR=[-1.3,0,0],armL=[.4,0,.7],foreL=[-1.3,0,0]),SLh=[.06,.12,0],
  ST=dict(hips=[-.12,.08,0],chest=[.16,-.05,0],head=[-.05,0,0],legR=[-.65,0,-.14],shinR=[.75,0,0],legL=[-.45,0,.16],shinL=[.80,0,0],armR=[-.4,0,-.6],foreR=[-1.4,0,0],armL=[-.4,0,.6],foreL=[-1.4,0,0]),
  U1=dict(hips=[.30,.1,.03],chest=[.22,-.1,0],head=[-.35,0,0],armR=[-.8,0,-.8],armL=[.5,0,.9],legL=[.55,0,.05]),U2=dict(hips=[.38,-.1,-.03],chest=[.28,.1,0],head=[-.45,0,0],legL=[-1.05,0,.12],shinL=[1.0,0,0],armR=[.4,0,-.8],armL=[-.8,0,.6])),
 # flowing: rolls through the hips like a wave, soft knees, the kick swings up in one curve
 water=dict(per=.60,lean=(.16,.12,-.24),twist=(.34,.62),sway=-.12,step=(1.04,1.60),arms=(1.05,.26,-1.05),lift=.15,
  BK=dict(hips=[-.10,.65,.10],chest=[-.30,.62,0],armR=[.9,0,-1.2],armL=[-1.1,0,1.45]),TH=dict(hips=[-.24,-.60,.14],chest=[.26,-.70,0],legR=[-1.85,0,.36],shinR=[.18,0,0],armR=[-1.1,0,-1.1],armL=[1.2,0,1.1],lift=.20),SL=dict(armR=[-1.2,0,-1.3],armL=[.7,0,1.0]),ST=dict(hips=[-.30,.40,.05],chest=[.06,-.45,0],shinR=[.55,0,0],shinL=[1.25,0,0])),
 # light: long floating jumps, arms open like wings, hardly touches the grass
 wind=dict(quick=1.12,per=.58,lean=(.18,.10,-.24),twist=(.22,.44),sway=-.05,step=(1.18,1.62),arms=(.80,.62,-.55),lift=.36,
  BK=dict(chest=[-.28,.55,0],armR=[.7,0,-1.5],foreR=[-.2,0,0],armL=[-.8,0,1.7]),TH=dict(legR=[-1.90,0,.24],legL=[.45,0,.08],shinL=[.60,0,0],armR=[-.8,0,-1.6],foreR=[-.2,0,0],armL=[.8,0,1.6],foreL=[-.2,0,0],lift=.55),LD=dict(armR=[-.2,0,-.9],armL=[.2,0,.9]),SL=dict(armR=[-1.0,0,-1.6],foreR=[-.1,0,0]),ST=dict(hips=[-.26,.25,0],armR=[-.3,0,-1.5],foreR=[-.2,0,0],armL=[-.1,0,1.5],foreL=[-.2,0,0]),U2=dict(armR=[.4,0,-1.6],armL=[-1.0,0,1.2])),
 # solid: wide sure steps, sways like a tree in the wind
 tree=dict(per=.68,lean=(.12,.12,-.20),twist=(.16,.36),sway=-.13,step=(.88,1.15),arms=(.80,.32,-1.05),lift=.06,wide=.07,TH=dict(legR=[-1.15,0,.14],lift=0.),ST=dict(hips=[-.20,.15,0],chest=[.20,-.1,0])),
 # heavy: rolls from side to side, long arms, the ground feels him
 stone=dict(per=.84,lean=(.22,.26,-.42),twist=(.14,.42),sway=-.17,step=(.80,1.0),arms=(.65,.52,-.70),lift=.04,wide=.10,TH=dict(legR=[-1.0,0,.12],lift=0.),ST=dict(hips=[-.16,.12,0],chest=[.28,-.1,0],armR=[-.6,0,-.9],armL=[-.4,0,.9])))
OWN={k:(lambda *a,D=D:own(*a,D)) for k,D in OWN_.items()}
BN=dict(armR='upper_R',armL='upper_L',foreR='fore_R',foreL='fore_L',handR='hand_R',handL='hand_L',legR='thigh_R',legL='thigh_L',shinR='shin_R',shinL='shin_L',bootR='foot_R',bootL='foot_L',hips='hips',chest='chest',head='head')
def fk(J,names,par,Q,p): # Q (bones,4) in Blender axes -> rotation and position of every bone
    G={}; 
    for i,n in enumerate(names):
        r=R.from_quat(Q[i]).as_matrix(); q=par[n]
        if q is None: G[n]=(r,np.asarray(J[n],'f8')+p)
        else: a,b=G[q]; G[n]=(a@r,a@(np.asarray(J[n],'f8')-J[q])+b)
    return G
def outline(names,J,par,V,I,W): # V points, I/W weights: 26 outermost points of every bone
    D=np.array([[x,y,z] for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1) if x or y or z],'f8'); P={}
    for i,n in enumerate(names):
        m=(W*(I==i)).sum(1)>.55
        if m.any(): v=V[m]; P[n]=v[np.unique((v@D.T).argmax(0))]-np.asarray(J[n])
    return P
def sample(k,J,P,names,par):
    out={}; ix={n:i for i,n in enumerate(names)}
    def low(G,only=None): return min(((v@r.T+b)[:,2].min() for n,(r,b) in G.items() if n in P and (only is None or n in only) for v in[P[n]]))
    for name,(f,dur,loop,x) in moves(k).items():
        n=max(2,round(dur*FPS)); Qs=np.zeros((n+(not loop),len(names),4)); Ps=np.zeros((len(Qs),3)); L=[]; toe=[]
        for i in range(len(Qs)):
            o=f(i*dur/n); Q=np.tile([0,0,0,1.],(len(names),1))
            for a,b in BN.items():
                e=o.get(a)
                if e is not None: Q[ix[b]]=R.from_matrix(C@R.from_euler('XYZ',e).as_matrix()@C.T).as_quat()
            h=R.from_quat(Q[ix['chest']]).as_rotvec(); Q[ix['chest']]=R.from_rotvec(h*.55).as_quat(); Q[ix['spine']]=R.from_rotvec(h*.45).as_quat(); h=R.from_quat(Q[ix['head']]).as_rotvec(); Q[ix['neck']]=R.from_rotvec(h*.4).as_quat(); Q[ix['head']]=R.from_rotvec(h*.6).as_quat()
            for N in 'RL': Q[ix['sho_'+N]]=R.from_rotvec(R.from_quat(Q[ix['upper_'+N]]).as_rotvec()*.42).as_quat()
            r=float(o.get('roll',0)); Q[ix['root']]=R.from_matrix(C@R.from_euler('XYZ',[0,float(o.get('yaw',0)),r]).as_matrix()@C.T).as_quat()
            # the body turns around the hips, not around the feet
            hp=np.asarray(J['hips'],'f8'); rr=R.from_quat(Q[ix['root']]).as_matrix(); p=np.array([float(o.get('x',0)),0,0])+hp-rr@hp; p[2]=0; G=fk(J,names,par,Q,p); g=low(G); p[2]=-g+float(o.get('lift',0)); Qs[i]=Q; Ps[i]=p; L.append({m:(a,b+[0,0,p[2]]) for m,(a,b) in G.items()})
        if 'plant' in x: # the standing foot stays where it is
            t0,t1,N=x['plant']; A=np.array([g['foot_'+N][1][:2] for g in L]); a,b=[int(round(t*n/dur)) for t in(t0,t1)]; d=np.zeros((len(Qs),2)); d[a:b+1]=A[a]-A[a:b+1]; d[b+1:]=d[b]; v=np.array([0,-3.4])*STYLE[k]['t']**.5; u=(np.arange(a)-a)*dur/n; d[:a]=u[:,None]*v; e=ss(b,len(Qs)-1,np.arange(len(Qs)))[:,None]; Ps[:,:2]+=d
        if 'speed' in x: # how fast the grass passes under the standing foot
            m=96; v=[]
            def feet(t):
                o=f(t); Q=np.tile([0,0,0,1.],(len(names),1))
                for a,b in BN.items():
                    if a in o: Q[ix[b]]=R.from_matrix(C@R.from_euler('XYZ',o[a]).as_matrix()@C.T).as_quat()
                G=fk(J,names,par,Q,np.zeros(3)); return [(P['foot_'+N]@G['foot_'+N][0].T+G['foot_'+N][1]) for N in 'RL']
            A=[feet(i*dur/m) for i in range(m+1)]
            for a,b in zip(A,A[1:]): i=int(a[1][:,2].min()<a[0][:,2].min()); q=a[i][:,2].argmin(); v.append((b[i][q,1]-a[i][q,1])*m/dur)
            x=dict(speed=float(np.median(v))*x['speed'])
        if 'hit' in x: i=int(round(x['hit']*n/dur)); g=L[i]['foot_R']; w=(P['foot_R']@g[0].T+g[1]); w[:,:2]+=Ps[i,:2]-(Ps[i,:2]*0); x=dict(hit=i,toe=w[w[:,1].argmin()].tolist())
        for j in range(1,len(Qs)): fl=(Qs[j]*Qs[j-1]).sum(1)<0; Qs[j][fl]*=-1
        out[name]=dict(q=Qs,p=Ps,loop=loop,**{a:b for a,b in x.items() if a not in('plant','flat')})
    return out
