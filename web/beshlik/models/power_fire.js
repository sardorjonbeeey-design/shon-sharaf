// Fire — Comet Shot. He drags his foot back, scoops the ball up, leaps and volleys it; the ball leaves as a comet and its line burns across the pitch for two seconds.
import * as T from 'three';
import {TIP,LACES,touching} from './touch.js';
import {PI,cl,ss,out,swing,rnd,timeline,flames,burningBall,synth} from './fx.js';
const s=Math.sin,c=Math.cos;
export const DUR=4.8, HIT=1.34, FREEZE=.10;
export const warp=t=>t<HIT?t:t<HIT+FREEZE?HIT:t-FREEZE;
const YAW=.24,DIR=new T.Vector3(s(YAW),0,c(YAW)),SPEED=15,LINE=8.2,DIE=3.55;
const P={
 rest:{armR:[.05,0,.12],armL:[.05,0,-.12],foreR:[-.35,0,.1],foreL:[-.35,0,-.1]},
 drag:{hips:[.30,.32,0],chest:[.34,.38,0],head:[-.48,-.55,0],legR:[.80,0,-.14],shinR:[.50,0,0],bootR:[.10,0,0],legL:[-.95,.1,.12],shinL:[1.15,0,0],bootL:[-.42,0,0],armR:[.95,0,-.45],foreR:[-.55,0,0],armL:[-.95,0,.45],foreL:[-.9,0,0]},
 under:{hips:[.10,.10,0],chest:[.26,.05,0],head:[-.05,-.05,0],legR:[-.42,0,-.04],shinR:[.36,0,0],bootR:[.10,0,0],legL:[-.62,0,.1],shinL:[.98,0,0],bootL:[-.36,0,0],armR:[.1,0,-.6],foreR:[-.5,0,0],armL:[-.1,0,.6],foreL:[-.5,0,0]},
 scoop:{hips:[-.05,-.12,0],chest:[.12,-.2,0],head:[.05,.2,0],legR:[-1.18,0,-.04],shinR:[.72,0,0],bootR:[-.10,0,0],legL:[-.25,0,.1],shinL:[.5,0,0],bootL:[-.25,0,0],armR:[-.35,0,-.7],foreR:[-.5,0,0],armL:[.35,0,.7],foreL:[-.5,0,0]},
 cock:{hips:[-.18,.55,.1],chest:[-.28,.55,.05],head:[.12,-.85,0],legR:[1.10,0,-.28],shinR:[1.75,0,0],bootR:[.6,0,0],legL:[-.55,0,.12],shinL:[.95,0,0],bootL:[.3,0,0],armL:[-1.45,0,.75],foreL:[-.2,0,0],armR:[.9,0,-1.05],foreR:[-.65,0,0]},
 strike:{hips:[-.40,-.35,.16],chest:[.16,-.5,.05],head:[.16,.6,-.05],legR:[-1.36,0,.10],shinR:[.06,0,0],bootR:[1.05,0,0],legL:[.45,0,.1],shinL:[1.05,0,0],bootL:[.5,0,0],armL:[1.05,0,.95],foreL:[-.35,0,0],armR:[-1.05,0,-.85],foreR:[-.45,0,0]},
 follow:{hips:[-.42,-.60,.2],chest:[.24,-.62,.05],head:[.05,.75,-.05],legR:[-1.85,0,.28],shinR:[.18,0,0],bootR:[.85,0,0],legL:[.25,0,.1],shinL:[.7,0,0],bootL:[.4,0,0],armL:[1.2,0,.8],foreL:[-.4,0,0],armR:[-1.2,0,-.55],foreR:[-.6,0,0]},
 land:{hips:[.34,-.15,0],chest:[.42,-.1,0],head:[-.62,.2,0],legR:[-1.25,-.2,-.18],shinR:[1.45,0,0],bootR:[-.42,0,0],legL:[-.55,.2,.2],shinL:[1.25,0,0],bootL:[-.35,0,0],armR:[.7,0,-.75],foreR:[-.45,0,0],armL:[.5,0,.8],foreL:[-.45,0,0]},
 win:{hips:[0,.05,-.05],chest:[-.10,.16,.03],head:[.02,-.18,.06],armR:[-.55,0,-.95],foreR:[-1.65,0,.15],armL:[.12,0,.30],foreL:[-.45,0,-.12],legR:[-.06,-.2,-.2],shinR:[.08,0,0],legL:[-.06,.2,.2],shinL:[.08,0,0]}};
