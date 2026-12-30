"""build.py <scratch> <out folder> : the PRIVATE test copy with the four test modes (user, 2026-12-30). Copies match/ to <scratch>/tm/beshlik, adds logic.js + tmodes.js + pick.js (the 2-second pick) and their imports to the COPY,
then builds the app file with the names of the files that are already online (tools/live.json, the build of 2026-12-28). The game in match/ is never touched.
Writes <out>/p/app-<hash>.js (gzip) and <out>/app.txt (its name). The page 'game_test' is the live page with only the app file swapped (the worker serves it only to the secret test cookie)."""
import sys,os,shutil,subprocess,gzip,hashlib
S=os.path.abspath(sys.argv[1]);O=os.path.abspath(sys.argv[2]);D=os.path.dirname(os.path.abspath(__file__));B=os.path.abspath(D+'/../..');W=S+'/tm';G=W+'/beshlik'
shutil.rmtree(W,ignore_errors=True);os.makedirs(G);shutil.copytree(B+'/match',G+'/match')
for d in('models','ui','test','brand','cards','art'): os.symlink(f'{B}/{d}',f'{G}/{d}')
for f in('logic.js','tmodes.js','pick.js','pickui.js','pickicons.js'): shutil.copy(D+'/'+f,G+'/match/'+f)
# the 2-second pick (user, 2026-12-30): three exact patches in the COPY of game.js, each must match once
g=open(G+'/match/game.js').read()
def patch(a,b):
    global g; assert g.count(a)==1,a; g=g.replace(a,b)
patch("passHold(dt);if(slT>0)","dt=window.PK?window.PK.tick(m,inp,dt,rdt):dt;passHold(dt);if(slT>0)")
patch("function look(p,g,f,dt,k=5){","function look(p,g,f,dt,k=5){{const w=window.PK&&mode==='match'?window.PK.w:0;if(w>.001){p=p.clone().sub(g).multiplyScalar(1+.6*w).add(g);p.z+=2.4*w;f+=6*w}}")
open(G+'/match/game.js','w').write(g+"\nimport './tmodes.js';import './pick.js';\n")
subprocess.run([sys.executable,D+'/tools/app.py',G,S,W+'/app.js'],check=True)
js=open(W+'/app.js','rb').read();n=f'app-{hashlib.sha256(js).hexdigest()[:16]}.js';os.makedirs(O+'/p',exist_ok=True);open(f'{O}/p/{n}','wb').write(gzip.compress(js,9,mtime=0));open(O+'/app.txt','w').write(n);print(n,len(js))
