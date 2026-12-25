"""balance.py : size and goalkeeper sums for the 3v3 match (metres, seconds). Simple model: a shot at a random spot of the goal, the keeper reacts, then dives."""
import numpy as np
g=np.random.default_rng(1); N=200000
def saves(goal,keeper,dist=8.,shot=19.):
    W,H=goal; hw,hg,area_arm,react,dive=keeper; y=g.uniform(-W/2+.25,W/2-.25,N)*1.; z=g.uniform(.24,H-.25,N); y0=g.normal(0,.25,N); d=g.normal(dist,1.2,N).clip(4); t=np.hypot(d,y)/g.normal(shot,2,N).clip(12); move=np.clip(t-react,0,None)*dive; dy=np.abs(y-y0); body=dy<hw+.24; reach=np.hypot(np.clip(dy-hw,0,None),np.clip(z-hg,0,None)); return (reach<np.minimum(move,area_arm)+.24).mean()
# keeper: half width, height of the body, longest stretch, reaction, dive speed
STONE=lambda s,v,r=.22:(.90*s,2.46*s*.95,1.9*s,r,v); SLIM=lambda v,r=.16:(.53,2.25*.86,1.7,r,v)
if __name__=='__main__':
    print('chosen: goal 6.0 x 3.2, Stone 1.08 dive 2.6:',f'{saves((6.,3.2),STONE(1.08,2.6,.25)):.0%}','| slim keeper dive 3.6:',f'{saves((6.,3.2),SLIM(3.6,.2)):.0%}','| before, 5.0 x 2.9, same speeds:',f'{saves((5.,2.9),STONE(1.,2.6,.25)):.0%}',f'{saves((5.,2.9),SLIM(3.6,.2)):.0%}')
    for G in((5.,2.9),(5.6,3.1),(6.,3.2),(6.4,3.3)):
        print(G,'Stone 1.0 dive 3/4/5:',*(f'{saves(G,STONE(1,v)):.0%}' for v in(3,4,5)),'| Stone 1.08:',*(f'{saves(G,STONE(1.08,v)):.0%}' for v in(3,4,5)),'| slim 5/6.5/8:',*(f'{saves(G,SLIM(v)):.0%}' for v in(5,6.5,8)),'| standing still share',f'{3.07*1.08**2/(G[0]*G[1]):.0%}')
