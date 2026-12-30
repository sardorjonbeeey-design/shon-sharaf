// logic.js: the rules of the four TEST modes (user, 2026-12-30: "Build them but as test, will be in the game but visible to me only!").
// No page, no pictures: node can test every rule (check.mjs). All numbers here are first guesses, to be tuned after playing.
export const rnd=s=>{let a=s>>>0||1;return()=>{a^=a<<13;a>>>=0;a^=a>>17;a^=a<<5;a>>>=0;return a/4294967296}};
export const cl=(v,a,b)=>v<a?a:v>b?b:v;
const ease=p=>p<0?0:p>1?1:1-(1-p)*(1-p);

// ---------- 1. PENALTY SHOOTING ----------
// The goal is x -1..1 (left post to right post), y 0..1 (ground to bar).
export const RUN={slow:{noise:.05,pow:-.1,read:.18},normal:{noise:.06,pow:0,read:.33},fast:{noise:.1,pow:.14,read:.42}};
// a swipe in screen pixels -> the shot. pts: [{x,y,t}], ball at b, goal ground line at gy, bar at gy-gh, posts gx0..gx0+gw, H screen height
export function aim(pts,b,G,H){
  const p0=pts[0],p1=pts[pts.length-1],dx=p1.x-p0.x,dy=p1.y-p0.y,L=Math.hypot(dx,dy),dt=Math.max(.04,(p1.t-p0.t)/1000);
  if(L<H*.06||dy>-H*.03)return null;
  let mx=0;for(const p of pts){const s=((p.x-p0.x)*dy-(p.y-p0.y)*dx)/L;if(Math.abs(s)>Math.abs(mx))mx=s}
  const curve=cl(-mx/L,-.45,.45),k=(b.y-G.gy)/-dy,gx=b.x+dx*k,xn=((gx-G.gx0)/G.gw)*2-1;
  const yn=cl(((p0.y-p1.y)/(b.y-(G.gy-G.gh)))*1.45-.2,0,1.5),pw=cl(L/dt/(H*2.6),.2,1);
  return{xn:xn+curve*1.15,yn,pw,curve}}
// the keeper of the rival: leans one way first (true 75%), reads a fast run-up more often
export function keeperPlan(r){const lean=r()<.5?-1:1,stay=r()<.12;return{lean,stay,honest:r()<.75}}
export function shoot(s,run,plan,r){
  const R=RUN[run]||RUN.normal,n=()=>(r()+r()-1)*R.noise;
  const x=s.xn+n(),y=cl(s.yn+n(),0,2),pw=cl(s.pw+R.pow,.2,1),T=.92-.5*pw; // seconds in the air
  let k; // where the keeper goes
  if(r()<R.read&&pw<.97)k={x:cl(x,-.86,.86),y:cl(y,.08,.78)};else if(plan.stay)k={x:0,y:.4};else{const sd=plan.honest?plan.lean:-plan.lean;k={x:sd*(.45+r()*.4),y:.15+r()*.5}}
  const react=.13,dive=.5,p=ease((T-react)/dive),kx=k.x*p,ky=.32+(k.y-.32)*p;
  let out;const ax=Math.abs(x);
  if(ax>1.04||y>1.04)out=(ax>1.04&&ax<1.12&&y<1.04)||(y>1.04&&y<1.1&&ax<1.04)?'post':ax>1.04?'wide':'over';
  else{const reach=.3*(1-.35*pw)+(pw<.35?.4:0),d=Math.hypot((x-kx)*.95,(y-ky)*1.25);out=d<reach?'save':'goal'}
  return{x,y,pw,T,k,kx,ky,out}}
// the shoot-out: 5 each, then one each until somebody misses. a,b: lists of true/false/null(not yet)
export function over(a,b,first='a'){const sa=a.filter(Boolean).length,sb=b.filter(Boolean).length,na=a.length,nb=b.length;
  if(na<=5&&nb<=5){const la=5-na,lb=5-nb;if(sa+la<sb||sb+lb<sa)return sa>sb?'a':'b';if(na===5&&nb===5&&sa!==sb)return sa>sb?'a':'b';return null}
  if(na===nb&&sa!==sb)return sa>sb?'a':'b';return null}

