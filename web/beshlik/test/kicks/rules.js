// rules.js: PENALTY DUEL and KEEPER HERO (plan: ../modes/MODES_LOGIC.md). No pictures here, so the same rules run in check.mjs. Screen sides: -1 left, 0 middle, 1 right. Metres, seconds.
export const G={w:3.6,h:2.1,br:.18,g:11.5},cl=(x,a=0,b=1)=>x<a?a:x>b?b:x;
export const rng=s=>()=>(s=s*16807%2147483647)/2147483647;
const gauss=r=>(r()+r()+r()+r()-2)*1.73;
// SIZE AND BALANCE BELONG TOGETHER (user, 2027-01-01). The goal is WIDE times as wide as the metres of the rules. Nobody saves by luck any more: a keeper reaches so many real metres to the side in the time he has, and a ball further out is a goal
export const WIDE=1.8;
// ------------------------------------------------------------ our kick. The ball flies exactly along the drawn line (user, 2027-01-01: "only last point matters"), so there is no luck in the aim: a miss is a badly drawn line
// The price: a slow careful line gives the keeper time to read it and a slower ball, a quick one is hard to draw exactly
// PRESSURE (user's recording, 2027-01-01: four seconds of loops and still a goal): the touch starts the run-up, so there are only TIME seconds to draw; the line is one clean bend; the keeper walks along his line (WALK metres to each side)
export const TIME=[1.0,.85,.72],WALK=[.45,.70,.95],BEND=.17;
export const P={D:8,read:[.16,.30,.40],slow:.22,habit:.28,reach:[2.10,2.35,2.55],T:p=>.56-.20*p};
// how far the rival keeper gets when he goes to the right side: a slow ball gives him time, a high one is further away
export const gets=(level,z,T)=>P.reach[level]+(T-.42)*6-.25*Math.max(0,z-1);
const chance=(level,d,z,T)=>cl(.5+(gets(level,z,T)-d)/1.7,.36,.84);
export const sideOf=y=>Math.abs(y)<.45?0:Math.sign(y);
// ky: where the keeper is when the ball is kicked, metres to the right on the screen. Sides count from him, not from the middle of the goal
// y,z: where the line ends, p: power 0..1, c: how much it bends (metres of the rules, with sign), early: the side its first part points to, len: longer than straight (1 = straight), hist: [side, bent] of the last kicks
export function ours(level,{y,z,p,c=0,early=null,len=1,ky=0},hist,r){const T=P.T(p)*Math.max(1,len),d=Math.abs(y*WIDE-ky),side=d<.75?0:Math.sign(y*WIDE-ky),H=hist.slice(-3),habit=H.length===3&&H.every(h=>h[0]===side),bends=hist.slice(-2).filter(h=>h[1]).length;
  const a=r(),b=r(),q=r(),read=P.read[level]+P.slow*(1-p)+(habit?P.habit:0)+(Math.abs(c)>.3?.09*bends:0);
  const k=a<read?side:b<.34&&early!=null?early:b<.34+.28?-1:b<.34+.56?1:0,w=G.w/2-G.br*.5/WIDE,h=G.h-G.br*.5;
  let out='goal';if(Math.abs(y)>w||z>h)out=Math.abs(y)<w+.09&&z<h+.2?'post':'miss';else if(k===side&&q<(side?chance(level,d,z,T):.94))out='save';
  return{y,z,c,side,keeper:k,out,T,habit}}
