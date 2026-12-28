"""build.py <scratch> : the PRIVATE Cup Run test (user, 2026-12-28). Copies the game to <scratch>/crun/beshlik, adds the run (rules.py, run.js, runui.js, run.css, rec.js) to the COPY and builds <scratch>/crun/out/.
The game in match/ is never touched. The Cup page of the menu becomes the Cup Run."""
import sys,os,re,shutil,subprocess,base64,json
S=os.path.abspath(sys.argv[1]);D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);from copy_ import copy,patch
W=S+'/crun';G=W+'/beshlik';M=G+'/match/';copy(G)
for f in('runui.js','rec.js'): shutil.copy(D+'/'+f,M+f)
patch(M+'hud.js',[
 ("export function bigGoal(k,num,score){const c=HUE[k],w=t('GOAL!','ГОЛ!');","export function bigGoal(k,num,score,n=0,why=''){const c=HUE[k],w=n?t('GOAL ×','ГОЛ ×')+(n+1):t('GOAL!','ГОЛ!');"),
 ('<div class="bgt">${[...w].map((x,i)=>`<b style="--i:${i}">${x}</b>`)','${why?`<div class="r_why">${why}</div>`:\'\'}<div class="bgt${n?\' r_big\':\'\'}">${[...w].map((x,i)=>`<b style="--i:${i}">${x===\' \'?\'&nbsp;\':x}</b>`)'),
 ("${m.cup?'':B(t('Restart'","${m.cup||m.rn?'':B(t('Restart'"),
 ("${m.cup?t('You will lose this cup','Вы проиграете этот кубок'):","${m.rn?t('It counts as a loss','Это засчитается как поражение'):m.cup?t('You will lose this cup','Вы проиграете этот кубок'):"),
 ("B(t('PLAY','ИГРАТЬ'),'ready')","B(window.RUNBACK&&RUNBACK()?t('Done','Готово'):t('PLAY','ИГРАТЬ'),'ready')")])