// ---------- 2. PENALTY KEEPING ----------
// every rival has one honest sign. The other one fakes.
export const TELL={fire:'hips',ice:'eyes',sand:'hips',tree:'eyes',lightning:'hips',shadow:'eyes',iron:'hips',stone:'eyes',water:'hips',wind:'eyes'};
export function kick(hero,r){const side=r()<.16?0:r()<.5?-1:1,high=r()<.4,honest=TELL[hero]||'hips',fake=-side||(r()<.5?-1:1);
  const sign={hips:honest==='hips'?side:fake,eyes:honest==='eyes'?side:fake};if(r()<.12)sign[honest]=side?-side:sign[honest]; // now and then even the honest sign lies
  return{side,high,sign,T:.5+r()*.18,at:1.25+r()*.35}} // at: seconds from the start of the run-up to the kick
// d: -1 left, 0 stay, 1 right, 2 jump (up). td: when you moved, seconds after the kick (negative = before), null = you never moved
export function save(k,d,td){let side=k.side,high=k.high;
  if(td!==null&&td<-.08){side=d===2||d===0?(k.side||(Math.random()<.5?-1:1)):-d;high=false;return{side,high,ok:false,early:true}}
  const late=td===null?0:td,need=k.T-.2;
  if(side===0){const ok=high?d===2&&late<need+.05:(td===null||d===0||d===2);return{side,high,ok,early:false}}
  return{side,high,ok:d===side&&late<need,early:false,late:d===side&&late>=need}}

