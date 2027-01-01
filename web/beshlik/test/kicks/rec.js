// rec.js: writes every game of the private test into the database of its own page (claude.use('db')). Without internet it waits on the phone
const KEY='rbkickrec',now=()=>Date.now(),sid=now().toString(36)+Math.random().toString(36).slice(2,5);let out={},db=null,busy=false,n=0;try{out=JSON.parse(localStorage.getItem(KEY)||'{}')||{}}catch(e){}
const keep=()=>{try{localStorage.setItem(KEY,JSON.stringify(out))}catch(e){}},send=(p,d)=>{out[p]=d;keep();pump()};
async function pump(){if(busy||!db)return;busy=true;try{for(;;){const p=Object.keys(out)[0];if(!p)break;const s=JSON.stringify(out[p]);await db.doc(p).set(JSON.parse(s));if(out[p]&&JSON.stringify(out[p])===s)delete out[p];keep()}}catch(e){setTimeout(pump,15000)}busy=false}
(async()=>{try{db=window.claude&&claude.use?await claude.use('db'):null}catch(e){}pump()})();addEventListener('online',()=>pump());
const ses={sid,at:now(),phone:navigator.userAgent.slice(0,200),w:innerWidth,h:innerHeight,dpr:window.devicePixelRatio||1,ev:[]};let T=0;
window.TELL=(k,v)=>{if(ses.ev.length<400)ses.ev.push([Math.round((now()-ses.at)/1000),k,v==null?'':typeof v==='object'?JSON.stringify(v).slice(0,300):String(v).slice(0,120)]);clearTimeout(T);T=setTimeout(()=>send('sessions/'+sid,ses),2000)};
addEventListener('error',e=>TELL('err',e.message));addEventListener('unhandledrejection',e=>TELL('err',e.reason&&e.reason.message||e.reason));document.addEventListener('visibilitychange',()=>TELL(document.hidden?'hidden':'back'));TELL('open');
export const report=d=>send('games/'+sid+'-'+String(++n).padStart(3,'0'),{sid,at:now(),no:n,fps:Math.round((window.STAT&&STAT.fps)||0),...d});
