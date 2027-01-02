// cloud.js: progress saved online by itself, with a secret code to get it back on any phone (user, 2026-12-26). No name, no e-mail, no password.
// Works only where the game has its own server (window.CLOUD, set by test/build.sh). Everywhere else the phone keeps the progress as before.
import {U,save,progress,take,hook} from './hud.js';
const K='e3v3c',get=()=>{try{return localStorage.getItem(K)}catch(e){return null}},put=c=>{try{c?localStorage.setItem(K,c):localStorage.removeItem(K)}catch(e){}};
const T='e3v3t',W='e3v3w',gl=k=>{try{return localStorage.getItem(k)}catch(e){return null}},sl=(k,v)=>{try{v?localStorage.setItem(k,v):localStorage.removeItem(k)}catch(e){}};
// tg = this save belongs to a Telegram account. ask(state) draws the sign-in page. In the Android app (window.API) nothing is sent before the player signs in
export const cloud={on:!!window.CLOUD,code:get(),tg:gl(T)==='1',state:'',done:null,ask:null};
const post=(p,b)=>fetch((window.API||'')+'/api/'+p,{method:'POST',body:JSON.stringify(b),credentials:'same-origin'}).then(r=>r.json());
const weight=()=>U.rec.n*1000+Object.values(U.gr).reduce((a,g)=>a+(g.s||[]).reduce((x,y)=>x+y,0),0);// more matches, then more improved: the newer one
export const norm=c=>{const s=String(c||'').toUpperCase().replace(/[^0-9A-Z]/g,'').replace(/O/g,'0').replace(/[IL]/g,'1').replace(/U/g,'V');return s.length===12?s.match(/.{4}/g).join('-'):null};
let tm=0,busy=false,again=false,mute=false;
async function push(){if(window.API&&!cloud.code)return;if(busy){again=true;return}busy=true;try{const r=await post('save',{c:cloud.code,n:weight(),d:JSON.stringify(progress())});if(r.ok){if(r.c){cloud.code=r.c;put(r.c)}cloud.state='ok'}else if(r.newer)adopt(r.d);else if(r.why==='gone'){cloud.code=null;put(null);tgSet(0);again=true}else cloud.state='off'}catch(e){cloud.state='off'}busy=false;if(again){again=false;later(2000)}cloud.done&&cloud.done()}
const later=ms=>{clearTimeout(tm);tm=setTimeout(push,ms)};
// a newer save from another phone wins
function adopt(d){let o;try{o=JSON.parse(d)}catch(e){return false}if(!take(o))return false;mute=true;save();mute=false;cloud.state='ok';return true}
export function start(){if(!cloud.on)return;hook.save=()=>{if(!mute&&U.rec.n>0)later(2500)};if(wait())setTimeout(look,1200);document.addEventListener('visibilitychange',()=>{if(!document.hidden&&wait())look()});setTimeout(async()=>{if(!cloud.code){if(U.rec.n>0)later(500);return}try{const r=await post('load',{c:cloud.code});if(r.ok&&r.n>weight())adopt(r.d);else if(r.ok&&r.n<weight())later(500);else if(!r.ok&&r.why==='gone'){cloud.code=null;put(null);tgSet(0);if(U.rec.n>0)later(500)}if(r.ok)tgSet(r.tg);cloud.state=r.ok?'ok':cloud.state}catch(e){cloud.state='off'}cloud.done&&cloud.done()},1500);addEventListener('online',()=>later(500))}
// the player types a code from another phone: '' = done, otherwise what is wrong
export async function use(txt){const c=norm(txt);if(!c)return'short';try{const r=await post('load',{c});if(!r.ok)return r.why==='gone'?'none':'net';clearTimeout(tm);if(!adopt(r.d))return'none';cloud.code=c;put(c);tgSet(r.tg);return''}catch(e){return'net'}}
export async function forget(){if(!cloud.code)return true;try{const r=await post('forget',{c:cloud.code});if(!r.ok)return false}catch(e){return false}clearTimeout(tm);cloud.code=null;put(null);tgSet(0);if(!window.API)cloud.on=false;return true}

// ---------------------------------------------------------------- Telegram is the account: one tap in the bot, and the same save opens on every phone
const tgSet=v=>{cloud.tg=!!v;sl(T,v?'1':'')};
// the open sign-in is kept on the phone: a phone may close the game while the player is in Telegram
export const wait=()=>{try{const w=JSON.parse(gl(W));return w&&Date.now()-w.at<6e5&&/^https:\/\/t\.me\/rivalball_bot\?start=[0-9a-f]+$/.test(w.url)?{...w,num:+w.num}:null}catch(e){return null}};
export const stop=()=>{clearTimeout(pt);sl(W,'')};
export async function tgNew(){stop();try{const r=await post('tg',{a:'new',L:U.L});if(!r.ok)return'net';sl(W,JSON.stringify({t:r.t,num:r.num,url:r.url,at:Date.now()}));pt=setTimeout(look,3000);return''}catch(e){return'net'}}
let pt=0,looking=false;export const both={d:null,c:null,n:0,me:0};
async function look(){clearTimeout(pt);const w=wait();if(!w||looking)return;if(document.hidden)return;looking=true;let r=null;try{r=await post('tg',{a:'check',t:w.t,c:cloud.code,n:weight(),d:JSON.stringify(progress())})}catch(e){}looking=false;const now=wait();if(!now||now.t!==w.t)return;
  if(!r||r.why==='wait'){pt=setTimeout(look,2000);return}
  stop();if(!r.ok){cloud.ask&&cloud.ask(r.why==='old'?'old':'net');return}
  if(r.d===undefined){own(r.c);later(300);cloud.ask&&cloud.ask('ok');return}
  let o;try{o=JSON.parse(r.d)}catch(e){o=null}const n=o&&o.rec&&+o.rec.n||0;
  // matches on both sides: the player chooses, nothing is lost silently
  if(U.rec.n>0&&n>0&&r.n!==weight()){Object.assign(both,{d:r.d,c:r.c,n,me:U.rec.n});cloud.ask&&cloud.ask('both');return}
  if(n>0){clearTimeout(tm);adopt(r.d);own(r.c)}else{own(r.c);force()}cloud.ask&&cloud.ask('ok')}
const own=c=>{cloud.code=c;put(c);tgSet(1);cloud.state='ok'};
const force=()=>post('save',{c:cloud.code,n:weight(),d:JSON.stringify(progress()),f:1}).then(r=>{if(!r.ok)later(3000)},()=>later(3000));
export function choose(phone){if(!both.c)return;clearTimeout(tm);if(!phone)adopt(both.d);own(both.c);if(phone)force();both.c=both.d=null}
