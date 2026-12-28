// The sound engine. The sounds themselves are made in sound/make.py and packed into the page by build.py (window.SND = {name:[first loud sample in s, base64 mp3]}).
// sfx.start() must be called from a tap. play(name, how hard, where on the pitch x) picks another take every time.
const VOL=.84,cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),PAD=.12,LOOP={crowd:12,crowdhot:10,music:60,musichot:53.3333};
let A=null,on=true,ready=false,want=.1,mus=0,slowk=1,duckT=0;const N={},B={},TAKES={},last={},when={},live=new Set();
const bytes=s=>{const q=atob(s),u=new Uint8Array(q.length);for(let i=0;i<q.length;i++)u[i]=q.charCodeAt(i);return u.buffer};
const names=()=>{for(const k in TAKES)delete TAKES[k];for(const k in window.SND||{}){const n=k.replace(/\d+$/,'');(TAKES[n]=TAKES[n]||[]).push(k)}};names();
// some phones keep a little silence at the start of an mp3: find the real start once
function head(b,t0){const d=b.getChannelData(0),n=Math.min(d.length,Math.round(b.sampleRate*.35));let m=0;for(let i=0;i<d.length;i++)m=Math.max(m,Math.abs(d[i]));for(let i=0;i<n;i++)if(Math.abs(d[i])>m*.1)return cl(i/b.sampleRate-t0,0,.09);return 0}
const decode=(c,k)=>new Promise((y,n)=>{const p=c.decodeAudioData((typeof window.SND[k][1]==='string'?bytes(window.SND[k][1]):window.SND[k][1].slice(0)),y,n);p&&p.then&&p.then(y,n)}).then(b=>{B[k]={b,t:head(b,window.SND[k][0])}}).catch(()=>{});
// the sounds arrive after the pictures (test/split.py): [u32 length][names and places][mp3 files]
function unpack(b){const n=new DataView(b).getUint32(0,true),I=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)));for(const k in I)window.SND[k]=[I[k][0],b.slice(4+n+I[k][1],4+n+I[k][1]+I[k][2])];names()}
function addPack(b){window.SND={};unpack(b);work=null;const O=window.OfflineAudioContext;return loadAll(A||new O(1,1,44100)).then(()=>{voiceIn()})}
// four commentators, but only the chosen one is unpacked: 0 English, 1 Russian, 2 Uzbek, 3 Arabic
const LG=['en_','ru_','uz_','ar_'];let vl=0;const other=k=>LG.some((p,i)=>i!==vl&&k.startsWith(p));
const sayV=()=>{const O=window.OfflineAudioContext,c=A||new O(1,1,44100);for(const k in window.SND||{})if(k.startsWith(LG[vl])&&!B[k])decode(c,k).then(()=>{if(other(k))delete B[k]})};
// on our own server a voice is a file of its own: only the chosen one is loaded
const voiceIn=()=>{if(!window.SND)return;const l=LG[vl];if(window.PART&&!Object.keys(window.SND).some(k=>k.startsWith(l)))PART('voice'+l.slice(0,2)).then(b=>{if(!Object.keys(window.SND).some(k=>k.startsWith(l)))unpack(b);sayV()});else sayV()};
let work=null;const loadAll=c=>work=work||Promise.all(Object.keys(window.SND||{}).filter(k=>!other(k)).map(k=>decode(c,k))).then(()=>{ready=true;if(A)beds()});
try{const O=window.OfflineAudioContext;if(O&&window.SND)setTimeout(()=>loadAll(new O(1,1,44100)),60)}catch(e){}
const gain=(v,to)=>{const g=A.createGain();g.gain.value=v;g.connect(to);return g};
let VM=1,VF=1,VC=1;function graph(){N.out=gain(on?VOL:0,A.destination);const c=A.createDynamicsCompressor();c.threshold.value=-9;c.knee.value=8;c.ratio.value=8;c.attack.value=.003;c.release.value=.16;c.connect(N.out);
  N.mix=gain(.86,c);N.fxg=gain(VF,N.mix);N.musg=gain(VM,N.mix);N.world=gain(1,N.fxg);N.ui=gain(1,N.fxg);N.music=gain(0,N.musg);N.mhot=gain(0,N.musg);N.md=gain(1,N.mix);N.musg.disconnect();N.musg.connect(N.md);N.say=gain(VC,N.mix);N.duck=gain(1,N.fxg);N.lp=A.createBiquadFilter();N.lp.type='lowpass';N.lp.frequency.value=16000;N.lp.connect(N.duck);N.calm=gain(0,N.lp);N.hot=gain(0,N.lp);N.voices=gain(1,N.lp)}