const at=timeline(P,[[0,'rest'],[.40,'drag',ss],[.50,'drag',ss],[.66,'under',ss],[.82,'scoop',out],[1.06,'cock',ss],[HIT,'strike',swing],[1.56,'follow',out],[2.02,'land',ss],[2.12,'land',ss],[2.55,'win',ss],[4.25,'win',ss],[DUR,'rest',ss]]);
const jump=t=>.72*s(PI*cl((t-.94)/.98));
export function pose(t0){const t=warp(t0),o=at(t),k=ss(.05,.42,t)*(1-ss(2.15,2.55,t)),f=.85*ss(.9,1.85,t)*(1-ss(4.25,DUR,t));o.yaw=YAW*k;o.x=DIR.x*f;o.z=DIR.z*f;o.hop=jump(t);if(t>.40&&t<.50)o.chest[1]+=.03*s(t*90);if(t>2.55&&t<4.25)o.chest[0]+=.02*s((t-2.45)*6);return o}
// how strongly his hair flares up
export const flare=t0=>{const t=warp(t0);return ss(.1,.5,t)*(1-.55*ss(HIT,1.7,t))*(1-ss(2.2,3.,t))+.35*Math.exp(-6*Math.abs(t-HIT))};
const fly=t=>cl(t-HIT,0,9),UNDER=.66,LIFT=.82,GR=15;
let P0,OFF0,P1,V1,HITB; const UP=new T.Vector3(0,1,0),OFF1=new T.Vector3(DIR.x*.30,.95,DIR.z*.30).normalize(),l0=new T.Vector3(...TIP),l1=new T.Vector3(...LACES);
const onBoot=(m,k,r)=>new T.Vector3().lerpVectors(l0,l1,k).applyMatrix4(m).add(OFF0.clone().lerp(OFF1,k).setLength(r*(1-.05*k)));
// everything the ball does is measured from the boot: where it is picked up, let go and struck
export function prepare(trace,r){const a=trace('power',UNDER,TIP);P0=touching(a,DIR,r);OFF0=P0.clone().sub(a);const mk=t=>{trace('power',t,TIP);return trace.boot().clone()};P1=onBoot(mk(LIFT),1,r);HITB=trace('power',HIT,TIP).addScaledVector(DIR,r*.93);const d=HIT-LIFT;V1=HITB.clone().sub(P1).divideScalar(d);V1.y+=.5*GR*d;return HITB}
export function ballAt(t0,hit,r,boot){const t=warp(t0);if(!hit||t>HIT+.62||t<.02)return null;const p=new T.Vector3();let z=1;
  if(t<UNDER)p.copy(P0);else if(t<LIFT)p.copy(onBoot(boot,ss(0,1,(t-UNDER)/(LIFT-UNDER)),r));else if(t<HIT){const d=t-LIFT;p.copy(P1).addScaledVector(V1,d);p.y-=.5*GR*d*d}else{p.copy(HITB).addScaledVector(DIR,SPEED*fly(t)).setY(HITB.y+(1.25-HITB.y)*ss(0,.3,fly(t)));if(t0<HIT+FREEZE)z=.78}
  return{p,scale:out(.02,.24,t),squash:z,heat:.65+.22*ss(.5,HIT,t),spin:t<UNDER?0:t<HIT?-(t-UNDER)*9*(1-ss(HIT-.12,HIT,t)):(t-HIT)*40}}
