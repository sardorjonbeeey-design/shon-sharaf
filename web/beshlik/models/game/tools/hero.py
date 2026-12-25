"""what differs from hero to hero: parts, triangle budget, joints. Everything else is shared."""
import pickle,numpy as np
KEEPER={'tree'}                                                   # needs open hands, dives, catch, throw
EXTRA={'wind':{'scarf':['Scarf']},'lightning':{'bolt':['Bolt_R','Bolt_L']},'sand':{'tail':['Turban_Tail'],'knot':['Turban_Knot']}}
QX=dict(scarf=420,bolt=640,tail=260,knot=140)                      # quads
NQ=dict(shirt=1500,shorts=1350,arm=1400,leg=640,boot=1200)
HEAD=dict(ice=5150,fire=5150,water=5200,lightning=4450,wind=4650,sand=4650,tree=4100,shadow=5100,iron=3000)
def quads(k): q={**NQ,**QX,'head':HEAD[k]}; q.update(dict(arm=2000,shirt=1800) if k=='iron' else {}); q.update(dict(arm=1250) if k=='tree' else {}); return q
def load(S,k):
    H=pickle.load(open(f'{S}hull_{k}.pkl','rb')); L=H['lm']; z=lambda r:(812-r)*.01; return H,L,dict(col=z(L['col']),hem=z(L['hem']),sb=z(L['sb']),bt=z(L['bt']),arm=z(L['arm']))
def regions(P,k):
    ex=EXTRA.get(k,{}); used=sum(ex.values(),[]); R=dict(shirt=[n for n in('Shirt','Collar','Number','Number_Back') if n in P],shorts=['Shorts','Stripe_R','Stripe_L'],**ex); arm=('Arm','Sleeve','Cuff','Palm','Finger_1','Finger_2','Finger_3','Finger_4','Thumb')
    for s in'RL': R['arm'+s]=[f'{q}_{s}' for q in arm]; R['leg'+s]=['Leg_'+s]; R['boot'+s]=['Boot_'+s]
    used+=sum(R.values(),[]); R['head']=[n for n in P if n not in used]; return R
HULL=dict(shirt='torso',shorts='shorts',head='head',armR='arm',legR='leg',bootR='boot')