function bed(k,to){const q=B[k];if(!q)return null;const s=A.createBufferSource();s.buffer=q.b;s.loop=true;s.loopStart=PAD;s.loopEnd=PAD+LOOP[k];s.connect(to);s.start(0,PAD+Math.random()*(k[0]==='m'?0:8));return s}
function beds(){if(N.b1)return;N.b1=bed('crowd',N.calm);N.b2=bed('crowdhot',N.hot);level();music()}
function level(){if(!N.b1)return;const t=A.currentTime,x=cl(want,0,2);N.calm.gain.setTargetAtTime(want<=0?0:.55+.55*Math.min(x,1),t,.5);N.hot.gain.setTargetAtTime(x<.12?0:.08+.75*Math.min(x,1)+.35*Math.max(0,x-1),t,x>1?.12:.7)}
// music: 0 = none, 1 = menu, 2 = the last seconds of a match
function music(){if(!A||!ready)return;const t=A.currentTime;[['music','music',1,.56],['musichot','mhot',2,.38]].forEach(([k,g,n,v])=>{const is=mus===n,b='m_'+n;if(is&&!N[b])N[b]=bed(k,N[g]);else if(!is&&N[b]){const s=N[b];N[b]=null;s.stop(t+1.4)}N[g].gain.cancelScheduledValues(t);N[g].gain.setTargetAtTime(is?v:0,t,is?.25:.3)})}
// the commentator: one line at a time; a more important line (p) cuts a smaller one, small ones wait their turn
let line=null,said=-99;
const CROWD={ooh:1,goal:1,groan:1,clap:1},UI={ui:1,no:1,ready:1,switch:1,tick:1,tock:1,win:1,lose:1,horn:1,whistle:1,short:1,end:1};
const GAP={step:.05,stepstone:.09,ooh:1.4,clap:1.6,board:.08,bounce:.06,touch:.07},DUCK={pblast:.5,procks:.55,pwave:.55,psand:.55,comet:.35,ice:.40,blink:.55,rise:.6,sink:.65,win:.35,lose:.4,post:.6,save:.7};
export const sfx={add:addPack,
start(){try{if(!A){A=new(window.AudioContext||window.webkitAudioContext)();graph();if(!ready)loadAll(A);else beds()}if(A.state!=='running')A.resume()}catch(e){A=null}},
// v = 0..1 how loud, x = place on the pitch in metres (left goal -15, right goal 15)
play(n,v=1,x=null){if(!A||!on||!ready||A.state==='closed')return;const L=TAKES[n];if(!L)return;const t=A.currentTime;if(t-(when[n]??-9)<(GAP[n]||.035))return;when[n]=t;if(live.size>(n==='step'||n==='stepstone'?12:32))return;
  let i=Math.floor(Math.random()*L.length);if(L.length>1&&i===last[n])i=(i+1)%L.length;last[n]=i;const q=B[L[i]];if(!q)return;
  try{const s=A.createBufferSource(),g=A.createGain();s.buffer=q.b;const ui=UI[n],cr=CROWD[n];s.playbackRate.value=ui?1:(1+(Math.random()-.5)*(cr?.04:.08))*(cr?1:slowk);g.gain.value=cl(v,0,1.4);s.connect(g);
    let o=g;if(x!==null&&!ui&&A.createStereoPanner){const p=A.createStereoPanner();p.pan.value=cl(x/22,-.7,.7);g.connect(p);o=p}o.connect(ui?N.ui:cr?N.voices:N.world);s.onended=()=>live.delete(s);live.add(s);s.start(t,q.t);
    if(DUCK[n]){N.duck.gain.cancelScheduledValues(t);N.duck.gain.setTargetAtTime(DUCK[n],t,.02);N.duck.gain.setTargetAtTime(1,t+(n==='win'||n==='lose'?1.6:.45),.4)}}catch(e){}},
after(d,n,v,x){setTimeout(()=>{if(!A||A.state==='running')sfx.play(n,v,x)},d*1000)},
crowd(x){if(Math.abs(x-want)<.02&&x!==0)return;want=x;if(A)level()},
// slow motion: everything on the pitch drops in pitch, the crowd goes far away
slow(k){const s=k<.99?.62+.38*k:1;if(s===slowk)return;slowk=s;if(A&&N.lp){const t=A.currentTime;N.lp.frequency.setTargetAtTime(k<.99?620:16000,t,k<.99?.03:.16)}},
music(v){v=+v;if(mus===v)return;mus=v;music()},
// the commentator changes his language; the old one is forgotten, the new one is ready in a moment
talk(v){v=+v||0;if(v===vl)return;vl=v;for(const k in B)if(other(k))delete B[k];if(work||ready)voiceIn()},
say(n,p=1){if(!A||!on||!ready||A.state!=='running'||VC===0)return;const t=A.currentTime,k=LG[vl]+n,T=TAKES[k];if(!T)return;if(line&&(line.p>=p&&t<line.end))return;if(t-said<[0,7,4,0][Math.min(p,3)])return;
  let i=Math.floor(Math.random()*T.length);if(T.length>1&&i===last[k])i=(i+1)%T.length;last[k]=i;const q=B[T[i]];if(!q)return;try{if(line&&t<line.end){line.g.gain.setTargetAtTime(0,t,.03);line.s.stop(t+.15)}
    const s=A.createBufferSource(),g=gain(1,N.say);s.buffer=q.b;s.connect(g);s.start(t,q.t);const d=q.b.duration;line={s,g,p,end:t+d,n:k};said=t+d;for(const[o,v]of[[N.md,.45],[N.duck,.6]]){o.gain.cancelScheduledValues(t);o.gain.setTargetAtTime(v,t,.05);o.gain.setTargetAtTime(1,t+d,.3)}}catch(e){}},
quiet(){if(line&&A){line.g.gain.setTargetAtTime(0,A.currentTime,.05);line=null}},
vol(m,f,c=1){VM=m*m;VF=f*f;VC=c*c;if(A){N.say.gain.setTargetAtTime(VC,A.currentTime,.05);N.musg.gain.setTargetAtTime(VM,A.currentTime,.05);N.fxg.gain.setTargetAtTime(VF,A.currentTime,.05)}},
set(v){on=v;if(A)N.out.gain.setTargetAtTime(v?VOL:0,A.currentTime,.03)},get on(){return on},hush(h){if(A)h?A.suspend():A.resume()},get info(){return{ready,state:A&&A.state,sounds:Object.keys(B).length,playing:live.size,beds:!!N.b1,music:mus,line:line&&line.n,want}},get ctx(){return A},nodes:N};
