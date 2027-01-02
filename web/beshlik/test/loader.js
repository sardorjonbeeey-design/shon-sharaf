// loader.js: the first script of the game on our own server (put in by split.py, FILES = its list). Order: page, menu, 3D files, sounds, the other pictures.
// Every file has the hash of its content in its name. A phone keeps it for good and a new version of the game simply asks for other names.
window.CLOUD=1;{const F=FILES,got={},pr={},O='rivalball',need=[...F.data,...F.paint].reduce((a,x)=>a+x[1],0),nap=ms=>new Promise(r=>setTimeout(r,ms));let miss=0,old='';
const say=()=>{const s=document.querySelector('#load span'),m=miss>2;if(!s||m===!!old)return;if(m){old=s.textContent;s.textContent=document.documentElement.lang==='ru'?'Нет интернета. Пробуем ещё…':document.documentElement.lang==='uz'?'Internet yo‘q. Yana urinyapmiz…':'No internet. Trying again…'}else{s.textContent=old;old=''}};
const bar=()=>{const e=document.querySelector('#load i');if(!e)return;const u=Math.min(1,Object.values(got).reduce((a,b)=>a+b,0)/need),s=document.querySelector('#load em');e.style.setProperty('--w',Math.round(6+94*u)+'%');if(s)s.textContent=Math.round(100*u)+'%'};
new MutationObserver(()=>{bar();say()}).observe(document.body,{childList:true});
// the phone's own store: browsers inside Instagram keep only small files by themselves
const box=(async()=>{try{return await caches.open(O)}catch(e){return null}})();
const file=async(n,len,main)=>{const u='/p/'+n,c=await box;try{const r=c&&await c.match(u);if(r){const b=await r.arrayBuffer();if(b.byteLength===len){if(main){got[n]=len;bar()}return b}}}catch(e){}
  for(let k=0;;k++)try{const r=await fetch(u);if(!r.ok)throw Error(r.status);const R=r.body.getReader(),b=new Uint8Array(len);let o=0;for(;;){const{done,value}=await R.read();if(done)break;b.set(value,o);o+=value.length;if(main){got[n]=o;bar()}}if(o!==len)throw Error('short');miss=0;say();if(c)c.put(u,new Response(b)).catch(()=>{});return b.buffer}catch(e){if(main){got[n]=0;miss++;say()}await nap(Math.min(8000,700*(k+1)))}};
// two files at a time, so a lost connection never costs more than two pieces
let run=0;const Q=[],turn=f=>new Promise((y,n)=>{Q.push(()=>f().then(y,n).finally(()=>{run--;next()}));next()}),next=()=>{while(run<2&&Q.length){run++;Q.shift()()}};
const join=async(L,main,blob)=>{const A=await Promise.all(L.map(([n,l])=>turn(()=>file(n,l,main))));if(blob)return new Blob(A);if(A.length<2)return A[0];const b=new Uint8Array(A.reduce((a,x)=>a+x.byteLength,0));let o=0;for(const x of A){b.set(new Uint8Array(x),o);o+=x.byteLength}return b.buffer};
window.PART=n=>pr[n]=pr[n]||join(F[n],n!=='snd'&&!n.startsWith('voice'),n==='data');
// pictures: the address becomes a picture in the memory, so no page has to wait for it later
const pic=async(o,k,must)=>{const u=o[k];if(typeof u!=='string'||!u.startsWith('/p/'))return;for(let i=0;must||i<4;i++)try{const r=await fetch(u);if(!r.ok)throw Error(r.status);o[k]=URL.createObjectURL(await r.blob());return}catch(e){await nap(Math.min(8000,700*(i+1)))}};
PART.art=()=>Promise.all([...Object.keys(TEX).map(k=>turn(()=>pic(TEX,k,true))),...Object.keys(IMGS).filter(k=>k.endsWith('_stand')).map(k=>turn(()=>pic(IMGS,k,true)))]);
PART.rest=async()=>{await Promise.all([IMGS,NIGHT].flatMap(o=>Object.keys(o).map(k=>turn(()=>pic(o,k)))));const c=await box,L=new Set(Object.values(F).flat().map(x=>'/p/'+x[0]));try{if(c)for(const q of await c.keys())if(!L.has(new URL(q.url).pathname))await c.delete(q)}catch(e){}};
// a picture of the menu that did not arrive is asked for again
addEventListener('error',e=>{const i=e.target;if(i&&i.tagName==='IMG'&&(i.src||'').includes('/p/')&&(i.n_=(i.n_||0)+1)<6){const u=i.src;setTimeout(()=>{if(i.isConnected){i.src='';i.src=u}},800*i.n_)}},true)}
