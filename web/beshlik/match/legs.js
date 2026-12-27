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
const L0=()=>({on:'',lx:0,ly:0,lz:0,ox:0,oy:0,oz:0,h:0,px:0,pz:0});
// two points under every boot, taken from its real shape: heel and ball of the foot (user's check, 2026-12-26: a still ankle is not a still boot, the sole turned and slid under it)
function soles(h){const g=h.mesh.Boots.geometry,I=g.attributes.skinIndex,W=g.attributes.skinWeight,p=g.attributes.position,o={};for(const s of['L','R']){const f=h.ix['foot_'+s],J=h.J[f],v=[];for(const i of new Set(g.index.array)){let w=0;for(let j=0;j<4;j++)if(I.getComponent(i,j)===f)w+=W.getComponent(i,j);if(w>.7)v.push([p.getX(i)-J[0],p.getY(i)-J[1],p.getZ(i)-J[2]])}const lo=Math.min(...v.map(q=>q[2])),b=v.filter(q=>q[2]<lo+.035).sort((x,y)=>x[1]-y[1]),at=u=>{const k=b.slice(Math.floor(b.length*u),Math.floor(b.length*u)+Math.max(3,b.length*.08|0)),m=j=>k.reduce((x,q)=>x+q[j],0)/k.length;return new T.Vector3(m(0),m(1),Math.min(...k.map(q=>q[2])))};o[s]={toe:at(.10),heel:at(.86)}}return o}
const REACH=.31/* ankle to the middle of the ball when the boot touches it */,GRASS=.012,A1=V(),P1=V(),P2=V(),arm=V(),c1=V(),c2=V();
// on: the legs run or step (not a slide, a dive, a fall). ball: THREE point of the ball, only while he pokes
export function legs(h,p,dt,on,v,ball){const G=h.G,k=p.poke,F=h.ft||(h.ft={L:L0(),R:L0()});let w=0;if(k&&ball)w=k.t<k.T?sm(0,1,k.t/k.T):k.hit?1-sm(.05,.22,k.t-k.hit):1;
  if(w>.01){G.position.z-=.085*w;G.rotation.x+=.10*w}
  // the ball is a little further than the leg is long: the hips go with the leg (drawing only, 20 cm at most)
  if(w>.01&&k.leg&&k.at){G.updateMatrixWorld(true);const n=k.leg,L=pos(h,'thigh_'+n,H).distanceTo(pos(h,'shin_'+n,K))+K.distanceTo(pos(h,'foot_'+n,A1)),t=k.hit?k.at:ball,x=t.x-H.x,z=t.z-H.z,d=Math.hypot(x,z)||1,far=Math.hypot(Math.max(0,d-REACH),H.y-.17)-L*.98;if(far>0){const m=Math.min(.2,far*1.25)*w;c1.set(x/d*m,0,z/d*m);const at=G.getWorldPosition(c2).add(c1);if(G.parent)G.parent.worldToLocal(at);G.position.copy(at)}}
  const idle=f=>!f.on&&f.h<.004&&Math.abs(f.ox)+Math.abs(f.oy)+Math.abs(f.oz)<.008;if(!on&&w<.01&&idle(F.L)&&idle(F.R))return;const so=h.so||(h.so=soles(h));
  G.updateMatrixWorld(true);side.set(1,0,0).applyQuaternion(wq(G,q)).setY(0).normalize();
  // ---- the foot that stands: the point of the sole on the grass keeps its place, heel first, then the ball of the foot; the boot turns over it
  for(const s of['L','R']){const f=F[s],b0=h.B[h.ix['foot_'+s]];pos(h,'foot_'+s,A1);const heel=P1.copy(so[s].heel).applyMatrix4(b0.matrixWorld),toe=P2.copy(so[s].toe).applyMatrix4(b0.matrixWorld),hy_=heel.y,ty=toe.y,low=Math.min(hy_,ty),ux=dt?(A1.x-f.px)/dt:0,uz=dt?(A1.z-f.pz)/dt:0,fwd=v>.2?((ux-p.vx)*p.vx-(uz+p.vy)*p.vy)/(v*v):0;f.px=A1.x;f.pz=A1.z;
    const can=on&&v>.25&&w<.01;if(f.on&&(!can||low>.12))f.on='';
    const want=hy_<ty-.012?'heel':'toe';
    if(can&&(f.on?want!==f.on&&want==='toe':low<.08&&fwd<.12)){const P=want==='heel'?heel:toe;if(f.on){/* rolls over: the new point is taken where it is drawn now */const O=f.on==='heel'?heel:toe;f.lx+=P.x-O.x;f.lz+=P.z-O.z}else{f.lx=P.x+f.ox;f.lz=P.z+f.oz;f.ly=Math.max(GRASS,P.y+f.oy+f.h)}f.on=want}
    let pitch=0;const lift=!f.on&&can&&v>1.2&&low<.09&&fwd>=.12?Math.min(.06,.10-low):0;f.h+=(lift-f.h)*(1-Math.exp(-dt*(f.on?60:40)));
    if(f.on){const P=f.on==='heel'?heel:toe;f.ly+=(GRASS-f.ly)*(1-Math.exp(-dt*70));pos(h,'thigh_'+s,H);pos(h,'shin_'+s,K);const L=(H.distanceTo(K)+K.distanceTo(A1))*.99;arm.copy(A1).sub(P);let ok=false;for(let i=0;i<9;i++){pitch=i*.11;c1.copy(arm).applyQuaternion(r.setFromAxisAngle(side,pitch));c1.x+=f.lx;c1.y+=f.ly;c1.z+=f.lz;if(c1.distanceTo(H)<=L){ok=true;break}if(f.on==='heel')break}
      if(!ok&&f.on==='heel'){f.lx+=toe.x-heel.x;f.lz+=toe.z-heel.z;f.on='toe';ok=true;pitch=.2;arm.copy(A1).sub(toe);c1.copy(arm).applyQuaternion(r.setFromAxisAngle(side,pitch));c1.x+=f.lx;c1.y+=f.ly;c1.z+=f.lz}
      f.ox=c1.x-A1.x;f.oy=c1.y-A1.y;f.oz=c1.z-A1.z;if(!ok||Math.hypot(f.ox,f.oz)>.42)f.on='';f.pi=pitch}
    if(!f.on){const e=Math.exp(-dt*16);f.ox*=e;f.oy*=Math.exp(-dt*45);f.oz*=e;f.pi=(f.pi||0)*e;pitch=f.pi;if(idle(f)&&pitch<.02)continue;c1.set(A1.x+f.ox,A1.y+f.oy+f.h,A1.z+f.oz)}
    bend(h,s,c2.copy(c1),pitch)}
  // ---- the leg that goes for the ball
  if(w>.01){if(!k.leg){const c=side.dot(a.copy(ball).sub(G.getWorldPosition(b)));k.leg=pos(h,'foot_L',a).sub(b).dot(side)*c>0?'L':'R'}if(!k.hit||!k.at)k.at=ball.clone();const s=k.leg;pos(h,'thigh_'+s,H);pos(h,'foot_'+s,A);b.copy(k.at).sub(H).setY(0);const d=b.length()||1;b.multiplyScalar(Math.max(-.14,d-REACH)/d);c1.set(H.x+b.x,.17,H.z+b.z).lerp(A,1-w);bend(h,s,c1,0);F[s].on=''}}

