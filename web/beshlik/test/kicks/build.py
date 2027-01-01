"""build.py <scratch>: the PRIVATE test of Penalty duel and Keeper hero (user, 2027-01-01). Copies the game to <scratch>/kicks/beshlik, adds rules.js, view.js, rec.js, kick.css to the COPY and builds <scratch>/kicks/out/. The game in match/ is never touched."""
import sys,os,re,shutil,subprocess,base64,json,io
S=os.path.abspath(sys.argv[1]);D=os.path.dirname(os.path.abspath(__file__));B=os.path.abspath(D+'/../..');W=S+'/kicks';GM=W+'/beshlik';M=GM+'/match/'
def patch(f,L):
    s=open(f).read()
    for a,b in L: assert s.count(a)==1,(os.path.basename(f),s.count(a),a[:90]); s=s.replace(a,b)
    open(f,'w').write(s)
shutil.rmtree(GM,ignore_errors=True);os.makedirs(GM+'/models');shutil.copytree(B+'/match',GM+'/match');shutil.copytree(B+'/models/arena',GM+'/models/arena')
for d in('ui','brand','cards','art'): os.symlink(f'{B}/{d}',f'{GM}/{d}')
for a,b in(('rules.js','kickrules.js'),('view.js','kickview.js'),('rec.js','kickrec.js'),('arc.js','kickarc.js')): shutil.copy(D+'/'+a,M+b)
patch(M+'venue.js',[('gap:1.98','gap:3.45')])
patch(M+'hud.js',[("['cup','trophy','Cup','Кубок'","['cup','trophy','Modes','Режимы'")])
patch(M+'hud.js',[("${m.cup?'':B(t('Restart'","${m.cup||m.arc?'':B(t('Restart'")])
# survival: goals move the clock, the rivals grow with our goals, no golden goal, short breaks
s_=open(M+'sim.js').read();assert s_.count("if(this.score[0]===this.score[1]){this.golden=true")==1 and s_.count("return this.score[0]===this.score[1]?(this.golden=true")==1
patch(M+'sim.js',[("if(this.score[0]===this.score[1]){this.golden=true","if(!this.rl.surv&&this.score[0]===this.score[1]){this.golden=true"),("return this.score[0]===this.score[1]?(this.golden=true","return !this.rl.surv&&this.score[0]===this.score[1]?(this.golden=true"),
 ("tougher(){","tougher(){if(this.rl.surv){this.q=Math.min(2.2,this.score[0]*.14);this.L=blend(Math.min(2,Math.floor(this.q)),this.q);return}"),
 ("this.phase='goal';this.pt=4.2;","this.phase='goal';this.pt=4.2;if(this.rl.surv){this.pt=t?1.5:1.9;this.add=t?-5:Math.max(8,16-this.score[0]);this.clock=Math.min(60,Math.max(0,this.clock)+this.add);if(this.clock<=0)this.clock=0}")])
