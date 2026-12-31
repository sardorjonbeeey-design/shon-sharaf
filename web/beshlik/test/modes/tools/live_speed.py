"""live_speed.py <1|0> <out dir> : the app file for EVERYONE (page 'game') = live Dec 28 build plus the three speed fixes (user, 2026-12-31 'Yes, make it live'): phones 1.5 pixel ratio, 1024 shadows, quality reacts below 48 fps. 0 = unchanged build (hash ed30b08c8f8c32a8). Needs <scratch> /home/user/sc like build.py."""
import sys,os,shutil,subprocess,gzip,hashlib
B=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..');S='/home/user/sc';W=S+'/lv';G=W+'/beshlik';patch_on=sys.argv[1]=='1';O=sys.argv[2]
shutil.rmtree(W,ignore_errors=True);os.makedirs(G);shutil.copytree(B+'/match',G+'/match')
for d in('models','ui','test','brand','cards','art'): os.symlink(f'{B}/{d}',f'{G}/{d}')
if patch_on:
    g=open(G+'/match/game.js').read();CO="matchMedia('(pointer:coarse)').matches"
    def rep(s,a,b):
        assert s.count(a)==1,a;return s.replace(a,b)
    g=rep(g,"dpr=Math.min(devicePixelRatio||1,2);R.setPixelRatio(dpr);","dpr=Math.min(devicePixelRatio||1,"+CO+"?1.5:2);R.setPixelRatio(dpr);")
    g=rep(g,"shF=sun.shadow.camera.far,shS=sun.shadow.mapSize.x;","shF=sun.shadow.camera.far,shS=("+CO+"?1024:sun.shadow.mapSize.x);")
    open(G+'/match/game.js','w').write(g)
    q=open(G+'/match/quality.js').read();q=rep(q,"const slow=f>1/(this.cap?26:33);","const slow=f>1/(this.cap?26:48);");q=rep(q,"if(this.level>0&&f<1/(this.cap?28.5:50))","if(this.level>0&&f<1/(this.cap?28.5:57))");open(G+'/match/quality.js','w').write(q)
subprocess.run([sys.executable,B+'/test/modes/tools/app.py',G,S,W+'/app.js'],check=True)
js=open(W+'/app.js','rb').read();n=f'app-{hashlib.sha256(js).hexdigest()[:16]}.js';os.makedirs(O,exist_ok=True);open(f'{O}/{n}','wb').write(gzip.compress(js,9,mtime=0));print(n,len(js),os.path.getsize(f'{O}/{n}'))
