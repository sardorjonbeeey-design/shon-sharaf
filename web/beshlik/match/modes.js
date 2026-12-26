// modes.js: ways to play (user, 2026-12-26: "little variety"). Three match types, the Rival of the day, the season ladder.
// rule = {len: seconds, to: goals that end the match, charge: how much faster powers fill, nopow, run: nobody gets tired, slick: wet ball rolls farther}. sim.js reads it as this.rl
export const TYPES=[{id:'time',n:['90 seconds','90 секунд'],rule:null},{id:'to3',n:['First to 3','До 3 голов'],rule:{to:3,len:180},d:['First to 3 goals','До трёх голов'],i:['Who scores 3 goals first, wins','Кто первым забьёт 3 гола, тот победил']},{id:'power',n:['Power','Матч сил'],rule:{charge:3},d:['Power match','Матч сил'],i:['Powers fill three times as fast','Силы копятся в три раза быстрее']}];
export const RULES=[
{id:'fast',rule:{charge:2},d:['Double power','Двойная сила'],i:['Powers fill twice as fast','Силы копятся вдвое быстрее']},
{id:'one',rule:{to:1,len:120},d:['One goal','Один гол'],i:['The first goal wins the match','Первый гол решает матч']},
{id:'run',rule:{run:1},d:['No limits','Без усталости'],i:['Nobody gets tired today','Сегодня никто не устаёт']},
{id:'nopow',rule:{nopow:1},d:['Only football','Только футбол'],i:['No powers today','Сегодня без сил']},
{id:'slick',rule:{slick:1},d:['Wet pitch','Мокрое поле'],i:['The ball rolls faster and farther','Мяч катится быстрее и дальше']},
{id:'to3',rule:{to:3,len:180},d:['First to 3','До трёх голов'],i:['Who scores 3 goals first, wins','Кто первым забьёт 3 гола, тот победил']},
{id:'long',rule:{len:150},d:['Big match','Большой матч'],i:['Two and a half minutes','Две с половиной минуты']}];
const NM=[['The Twins of Night','Близнецы ночи'],['Hot Sand','Горячий песок'],['Iron Garden','Железный сад'],['Ice Breakers','Ледоколы'],['The Storm Seven','Штормовая семёрка'],['Smoke and Steel','Дым и сталь'],['River Kings','Короли реки'],['Wild Wind','Дикий ветер'],['The Last Flame','Последнее пламя'],['Deep Roots','Глубокие корни'],['Cold Thunder','Холодный гром']];
export const BONUS=3; // points for each of our heroes: first win against the Rival of the day, or a won ladder cup
// the same day, rival and rule for everybody: the day changes at midnight in Tashkent
export const dayNo=(now=Date.now())=>Math.floor((now+18e6)/864e5),hoursLeft=(now=Date.now())=>Math.ceil(24-((now+18e6)%864e5)/36e5);
export function today(d=dayNo()){let s=(d*48271+11)%2147483647;const r=()=>(s=s*16807%2147483647)/2147483647;r();r();const L=['ice','fire','sand','lightning','shadow','iron','water','wind'];for(let i=L.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[L[i],L[j]]=[L[j],L[i]]}return{day:d,h:[...L.slice(0,3),r()<.5?'stone':'tree'],s:['','press','block'][Math.floor(r()*3)],n:NM[d%NM.length],...RULES[d%RULES.length]}}
// THE LADDER: every step is one cup (three rivals). l: level, f: how clever inside this level. Measured with check/ladder.mjs
export const LAD=[{n:['Street','Двор'],l:0,f:.3},{n:['District','Район'],l:0,f:.8},{n:['City','Город'],l:0,f:1.1},{n:['Region','Область'],l:1,f:-.7},{n:['Country','Страна'],l:1,f:-.45},{n:['Champions','Чемпионы'],l:1,f:-.2}];
export const lad=u=>u&&Number.isFinite(u.s)?{s:Math.max(0,Math.min(LAD.length-1,u.s|0)),n:Math.max(1,(u.n|0)||1)}:{s:0,n:1};
// round 0, 1, 2 = quarter-final to final. A new season is a little harder, up to the fifth
export const ladForm=(q,r)=>LAD[q.s].f+[-.15,0,.15][r]+.12*Math.min(4,q.n-1);
export const climb=q=>q.s+1<LAD.length?{s:q.s+1,n:q.n}:{s:0,n:q.n+1};