patch(M+'game.js',[
 ("import {TINT,NUM,vars} from './heropage.js';","import {TINT,NUM,vars} from './heropage.js';import * as RU from './runui.js';import './rec.js';let inRun=false;window.RUNBACK=()=>RU.S.back;"),
 ("const lvl=()=>inCup?","const lvl=()=>inRun?RU.power().l:inCup?"),("frm=()=>inCup?","frm=()=>inRun?RU.power().f:inCup?"),("rule=()=>inDay||","rule=()=>inRun?RU.now():inDay||"),
 ("where=()=>inDay?","where=()=>inRun?['night','beach','night','cyber','night'][RU.S.q.r]:inDay?"),
 ("function dayMatch(){","function runMatch(){if(!RU.S.q||RU.S.q.o)return RU.map();inCup=false;inDay=null;inRun=true;const v=RU.now();foes=[...v.h];how=v.s;start(v.n)}\nfunction dayMatch(){inRun=false;"),
 ("if(!nm){inCup=false;inDay=null;rivals();","if(!nm){inRun=false;inCup=false;inDay=null;rivals();"),
 ("rule:teach||teams||!rule()?null:rule().rule});","rule:teach||teams||!rule()?null:rule().rule,rn:inRun&&!teach?{cards:[...RU.S.q.c],react:RU.power().k}:null});"),
 ("H.hud(true,m);if(teach)H.task(0);","H.hud(true,m);RU.chips(m);if(teach)H.task(0);"),
 ("const quick=!m.cup&&!m.day;","const quick=!m.cup&&!m.day&&!m.rn;"),
 ("record();H.result(m);","record();if(m.rn){inRun=false;tell('run',RU.ended(m.win,m.score.join(':'))+' '+m.score.join(':'))}else H.result(m);"),
 ("case'tick':","case'card':if(e.c==='press')H.msg('band',t('They run past you!','Вас обходят!'),t('Let go of PRESS and TACKLE','Отпустите ПРЕССИНГ и жмите ОТБОР'),2600);else{RU.flash(e.c);sfx.play('ready')}break;\n  case'tick':"),
 ("H.bigGoal(m.scorer.k,NUM[m.scorer.k],m.score[0]+' : '+m.score[1])","H.bigGoal(m.scorer.k,NUM[m.scorer.k],m.score[0]+' : '+m.score[1],(m.why||[]).length,RU.why(m));for(const c of m.why||[])RU.flash(c)"),
 ("else if(k==='lang'){","else if(k==='cup'||k.startsWith('r_')){if(k==='r_no')return;if(k==='cup'){if(rep)repEnd();ST.close();sfx.crowd(0);m=null;H.hud(false);H.msg('');fx.clear();mode='run';RU.map()}else if(k==='r_new'){if(!RU.S.q){RU.begin();tell('run','new '+RU.S.q.T.join(' '))}mode='run';RU.map()}else if(k==='r_rival'){mode='run';RU.rival()}else if(k==='r_team'){RU.S.back=1;act('team')}else if(k==='r_play')runMatch();else if(k==='r_sel'){RU.pick(v)}else if(k==='r_take'){const o=RU.S.q&&RU.S.q.o?RU.S.q.o.join(' '):'',c=RU.choose();if(c){tell('run','card '+c+' of '+o);sfx.play('win');buzz(30)}mode='run';RU.map()}}else if(k==='lang'){"),
 ("'cupgo','hero'","'cupgo','r_play','r_team','hero'"),
 ("else if(k==='ready'){","else if((k==='ready'||k==='home')&&mode==='team'&&RU.S.back&&RU.S.q){mode='run';RU.rival()}else if(k==='ready'){"),
 ("{quit();left('exit');if(","{quit();left('exit');if(m&&m.rn&&mode==='match'&&m.phase!=='end'){tell('run','left, '+RU.leave())}inRun=false;if("),
 ("if(w!==VP.wide){if(mode==='team')H.team();","if(mode==='run'||mode==='result'&&m&&m.rn)RU.again();if(w!==VP.wide){if(mode==='team')H.team();"),
 ("window.BACK=()=>{","window.BACK=()=>{if(mode==='run'&&$('#page .r_s,#page .r_c')){act('cup');return true}"),
])
with open(M+'game.js','a') as f: f.write("\nif(window.SHOT)window.RUNT={act,RU};\nsetInterval(()=>mode==='match'&&RU.tick(m),100);if(RU.S.back=0,U.seen!==1){U.seen=1;H.save()}\nif(!window.NORUN)setTimeout(()=>mode==='home'&&act('cup'),0);\n")
patch(M+'build.py',[("storefront sliders-horizontal'","storefront sliders-horizontal drop heart timer flag-checkered prohibit number-circle-three'"),
 ("+open(D+'night.css').read()","+open(D+'night.css').read()+open(D+'run.css').read()")])
open(M+'run.css','w').write(open(D+'/run.css').read().replace('NIGHTBG','data:image/webp;base64,'+base64.b64encode(open(D+'/../../ui/night/pl_night.webp','rb').read()).decode()))
h0=open(S+'/ar/match.bin.gz','rb').read();subprocess.run([sys.executable,M+'build.py',S,W+'/test.html'],check=True);assert open(S+'/ar/match.bin.gz','rb').read()==h0
red='<script>window.REDS='+json.dumps({f[:-5]:'data:image/webp;base64,'+base64.b64encode(open(D+'/red/'+f,'rb').read()).decode() for f in sorted(os.listdir(D+'/red'))})+'</script>'
h=open(W+'/test.html').read().replace('<script>window.LAZY',red+'<script>window.LAZY',1);open(W+'/test.html','w').write(h)
# one page is too big for one file: the big parts go beside it
O=W+'/out';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);tags=''
for k in('REDS','IMGS','NIGHT','PAINT','SND','DATA'):
    i=h.index(f'window.{k}=');e=[h.find(x,i) for x in(';window.','</script>')];j=min(x for x in e if x>0);open(f'{O}/{k.lower()}.js','w').write(h[i:j]+';');h=h[:i]+'0'+h[j:];tags+=f'<script src="{k.lower()}.js"></script>'
i=h.index('<script>window.LAZY');h=h[:i]+tags+h[i:]
h=h.replace('<title>Rival Ball</title>','<title>Rival Ball Cup Run test</title>',1);h=re.sub(r'(<meta name="claude:search" content=")[^"]*','\\1A private test of the Cup Run in the football game Rival Ball for the phone: five rivals with their own rules, one card of three after every win, one second chance. It saves how each match went in a private database.',h,count=1)
open(O+'/index.html','w').write(h);print({f:os.path.getsize(O+'/'+f) for f in sorted(os.listdir(O))})