// THE KEEPER'S HANDS ON THE BALL (2026-12-27, measured: a save turned the ball 32 cm in front of the hand). Both arms bend so that the palms are at the ball when it arrives; what is missing the body gives (25 cm at most). Drawing only
const g0=Q(),g1=Q(),g2=Q(),tg=V(),mid=V();
export function grip(h,at,w){if(w<.02)return;const G=h.G;G.updateMatrixWorld(true);side.set(1,0,0).applyQuaternion(wq(G,q)).normalize();const r0=h.k==='stone'?.22:.17;let far=0;
  const len=s=>pos(h,'upper_'+s,H).distanceTo(pos(h,'fore_'+s,K))+K.distanceTo(pos(h,'hand_'+s,A)),near=pos(h,'upper_L',a).distanceTo(at)<pos(h,'upper_R',b).distanceTo(at)?'L':'R';
  {const L=len(near);far=H.distanceTo(at)-r0-L*.97;if(far>0){tg.copy(at).sub(H).normalize().multiplyScalar(Math.min(.25,far)*w);const n=G.getWorldPosition(mid).add(tg);if(G.parent)G.parent.worldToLocal(n);G.position.copy(n);G.updateMatrixWorld(true)}}
  for(const s of['L','R']){const U=h.B[h.ix['upper_'+s]],E=h.B[h.ix['fore_'+s]],L=len(s);if(s!==near&&H.distanceTo(at)-r0>L*1.25)continue;g0.copy(U.quaternion);g1.copy(E.quaternion);mid.copy(H).add(pos(h,'upper_'+(s==='L'?'R':'L'),a)).multiplyScalar(.5);
    // the palm: on the side of the ball where this shoulder is, a little in front of it
    tg.copy(H).sub(at).normalize().multiplyScalar(.62*r0);a.copy(H).sub(mid).normalize().multiplyScalar(.78*r0);tg.add(a).normalize().multiplyScalar(r0).add(at);
    const l1=H.distanceTo(K),l2=K.distanceTo(A),d=cl(H.distanceTo(tg),Math.abs(l1-l2)+.02,(l1+l2)*.995);a.copy(H).sub(K);b.copy(A).sub(K);const now=a.angleTo(b),want=Math.acos(cl((l1*l1+l2*l2-d*d)/(2*l1*l2),-1,1));t.crossVectors(a,b);if(t.length()<l1*l2*.05)t.copy(side);turn(E,r.setFromAxisAngle(t.normalize(),want-now));
    pos(h,'hand_'+s,A);a.copy(A).sub(H).normalize();b.copy(tg).sub(H).normalize();turn(U,r.setFromUnitVectors(a,b));if(w<1){U.quaternion.copy(g0.slerp(U.quaternion,w));E.quaternion.copy(g1.slerp(E.quaternion,w));U.updateMatrixWorld(true)}}}
