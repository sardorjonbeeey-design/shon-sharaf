"""remove.py <scratch> <id..> : new moves (../fix/moves.py) into a hero that is already packed. Shape, paint and size are not touched."""
import sys,os,json,numpy as np; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../fix')); import moves as MV
S=sys.argv[1]; SIZE=dict(stone=1.28) # the same sizes as in ../fix/fix.py
for k in sys.argv[2:]:
    z=dict(np.load(f'{S}/hb/{k}_flat.npz')); mt=json.loads(str(z['meta'])); names=mt['names']; par={n:(names[p] if p>=0 else None) for n,p in zip(names,mt['par'])}
    size=SIZE.get(k,.90)
    J={n:v/size for n,v in zip(names,z['J'])}; X=MV.sample(k,J,MV.outline(names,J,par,z['V']/size,z['I'].astype(int),z['W']/255.),names,par)
    for f in('flat','web'):
        p=f'{S}/hb/{k}_{f}.npz'; y=dict(np.load(p)); m=json.loads(str(y['meta'])); m['moves']={}
        for n,q in X.items(): y['q_'+n]=np.round(q['q']*32767).astype('i2'); y['p_'+n]=(q['p']*size).astype('f4'); m['moves'][n]={a:([round(v*size,4) for v in b] if isinstance(b,list) else b*size if a=='speed' else b) for a,b in q.items() if a not in('q','p')}
        y['meta']=np.array(json.dumps(m)); np.savez(p,**y)
    print(k,{n:len(q['q']) for n,q in X.items()},'speed',X['Run']['speed']*size)