export function make(S,Rr,B,C,BR){const G=new T.Group();G.visible=false;S.add(G);const F=flames(G,220,C),v=new T.Vector3(),o=new T.Object3D(),Q=new T.Quaternion().setFromUnitVectors(new T.Vector3(0,0,1),DIR),SIDE=new T.Vector3(DIR.z,0,-DIR.x);
  // the burnt strip on the ground
  const U={uT:{value:0},uHead:{value:0},uHeat:{value:1},uA:{value:1}},strip=new T.Mesh(new T.PlaneGeometry(1.9,LINE+.6,1,1).rotateX(-PI/2),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:U,vertexShader:`varying vec2 vP;void main(){vP=position.xz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
   fragmentShader:`uniform float uT,uHead,uHeat,uA;varying vec2 vP;vec2 h2(vec2 p){p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3)));return fract(sin(p)*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i).x,h2(i+vec2(1,0)).x,f.x),mix(h2(i+vec2(0,1)).x,h2(i+vec2(1,1)).x,f.x),f.y);}
   float cell(vec2 x){vec2 a=floor(x),f=fract(x);float d1=8.,d2=8.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 g=vec2(i,j);float d=length(g+h2(a+g)-f);if(d<d1){d2=d1;d1=d;}else if(d<d2)d2=d;}return d2-d1;}
   void main(){float d=vP.y+${((LINE+.6)/2).toFixed(2)},w=.42+.20*n(vec2(d*2.2,1.))+.16*n(vec2(d*6.,4.));w*=smoothstep(0.,1.3,d)*smoothstep(${(LINE+.6).toFixed(1)},${(LINE-1.4).toFixed(1)},d);float e=w-abs(vP.x+.12*(n(vec2(d*1.3,8.))-.5));if(d+.9*n(vec2(vP.x*5.,3.))>uHead)discard;float a=smoothstep(0.,.10,e);float k=1.-smoothstep(.02,.13,cell(vP*vec2(3.4,2.6)));float fl=.65+.35*n(vP*3.+vec2(0.,-uT*2.));vec3 col=mix(vec3(.012,.008,.02),mix(vec3(.55,.03,0.),vec3(1.05,.42,.02),fl),k*uHeat);float lip=smoothstep(.16,.0,abs(e-.05));col=mix(col,vec3(1.,.30,.0),lip*uHeat*.8);gl_FragColor=vec4(col,a*uA*.94);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   }`}));strip.position.y=.016;strip.quaternion.setFromUnitVectors(new T.Vector3(0,0,1),DIR);strip.renderOrder=1;G.add(strip);
  // speed rings left hanging in the air
  const rings=[0,1,2,3].map(()=>{const m=new T.Mesh(new T.TorusGeometry(1,.035,8,72),new T.MeshBasicMaterial({color:new T.Color(1.1,.55,.06),transparent:true,depthWrite:false}));m.quaternion.copy(Q);G.add(m);return m});
  // sparks: stretched splinters
  const NS=330,sm=new T.InstancedMesh(new T.OctahedronGeometry(1,0),new T.MeshBasicMaterial({color:0xffffff}),NS);sm.frustumCulled=false;for(let i=0;i<NS;i++)sm.setColorAt(i,[new T.Color(1.,.42,.02),new T.Color(1.,.20,.0),new T.Color(1.05,.66,.08)][i%3]);G.add(sm);
  const lamp=new T.PointLight(0xff9434,0,11,1.5),glow=new T.PointLight(0xff8a2a,0,12,1.4);G.add(lamp,glow);
  const dc=document.createElement('canvas');dc.width=dc.height=128;{const g=dc.getContext('2d'),q=g.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'#fffbe0');q.addColorStop(.22,'rgba(255,214,90,.95)');q.addColorStop(.5,'rgba(255,130,10,.42)');q.addColorStop(.75,'rgba(255,90,0,.10)');q.addColorStop(1,'rgba(255,60,0,0)');g.fillStyle=q;g.fillRect(0,0,128,128)}const dt=new T.CanvasTexture(dc);dt.colorSpace=T.SRGBColorSpace;const flash=new T.Sprite(new T.SpriteMaterial({map:dt,transparent:true,depthWrite:false}));flash.renderOrder=5;G.add(flash);
  const Ls=S.children.filter(l=>l.isLight).map(l=>[l,l.intensity]),bg=S.background.clone(),dark=new T.Color(0x050a24);let was=false;
  const mood=k=>{S.background.copy(bg).lerp(dark,k);S.fog.color.copy(S.background);for(const[l,i]of Ls)l.intensity=i*(1-.52*k)};
  return(t0,hit)=>{const on=t0<DUR+.15&&!!hit;G.visible=on;if(!on){if(was){mood(0);was=false}return}was=true;const t=warp(t0),w=t-HIT,L=[],fw=fly(t);
    mood(ss(.12,.6,t)*(1-.45*ss(HIT,HIT+.1,t))*(1-ss(3.6,4.5,t)));
    // the ball: small flames while it waits, a comet once it is struck
    const b=ballAt(t0,hit,BR,B.bootR.matrixWorld);if(b){const k=b.scale*(t<UNDER?.75+.5*ss(.3,UNDER,t):1.35);L.push(...burningBall(b.p,BR,w>0?2.3:k,w>0?v.copy(DIR).multiplyScalar(-3).clone():new T.Vector3(),C));if(w>0)for(let i=0;i<16;i++){const a=i*2.4,r=BR*.62*Math.sqrt(rnd(i,1)),len=(1.6+3.2*(1-r/BR)*(.6+.4*rnd(i,2)))*ss(0,.10,fw+.02);L.push([b.p.x+SIDE.x*c(a)*r-DIR.x*.1,b.p.y+s(a)*r,b.p.z+SIDE.z*c(a)*r-DIR.z*.1,BR*(.62+.35*rnd(i,3)),-DIR.x*len,.12*len*(rnd(i,4)-.3),-DIR.z*len,rnd(i,5),1])}lamp.position.copy(b.p);lamp.intensity=(w>0?46:9+16*ss(.2,HIT,t))*b.scale}else lamp.intensity=0;
    // his striking foot burns from the drag to the landing
    const fk=ss(.18,.5,t)*(1-ss(1.7,2.05,t));if(fk>.01){const m=B.bootR.matrixWorld;for(let i=0;i<13;i++){v.set((rnd(i,1)-.5)*.62,-.30+.42*rnd(i,2),-.25+1.05*rnd(i,3)).applyMatrix4(m);const h=(.45+.6*rnd(i,4))*fk;L.push([v.x,v.y,v.z,.15+.09*rnd(i,5),DIR.x*-.30*h,h,DIR.z*-.30*h,rnd(i,6),1])}}
    // the burning line
    const head=.35+SPEED*fw*1.0,die=ss(DIE,DIE+.6,t);if(w>0)for(let i=0;i<110;i++){const d=.55+(LINE-.7)*(i+rnd(i,1)*.9)/110,age=(head-d)/SPEED;if(age<=0)continue;const up=out(0,.16,age)*(1+.45*Math.exp(-7*age)),h=(.62+.95*rnd(i,2)*(1+.35*s(t*3+i)))*up*(1-ss(0,1,cl(die*1.7-.7*rnd(i,3))))*(.55+.45*s(PI*cl(d/LINE*1.05+.05))),sd=(rnd(i,4)-.5)*.62;if(h<.03)continue;L.push([hit.x*0+LX(d,hit).x+SIDE.x*sd,.02,LX(d,hit).z+SIDE.z*sd,(.24+.17*rnd(i,5))*Math.min(1,h*1.6),.10*h*s(i),h,.10*h*c(i*2),rnd(i,6),1])}
    // the little flame he keeps on his fist, until he lets it go out
    const hk=ss(2.6,2.85,t)*(1-ss(4.05,4.25,t));if(hk>.01){v.set(0,-.30,.05).applyMatrix4(B.fistR.matrixWorld);for(let i=0;i<5;i++)L.push([v.x+(i-2)*.10,v.y+.12,v.z+.05*(i%2),.20,(i-2)*.05,(.62+.5*rnd(i,1)-.12*Math.abs(i-2))*hk,0,rnd(i,2),1])}
    F.draw(L,t0);
    U.uT.value=t0;U.uHead.value=w>0?head:0;U.uHeat.value=1-.92*ss(DIE-.1,DIE+.8,t);U.uA.value=1-ss(4.15,DUR,t);const m0=LX((LINE+.6)/2,hit);strip.position.x=m0.x;strip.position.z=m0.z;strip.visible=w>0;
    const mid=LX(3.2,hit);glow.position.set(mid.x,1.1,mid.z);glow.intensity=w>0?ss(.05,.3,w)*(1-die)*(30+7*s(t*19)+4*s(t*31)):0;
    rings.forEach((m,i)=>{const d=[.15,1.7,3.4,5.2][i],a=w-d/SPEED;m.visible=a>0&&a<.55;if(!m.visible)return;const q=out(0,.55,a);m.position.copy(hit).addScaledVector(DIR,d);m.scale.set(.35+(1.75-.22*i)*q,.35+(1.75-.22*i)*q,1.4*(1-q)+.2);m.material.opacity=(1-q)*.95});
    const u=t0-HIT;flash.visible=u>-.02&&u<.26;if(flash.visible){flash.position.copy(hit);flash.scale.setScalar(1.2+2.6*out(-.02,.09,u));flash.material.opacity=1-ss(.08,.26,u)}
    for(let i=0;i<NS;i++){let x=0,y=-9,z=0,k=0,vx=0,vy=1,vz=0;if(i<130){const a=i*2.4,q=2+7*rnd(i,1),fwd=2+9*rnd(i,2),g=w-.01*rnd(i,3);if(g>0&&g<.9){const e=(1-Math.exp(-3*g))/3;vx=SIDE.x*c(a)*q+DIR.x*fwd;vy=s(a)*q+1.5;vz=SIDE.z*c(a)*q+DIR.z*fwd;x=hit.x+vx*e;y=hit.y+vy*e-3.2*g*g;z=hit.z+vz*e;vy-=6.4*g*3;k=(.020+.035*rnd(i,4))*(1-ss(.35,.9,g))}}
     else if(i<200){const T0=.12+.44*rnd(i,1),g=t-T0;if(g>0&&g<.6){v.set(0,-.35,.1).applyMatrix4(B.bootR.matrixWorld);const a=(rnd(i,2)-.5)*2.2;vx=-DIR.x*(1.5+2*rnd(i,3))+SIDE.x*a;vz=-DIR.z*(1.5+2*rnd(i,3))+SIDE.z*a;vy=1.2+2.6*rnd(i,4)-9*g;x=v.x+vx*g;y=.05+(1.2+2.6*rnd(i,4))*g-4.5*g*g;z=v.z+vz*g;k=(.014+.022*rnd(i,5))*(1-ss(.3,.6,g))}}
     else{const d=.6+(LINE-1)*rnd(i,1),g=t-HIT-d/SPEED-.1;if(g>0&&t<DIE+1.1){const l=(g*(.35+.4*rnd(i,2))+rnd(i,3))%1,p=LX(d,hit);if(!(t>DIE+.3&&l<.25)){x=p.x+(rnd(i,4)-.5)*.8+.25*s(t*2+i);y=.3+3.1*l;z=p.z+(rnd(i,5)-.5)*.8+.25*c(t*1.7+i);vx=.3*s(i);k=(.016+.028*rnd(i,6))*Math.min(1,l*7,(1-l)*3)}}}
     o.position.set(x,y,z);v.set(vx,vy,vz);const sp=v.length();o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),sp>.01?v.divideScalar(sp):v.set(0,1,0));o.scale.set(k+1e-5,k*(i<130?1.5+sp*.42:1.7)+1e-5,k+1e-5);o.updateMatrix();sm.setMatrixAt(i,o.matrix)}sm.instanceMatrix.needsUpdate=true}}
const _l=new T.Vector3(),LX=(d,hit)=>_l.set(hit.x,0,hit.z).addScaledVector(DIR,d-.3);
// sound: rising fire while he draws back, a tick when the ball lifts, a cannon hit, the comet passing, two seconds of crackling
export function sound(){const{noise,tone}=synth(.8,7000);noise(.1,1.1,180,900,.7,.55,.85);tone(.1,1.1,55,120,.22,'sawtooth');noise(.68,.12,1400,700,2,.35);noise(.98,.36,700,2600,1.1,.4,.8);tone(HIT,.7,170,34,1.);tone(HIT,.16,420,90,.5,'triangle');noise(HIT,.24,1500,260,.5,1.2,.04);noise(HIT+.08,.95,2400,240,.8,.9,.12);noise(HIT+.15,2.5,520,300,.4,1.3,.12);for(let i=0;i<54;i++)noise(HIT+.25+2.1*rnd(i,1),.018+.03*rnd(i,2),1400+3800*rnd(i,3),900+1500*rnd(i,4),3,.5+2.2*rnd(i,5)*rnd(i,6),.05);noise(DIE+FREEZE,.7,900,160,.6,.3);noise(4.12+FREEZE,.16,1500,400,.8,.28)}
// camera: beside his kicking foot until the strike, then round to the front with the comet
export const cam=t0=>{const t=warp(t0),q=ss(HIT+.04,HIT+.80,t);return{k:ss(0,.38,t)*(1-ss(4.0,DUR,t)),az:-.80+.90*q,y:2.5+2.3*q,d:18.4-1.0*ss(.9,HIT,t)*(1-q)-1.2*q,tx:.2,ty:2.75,tz:1.45*(1-q)+.5*q}};
