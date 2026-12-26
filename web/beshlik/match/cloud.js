// cloud.js: progress saved online by itself, with a secret code to get it back on any phone (user, 2026-12-26). No name, no e-mail, no password.
// Works only where the game has its own server (window.CLOUD, set by test/build.sh). Everywhere else the phone keeps the progress as before.
import {U,save,progress,take,hook} from './hud.js';
const K='e3v3c',get=()=>{try{return localStorage.getItem(K)}catch(e){return null}},put=c=>{try{c?localStorage.setItem(K,c):localStorage.removeItem(K)}catch(e){}};
export const cloud={on:!!window.CLOUD,code:get(),state:'',done:null};
const post=(p,b)=>fetch('/api/'+p,{method:'POST',body:JSON.stringify(b),credentials:'same-origin'}).then(r=>r.json());
const weight=()=>U.rec.n*1000+Object.values(U.gr).reduce((a,g)=>a+(g.s||[]).reduce((x,y)=>x+y,0),0);// more matches, then more improved: the newer one
export const norm=c=>{const s=String(c||'').toUpperCase().replace(/[^0-9A-Z]/g,'').replace(/O/g,'0').replace(/[IL]/g,'1').replace(/U/g,'V');return s.length===12?s.match(/.{4}/g).join('-'):null};
let tm=0,busy=false,again=false,mute=false;
async function push(){if(busy){again=true;return}busy=true;try{const r=await post('save',{c:cloud.code,n:weight(),d:JSON.stringify(progress())});if(r.ok){if(r.c){cloud.code=r.c;put(r.c)}cloud.state='ok'}else if(r.newer)adopt(r.d);else if(r.why==='gone'){cloud.code=null;put(null);again=true}else cloud.state='off'}catch(e){cloud.state='off'}busy=false;if(again){again=false;later(2000)}cloud.done&&cloud.done()}
const later=ms=>{clearTimeout(tm);tm=setTimeout(push,ms)};
// a newer save from another phone wins
function adopt(d){let o;try{o=JSON.parse(d)}catch(e){return false}if(!take(o))return false;mute=true;save();mute=false;cloud.state='ok';return true}
export function start(){if(!cloud.on)return;hook.save=()=>{if(!mute&&U.rec.n>0)later(2500)};setTimeout(async()=>{if(!cloud.code){if(U.rec.n>0)later(500);return}try{const r=await post('load',{c:cloud.code});if(r.ok&&r.n>weight())adopt(r.d);else if(r.ok&&r.n<weight())later(500);else if(!r.ok&&r.why==='gone'){cloud.code=null;put(null);if(U.rec.n>0)later(500)}cloud.state=r.ok?'ok':cloud.state}catch(e){cloud.state='off'}cloud.done&&cloud.done()},1500);addEventListener('online',()=>later(500))}
// the player types a code from another phone: '' = done, otherwise what is wrong
export async function use(txt){const c=norm(txt);if(!c)return'short';try{const r=await post('load',{c});if(!r.ok)return r.why==='gone'?'none':'net';clearTimeout(tm);if(!adopt(r.d))return'none';cloud.code=c;put(c);return''}catch(e){return'net'}}
export async function forget(){if(!cloud.code)return true;try{const r=await post('forget',{c:cloud.code});if(!r.ok)return false}catch(e){return false}clearTimeout(tm);cloud.code=null;put(null);cloud.on=false;return true}
