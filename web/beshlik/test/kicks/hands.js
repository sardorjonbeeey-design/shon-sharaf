// hands.js: KEEPER HERO through the eyes of Stone, pure rules (user, 2027-01-02: "I wanna feel difference between modes"). The finger moves his two hands, balls fly at his face.
// Everything happens in one window 1.3 m in front of the eyes: y to the right (m), z up (m). A ball that is not met there is a goal.
import {rng} from './rules.js';
const cl=(v,a,b)=>Math.min(b,Math.max(a,v)),hy=Math.hypot;
const A=20,T0=.37,T1=.68;
export const H={w:1.32,z0:.66,z1:1.98,R:.43,clean:.12,v:6.2,lives:3,fire:5};
// ball n: where it starts (0 1 2 = the three shooters), where it comes, how long it flies, how much it bends, how long after the one before
export function ball(n,r,last,fire){const k=Math.exp(-n/A),hard=1-k;let y,z,i=0;do{y=(r()*2-1)*(.55+.77*Math.min(1,n/7));z=H.z0+(H.z1-H.z0)*(n<3?.25+.5*r():r())}while(last&&hy(y-last.y,z-last.z)<.35+.45*hard&&i++<8);
 const c=n<6?0:(r()<.25+.45*hard?(r()<.5?-1:1)*(.45+.75*r())*Math.min(1,(n-5)/10):0),two=n>10&&r()<.10+.22*hard;return{n,who:Math.floor(r()*3),y,z,c,T:(T0+T1*k)*(fire?.86:1),gap:fire?1.5:two?.42:.72+.75*k,two,fire:!!fire}}
export class Hands{constructor(seed){this.r=rng(seed);this.n=0;this.pts=0;this.saves=0;this.clean=0;this.row=0;this.best=0;this.lives=H.lives;this.y=0;this.z=1.25;this.ty=0;this.tz=1.25;this.t=0;this.wait=1.1;this.B=[];this.ev=[];this.over=false;this.last=null;this.next=ball(1,this.r,null,false)}
 aim(y,z){this.ty=cl(y,-H.w-.1,H.w+.1);this.tz=cl(z,.5,2.1)}
 // where a ball is at time t of its flight: u 0 at the foot, 1 at the window; the bend is strongest in the second half
 at(b,u){return{y:b.y*u+(1-u)*b.sy+b.c*Math.pow(u,1.4)*(1-u)*3.4,z:.18+(b.z-.18)*u+(.75+.5*(b.z>1.4?1:0))*u*(1-u)}}
 step(dt){if(this.over)return;this.t+=dt;const dy=this.ty-this.y,dz=this.tz-this.z,d=hy(dy,dz),m=H.v*dt,k=d>m?m/d:1;this.y+=dy*k;this.z+=dz*k;
  this.wait-=dt;const N=this.next;if(N&&this.wait<=.42&&!N.told){N.told=1;this.ev.push({t:'run',b:N})}
  if(N&&this.wait<=0&&!(this.B.length&&N.fire)){N.sy=(N.who-1)*2.7;N.t=0;this.n=N.n;this.B.push(N);this.last=N;this.ev.push({t:'shot',b:N});this.next=null}
  if(!this.next&&(!this.lastFire()||!this.B.length)){const fire=this.hot();const q=ball(this.n+1,this.r,this.last,fire);this.next=q;this.wait=q.gap+(fire?.3:0)}
  for(const b of[...this.B]){b.t+=dt;if(b.t>=b.T){this.B=this.B.filter(x=>x!==b);const e=hy(this.y-b.y,this.z-b.z);b.e=e;if(e<H.R){const c=e<H.clean,p=(c?2:1)*(b.fire?2:1);this.pts+=p;this.saves++;if(c)this.clean++;this.row++;this.best=Math.max(this.best,this.row);this.ev.push({t:'save',b,clean:c,p})}else{this.lives--;this.row=0;this.ev.push({t:'goal',b});if(this.lives<=0){this.over=true;this.ev.push({t:'over'})}}}}
  if(!this.over&&this.hot()&&this.next&&!this.next.fire){this.next=ball(this.n+1,this.r,this.last,true);this.wait=1.5}}
 hot(){return this.row>0&&this.row%(H.fire+1)===H.fire&&!this.B.length}
 lastFire(){return this.B.some(b=>b.fire)}}
