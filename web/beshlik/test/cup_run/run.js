// run.js: the Cup Run (private test, user 2026-12-28). Five rivals, each with one rule; after every win one card out of three; one loss ends the run, with one second chance.
// Only data and counting here: no pictures, so run_sim.mjs can play hundreds of runs with it.
export const CARDS=['long','team','board','thief','last','behind'];
// h: heroes, s: how they play, rule: see modes.js
export const RIVALS={
 river:{n:['River','Река'],h:['water','sand','ice','tree'],s:'block',ic:'drop',d:['Wet pitch','Мокрое поле'],i:['The ball rolls farther for everybody','Мяч катится дальше у всех'],rule:{slick:1}},
 storm:{n:['Storm','Шторм'],h:['lightning','wind','water','stone'],s:'press',ic:'lightning',d:['Double power','Двойная сила'],i:['Powers fill twice as fast','Силы копятся вдвое быстрее'],rule:{charge:2}},
 desert:{n:['Desert','Пустыня'],h:['sand','fire','wind','tree'],s:'',ic:'number-circle-three',d:['First to 3','До 3 голов'],i:['Who scores 3 first, wins','Кто первым забьёт 3, победит'],rule:{to:3,len:180}},
 metal:{n:['Metal','Металл'],h:['iron','fire','shadow','stone'],s:'press',ic:'prohibit',d:['No powers','Без сил'],i:['Only football today','Только футбол'],rule:{nopow:1}},
 frost:{n:['Frost','Мороз'],h:['ice','water','wind','stone'],s:'block',ic:'sneaker-move',d:['Never tired','Без усталости'],i:['Nobody gets tired','Никто не устаёт'],rule:{run:1}},
 night:{n:['Night','Ночь'],h:['shadow','lightning','iron','stone'],s:'',ic:'star',d:['Big final','Большой финал'],i:['Two and a half minutes','Две с половиной минуты'],rule:{len:150}}};
export const N=5;
const mix=(a,r)=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
// how strong rival r is (0..4): the level, how clever inside it, and how well he reacts to pressing. st: how often the Cup was won already
export const POWER=[{l:0,f:.2,k:.5},{l:0,f:.75,k:.7},{l:1,f:.1,k:.85},{l:1,f:.45,k:1},{l:1,f:.8,k:1}];
// d: easy wins (3 goals or more) in this run make the next rivals stronger
export const strong=(r,st=0,d=0)=>{const q=POWER[r];return{l:q.l,f:Math.min(2.2-q.l,q.f+.15*Math.min(4,st)+.22*Math.min(4,d)),k:Math.min(1,q.k+.1*(st+d))}};
// a new run. Metal never comes first; Night is always the final
export const fresh=(rnd=Math.random)=>{let T;do T=mix(['river','storm','desert','metal','frost'],rnd).slice(0,4);while(T[0]==='metal');return{r:0,T:[...T,'night'],c:[],h:1,d:0,res:[],o:null}};
export const offer=(q,rnd=Math.random)=>q.o=mix(CARDS.filter(c=>!q.c.includes(c)),rnd).slice(0,3);
// after a match. win 0: we won, 1: we lost, -1: draw. Returns what happens next: pick, cup, chance, over, again
export function after(q,win,score,rnd){if(win===0){const[a,b]=score.split(':').map(Number);if(a-b>=3)q.d=(q.d||0)+1;q.res.push(score);q.r++;if(q.r===N)return'cup';offer(q,rnd);return'pick'}if(win<0)return'again';if(q.h){q.h=0;return'chance'}q.lost=score;return'over'}
export const take=(q,c)=>{if(!q.o||!q.o.includes(c))return false;q.c.push(c);q.o=null;return true};
// a saved run from the phone is only used when it is whole
export const good=q=>!!q&&Number.isInteger(q.r)&&q.r>=0&&q.r<N&&Array.isArray(q.T)&&q.T.length===N&&q.T.every(k=>RIVALS[k])&&Array.isArray(q.c)&&q.c.every(c=>CARDS.includes(c))&&new Set(q.c).size===q.c.length&&Array.isArray(q.res)&&(q.o===null||Array.isArray(q.o)&&q.o.length>0&&q.o.every(c=>CARDS.includes(c)&&!q.c.includes(c)));