patch(M+'game.js',[
 ("const lvl=()=>inCup?","const lvl=()=>AR.R.k?AR.power().l:inCup?"),("frm=()=>inCup?","frm=()=>AR.R.k?AR.power().f:inCup?"),("rule=()=>inDay||","rule=()=>AR.R.k?AR.rule():inDay||"),
 ("if(!nm){inCup=false;","if(!nm){AR.R.k=null;inCup=false;"),("function dayMatch(){","function dayMatch(){AR.R.k=null;"),
 ("H.hud(true,m);if(teach)H.task(0);","if(AR.R.k&&!teach){m.arc=AR.R.k;if(m.arc==='king')AR.kingOn()}H.hud(true,m);if(m.arc)arcHud();if(teach)H.task(0);"),
 ("function result(){","function result(){if(m.arc)return arcEnd();"),
 ("&&!m.train&&!m.demo;sfx.play('net'","&&!m.train&&!m.demo&&!m.rl.surv;sfx.play('net'"),
 ("const special=()=>{","const special=()=>{if(m.rl.surv)return false;"),
 ("if(m.phase==='goal'&&m.pt<2.1&&!m.goalNo)","if(m.arc)arcStep(rdt);if(m.phase==='goal'&&m.pt<2.1&&!m.goalNo&&!m.rl.surv)"),

 ("import {TINT,NUM,vars} from './heropage.js';","import {TINT,NUM,vars} from './heropage.js';import * as KQ from './kickview.js';import {report} from './kickrec.js';import * as AR from './kickarc.js';"),
 ("if(mode==='match'){if(!paused)play(dt)}","if(mode==='kick'){if(!paused)KQ.frame(dt)}else if(mode==='match'){if(!paused)play(dt)}"),
 ("Math.min(mode==='match'?.25:.05,real)","Math.min(mode==='match'||mode==='kick'?.25:.05,real)"),
 ("live_=()=>mode==='match'||mode==='wait'","live_=()=>mode==='match'||mode==='kick'||mode==='wait'"),
 ("q.tick(real,!live_()||!m||m.phase!=='play'||!!rep)","q.tick(real,!live_()||!m||m.phase!=='play'||!!rep||mode==='kick'&&!KQ.game())"),
 ("else if(k==='lang'){","else if((k==='ready'||k==='home')&&mode==='team'&&arcBack){arcBack=0;mode='modes';AR.kingPage()}else if(k==='home'&&AR.R.k&&(mode==='match'||mode==='versus')){arcLeave();kickAct('cup')}else if(k==='cup'||k.startsWith('k_')){kickAct(k,v)}else if(k==='lang'){"),
 ("'cupgo','hero'","'cupgo','k_pen','k_keep','k_free','k_tgt','k_surv','k_kgo','k_code','hero'"),
 ("window.BACK=()=>{","window.BACK=()=>{if(mode==='kick'){kickAct(paused?'k_go':'k_pause');return true}if(mode==='modes'){act('home');return true}"),
 ("if(w!==VP.wide){if(mode==='team')H.team();","if(mode==='modes')KQ.again();if(w!==VP.wide){if(mode==='team')H.team();"),
])
open(M+'game.js','a').write(r"""
// ---------------------------------------------------------------- private test: Penalty duel, Keeper hero
let arcBack=0;
// survival and king: real matches with other rules
function arcGo(k){if(!ended&&mode==='kick')KQ.quit();paused=false;AR.R.k=k;inCup=false;inDay=null;if(k==='king'){AR.kingCheck();const q=AR.nextKing();foes=[...q.f];how=q.h;start(NAMES[q.n])}else{foes=AR.squad();how='';start(NAMES[Math.random()*NAMES.length|0])}}
function arcHud(){const e=document.createElement('div');e.id='arc';e.innerHTML=`<b>${m.arc==='surv'?t('WAVE','ВОЛНА')+' '+((m.wv|0)+1):t('RIVAL','СОПЕРНИК')+' '+(KQ.S.king.w+1)}</b><i></i>`;$('#hud').append(e)}
function arcStep(dt){if(m.phase==='play')m.alive=(m.alive||0)+dt;if(m.add){const i=$('#arc i');if(i){i.textContent=(m.add>0?'+':'')+m.add+t(' s',' с');i.className=m.add>0?'y':'n';void i.offsetWidth;i.classList.add('on')}m.add=0;if(m.arc==='surv'&&m.goalTeam===0&&m.score[0]%3===0){m.nf=AR.squad();m.nf.forEach((k,i)=>setTimeout(()=>body(k),80+i*120))}}if(m.nf&&m.phase==='play')wave()}
function wave(){const o=m,f=o.nf;foes=f;how=['','press','block'][((o.wv|0)+1)%3];const q=Math.min(2.2,o.score[0]*.14),l=Math.min(2,Math.floor(q));m=new Match(clips,{level:l,style:how,teams:sides(),up:[GR.kit(U.team,H.sOf),GR.rivals(foes,l,GR.mean(U.team.slice(0,3).map(H.sOf)))],form:0,rule:o.rl});Object.assign(m,{score:o.score,clock:o.clock,alive:o.alive,arc:o.arc,wv:(o.wv|0)+1,st:o.st,scorers:o.scorers,rv:o.rv,fl:o.fl,used:o.used,lv:o.lv});for(let i=0;i<4;i++)Object.assign(m.p[i],{en:o.p[i].en,goals:o.p[i].goals,stam:1});m.tougher();m.reset(1);m.phase='play';fit(m);ghosts();pf.clear();fx.clear();lb=null;reset();H.hud(true,m);arcHud();shot.k='';for(const k in V){V[k].key='';V[k].bt=9}H.msg('band',t('WAVE','ВОЛНА')+' '+(m.wv+1),t('New rivals, a little stronger','Новые соперники, чуть сильнее'),1500);sfx.play('ready')}
function arcOff(){H.msg('');ghost.value=0;H.hud(false);sfx.slow(1);document.body.classList.remove('cele');fx.clear();cam.on=0;shot.k='';arrow.visible=aim.visible=land.visible=false}
function arcEnd(){const k=m.arc,o=m;arcOff();mode='modes';const r=k==='surv'?AR.survEnd(o):AR.kingEnd(o),w=k==='surv'?r:o.win===0;sfx.crowd(w?.6:.1);sfx.play(w?'win':k==='surv'?'end':'lose');if(w)sfx.say('win',4);setTimeout(()=>{if(mode==='modes'){sfx.crowd(0);sfx.music(true)}},window.SHOT?0:3500);tell('arc',k+' '+o.score.join(':'));m=null}
function arcLeave(){if(mode==='match'&&m&&m.arc&&m.phase!=='end'){if(m.arc==='surv')AR.survEnd(m,1);else AR.kingEnd(m,1)}AR.R.k=null}
function kickAct(k,v){if(k==='k_surv')return arcGo('surv');if(k==='k_kgo')return arcGo('king');
 if(k==='k_king'||k==='k_beat'){if(mode!=='modes')kickAct('cup');return k==='k_king'?AR.kingPage():AR.enterPage()}if(k==='k_team'){arcBack=1;return act('team')}
 if(k==='k_send'){const q=KQ.mine();return q&&AR.sendPage(q.k,q.seed,q.n)}
 if(k==='k_copy'){const e=$('#k_code');e.focus();e.select();e.setSelectionRange(0,99);const ok=()=>{b0.textContent=t('COPIED','СКОПИРОВАНО')};try{navigator.clipboard.writeText(e.value).then(ok,()=>document.execCommand('copy')&&ok())}catch(x){document.execCommand('copy')&&ok()}return}
 if(k==='k_code'){const q=AR.read($('#k_code').value);if(!q){$('#k_er').textContent=t('This code is not right. Check it again.','Код неверный. Проверьте ещё раз.');sfx.play('no');return}$('#k_code').blur();return kickGo(q.k,false,q)}
 if(k==='cup'||k==='k_out'){AR.R.k=null;KQ.quit();ST.close();paused=false;ghost.value=0;m=null;H.hud(false);H.msg('');fx.clear();sfx.slow(1);sfx.crowd(0);sfx.music(true);arrow.visible=aim.visible=land.visible=false;mode='modes';goals(1);cam.on=0;shot.k='';KQ.menu()}
 else if(k==='k_lv'){KQ.S.lv=+v;KQ.menu()}else if(k==='k_pause'){if(mode==='kick'&&!paused){paused=true;KQ.pause();sfx.hush(true)}}else if(k==='k_go'){paused=false;KQ.cleanPage();sfx.hush(false)}
 else if(k==='k_again'||/^k_(pen|keep|free|tgt)$/.test(k))kickGo(k==='k_again'?KQ.kind():k.slice(2),mode==='kick',k==='k_again'&&KQ.mine()?KQ.mine().ch:null)}
function kickGo(q,ag,ch){if(!ended)KQ.quit();AR.R.k=null;ended=0;paused=false;sfx.hush(false);ST.close();sfx.music(false);sfx.crowd(.5);tell('kick_start',q);KQ.start(q,ag,ch)}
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
if(window.SHOT)window.KT={act:kickAct,KQ,AR,get mode(){return mode},hand(p){const h=V[p.v_];let n=1e9,q=[0,0,0];for(const s of['hand_L','hand_R']){h.B[h.ix[s]].getWorldPosition(vc);Z.worldToLocal(vc);const d=hy(vc.x-m.b.x,vc.y-m.b.y,vc.z-m.b.z);if(d<n){n=d;q=[vc.x,vc.y,vc.z]}}return q},get paused(){return paused}};if(U.seen!==1){U.seen=1;H.save()}if(!window.NOKICK)setTimeout(()=>mode==='home'&&kickAct('cup'),0);
""")
b=open(M+'build.py').read();i=b.index("storefront sliders-horizontal'");b=b.replace("storefront sliders-horizontal'","storefront sliders-horizontal heart arrow-fat-left arrow-fat-right'",1)
b=b.replace("+open(D+'night.css').read()","+open(D+'night.css').read()+open(D+'kick.css').read()",1);open(M+'build.py','w').write(b)
U=lambda p:'data:image/webp;base64,'+base64.b64encode(open(p,'rb').read()).decode()
open(M+'kick.css','w').write(open(D+'/kick.css').read().replace('NIGHTBG',U(B+'/ui/night/pl_night.webp')))
h0=open(S+'/ar/match.bin.gz','rb').read();subprocess.run([sys.executable,M+'build.py',S,W+'/test.html'],check=True);assert open(S+'/ar/match.bin.gz','rb').read()==h0
h=open(W+'/test.html').read().replace('<script>window.LAZY','<script>window.KPIC='+json.dumps({k:U(f'{D}/{k}.webp') for k in('pen','keep','free','tgt','surv','king','beat')})+'</script><script>window.LAZY',1);open(W+'/test.html','w').write(h)
O=W+'/out';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);tags=''
for k in('KPIC','IMGS','NIGHT','PAINT','SND','DATA'):
    i=h.index(f'window.{k}=');e=[h.find(x,i) for x in(';window.','</script>')];j=min(x for x in e if x>0);open(f'{O}/{k.lower()}.js','w').write(h[i:j]+';');h=h[:i]+'0'+h[j:];tags+=f'<script src="{k.lower()}.js"></script>'
i=h.index('<script>window.LAZY');h=h[:i]+tags+h[i:]
h=h.replace('<title>Rival Ball</title>','<title>Rival Ball new modes test</title>',1);h=re.sub(r'(<meta name="claude:search" content=")[^"]*','\\1A private test of new modes of the football game Rival Ball for the phone: Penalty duel, Keeper hero, Free kicks, Target shots, Survival, King of the street and Beat my score. It saves how each game went in a private database.',h,count=1)
open(O+'/index.html','w').write(h);print({f:os.path.getsize(O+'/'+f) for f in sorted(os.listdir(O))})
