"""hero.py's Stone in full detail, as arrays for stone_match.py: stone_master.py 1 <out.pkl> (about half a minute)"""
import sys,numpy as np,pickle,time

import hero,tosh; from multiprocessing import Pool
if __name__=='__main__':
    t=time.time(); P=hero.P
    with Pool(4) as p: G0=np.min(p.map(tosh.field,[i for i in range(len(P)) if not P[i][0].startswith('open')],chunksize=1),0)
    print('field',time.time()-t,flush=True)
    with Pool(4,tosh.init,(G0,)) as p: R=sorted(p.imap_unordered(hero.run,range(len(P)),chunksize=1),key=lambda x:x[0])
    out={P[i][0]:dict(bone=P[i][1],mat=P[i][-1],v=v,t=t_,n=n,c=c) for i,v,t_,n,c in R}
    pickle.dump(out,open(sys.argv[2],'wb')); print('done',time.time()-t,sum(len(o['t']) for o in out.values()))
