"""build.py <scratch>: the PRIVATE test of Penalty duel and Keeper hero (user, 2027-01-01). Copies the game to <scratch>/kicks/beshlik, adds rules.js, view.js, rec.js, kick.css to the COPY and builds <scratch>/kicks/out/. The game in match/ is never touched."""
import sys,os,re,shutil,subprocess,base64,json,io
S=os.path.abspath(sys.argv[1]);D=os.path.dirname(os.path.abspath(__file__));B=os.path.abspath(D+'/../..');W=S+'/kicks';GM=W+'/beshlik';M=GM+'/match/'
def patch(f,L):
    s=open(f).read()
    for a,b in L: assert s.count(a)==1,(os.path.basename(f),s.count(a),a[:90]); s=s.replace(a,b)
    open(f,'w').write(s)
shutil.rmtree(GM,ignore_errors=True);os.makedirs(GM+'/models');shutil.copytree(B+'/match',GM+'/match');shutil.copytree(B+'/models/arena',GM+'/models/arena')
for d in('ui','brand','cards','art'): os.symlink(f'{B}/{d}',f'{GM}/{d}')
for a,b in(('rules.js','kickrules.js'),('view.js','kickview.js'),('rec.js','kickrec.js')): shutil.copy(D+'/'+a,M+b)
patch(M+'venue.js',[('gap:1.98','gap:3.45')])
patch(M+'hud.js',[("['cup','trophy','Cup','Кубок'","['cup','trophy','Modes','Режимы'")])
patch(M+'game.js',[
 ("import {TINT,NUM,vars} from './heropage.js';","import {TINT,NUM,vars} from './heropage.js';import * as KQ from './kickview.js';import {report} from './kickrec.js';"),
 ("if(mode==='match'){if(!paused)play(dt)}","if(mode==='kick'){if(!paused)KQ.frame(dt)}else if(mode==='match'){if(!paused)play(dt)}"),
 ("Math.min(mode==='match'?.25:.05,real)","Math.min(mode==='match'||mode==='kick'?.25:.05,real)"),
 ("live_=()=>mode==='match'||mode==='wait'","live_=()=>mode==='match'||mode==='kick'||mode==='wait'"),
 ("q.tick(real,!live_()||!m||m.phase!=='play'||!!rep)","q.tick(real,!live_()||!m||m.phase!=='play'||!!rep||mode==='kick'&&!KQ.game())"),
 ("else if(k==='lang'){","else if(k==='cup'||k.startsWith('k_')){kickAct(k,v)}else if(k==='lang'){"),
 ("'cupgo','hero'","'cupgo','k_pen','k_keep','k_free','k_tgt','hero'"),
 ("window.BACK=()=>{","window.BACK=()=>{if(mode==='kick'){kickAct(paused?'k_go':'k_pause');return true}if(mode==='modes'){act('home');return true}"),
 ("if(w!==VP.wide){if(mode==='team')H.team();","if(mode==='modes')KQ.menu();if(w!==VP.wide){if(mode==='team')H.team();"),
])
open(M+'game.js','a').write(r"""
// ---------------------------------------------------------------- private test: Penalty duel, Keeper hero
function kickAct(k,v){if(k==='cup'||k==='k_out'){KQ.quit();ST.close();paused=false;ghost.value=0;m=null;H.hud(false);H.msg('');fx.clear();sfx.slow(1);sfx.crowd(0);sfx.music(true);arrow.visible=aim.visible=land.visible=false;mode='modes';goals(1);cam.on=0;shot.k='';KQ.menu()}
 else if(k==='k_lv'){KQ.S.lv=+v;KQ.menu()}else if(k==='k_pause'){if(mode==='kick'&&!paused){paused=true;KQ.pause();sfx.hush(true)}}else if(k==='k_go'){paused=false;KQ.cleanPage();sfx.hush(false)}
 else if(k==='k_again'||/^k_(pen|keep|free|tgt)$/.test(k)){const q=k==='k_again'?KQ.kind():k.slice(2),ag=mode==='kick';if(!ended)KQ.quit();ended=0;paused=false;sfx.hush(false);ST.close();sfx.music(false);sfx.crowd(.5);tell('kick_start',q);KQ.start(q,ag)}}
const GY=new Map(),goals=k=>{/* posts move out, the bar and the net become longer; nothing gets thicker or higher */for(const o of Z.children)if(/^(goal|cloth)/.test(o.name)){const p=o.geometry.attributes.position;if(!GY.has(o)){const a=new Float32Array(p.count);for(let i=0;i<p.count;i++)a[i]=p.getY(i);GY.set(o,a)}const a=GY.get(o),net=o.name.startsWith('cloth'),d=1.8*(k-1);for(let i=0;i<p.count;i++)p.setY(i,net||Math.abs(a[i])<1.5?a[i]*k:a[i]+Math.sign(a[i])*d);p.needsUpdate=true;o.geometry.computeBoundingSphere();o.frustumCulled=false}};
let cutB=false;const CUT=new T.Plane(new T.Vector3(1,0,0),17.2);let ended=0;const near0=C.near;
KQ.setup({T,Z,V,W,C,ball,fx,sfx,EL,ghost,look,hero,buzz,tell,report,get clips(){return clips},get m(){return m},paused:()=>paused,on:()=>mode==='kick',
 open(A,B,go){const L=[...A,...B],t0=performance.now(),q={};[...new Set(L)].forEach(body);const w=()=>{const ok=L.every(k=>V[k]&&V[k].painted());if(!ok&&performance.now()-t0<5000)return setTimeout(w,40);fade(()=>{ST.close();place(mine_());sh.forget();m=new Match(clips,{level:1,teams:[A,B]});mode='kick';goals(1.8);fit(m);ghosts();pf.clear();fx.clear();lb=null;hole.visible=aim.visible=land.visible=arrow.visible=false;for(const a of ask)a.visible=false;H.hud(false);H.msg('');for(const k in V){V[k].key='';V[k].bt=9}cam.on=0;shot.k='kick';go()})};w()},
 cut(){cam.on=0},near(v){v=v<.2?near0:v;/* the boards beside our own goal would be black blocks in front of the keeper */const cut=v>5;if(cut!==cutB){cutB=cut;R.localClippingEnabled=true;for(const o of Z.children)if(/^(LED_|camblack|lensglass|pole|flagred)/.test(o.name)){o.material.clippingPlanes=cut?[CUT]:null;o.material.needsUpdate=true}}if(C.near!==v){C.near=v;C.updateProjectionMatrix()}},shake(k){cam.sh=Math.max(cam.sh,k)},hideHero(p){const h=V[p.v_];h.G.visible=h.rg.visible=h.gl.visible=false},ringOf:p=>V[p.v_].rg,shadows:L=>sh.shadows(L),
 jolt(p,k){sh.jolt(V[p.v_],Math.sin(p.a),-Math.cos(p.a),k,1.5)},goal(b,us,w){vn.goal({...b,x:b.x,y:b.y/1.8,z:b.z},us,w);cam.sh=.9},say:(n,p)=>sfx.say(n,p),
 roll(b){if(lb){const dx=b.x-lb[0],dy=b.y-lb[1],L=hy(dx,dy);if(L>1e-4&&L<1.5){va.set(-dy/L,dx/L,0);qa.setFromAxisAngle(va,L/BR);ball.quaternion.premultiply(qa)}}lb=[b.x,b.y]},
 // a caught ball stays between his hands
 hand(p,b){const h=V[p.v_],q=[0,0,0];let n=0;for(const s of['hand_L','hand_R']){const i=h.ix[s];if(i==null)continue;h.B[i].getWorldPosition(vc);Z.worldToLocal(vc);q[0]+=vc.x;q[1]+=vc.y;q[2]+=vc.z;n++}if(n){b.x+=(q[0]/n-b.x)*.35;b.y+=(q[1]/n-b.y)*.35;b.z+=(Math.max(.18,q[2]/n)-b.z)*.35}},
 ended(){ended=1;sfx.crowd(.1);sfx.music(true)}});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&mode==='kick'&&!ended)kickAct('k_pause')});
if(window.SHOT)window.KT={act:kickAct,KQ,hand(p){const h=V[p.v_];let n=1e9,q=[0,0,0];for(const s of['hand_L','hand_R']){h.B[h.ix[s]].getWorldPosition(vc);Z.worldToLocal(vc);const d=hy(vc.x-m.b.x,vc.y-m.b.y,vc.z-m.b.z);if(d<n){n=d;q=[vc.x,vc.y,vc.z]}}return q},get paused(){return paused}};if(U.seen!==1){U.seen=1;H.save()}if(!window.NOKICK)setTimeout(()=>mode==='home'&&kickAct('cup'),0);
""")
b=open(M+'build.py').read();i=b.index("storefront sliders-horizontal'");b=b.replace("storefront sliders-horizontal'","storefront sliders-horizontal heart arrow-fat-left arrow-fat-right'",1)
b=b.replace("+open(D+'night.css').read()","+open(D+'night.css').read()+open(D+'kick.css').read()",1);open(M+'build.py','w').write(b)
U=lambda p:'data:image/webp;base64,'+base64.b64encode(open(p,'rb').read()).decode()
open(M+'kick.css','w').write(open(D+'/kick.css').read().replace('NIGHTBG',U(B+'/ui/night/pl_night.webp')))
h0=open(S+'/ar/match.bin.gz','rb').read();subprocess.run([sys.executable,M+'build.py',S,W+'/test.html'],check=True);assert open(S+'/ar/match.bin.gz','rb').read()==h0
h=open(W+'/test.html').read().replace('<script>window.LAZY','<script>window.KPIC='+json.dumps({k:U(f'{D}/{k}.webp') for k in('pen','keep','free','tgt')})+'</script><script>window.LAZY',1);open(W+'/test.html','w').write(h)
O=W+'/out';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);tags=''
for k in('KPIC','IMGS','NIGHT','PAINT','SND','DATA'):
    i=h.index(f'window.{k}=');e=[h.find(x,i) for x in(';window.','</script>')];j=min(x for x in e if x>0);open(f'{O}/{k.lower()}.js','w').write(h[i:j]+';');h=h[:i]+'0'+h[j:];tags+=f'<script src="{k.lower()}.js"></script>'
i=h.index('<script>window.LAZY');h=h[:i]+tags+h[i:]
h=h.replace('<title>Rival Ball</title>','<title>Rival Ball new modes test</title>',1);h=re.sub(r'(<meta name="claude:search" content=")[^"]*','\\1A private test of new modes of the football game Rival Ball for the phone: Penalty duel, Keeper hero, Free kicks and Target shots. It saves how each game went in a private database.',h,count=1)
open(O+'/index.html','w').write(h);print({f:os.path.getsize(O+'/'+f) for f in sorted(os.listdir(O))})
