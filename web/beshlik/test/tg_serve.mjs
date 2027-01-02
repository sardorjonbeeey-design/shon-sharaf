// tg_serve.mjs <out folder of build.sh> <port> : the real worker.js with a REAL data base (SQLite in memory) and a stand-in for the Telegram app.
// POST /_tg {start:'<code>', uid, pick:'right'|'wrong'|'no'} acts like a player in the bot; returns what the bot said. Used by check_tg.mjs
import http from 'node:http';import fs from 'node:fs';import{pathToFileURL}from'node:url';import{Readable}from'node:stream';import{DatabaseSync}from'node:sqlite';
const[,,D,PORT]=process.argv;fs.copyFileSync(D+'/worker.js',D+'/worker_tg.mjs');const w=(await import(pathToFileURL(D+'/worker_tg.mjs'))).default,sq=new DatabaseSync(':memory:');sq.exec(fs.readFileSync(D+'/schema.sql','utf8'));sq.exec("UPDATE conf SET v=1 WHERE k='open';UPDATE conf SET v=1000 WHERE k='cap'");
const prep=sql=>{let a=[];const s=sq.prepare(sql),st={bind:(...x)=>{a=x;return st},all:async()=>({results:s.all(...a)}),first:async()=>s.get(...a)??null,run:async()=>({meta:{changes:Number(s.run(...a).changes)}})};return st};
const f=n=>{const p=n==='bot-hello.jpg'?new URL('./bot/hello.jpg',import.meta.url).pathname:D+'/'+(n==='game'?'game.html.gz':n);return fs.existsSync(p)?new ReadableStream({start(c){c.enqueue(fs.readFileSync(p));c.close()}}):null};
const env={KEY:'k',GAME:{get:async n=>f(n),getWithMetadata:async n=>({value:f(n),metadata:{tag:'t'}})},DB:{prepare:prep,batch:async l=>{for(const x of l)await x.run()}}};
const key=[...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode('rivalball:hook:k')))].map(x=>x.toString(16).padStart(2,'0')).join('');
const up=async(b,k=key)=>{const r=await w.fetch(new Request('http://localhost:'+PORT+'/tg',{method:'POST',headers:{'x-telegram-bot-api-secret-token':k},body:JSON.stringify(b)}),env),s=await r.text();return{s:r.status,b:s.startsWith('{')?JSON.parse(s):s}};
http.createServer(async(q,r)=>{const b=q.method==='POST'?await new Promise(y=>{let s='';q.on('data',x=>s+=x).on('end',()=>y(s))}):undefined;
 if(q.url==='/_sql'){r.end(JSON.stringify(sq.prepare(b).all()));return}
 if(q.url==='/_tg'){const o=JSON.parse(b),from={id:o.uid,language_code:o.lang||'uz'},chat={id:o.uid,type:'private'};if(o.key)return r.end(JSON.stringify(await up({},o.key)));
  const a=await up({message:{from,chat,text:'/start'+(o.start?' '+o.start:'')}});if(!o.pick||!a.b.reply_markup)return r.end(JSON.stringify(a));
  const num=(sq.prepare('SELECT num FROM links WHERE c=?').get(o.start)||{}).num,bs=a.b.reply_markup.inline_keyboard.flat(),x=o.pick==='no'?bs.at(-1):bs.find(z=>/^\d+$/.test(z.text)&&(+z.text===num)===(o.pick==='right'));const e=await up({callback_query:{from,message:{chat,message_id:1},data:x.callback_data}});return r.end(JSON.stringify({ask:a.b,end:e.b}))}
 const a=await w.fetch(new Request('http://localhost:'+PORT+q.url,{method:q.method,headers:q.headers,body:b}),env);r.writeHead(a.status,Object.fromEntries(a.headers));a.body?Readable.fromWeb(a.body).pipe(r):r.end()}).listen(+PORT,()=>console.log('up',PORT));