// ---------- 3. DRAW THE LINE ----------
// the pitch: x 0..1, y 0 (goal line) .. 1.4. Goal mouth x .34-.66. a: our heroes (first one has the ball), d: rivals [x,y] or {a:[x,y],b:[x,y],T}
export const MOUTH=[.34,.66],RAD=.052,KEEPR=.062;
export const LINES=[
 {n:1,a:[[.5,1.05],[.78,.62]],d:[[.5,.62]],kv:.42,star:'curve'},
 {n:1,a:[[.3,1.1],[.72,.55]],d:[[.5,.8],[.62,.36]],kv:.42,star:'one'},
 {n:2,a:[[.5,1.15],[.2,.75],[.78,.42]],d:[[.5,.85],[.5,.5],{a:[.62,.24],b:[.86,.24],T:2.2}],kv:.4,star:'all'},
 {n:2,a:[[.8,1.15],[.28,.88],[.5,.42]],d:[{a:[.3,1.02],b:[.72,1.02],T:2.6},[.42,.64],[.62,.62],[.5,.2]],kv:.42,star:'curve'},
 {n:1,a:[[.15,1.2],[.85,.3]],d:[[.4,.95],[.55,.7],[.72,.55],{a:[.4,.3],b:[.6,.3],T:1.8}],kv:.45,star:'one'},
 {n:2,a:[[.5,1.25],[.85,.85],[.15,.45]],d:[[.5,1.0],[.68,.62],[.35,.65],[.32,.25],{a:[.45,.12],b:[.7,.12],T:1.6}],kv:.42,star:'all'},
 {n:3,a:[[.5,1.3],[.12,1.0],[.88,.75],[.5,.45]],d:[{a:[.25,1.15],b:[.75,1.15],T:2},[.3,.85],[.7,.95],[.65,.6],[.35,.55],[.5,.22]],kv:.45,star:'curve'},
 {n:2,a:[[.88,1.25],[.12,.9],[.82,.4]],d:[{a:[.3,1.05],b:[.7,1.05],T:1.5},{a:[.35,.65],b:[.65,.65],T:1.7},[.6,.35],[.82,.18]],kv:.48,star:'one'},
];
// found by solve.mjs: one winning plan per level, shown by the Hint button
export const HINTS=[[[[0.5,1.05],[0.547,0.968],[0.585,0.887],[0.616,0.806],[0.638,0.726],[0.652,0.646],[0.658,0.567],[0.656,0.489],[0.646,0.412],[0.628,0.335],[0.601,0.259],[0.566,0.183],[0.524,0.108],[0.473,0.034],[0.446,0]]],[[[0.3,1.1],[0.368,1.065],[0.43,1.025],[0.487,0.981],[0.537,0.933],[0.582,0.88],[0.621,0.823],[0.655,0.761],[0.682,0.695],[0.704,0.625],[0.72,0.55]],[[0.72,0.55],[0.732,0.492],[0.739,0.437],[0.74,0.384],[0.737,0.334],[0.729,0.286],[0.717,0.24],[0.699,0.197],[0.676,0.156],[0.648,0.117],[0.616,0.081],[0.578,0.047],[0.536,0.016],[0.51,0]]],[[[0.5,1.15],[0.481,1.102],[0.459,1.056],[0.435,1.011],[0.409,0.969],[0.38,0.928],[0.349,0.889],[0.315,0.851],[0.279,0.816],[0.241,0.782],[0.2,0.75]],[[0.2,0.75],[0.279,0.753],[0.352,0.748],[0.422,0.735],[0.487,0.714],[0.547,0.685],[0.603,0.648],[0.654,0.603],[0.7,0.55],[0.743,0.489],[0.78,0.42]],[[0.78,0.42],[0.754,0.385],[0.727,0.35],[0.699,0.316],[0.672,0.281],[0.644,0.248],[0.615,0.214],[0.586,0.181],[0.557,0.149],[0.527,0.116],[0.497,0.084],[0.467,0.053],[0.436,0.021],[0.414,0]]],[[[0.8,1.15],[0.755,1.109],[0.709,1.071],[0.661,1.036],[0.612,1.004],[0.561,0.975],[0.508,0.95],[0.453,0.928],[0.397,0.909],[0.339,0.893],[0.28,0.88]],[[0.28,0.88],[0.245,0.793],[0.218,0.71],[0.201,0.63],[0.192,0.553],[0.193,0.479],[0.203,0.408],[0.222,0.341],[0.25,0.277],[0.287,0.216],[0.333,0.158],[0.388,0.104],[0.452,0.053],[0.525,0.005],[0.534,0]]],[[[0.15,1.2],[0.111,1.087],[0.082,0.978],[0.064,0.872],[0.057,0.77],[0.061,0.672],[0.076,0.578],[0.101,0.488],[0.138,0.401],[0.185,0.318],[0.242,0.239],[0.311,0.164],[0.391,0.092],[0.481,0.024],[0.519,0]]],[[[0.5,1.25],[0.421,1.189],[0.351,1.125],[0.291,1.055],[0.242,0.982],[0.202,0.904],[0.172,0.822],[0.151,0.735],[0.141,0.645],[0.141,0.549],[0.15,0.45]],[[0.15,0.45],[0.192,0.54],[0.239,0.619],[0.294,0.686],[0.354,0.743],[0.421,0.788],[0.494,0.823],[0.574,0.846],[0.659,0.859],[0.752,0.86],[0.85,0.85]],[[0.85,0.85],[0.873,0.757],[0.888,0.669],[0.894,0.585],[0.891,0.506],[0.88,0.431],[0.86,0.361],[0.831,0.295],[0.794,0.234],[0.748,0.177],[0.693,0.124],[0.63,0.077],[0.558,0.033],[0.49,0]]],[[[0.5,1.3],[0.469,1.261],[0.437,1.224],[0.403,1.189],[0.367,1.156],[0.33,1.125],[0.291,1.096],[0.251,1.069],[0.209,1.044],[0.165,1.021],[0.12,1]],[[0.12,1],[0.094,0.9],[0.078,0.804],[0.07,0.712],[0.072,0.624],[0.082,0.54],[0.101,0.459],[0.13,0.383],[0.167,0.311],[0.213,0.242],[0.268,0.178],[0.332,0.118],[0.406,0.061],[0.488,0.009],[0.505,0]]],[[[0.88,1.25],[0.82,1.18],[0.757,1.118],[0.69,1.063],[0.619,1.017],[0.545,0.978],[0.467,0.947],[0.386,0.923],[0.301,0.908],[0.212,0.9],[0.12,0.9]],[[0.12,0.9],[0.155,0.834],[0.19,0.767],[0.224,0.7],[0.259,0.634],[0.293,0.567],[0.327,0.5],[0.36,0.433],[0.394,0.366],[0.427,0.298],[0.46,0.231],[0.492,0.163],[0.525,0.096],[0.557,0.028],[0.57,0]]]];
const segLen=s=>{let L=0;for(let i=1;i<s.length;i++)L+=Math.hypot(s[i][0]-s[i-1][0],s[i][1]-s[i-1][1]);return L};
export const at=(s,l)=>{for(let i=1;i<s.length;i++){const q=Math.hypot(s[i][0]-s[i-1][0],s[i][1]-s[i-1][1]);if(l<=q||i===s.length-1){const f=q?cl(l/q,0,1):1;return[s[i-1][0]+(s[i][0]-s[i-1][0])*f,s[i-1][1]+(s[i][1]-s[i-1][1])*f]}l-=q}return s[s.length-1]};
export const dpos=(d,t)=>{if(Array.isArray(d))return d;const f=(t/d.T)%2,w=f<1?f:2-f,e=.5-.5*Math.cos(Math.PI*w);return[d.a[0]+(d.b[0]-d.a[0])*e,d.a[1]+(d.b[1]-d.a[1])*e]};
// how much a line bends: the biggest distance from the straight line, over its length
export const bend=s=>{const a=s[0],b=s[s.length-1],L=Math.hypot(b[0]-a[0],b[1]-a[1])||1;let m=0;for(const p of s)m=Math.max(m,Math.abs((p[0]-a[0])*(b[1]-a[1])-(p[1]-a[1])*(b[0]-a[0]))/L);return m/L};
// the shot ends where its line crosses the goal line
export function cutShot(s){for(let i=1;i<s.length;i++)if(s[i][1]<=0){const a=s[i-1],b=s[i],f=a[1]/(a[1]-b[1]);return[...s.slice(0,i),[a[0]+(b[0]-a[0])*f,0]]}return null}
// play a drawn plan: segs = list of lines (each a list of [x,y]), the last one may be the shot. -> {out, t, frames(t)} 
export const SPEED={pass:.95,shot:1.65};
export function play(L,segs){const T=[];let t=0;for(const s of segs){const shot=s===segs[segs.length-1]&&s[s.length-1][1]<=0,len=segLen(s),d=len/(shot?SPEED.shot:SPEED.pass);T.push({s,shot,t0:t,d,len});t+=d}
  const total=t,dt=1/120,K=[];let kx=.5,out=null,why=null,where=null;
  for(let tt=0;tt<=total+1e-9;tt+=dt){const g=T.find(q=>tt<=q.t0+q.d+1e-9)||T[T.length-1],b=at(g.s,(tt-g.t0)/g.d*g.len);
    const tx=cl(b[0],MOUTH[0]+.03,MOUTH[1]-.03),kv=g.shot?L.kv:.12;kx+=cl(tx-kx,-kv*dt,kv*dt);K.push(kx);
    for(let i=0;i<L.d.length;i++){const p=dpos(L.d[i],tt);if(Math.hypot(p[0]-b[0],p[1]-b[1])<RAD&&!(g===T[0]&&tt<.12)){out='blocked';why=i;where=b;break}}
    if(out)return{out,why,where,t:tt,T,total,K};
    if(g.shot&&b[1]<=.012){if(b[0]<MOUTH[0]||b[0]>MOUTH[1])return{out:'wide',t:tt,T,total,where:b,K};if(Math.abs(b[0]-kx)<KEEPR)return{out:'saved',t:tt,T,total,where:b,kx,K};return{out:'goal',t:tt,T,total,where:b,kx,K}}}
  return{out:'short',t:total,T,total,K}}
