// Feet on the grass and a leg that reaches for the ball (audit C2 and C3, 2026-12-26).
// The recorded steps are kept. While a foot carries the body it stays where it landed, the leg is bent to fit (hip, knee, ankle), the heel lifts at the end of the step; then the foot swings on freely.
import {T,cl,sm} from '../models/arena/stage.js';
const V=()=>new T.Vector3(),H=V(),K=V(),A=V(),a=V(),b=V(),x=V(),t=V(),side=V(),Q=()=>new T.Quaternion(),q=Q(),qp=Q(),fw=Q(),r=Q(),s_=V();
const pos=(h,n,v)=>v.setFromMatrixPosition(h.B[h.ix[n]].matrixWorld),wq=(o,z)=>{o.matrixWorld.decompose(x,z,s_);return z};
// turn a bone in the world, everything below it follows
function turn(o,R){wq(o.parent,qp);o.quaternion.premultiply(qp).premultiply(R).premultiply(qp.invert());o.updateMatrixWorld(true)}
// the ankle of leg s goes to the point p, the sole keeps its angle plus pitch (heel up)
function bend(h,s,p,pitch){const T_=h.B[h.ix['thigh_'+s]],S=h.B[h.ix['shin_'+s]],F=h.B[h.ix['foot_'+s]];wq(F,fw);pos(h,'thigh_'+s,H);pos(h,'shin_'+s,K);pos(h,'foot_'+s,A);const l1=H.distanceTo(K),l2=K.distanceTo(A),d=cl(H.distanceTo(p),Math.abs(l1-l2)+.02,(l1+l2)*.995);
  a.copy(H).sub(K);b.copy(A).sub(K);const now=a.angleTo(b),want=Math.acos(cl((l1*l1+l2*l2-d*d)/(2*l1*l2),-1,1));t.crossVectors(a,b);if(t.length()<l1*l2*.05)t.copy(side).negate();turn(S,r.setFromAxisAngle(t.normalize(),want-now));
  pos(h,'foot_'+s,A);a.copy(A).sub(H).normalize();b.copy(p).sub(H).normalize();turn(T_,r.setFromUnitVectors(a,b));
  if(pitch)fw.premultiply(r.setFromAxisAngle(side,pitch));wq(S,qp);F.quaternion.copy(qp.invert().multiply(fw));F.updateMatrixWorld(true)}
const L0=()=>({on:0,x:0,z:0,ox:0,oz:0,lo:9,y:0,h:0,px:0,pz:0});
// on: the legs run or step (not a slide, a dive, a fall). ball: THREE point of the ball, only while he pokes
export function legs(h,p,dt,on,v,ball){const G=h.G,k=p.poke,F=h.ft||(h.ft={L:L0(),R:L0()});let w=0;if(k&&ball)w=k.t<k.T?sm(0,1,k.t/k.T):k.hit?1-sm(.05,.22,k.t-k.hit):1;
  if(w>.01){G.position.z-=.085*w;G.rotation.x+=.10*w}
  if(!on&&w<.01&&!F.L.on&&!F.R.on&&Math.abs(F.L.ox)+Math.abs(F.L.oz)+Math.abs(F.R.ox)+Math.abs(F.R.oz)<.01)return;
  G.updateMatrixWorld(true);side.set(1,0,0).applyQuaternion(wq(G,q)).setY(0).normalize();const P={L:pos(h,'foot_L',V()),R:pos(h,'foot_R',V())},hip=.5*(pos(h,'thigh_L',a).y+pos(h,'thigh_R',b).y);
  // ---- the foot that stands
  for(const s of['L','R']){const f=F[s],A0=P[s],o=P[s==='L'?'R':'L'],ux=dt?(A0.x-f.px)/dt:0,uz=dt?(A0.z-f.pz)/dt:0;f.px=A0.x;f.pz=A0.z;f.lo=Math.min(f.lo+dt*.10,A0.y);
    const e=Math.exp(-dt*15);if(!f.on){f.ox*=e;f.oz*=e}
    // body-relative: does the foot go backwards against the way he runs?
    const back=(ux-p.vx)*p.vx+(uz+p.vy)*-p.vy<0,low=A0.y<f.lo+.045;
    if(f.on){const X=f.x-A0.x,Z=f.z-A0.z;if(!on||v<.15||A0.y>f.y+.075||Math.hypot(X,Z)>.34||!Number.isFinite(X)){f.on=0}else{f.ox=X;f.oz=Z;f.y=Math.min(f.y,A0.y)}}
    else if(on&&v>.3&&low&&back&&A0.y<o.y+.01){f.on=1;f.x=A0.x+f.ox;f.z=A0.z+f.oz;f.y=A0.y}
    // just before he lands the foot is still flying forward: a little higher, so it comes down on the grass and does not brush along it
    f.h+=((!f.on&&on&&v>3&&A0.y<f.lo+.06?.055:0)-f.h)*(1-Math.exp(-dt*(f.on?60:34)));
    if(f.on||f.h>.004||Math.abs(f.ox)+Math.abs(f.oz)>.006){t.set(A0.x+f.ox,A0.y+f.h,A0.z+f.oz);pos(h,'thigh_'+s,H);pos(h,'shin_'+s,K);const L=(H.distanceTo(K)+K.distanceTo(A0))*.985,g=Math.hypot(t.x-H.x,t.z-H.z),m=g<L?H.y-Math.sqrt(L*L-g*g):H.y;let up=Math.max(0,m-t.y);if(up>.17){if(f.on){f.on=0}up=.17}t.y+=up;bend(h,s,c1.copy(t),up>.01?Math.asin(cl(up/.24,0,.8)):0)}}
  // ---- the leg that goes for the ball
  if(w>.01){if(!k.leg){const c=side.dot(a.copy(ball).sub(G.getWorldPosition(b)));k.leg=pos(h,'foot_L',a).sub(b).dot(side)*c>0?'L':'R'}if(!k.hit||!k.at)k.at=ball.clone();const s=k.leg;pos(h,'thigh_'+s,H);pos(h,'foot_'+s,A);b.copy(k.at).sub(H).setY(0);const d=b.length()||1;b.multiplyScalar(Math.max(0,d-.42)/d);c1.set(H.x+b.x,.17,H.z+b.z).lerp(A,1-w);bend(h,s,c1,0);F[s].on=0}}
const c1=V();
