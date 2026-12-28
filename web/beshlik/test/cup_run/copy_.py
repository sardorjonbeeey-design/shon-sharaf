"""copy.py: the copy of the game with the rules of the run. Used by build.py and by the simulations."""
import os,shutil,runpy
D=os.path.dirname(os.path.abspath(__file__));B=os.path.abspath(D+'/../..')
def patch(f,L):
    s=open(f).read()
    for a,b in L: assert s.count(a)==1,(os.path.basename(f),s.count(a),a[:90]); s=s.replace(a,b)
    open(f,'w').write(s)
def copy(G):
    shutil.rmtree(G,ignore_errors=True);os.makedirs(G+'/models');shutil.copytree(B+'/match',G+'/match');shutil.copytree(B+'/models/arena',G+'/models/arena')
    for d in('ui','brand','cards','art'): os.symlink(f'{B}/{d}',f'{G}/{d}')
    patch(G+'/match/sim.js',runpy.run_path(D+'/rules.py')['SIM']);shutil.copy(D+'/run.js',G+'/match/run.js')
if __name__=='__main__': import sys; copy(os.path.abspath(sys.argv[1]))
