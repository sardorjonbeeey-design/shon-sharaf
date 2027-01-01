// rules.js: PENALTY DUEL and KEEPER HERO (plan: ../modes/MODES_LOGIC.md). No pictures here, so the same rules run in check.mjs. Screen sides: -1 left, 0 middle, 1 right. Metres, seconds.
export const G={w:3.6,h:2.1,br:.18,g:11.5},cl=(x,a=0,b=1)=>x<a?a:x>b?b:x;
export const rng=s=>()=>(s=s*16807%2147483647)/2147483647;
const gauss=r=>(r()+r()+r()+r()-2)*1.73;
// SIZE AND BALANCE BELONG TOGETHER (user, 2027-01-01). The goal is WIDE times as wide as the metres of the rules. Nobody saves by luck any more: a keeper reaches so many real metres to the side in the time he has, and a ball further out is a goal
export const WIDE=1.8;
// ------------------------------------------------------------ our kick
export const P={D:8,read:[.06,.24,.40],habit:.30,reach:[2.20,2.56,2.84],sig:p=>.07+.17*p*p,T:p=>.53-.19*p};
// how far the rival keeper gets when he goes to the right side: a slow ball gives him time, a high one is further away
export const gets=(level,z,T)=>P.reach[level]+(T-.42)*8-.30*Math.max(0,z-1);
const chance=(level,y,z,T)=>cl(.5+(gets(level,z,T)-Math.abs(y)*WIDE)/1.3,.05,.80);
export const sideOf=y=>Math.abs(y)<.45?0:Math.sign(y);
// y,z: where the person aims, p: power 0..1, c: curl -1.2..1.2, hist: sides of the last kicks. A curved ball is harder to read, but less exact
export function ours(level,{y,z,p,c=0},hist,r){const e=P.sig(p)+.03*Math.abs(c),T=P.T(p),Y=y+gauss(r)*e,Z=Math.max(G.br,z+gauss(r)*e*.8),side=sideOf(Y),H=hist.slice(-3),habit=H.length===3&&H.every(s=>s===side);
  const a=r(),b=r(),q=r(),k=a<P.read[level]+(habit?P.habit:0)-.08*Math.abs(c)?side:b<.42?-1:b<.84?1:0,w=G.w/2-G.br*.5/WIDE,h=G.h-G.br*.5;
  let out='goal';if(Math.abs(Y)>w||Z>h)out=Math.abs(Y)<w+.12&&Z<h+.2?'post':'miss';else if(k===side&&q<(side?chance(level,Y,Z,T)-.10*Math.abs(c):.93))out='save';
  return{y:Y,z:Z,c,side,keeper:k,out,T,habit}}
// ------------------------------------------------------------ a rival kicks. lead: he shows a side so long before the kick. fake: he shows the other side first
const shot=(r,o)=>{const a=r(),side=a<.12?0:a<.56?-1:1,y=side?side*(o.y0+(o.y1-o.y0)*r()):(r()-.5)*.4,z=.3+1.25*r(),off=r()<o.off,q=r();return{side,y:off?side?side*(1.98+.3*r()):y:y,z:off&&!side?2.45+.4*r():z,off,lead:o.lead,T:o.T,show:side,fake:0,roll:q}};
export const LEAD=[.41,.38,.35],TRUE=[.84,.80,.76],OFF=[.08,.05,.04],FAR=[[.85,1.55],[.90,1.60],[.90,1.60]];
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
  get hot(){if(this.turn)return false;const q=Object.assign(Object.create(Duel.prototype),{a:[...this.a],b:[...this.b],win:null});return q.put(1)!=null}}
export class Hero{constructor(seed){this.r=rng(seed);this.n=0;this.saves=0;this.lives=K.lives;this.row=0;this.best=0}
  next(){return wave(++this.n,this.r)}
  put(ok){let up=0;if(ok){this.saves++;this.row++;this.best=Math.max(this.best,this.row);if(this.saves%K.up===0&&this.lives<K.lives){this.lives++;up=1}}else{this.lives--;this.row=0}return up}
  get over(){return this.lives<=0}}
