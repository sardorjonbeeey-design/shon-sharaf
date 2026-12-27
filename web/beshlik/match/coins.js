// coins.js: ONE kind of money, earned only by playing, for LOOKS only: nothing here makes a hero stronger (user, 2026-12-27: "should not be so easy").
// A normal player (3 matches a day) needs about 3 days for a first common thing, about two weeks for a gold one, more than two months for everything. Measured by check/coins.mjs
export const WIN=[15,20,30],DRAW=8,LOSS=5,FULL=8,DAY=40; // win on Easy, Normal, Hard; after FULL matches in one day a match pays a third; first win against the Rival of the day
export const RUN={3:30,5:80}; // wins in a row, each prize once a day. A loss starts the row again, a draw changes nothing. On Easy the row stops at 3
// the gift of the day comes after the first finished match of a day. Who misses a day goes on where he stopped. First week, then every other week
export const WEEK=[[20,'shirt',30,40,50,60,'boots'],[20,40,30,40,50,60,120]];
// c: colour as seen, n: colour of the number (none = stays white), k: 0 common, 1 rare, 2 gold. need: what must be done first
export const ITEMS=[
 {id:'s_white',t:'shirt',k:0,p:300,c:'#F4F6FA',n:'#10246B',l:['White','Белая']},{id:'s_black',t:'shirt',k:0,p:300,c:'#1B2030',l:['Black','Чёрная']},{id:'s_sky',t:'shirt',k:0,p:300,c:'#39C4FF',n:'#0B1F5C',l:['Sky','Небесная']},
 {id:'s_violet',t:'shirt',k:1,p:700,c:'#8A3CF0',l:['Violet','Лиловая']},{id:'s_yellow',t:'shirt',k:1,p:700,c:'#FFD21E',n:'#10246B',l:['Yellow','Жёлтая']},{id:'s_gold',t:'shirt',k:2,p:1500,c:'#E09A12',n:'#201400',l:['Gold','Золотая'],need:['cups',1]},
 {id:'b_blue',t:'boots',k:0,p:400,c:'#1552F0',l:['Blue','Синие']},{id:'b_black',t:'boots',k:0,p:400,c:'#232838',l:['Black','Чёрные']},{id:'b_orange',t:'boots',k:0,p:400,c:'#FF7A1C',l:['Orange','Оранжевые']},
 {id:'b_violet',t:'boots',k:1,p:900,c:'#9A48FF',l:['Violet','Лиловые']},{id:'b_pink',t:'boots',k:1,p:900,c:'#FF4FA3',l:['Pink','Розовые']},{id:'b_gold',t:'boots',k:2,p:2000,c:'#F0AE1E',l:['Gold','Золотые'],need:['days',10]}];
// stadiums (user, 2026-12-27: by level AND coins, both). lv: level of the best hero, p: coins. They change nothing in the match. pv: this save already knows about locked stadiums
export const PLACE=[null,{id:'p_beach',lv:10,p:300},{id:'p_cyber',lv:25,p:800}];
export const open=(q,i)=>!PLACE[i]||q.o.includes(PLACE[i].id);
export function buyPlace(q,i,best){const x=PLACE[i];if(!x||open(q,i))return'no';if(best<x.lv)return'level';if(q.c<x.p)return'coins';q.c-=x.p;q.o.push(x.id);return''}
export const item=id=>ITEMS.find(x=>x.id===id);
const int=(v,a,b)=>Math.max(a,Math.min(b,Math.round(+v)||0));
// c coins, sk wins in a row, d day of the last match, n matches of that day, g gifts taken, gd day of the last gift, r3 r5 days of the row prizes, o owned, s b what the team wears, fs fb free choices
export const fresh=()=>({c:0,sk:0,d:0,n:0,g:0,gd:0,r3:0,r5:0,o:[],s:'',b:'',fs:0,fb:0,pv:1});
export function clean(x){const q=fresh();if(!x||typeof x!=='object')return q;q.c=int(x.c,0,99999);q.sk=int(x.sk,0,5);for(const k of['d','gd','r3','r5'])q[k]=int(x[k],0,99999);q.n=int(x.n,0,999);q.g=int(x.g,0,9999);q.fs=int(x.fs,0,3);q.fb=int(x.fb,0,3);q.o=Array.isArray(x.o)?[...ITEMS,PLACE[1],PLACE[2]].map(i=>i.id).filter(i=>x.o.includes(i)):[];q.pv=x.pv?1:0;for(const[k,t]of[['s','shirt'],['b','boots']])q[k]=q.o.includes(x[k])&&item(x[k]).t===t?x[k]:'';return q}
export const gift=n=>WEEK[n<7?0:1][n%7];
const left=(q,t)=>ITEMS.filter(i=>i.t===t&&!i.k&&!q.o.includes(i.id)).length;
// one finished match. w: win 0 / loss 1 / draw 2, l: level, first: first win against the Rival of the day. Returns what was earned and why
export function pay(q,{w,l,day,first}){const out=[];if(q.d!==day){q.d=day;q.n=0}q.n++;const base=w===0?WIN[l]:w===2?DRAW:LOSS,add=(n,why)=>{q.c=Math.min(99999,q.c+n);out.push([n,why])};add(q.n>FULL?Math.ceil(base/3):base,'match');if(first)add(DAY,'day');
  if(w===1)q.sk=0;else if(w===0){if(q.sk>=5)q.sk=0;q.sk=l===0?Math.max(q.sk,Math.min(3,q.sk+1)):q.sk+1;for(const n of[3,5])if(q.sk===n&&q['r'+n]!==day){q['r'+n]=day;add(RUN[n],'row'+n)}}
  if(q.gd!==day){q.gd=day;const g=gift(q.g++);if(typeof g==='number')add(g,'gift');else if(left(q,g)>q[g==='shirt'?'fs':'fb']){q[g==='shirt'?'fs':'fb']++;out.push([0,g])}else add(150,'gift')}return out}
export const met=(i,rec,days)=>!i.need||(i.need[0]==='cups'?(rec.cups||0):days)>=i.need[1];
export const free=(q,i)=>!i.k&&!q.o.includes(i.id)&&q[i.t==='shirt'?'fs':'fb']>0;
// buy and put on. '' = done
export function buy(q,id,rec,days){const i=item(id);if(!i||q.o.includes(id))return'no';if(!met(i,rec,days))return'need';const f=i.t==='shirt'?'fs':'fb';if(free(q,i))q[f]--;else if(q.c>=i.p)q.c-=i.p;else return'coins';q.o.push(id);q[i.t==='shirt'?'s':'b']=id;return''}
export const wins=(q,i,l)=>Math.ceil(Math.max(0,i.p-q.c)/WIN[l]);