export function stars(L,segs,res,hints){if(res.out!=='goal')return 0;let s=1;const passes=segs.length-1;if(passes<=L.n)s++;
  const ok=L.star==='curve'?bend(segs[segs.length-1])>.12:L.star==='one'?passes<=1:L.star==='all'?new Set(segs.slice(0,-1).map(q=>q.to)).size>=L.a.length-1:false;
  if(ok&&s===2)s++;return s}

// ---------- 4. TRICK SHOT ----------
// the board: x 0..1, y 0..1.5, the goal in the top wall (gap x g0..g1). w: stone walls [x,y,w,h]; t: tiles [kind,x,y,w,h]; m: moving walls [x,y,w,h,dx,T]
export const BR=.028;
export const TRICKS=[
 {g:[.38,.62],b:[.5,1.3],w:[[.28,.62,.44,.06]],t:[['ice',.62,.9,.22,.22]],st:'bounce'},
 {g:[.38,.62],b:[.5,1.35],w:[[.25,.95,.5,.05],[.25,.55,.05,.45],[.7,.55,.05,.45],[.3,.55,.12,.05],[.58,.55,.12,.05]],t:[['sand',.36,.62,.28,.2],['ice',.03,.3,.18,.7],['wind',.79,.3,.18,.7,0,-.9]],k:2,st:'tiles'},
 {g:[.38,.62],b:[.25,1.3],w:[[0,.7,.62,.06]],t:[['ice',.72,.95,.2,.3],['sand',.3,.25,.3,.18]],st:'tiles'},
 {g:[.7,.95],b:[.15,1.35],w:[[.35,.3,.06,.85]],t:[['ice',.05,.5,.25,.6],['wind',.5,.05,.45,.25,.9,0]],m:[[.45,.75,.2,.05,.3,2.4]],st:'tiles'},
 {g:[.05,.3],b:[.8,1.3],w:[[.0,.55,.7,.05]],t:[['wind',.72,.7,.28,.35,-.9,0]],st:'tiles'},
 {g:[.05,.3],b:[.85,1.38],w:[[.35,1.05,.65,.05],[0,.7,.6,.05]],t:[['ice',.05,.75,.28,.3],['wind',.62,.3,.38,.4,-1.2,0],['ice',.6,1.1,.4,.25]],st:'tiles'},
 {g:[.38,.62],b:[.5,1.38],w:[[.0,1.0,.4,.05],[.6,1.0,.4,.05],[.2,.62,.6,.05]],t:[['ice',.4,1.05,.2,.3],['wind',.0,.3,.2,.65,.0,-.9],['sand',.82,.3,.18,.3]],m:[[.38,.3,.24,.05,.22,1.8]],k:2,st:'tiles'},
 {g:[.38,.62],b:[.5,1.35],w:[[.22,.85,.56,.05],[.0,.45,.32,.05],[.68,.45,.32,.05]],t:[['ice',.03,.95,.17,.4],['sand',.38,.15,.24,.14],['wind',.8,.5,.17,.85,0,-.9]],k:2,st:'tiles'},
];
const TF={ice:.12,sand:2.6};
// one kick: v = [vx,vy] in board units per second. -> {path:[[x,y]...] every 1/60 s, out:'goal'|'stop', hits, touched:Set}
export function roll(L,v,max=9){let x=L.b[0],y=L.b[1],vx=v[0],vy=v[1],hits=0,time=0;const touched=new Set,path=[[x,y]],dt=1/240,inT=new Set;
  const box=(r,ox=0)=>{const x0=r[0]+ox,y0=r[1],x1=x0+r[2],y1=y0+r[3];const nx=cl(x,x0,x1),ny=cl(y,y0,y1),dx=x-nx,dy=y-ny,d=Math.hypot(dx,dy);if(d<BR){if(d===0){vy=-vy;return true}const ux=dx/d,uy=dy/d,dot=vx*ux+vy*uy;if(dot<0){vx-=1.8*dot*ux;vy-=1.8*dot*uy;x=nx+ux*BR;y=ny+uy*BR;return true}}return false};
  for(let i=0;time<max;i++){time+=dt;let f=.45,on=null;
    for(let j=0;j<(L.t||[]).length;j++){const q=L.t[j];if(x>q[1]&&x<q[1]+q[3]&&y>q[2]&&y<q[2]+q[4]){on=q;touched.add(j);if(q[0]==='wind'){vx+=q[5]*dt;vy+=q[6]*dt}else f=TF[q[0]];if(q[0]==='ice'&&!inT.has(j)){vx*=1.18;vy*=1.18}inT.add(j)}else inT.delete(j)}
    const s=Math.hypot(vx,vy),dec=Math.min(s,(f*s*.9+.06*(f>1?3:1))*dt);if(s>0){vx-=vx/s*dec;vy-=vy/s*dec}
    x+=vx*dt;y+=vy*dt;
    if(y<BR){if(x>L.g[0]+BR*.6&&x<L.g[1]-BR*.6){if(y<-BR){path.push([x,y]);return{path,out:'goal',hits,touched,time}}}else{y=BR;vy=Math.abs(vy)*.82;hits++}}
    if(x<BR){x=BR;vx=Math.abs(vx)*.82;hits++}if(x>1-BR){x=1-BR;vx=-Math.abs(vx)*.82;hits++}if(y>1.5-BR){y=1.5-BR;vy=-Math.abs(vy)*.82;hits++}
    for(const w of L.w)if(box(w))hits++;
    for(const m of L.m||[]){const f2=(time/m[5])%2,e=.5-.5*Math.cos(Math.PI*(f2<1?f2:2-f2));if(box(m,m[4]*e))hits++}
    if(i%4===3)path.push([x,y]);
    if(Math.hypot(vx,vy)<.025&&!(on&&on[0]==='wind'))return{path,out:'stop',hits,touched,time}}
  return{path,out:'stop',hits,touched,time}}
export const MAXV=2.6;
export function tstars(L,r){if(r.out!=='goal')return 0;return 1+(r.hits>0?1:0)+((L.st==='bounce'?r.hits>=2:r.touched.size>=(L.k||(L.t||[]).length))?1:0)}
export const mpos=(m,time)=>{const f=(time/m[5])%2;return m[4]*(.5-.5*Math.cos(Math.PI*(f<1?f:2-f)))};
