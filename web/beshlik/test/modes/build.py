"""build.py <scratch> <out folder> : the PRIVATE test copy with the four test modes (user, 2026-12-30). Copies match/ to <scratch>/tm/beshlik, adds logic.js + tmodes.js + pick.js (the 2-second pick) and their imports to the COPY,
then builds the app file with the names of the files that are already online (tools/live.json, the build of 2026-12-28). The game in match/ is never touched.
Writes <out>/p/app-<hash>.js (gzip) and <out>/app.txt (its name). The page 'game_test' is the live page with only the app file swapped (the worker serves it only to the secret test cookie)."""
import sys,os,shutil,subprocess,gzip,hashlib
S=os.path.abspath(sys.argv[1]);O=os.path.abspath(sys.argv[2]);D=os.path.dirname(os.path.abspath(__file__));B=os.path.abspath(D+'/../..');W=S+'/tm';G=W+'/beshlik'
shutil.rmtree(W,ignore_errors=True);os.makedirs(G);shutil.copytree(B+'/match',G+'/match')
for d in('models','ui','test','brand','cards','art'): os.symlink(f'{B}/{d}',f'{G}/{d}')
for f in('logic.js','tmodes.js','pick.js','pickui.js','pickicons.js','jobs.js','newheroes.js','nhart.js'): shutil.copy(D+'/'+f,G+'/match/'+f)
# the 2-second pick (user, 2026-12-30): three exact patches in the COPY of game.js, each must match once
g=open(G+'/match/game.js').read()
def patch(a,b):
    global g; assert g.count(a)==1,a; g=g.replace(a,b)
patch("passHold(dt);if(slT>0)","dt=window.PK?window.PK.tick(m,inp,dt,rdt):dt;passHold(dt);if(slT>0)")
patch("function look(p,g,f,dt,k=5){","function look(p,g,f,dt,k=5){{const w=window.PK&&mode==='match'?window.PK.w:0;if(w>.001){p=p.clone().sub(g).multiplyScalar(1+.6*w).add(g);p.z+=2.4*w;f+=6*w}}")
# speed check (user, 2026-12-31 "Start speed check"): test copy only
CO="matchMedia('(pointer:coarse)').matches"
patch("dpr=Math.min(devicePixelRatio||1,2);R.setPixelRatio(dpr);","dpr=Math.min(devicePixelRatio||1,"+CO+"?1.5:2);R.setPixelRatio(dpr);") # phones: 1.5 points per screen point, not 2 (44% fewer pixels to draw)
patch("shF=sun.shadow.camera.far,shS=sun.shadow.mapSize.x;","shF=sun.shadow.camera.far,shS=("+CO+"?1024:sun.shadow.mapSize.x);") # phones: shadow picture 1024, not 2048 (4x fewer points)
SPD="setInterval(()=>{let e=document.getElementById('spd');if(!e){e=document.createElement('div');e.id='spd';e.style.cssText='position:fixed;left:6px;top:calc(env(safe-area-inset-top,0px) + 2px);z-index:2147483647;font:700 11px/1.3 system-ui,sans-serif;color:#3f3;background:rgba(0,0,0,.6);padding:2px 6px;border-radius:5px;pointer-events:none';document.documentElement.appendChild(e)}e.textContent=Math.round(STAT.fps||0)+' fps  q'+QM.level+'  px '+R.getPixelRatio().toFixed(2)+'  sh '+sun.shadow.mapSize.x},500);"
q=open(G+'/match/quality.js').read();A="const slow=f>1/(this.cap?26:33);";B="if(this.level>0&&f<1/(this.cap?28.5:50))"
assert q.count(A)==1 and q.count(B)==1
open(G+'/match/quality.js','w').write(q.replace(A,"const slow=f>1/(this.cap?26:48);").replace(B,"if(this.level>0&&f<1/(this.cap?28.5:57))")) # lighter picture below 48 a second (was 33), back up above 57 (was 50)
# 1-minute matches (user, 2026-12-31). Power charging is the same as the live game (user, 2026-12-31: "No changes on power charges, same as live game!")
sm=open(G+'/match/sim.js').read()
# 5x faster power charging, same rules as live (user, 2026-12-31 "Yes, 5x faster": 1 minute was too short to fill a bar). 5x is a guess.
for a,c in(("*(this.rl.charge||1));if(this.rl.nopow)","*(this.rl.charge||1)*5);if(this.rl.nopow)"),("p.en=Math.min(100,p.en+14)","p.en=Math.min(100,p.en+70)"),("q.en=Math.min(100,q.en+8)","q.en=Math.min(100,q.en+40)"),("sc.en=Math.min(100,sc.en+10)","sc.en=Math.min(100,sc.en+50)"),
  ("this.clock=this.rl.len||F.len","this.clock=F.len"),("len:90,extra:45","len:60,extra:15"),
  # stronger rivals (user, 2026-12-31 "Yes, stronger rivals"; his last two were 7-1 and 9-1 on Easy): rivals always think at least at Hard, and they push harder from a 1-goal lead (was 2). Guesses.
  ("this.c=clips;this.rnd=rnd;this.level=level;","this.c=clips;this.rnd=rnd;this.lv0=level;level=Math.max(2,level);this.level=level;"),
  ("tougher(){const n=this.score[0]-this.score[1]-2;","tougher(){const n=this.score[0]-this.score[1]-1;")):
    assert sm.count(a)==1,a; sm=sm.replace(a,c)
open(G+'/match/sim.js','w').write(sm)
open(G+'/match/game.js','w').write(g+"\nimport './tmodes.js';import './pick.js';import './jobs.js';import './newheroes.js';\n"+SPD+"\n")
subprocess.run([sys.executable,D+'/tools/app.py',G,S,W+'/app.js'],check=True)
js=open(W+'/app.js','rb').read();n=f'app-{hashlib.sha256(js).hexdigest()[:16]}.js';os.makedirs(O+'/p',exist_ok=True);open(f'{O}/p/{n}','wb').write(gzip.compress(js,9,mtime=0));open(O+'/app.txt','w').write(n);print(n,len(js))
