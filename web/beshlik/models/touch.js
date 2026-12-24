// Boot and ball stay connected: where the ball must be so that the boot really touches it.
import * as T from 'three';
import {PI,cl,ss,out,swing,timeline} from './fx.js';
const s=Math.sin;
export const TIP=[0,-.45,.98],LACES=[0,-.06,.60];
// ball centre when the boot tip touches it from behind; on the ground if the boot is low
export function touching(tip,dir,r,press=.05){const h=Math.max(r,tip.y),dy=Math.min(r*.95,h-tip.y),d=Math.sqrt(r*r-dy*dy)-press;return new T.Vector3(tip.x+dir.x*d,h,tip.z+dir.z*d)}
// --- normal kick: two steps, plant, back-swing, strike through the ball, follow through
const P={
 a:{hips:[.10,.12,0],chest:[.14,-.25,0],head:[-.2,.1,0],legR:[-.75,0,0],shinR:[.55,0,0],bootR:[-.05,0,0],legL:[.65,0,0],shinL:[.65,0,0],bootL:[.35,0,0],armR:[.8,0,-.15],foreR:[-1.2,0,0],armL:[-.8,0,.15],foreL:[-1.2,0,0]},
 b:{hips:[.12,.2,0],chest:[.10,.25,0],head:[-.2,-.2,0],legR:[.55,0,-.05],shinR:[.9,0,0],bootR:[.4,0,0],legL:[-.80,0,.08],shinL:[.45,0,0],bootL:[.1,0,0],armR:[.2,0,-.5],foreR:[-.7,0,0],armL:[-.6,0,.7],foreL:[-.4,0,0]},
 back:{hips:[-.06,.40,.06],chest:[-.12,.45,0],head:[.10,-.60,0],legR:[.85,0,-.16],shinR:[1.55,0,0],bootR:[.7,0,0],legL:[-.42,0,.10],shinL:[.42,0,0],bootL:[.06,0,0],armR:[.85,0,-.6],foreR:[-.4,0,0],armL:[-1.0,0,1.0],foreL:[-.2,0,0]},
 hit:{hips:[-.04,-.05,.08],chest:[.20,-.05,0],head:[.10,.05,0],legR:[-.38,0,.02],shinR:[.22,0,0],bootR:[.62,0,0],legL:[-.10,0,.10],shinL:[.38,0,0],bootL:[-.24,0,0],armR:[-.3,0,-.7],foreR:[-.4,0,0],armL:[.3,0,.8],foreL:[-.3,0,0]},
 thru:{hips:[-.20,-.35,.10],chest:[.24,-.42,0],head:[-.02,.45,0],legR:[-1.55,0,.22],shinR:[.10,0,0],bootR:[.80,0,0],legL:[.12,0,.08],shinL:[.12,0,0],bootL:[.35,0,0],armR:[-1.0,0,-.7],foreR:[-.5,0,0],armL:[1.0,0,.6],foreL:[-.3,0,0]},
 end:{hips:[0,0,0],chest:[.04,0,0],head:[-.04,0,0],legR:[-.06,-.15,-.1],shinR:[.08,0,0],legL:[-.06,.15,.1],shinL:[.08,0,0],armR:[.05,0,0],foreR:[-.4,0,0],armL:[.05,0,0],foreL:[-.4,0,0]}};
export const KICK=.74; const at=timeline(P,[[0,'a'],[.26,'b',ss],[.50,'back',ss],[KICK,'hit',swing],[.92,'thru',out],[1.12,'thru',ss],[1.6,'end',ss],[3,'end',ss]]);
export const kickPose=t=>{const o=at(t);o.z=-1.5*(1-ss(0,.52,t));return o};
// p0 = resting place found from the strike itself
export function kickBall(t,p0,r){if(t<KICK)return p0.clone();const f=t-KICK;if(f<.75)return new T.Vector3(p0.x+f*1.2,p0.y+f*5.6-3.4*f*f,p0.z+f*13);const k=cl((t-1.75)/.75);if(t<1.75)return null;return new T.Vector3(p0.x,r+2.6*Math.abs(Math.cos(k*PI*1.5))*(1-k),p0.z)}
// --- dribble: the right boot pushes the ball once per stride, the ball rolls ahead and he catches up
export const STRIDE=2*PI/10; // seconds per stride of MOVES.run
export function dribble(trace,r){let z0=-9,t0=0,x0=0;for(let i=0;i<90;i++){const t=i/90*STRIDE,p=trace('run',t,TIP),dy=p.y-r;if(Math.abs(dy)>=r)continue;const z=p.z+Math.sqrt(r*r-dy*dy)-.04;if(z>z0){z0=z;t0=t;x0=p.x}}
  return t=>{const u=(((t-t0)/STRIDE)%1+1)%1,d=3.4*u*(1-u)*(1.25-.5*u);return{p:new T.Vector3(x0,r,z0+d),spin:(t*9+d)/r}}}
// show the touch from his kicking side, then come back. k = how much the camera follows this instead of the user's own view
export const kickCam=t=>({k:ss(0,.35,t)*(1-ss(1.15,1.8,t)),az:-.78,y:2.7,d:16.5,tx:0,ty:2.7,tz:1.0});