// ------------------------------------------------------------ a rival kicks. lead: he shows a side so long before the kick. fake: he shows the other side first
const shot=(r,o)=>{const a=r(),side=a<.12?0:a<.56?-1:1,y=side?side*(o.y0+(o.y1-o.y0)*r()):(r()-.5)*.4,z=.3+1.25*r(),off=r()<o.off,q=r();return{side,y:off?side?side*(1.98+.3*r()):y:y,z:off&&!side?2.45+.4*r():z,off,lead:o.lead,T:o.T,show:side,fake:0,roll:q}};
export const LEAD=[.41,.38,.35],TRUE=[.84,.80,.76],OFF=[.17,.07,.04],FAR=[[.85,1.55],[.90,1.60],[.90,1.60]];
export function theirs(level,r){const[y0,y1]=FAR[level],s=shot(r,{lead:LEAD[level],T:.45,off:OFF[level],y0,y1});if(r()>TRUE[level])s.show=[-1,0,1].filter(x=>x!==s.side)[r()<.5?0:1];return s}
// Keeper hero, shot n = 1,2,3...
export const K={lives:3,up:15,lead:n=>.15+.20*Math.exp(-n/18),T:n=>.56+.06*Math.exp(-n/18),far:n=>Math.min(1.55,1.05+.025*n),fake:n=>n<9?0:Math.min(.25,.012*(n-8)),gap:n=>Math.max(1.1,2.0-.03*n)};
export function wave(n,r){const s=shot(r,{lead:K.lead(n),T:K.T(n),off:0,y0:.85,y1:K.far(n)});s.fake=r()<K.fake(n)&&s.side?1:0;s.who=r()*3|0;if(s.fake)s.show=-s.side;return s}
// Stone reaches further the earlier the person goes: metres to the side for the seconds that are left. No luck in it
export const REACH=left=>left<.10?0:Math.min(3.15,1.45+3.5*(left-.10));
// dive: side the person chose, left: seconds until the ball is there when he chose (0 = he stays in the middle)
export function judge(s,dive,left){if(s.off)return'miss';if(dive!==s.side)return'goal';if(!s.side)return'save';return Math.abs(s.y)*WIDE<=REACH(left)?'save':'goal'}
// ------------------------------------------------------------ the duel: 5 kicks each, it stops when nobody can catch up, then pairs
export class Duel{constructor(level,seed){this.level=level;this.r=rng(seed);this.a=[];this.b=[];this.hist=[];this.win=null}
  get turn(){return this.a.length===this.b.length?0:1}
  get score(){const n=L=>L.filter(x=>x).length;return[n(this.a),n(this.b)]}
  put(ok){(this.turn?this.b:this.a).push(ok?1:0);const[x,y]=this.score,la=Math.max(0,5-this.a.length),lb=Math.max(0,5-this.b.length);if(this.a.length<=5&&this.b.length<=5&&(la||lb)){if(x>y+lb)this.win=1;else if(y>x+la)this.win=0}else if(this.a.length===this.b.length&&x!==y)this.win=x>y?1:0;return this.win}
  // does this kick decide the duel (for the slow motion)
  get last(){const q=Object.assign(Object.create(Duel.prototype),{a:[...this.a],b:[...this.b],win:null});return q.put(this.turn?0:1)===1}
  get hot(){if(this.turn)return false;const q=Object.assign(Object.create(Duel.prototype),{a:[...this.a],b:[...this.b],win:null});return q.put(1)!=null}}
export class Hero{constructor(seed){this.r=rng(seed);this.n=0;this.saves=0;this.lives=K.lives;this.row=0;this.best=0}
  // IMPOSSIBLE SAVE: after five saves in a row comes a ball of fire. Less time, no fake, counts 2
  get fire(){return this.row>0&&this.row%6===5}
  next(){const s=wave(++this.n,this.r);if(this.fire){s.fire=1;if(!s.side){s.side=s.show=this.n%2?1:-1;s.y=s.side*(Math.abs(s.y)>.9?Math.abs(s.y):1.25)}s.fake=0;s.show=s.side;s.lead*=.90;s.z=Math.max(.9,Math.min(1.5,s.z))}return s}
  put(ok){let up=0;const big=this.fire;if(ok){const s0=this.saves;this.saves+=big?2:1;this.row++;this.best=Math.max(this.best,this.row);if(Math.floor(this.saves/K.up)>Math.floor(s0/K.up)&&this.lives<K.lives){this.lives++;up=1}}else{this.lives--;this.row=0}return up}
  get over(){return this.lives<=0}}
