"""build.py <scratch> <out folder> : the PRIVATE test copy with the four test modes (user, 2026-12-30). Copies match/ to <scratch>/tm/beshlik, adds logic.js + tmodes.js and one import to the COPY,
then builds the app file with the names of the files that are already online (tools/live.json, the build of 2026-12-28). The game in match/ is never touched.
Writes <out>/p/app-<hash>.js (gzip) and <out>/app.txt (its name). The page 'game_test' is the live page with only the app file swapped (the worker serves it only to the secret test cookie)."""
import sys,os,shutil,subprocess,gzip,hashlib
S=os.path.abspath(sys.argv[1]);O=os.path.abspath(sys.argv[2]);D=os.path.dirname(os.path.abspath(__file__));B=os.path.abspath(D+'/../..');W=S+'/tm';G=W+'/beshlik'
shutil.rmtree(W,ignore_errors=True);os.makedirs(G);shutil.copytree(B+'/match',G+'/match')
for d in('models','ui','test','brand','cards','art'): os.symlink(f'{B}/{d}',f'{G}/{d}')
for f in('logic.js','tmodes.js'): shutil.copy(D+'/'+f,G+'/match/'+f)
with open(G+'/match/game.js','a') as f: f.write("\nimport './tmodes.js';\n")
subprocess.run([sys.executable,D+'/tools/app.py',G,S,W+'/app.js'],check=True)
js=open(W+'/app.js','rb').read();n=f'app-{hashlib.sha256(js).hexdigest()[:16]}.js';os.makedirs(O+'/p',exist_ok=True);open(f'{O}/p/{n}','wb').write(gzip.compress(js,9,mtime=0));open(O+'/app.txt','w').write(n);print(n,len(js))
