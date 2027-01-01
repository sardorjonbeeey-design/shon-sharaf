// rules.js: PENALTY DUEL and KEEPER HERO (plan: ../modes/MODES_LOGIC.md). No pictures here, so the same rules run in check.mjs. Screen sides: -1 left, 0 middle, 1 right. Metres, seconds.
export const G={w:3.6,h:2.1,br:.18,g:11.5},cl=(x,a=0,b=1)=>x<a?a:x>b?b:x;
export const rng=s=>()=>(s=s*16807%2147483647)/2147483647;
const gauss=r=>(r()+r()+r()+r()-2)*1.73;
// ------------------------------------------------------------ our kick
export const P={D:8,read:[.06,.22,.38],habit:.35,sig:p=>.05+.36*p*p,T:p=>8/(15.2+.045*80+3.2*p),need:.26};
// he is at the right side: power beats him anywhere in the goal, a weak ball is saved even near the corner (user, 2027-01-01: "only corner is possible to score")
export const chance=(y,z,p)=>cl(.94-.42*Math.max(0,Math.abs(y)-.6)-.18*Math.max(0,z-.6)/1.2-.60*(p-.5),.08,.92);
export const sideOf=y=>Math.abs(y)<.5?0:Math.sign(y);
// y,z: where the person aims, p: power 0..1, hist: sides of the last kicks
// c: curl of the swipe, -1.2..1.2. A curved ball is harder to read and to reach, but less exact
export function ours(level,{y,z,p,c=0},hist,r){const e=P.sig(p)+.05*Math.abs(c),Y=y+gauss(r)*e,Z=Math.max(G.br,z+gauss(r)*e*.8),side=sideOf(Y),H=hist.slice(-3),habit=H.length===3&&H.every(s=>s===side);
  const a=r(),b=r(),q=r(),k=a<P.read[level]+(habit?P.habit:0)+.45*Math.max(0,1-p/.4)/* a slow ball: he sees where it goes */-.08*Math.abs(c)?side:b<.42?-1:b<.84?1:0,w=G.w/2-G.br*.5,h=G.h-G.br*.5;
  let out='goal';if(Math.abs(Y)>w||Z>h)out=Math.abs(Y)<w+.20&&Z<h+.2?'post':'miss';else if(k===side&&q<(side?chance(Y,Z,p)-.16*Math.abs(c):.92))out='save';else if(k!==side&&!side&&q<.15)out='save';
  return{y:Y,z:Z,c,side,keeper:k,out,T:P.T(p),habit}}
// ------------------------------------------------------------ a rival kicks. lead: he shows a side so long before the kick. fake: he shows the other side first
const shot=(r,o)=>{const a=r(),side=a<.12?0:a<.56?-1:1,y=side?side*(.95+.5*r()):(r()-.5)*.5,z=.3+1.25*r(),off=r()<o.off,q=r();return{side,y:off?side?side*(2.05+.4*r()):y:y,z:off&&!side?2.45+.4*r():z,off,lead:o.lead,T:o.T,show:side,fake:0,roll:q,hold:o.hold}};
export const LEAD=[.44,.36,.30],TRUE=[.82,.76,.72],OFF=[.10,.05,.03];
export function theirs(level,r){const s=shot(r,{lead:LEAD[level],T:.42,off:OFF[level],hold:.82});if(r()>TRUE[level])s.show=[-1,0,1].filter(x=>x!==s.side)[r()<.5?0:1];return s}
// Keeper hero, shot n = 1,2,3...
export const K={lives:3,up:15,lead:n=>.14+.20*Math.exp(-n/16),T:n=>.56+.06*Math.exp(-n/16),fake:n=>n<9?0:Math.min(.25,.012*(n-8)),gap:n=>Math.max(1.1,2.0-.03*n)};
export function wave(n,r){const s=shot(r,{lead:K.lead(n),T:K.T(n),off:0,hold:.955});s.fake=r()<K.fake(n)&&s.side?1:0;s.who=r()*3|0;if(s.fake)s.show=-s.side;return s}
// dive: side the person chose, left: seconds until the ball is there when he chose (0 = nothing chosen, he stays in the middle)
export function judge(s,dive,left){if(s.off)return'miss';const on=dive===0||left>=P.need;return on&&dive===s.side&&s.roll<(s.side?s.hold:.92)?'save':'goal'}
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
