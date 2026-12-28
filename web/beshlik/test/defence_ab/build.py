"""build.py <scratch> : the PRIVATE defence test (user, 2026-12-28). Copies the game into <scratch>/ab, changes two places in the COPY of sim.js, adds panel.js, builds <scratch>/ab/out/.
The game in match/ is never touched. With A and B off the rules are exactly those of match/sim.js.
A: a hero without any input (no stick, no PRESS) fights for the ball with the numbers of a team-mate, not with the bonus of a person.
B: PRESS steers to where the rival's ball was .25 s ago (Match.ago, which the heroes of the game use too). Only the steering: the hero runs from the first moment, a free ball is met without delay."""
import sys,os,re,shutil,subprocess
S=os.path.abspath(sys.argv[1]);D=os.path.dirname(os.path.abspath(__file__));B=os.path.abspath(D+'/../..');W=S+'/ab';G=W+'/beshlik'
shutil.rmtree(G,ignore_errors=True);os.makedirs(G+'/models');shutil.copytree(B+'/match',G+'/match');shutil.copytree(B+'/models/arena',G+'/models/arena')
for d in('ui','brand','cards','art'): os.symlink(f'{B}/{d}',f'{G}/{d}')
def patch(f,L):
    s=open(f).read()
    for a,b in L: assert s.count(a)==1,(f,s.count(a),a); s=s.replace(a,b)
    open(f,'w').write(s)
patch(G+'/match/sim.js',[
 ('export const LV=[','const AB=globalThis.AB||(globalThis.AB={a:0,b:0}); // the private defence test\nexport const LV=['),
 ("const o=b.own,m=o?{x:b.x+o.vx*.22+Math.sign(-F.gx-b.x)*.25,y:b.y+o.vy*.22}:this.meet(p)","const o=b.own,m=o?AB.b?this.ago(.25):{x:b.x+o.vx*.22+Math.sign(-F.gx-b.x)*.25,y:b.y+o.vy*.22}:this.meet(p)"),
 ('if(!inp.auto)this.autoSwitch(dt);','this.idle=hy(inp.x,inp.y)<.12&&!inp.sprint;if(!inp.auto)this.autoSwitch(dt);'),
 ('(mine?[.80,.72,.66]:[.50,.46,.42])','(mine&&!(AB.a&&this.idle)?[.80,.72,.66]:[.50,.46,.42])')])
shutil.copy(D+'/panel.js',G+'/match/panel.js')
with open(G+'/match/game.js','a') as f: f.write("\nimport './panel.js';\n")
if '--rules' in sys.argv: sys.exit()
h0=open(S+'/ar/match.bin.gz','rb').read();subprocess.run([sys.executable,G+'/match/build.py',S,W+'/test.html'],check=True);assert open(S+'/ar/match.bin.gz','rb').read()==h0
# one page is too big for one file: the big parts go beside it
h=open(W+'/test.html').read();O=W+'/out';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);tags=''
for k in('IMGS','NIGHT','PAINT','SND','DATA'):
    i=h.index(f'window.{k}=');e=[h.find(x,i) for x in(';window.','</script>')];j=min(x for x in e if x>0);open(f'{O}/{k.lower()}.js','w').write(h[i:j]+';');h=h[:i]+'0'+h[j:];tags+=f'<script src="{k.lower()}.js"></script>'
i=h.index('<script>window.LAZY');h=h[:i]+tags+h[i:]
h=h.replace('<title>Rival Ball</title>','<title>Rival Ball defence test</title>',1);h=re.sub(r'(<meta name="claude:search" content=")[^"]*','\\1A private test version of the football game Rival Ball for the phone. The orange TEST button opens four versions of defending: Original, A only, B only, A and B. It lists what happened in each finished match and saves it in a private database.',h,count=1)
open(O+'/index.html','w').write(h);print({f:os.path.getsize(O+'/'+f) for f in sorted(os.listdir(O))})
