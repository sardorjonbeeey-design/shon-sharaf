// check.mjs: node check.mjs -> every level can be won, the hints work, penalty numbers look sane
import * as G from './logic.js';
let bad=0;const say=(ok,m)=>{console.log((ok?'ok  ':'BAD ')+m);if(!ok)bad++};
// draw the line: the hint must score and give 2+ stars
G.LINES.forEach((L,i)=>{const segs=G.HINTS[i].map(s=>s.map(p=>[...p]));let cur=0;segs.slice(0,-1).forEach(s=>{const e=s[s.length-1];s.to=L.a.findIndex(a=>Math.hypot(a[0]-e[0],a[1]-e[1])<.01)});
  const r=G.play(L,segs),st=G.stars(L,segs,r,0);say(r.out==='goal'&&st>=2,`line ${i+1}: hint -> ${r.out}${r.why!=null?' by '+r.why:''} stars ${st} (bend ${G.bend(segs[segs.length-1]).toFixed(2)})`);
  // a straight shot from the holder must NOT win (else the level is too easy)
  const h=L.a[0],s1=[[h[0],h[1]],[.5,0]];const r2=G.play(L,[s1]);say(r2.out!=='goal',`line ${i+1}: straight shot -> ${r2.out}`)});
// trick shot: search kicks
G.TRICKS.forEach((L,i)=>{let best=0,n=0,N=0;for(let a=0;a<360;a+=.75)for(let p=.15;p<=1.001;p+=.05){N++;const v=[Math.cos(a*Math.PI/180)*G.MAXV*p,Math.sin(a*Math.PI/180)*G.MAXV*p],r=G.roll(L,v);if(r.out==='goal'){n++;best=Math.max(best,G.tstars(L,r))}}
  say(n>0&&best===3&&n/N<.08,`trick ${i+1}: ${n} of ${N} kicks score (${(100*n/N).toFixed(1)}%), best ${best} stars`)});
// penalties
const r=G.rnd(7);const P={};for(const run of['slow','normal','fast'])for(const [nm,xn,yn,pw] of[['centre',0,.4,.6],['low corner',.85,.15,.7],['top corner',.88,.85,.8],['half',.5,.4,.6],['weak',.8,.2,.25]]){let g=0;for(let i=0;i<4000;i++){const pl=G.keeperPlan(r);if(G.shoot({xn:xn*(r()<.5?-1:1),yn,pw},run,pl,r).out==='goal')g++}P[run+' '+nm]=Math.round(g/40)+'%'}
console.log(P);
let ks={early:0,read:0,guess:0};for(let i=0;i<3000;i++){const k=G.kick('fire',r);const d=k.sign.hips===0?(k.high?2:0):k.sign.hips;if(G.save(k,d,.05).ok)ks.read++;if(G.save(k,r()<.5?-1:1,.05).ok)ks.guess++;if(G.save(k,d,-.3).ok)ks.early++}
console.log('keeper saves: trust the honest sign',Math.round(ks.read/30)+'%','guess',Math.round(ks.guess/30)+'%','too early',Math.round(ks.early/30)+'%');
say(G.over([1,1,1],[0,0,0])==='a','shoot-out ends early');say(G.over([1,1,1,1,1],[1,1,1,1,1])===null,'5:5 goes on');say(G.over([1,1,1,1,1,1],[1,1,1,1,1,0])==='a','sudden death');
process.exit(bad?1:0)