// ------------------------------------------------------------ FREE KICKS: 5 kicks, each from a harder place, 1 point for a goal, 2 in a top corner; all five in = a bonus kick for 3
// d: metres to the goal line, y: metres to the side (screen), n: men in the wall, side: the side of the goal the wall covers, L: how good the keeper is
export const FREE={at:[{d:11,y:0,n:2,side:-1,L:0},{d:12,y:3.2,n:2,side:-1,L:0},{d:13,y:-3.6,n:2,side:1,L:1},{d:14,y:2.2,n:3,side:1,L:1},{d:15,y:-1.2,n:3,side:1,L:2},{d:17,y:0,n:3,side:-1,L:2}],bend:.30,wall:4.6,man:.31,tall:1.52,walk:0};
export const wallHit=(w,y,z)=>!!w&&Math.abs(y-w.y)<w.n*FREE.man+.16&&z<FREE.tall+.10;
export const topCorner=a=>Math.abs(a.y)>1.15&&a.z>1.30;
// where the keeper stands (metres on the screen, + = right): beside the wall, and closer to the side of the goal that was used in the last kicks. w: list of +1 right, -1 left
export const stand=(w,side=1)=>{let n=0;const l=w[w.length-1];for(let i=w.length-1;i>=0&&w[i]===l;i--)n++;/* right, left, right: he has seen it and waits on the next side */let e=1;for(let i=w.length-1;i>0&&w[i]!==w[i-1];i--)e++;const s=e>=3?-l:l;return cl(-side*1.0+(n?s*(e>=3?1.9:[0,1.5,1.9,2.3][Math.min(3,n)]):0),-1.7,1.7)};
// NO LUCK (user, 2027-01-01: "hard by chance"; the same shots gave 0 and then 8 points). The keeper reaches a zone that everybody can see on the goal: inside = saved, outside = goal. A harder ball makes it smaller, high balls too
// ENDLESS (user: "feeling easy doesn't make user come back"): 3 misses end it, every kick is a little harder than the last, a good player always finds his limit. The places come from the seed, so a friend with the code gets the same kicks
FREE.zone=i=>1.7+1.15*(1-Math.exp(-i/11));FREE.time=i=>.80+.8*Math.exp(-i/9);
export const place=(seed,i)=>{if(i<5)return FREE.at[i];const r=rng((seed%1e6+i*7919)%2147483646+1);r();r();const d=13+4*r();return{d,y:(r()*2-1)*3.6,n:3,side:r()<.5?-1:1}};
export const half=(i,z,p)=>FREE.zone(i)+.7*(1-p)-.25*Math.max(0,z-1); // metres to each side of the keeper
export function free(q,i,a,wall){const k=Math.pow(q.d/8,.75),T=P.T(a.p)*k*Math.max(1,a.len||1),w=G.w/2-G.br*.5/WIDE,h=G.h-G.br*.5,d=a.y*WIDE-a.ky,side=Math.abs(d)<.75?0:Math.sign(d),off=Math.abs(a.y)>w||a.z>h,out=off?Math.abs(a.y)<w+.09&&a.z<h+.2?'post':'miss':wall?'wall':Math.abs(d)<half(i,a.z,a.p)?'save':'goal';return{y:a.y,z:a.z,c:a.c||0,side,keeper:side,out,T,pts:out==='goal'?topCorner(a)?2:1:0}}
// ------------------------------------------------------------ TARGET SHOTS: 60 seconds, no keeper. r: metres, from: seconds after which it moves, v: metres a second
export const TGT={d:9.5,time:60,kinds:{'+2':{r:.36,c:'#FF7A1A'},10:{r:.60,c:'#2F6BFF'},25:{r:.45,c:'#1FA84F'},50:{r:.31,c:'#FF8A1F'},100:{r:.28,c:'#9A3DF0'}},back:1.0,x2:4,x3:8,draw:1.3};
export const mult=n=>n>=TGT.x3?3:n>=TGT.x2?2:1;
// what hangs in the goal at the start; 100 comes for 4.5 seconds every 9 seconds and always moves
export const SET=[10,25,25,50];
export function spot(list,p,r){const R=TGT.kinds[p].r;for(let i=0;i<60;i++){const q={p,y:(r()*2-1)*(G.w/2*WIDE-R-.12),z:R+.12+r()*(G.h-2*R-.2),s:r()<.5?-1:1};if(list.every(o=>Math.hypot(o.y-q.y,o.z-q.z)>TGT.kinds[o.p].r+R+.10))return q}return null}
export function move(q,t,dt){const v=q.p===100?1.1+.5*Math.min(1,t/40):q.p===50?t>20?.7:.35:t>40?.45:0;if(!v)return;const L=G.w/2*WIDE-TGT.kinds[q.p].r-.1;q.y+=q.s*v*dt;if(Math.abs(q.y)>L){q.y=Math.sign(q.y)*L;q.s*=-1}}
