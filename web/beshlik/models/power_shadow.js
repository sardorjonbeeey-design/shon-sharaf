// Shadow — Swap. He falls backwards into his own shadow, slides over the pitch as a dark pool with two eyes, and climbs out of a rival's shadow with the ball. The rival comes out where he stood.
import * as T from 'three';
import {TIP} from './touch.js';
import {PI,cl,ss,out,inn,rnd,timeline,synth,flames} from './fx.js';
import {ghost,lighten,light} from './bolts.js';
const s=Math.sin,c=Math.cos,V=(x,y,z)=>new T.Vector3(x,y,z);
export const DUR=4.9,HIT=2.3,FREEZE=0;
const A=[-2.05,0],Z=[2.05,.1],BACK=-1.5,DIVE=1.16,GO=1.22,IN=1.92,UP=2.22,LAND=2.80,RUP=2.42,GONE=3.78,SINK=3.96,HOME=4.26;
const P={rest:{armR:[.05,0,.12],armL:[.05,0,-.12],foreR:[-.35,0,.1],foreL:[-.35,0,-.1]},
 hop:{hips:[.10,0,.10],chest:[.10,0,.06],legR:[-.85,0,-.15],shinR:[1.35,0,0],legL:[-.45,0,.25],shinL:[.95,0,0],armR:[.3,0,-.75],armL:[.3,0,.75],foreR:[-.6,0,0],foreL:[-.6,0,0]},
 spread:{hips:[-.06,0,0],chest:[-.16,0,0],head:[.10,.05,.12],armR:[-.15,0,-1.22],armL:[-.15,0,1.22],foreR:[-.25,0,-.15],foreL:[-.25,0,.15],legR:[.02,0,-.06],legL:[.02,0,.06]},
 fall:{chest:[-.10,0,0],head:[.30,0,0],armR:[-.30,0,-1.45],armL:[-.30,0,1.45],foreR:[-.10,0,0],foreL:[-.10,0,0]},
 burst:{hips:[-.12,0,0],chest:[-.30,0,0],head:[-.12,0,0],armR:[-2.75,0,-.42],armL:[-2.75,0,.42],foreR:[-.25,0,0],foreL:[-.25,0,0],legR:[.25,0,-.10],shinR:[.75,0,0],legL:[-.55,0,.14],shinL:[1.05,0,0]},
 land:{hips:[.30,0,0],chest:[.30,0,0],head:[-.45,0,0],legR:[-1.05,0,-.35],shinR:[1.35,0,0],bootR:[-.55,0,.2],legL:[-1.05,0,.35],shinL:[1.35,0,0],bootL:[-.55,0,-.2],armR:[.35,0,-.85],armL:[.35,0,.85],foreR:[-.4,0,0],foreL:[-.4,0,0]},
 brag:{hips:[-.04,-.10,-.05],chest:[.02,-.18,.03],head:[.08,-.30,.10],armR:[-.95,0,-.30],foreR:[-1.55,0,.5],armL:[.35,0,.70],foreL:[-1.5,0,-.55],legL:[-.02,.12,.12],shinL:[.05,0,0],bootL:[-.03,0,-.08]}};
let at=null;
export function use(o){for(const k of['legR','shinR','bootR'])P.brag[k]=o[k];
 at=timeline(P,[[0,'rest'],[.16,'hop',ss],[.34,'rest',ss],[.62,'spread',ss],[.78,'spread',ss],[1.0,'fall',ss],[UP,'burst',ss],[2.56,'burst',ss],[LAND,'land',ss],[2.90,'land',ss],[3.12,'brag',out],[SINK,'brag',ss],[4.12,'spread',ss],[HOME,'burst',ss],[4.42,'burst',ss],[4.62,'land',ss],[4.84,'rest',ss],[DUR,'rest',ss]])}
const DEEP=-7;
export function pose(t){const o=at(t);o.hop=0;o.hide=false;o.yaw=0;let x=0,z=0;
 if(t<UP-.02){x=A[0]*ss(0,.34,t);z=A[1];o.hop=.75*s(PI*cl(t/.34));o.yaw=.62*ss(.34,.6,t);const f=Math.pow(cl((t-.70)/.40),2);if(t>.70){o.pitch=-1.52*f;o.abs=.05+.25*f-2.6*ss(1.05,DIVE+.02,t)}if(t>DIVE)o.hide=true}
 else if(t<SINK+.34){x=Z[0];z=Z[1];if(t<LAND){const k=t-UP;o.abs=t<UP+.20?DEEP+(DEEP*-1+1.55)*out(UP,UP+.24,t):1.55+(0-1.55)*inn(UP+.34,LAND,t)*1.;if(o.abs<=.02&&t>UP+.5)delete o.abs;o.yaw=-2*PI*(1-out(UP,LAND,t));o.sc=[1-.18*(1-ss(UP+.05,UP+.4,t)),1+.30*(1-ss(UP+.05,UP+.4,t)),1-.18*(1-ss(UP+.05,UP+.4,t))]}else{const e=Math.exp(-(t-LAND)*13)*c((t-LAND)*24);o.sc=[1+.14*e,1-.14*e,1+.14*e];o.yaw=-.16*ss(2.9,3.2,t);if(t>3.1){o.head[1]+=.10*s(t*4);o.foreR[2]+=.32*s(t*15)*(1-ss(3.65,3.85,t));o.chest[0]+=.03*s(t*16)}}if(t>SINK){o.abs=DEEP*inn(SINK,SINK+.24,t);if(t>SINK+.24)o.hide=true}}
 else{o.hide=t<HOME;const k=out(HOME,HOME+.20,t);o.abs=t<HOME+.20?DEEP+(.9-DEEP)*k:.9*(1-inn(HOME+.22,4.60,t));if(t>4.6)delete o.abs}
 o.x=x;o.z=z;return o}
// the pool on its way: a curve from his place to the rival
const way=t=>{const k=ss(GO,IN,t),q=1-k;return V((A[0]-.75)*q+Z[0]*k+.35*s(k*PI*2),0,(A[1]+BACK*.85)*q+Z[1]*k+1.35*s(k*PI))};
export function ballAt(t,hit,r,m){const tip=V(...TIP).applyMatrix4(m),sole=V(0,-.62,.22).applyMatrix4(m),x0=V(Z[0]-.05,r,Z[1]+1.05);if(t<.06)return null;const sc=ss(.06,.28,t);
 if(t<IN+.12)return{p:x0,scale:sc,spin:0};if(t<UP+.10)return{p:V(x0.x,r-3*inn(IN+.12,UP+.06,t),x0.z-.5*ss(IN,UP,t)),scale:1,spin:-t*3};
 if(t<3.12){const u=t-UP-.10,h=3.12-UP-.10,y=r+7.2*u*(1-u/h)/h*1.35,k=ss(2.75,3.12,t),p=V(x0.x,y,Z[1]+1.25);p.lerp(V(sole.x,r,sole.z),k*.999);p.y=Math.max(r,y);return{p,scale:1,spin:-t*9}}
 if(t<SINK+.05)return{p:V(sole.x,r,sole.z),scale:1,spin:-3.12*9};return{p:V(sole.x,r-3*inn(SINK+.05,SINK+.3,t),sole.z),scale:t<SINK+.3?1:.001,spin:0}}
export function prepare(){return V(Z[0],0,Z[1])}
const VIOLET=['.10,.02,.30','.26,.06,.78','.42,.14,1.','.62,.34,1.','.86,.68,1.'];
export function make(S,Rr,B,C,BR,X){const G=new T.Group();G.visible=false;S.add(G);const F=flames(G,190,C,VIOLET);let g=null;const v=V(0,0,0),o=new T.Object3D();
  X.onload(async()=>{await lighten(X.PARTS);g=ghost(S,X);const M={},std=(n,col,r=.75)=>M[n]||(M[n]=new T.MeshStandardMaterial({color:col,roughness:r}));let i=0;for(const m of g.root.children){if(!m.isMesh)continue;const n=X.PARTS[i++].name;m.castShadow=true;if(/^(Hood|Hair|Flame|Void|Iris|Pupil|Glint|Brow|Num|Mouth|Teeth|Tongue|Lip)/.test(n))m.visible=false;else m.material=/^(Shirt|Sleeve|Body)/.test(n)?std('r',0xd0202c):/^(Eye)/.test(n)?std('e',0x1a2238,.4):/^(Head|Neck|Ear|Arm|Leg|Hand)/.test(n)?std('c',0xaeb9cf):std('w',0xf0f2f8)}});
  // a pool of shadow: black, slowly turning smoke inside, a thin violet rim; it can have eyes
  const mk=()=>{const m=new T.Mesh(new T.PlaneGeometry(6,6).rotateX(-PI/2),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{uR:{value:0},uT:{value:0},uE:{value:0},uD:{value:new T.Vector2()}},vertexShader:'varying vec2 vP;void main(){vP=position.xz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`uniform float uR,uT,uE;uniform vec2 uD;varying vec2 vP;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
   float eye(vec2 p,float sg){p.x*=sg;p-=vec2(.42,.10);float a=-.42;p=mat2(cos(a),-sin(a),sin(a),cos(a))*p;p/=vec2(.40,.20);return length(p)+step(p.y,-.25)*9.;}
   void main(){if(uR<.02)discard;vec2 p=vP;float sp=length(uD);if(sp>.01){vec2 d=uD/sp;float a=dot(p,d);p-=d*a;p+=d*a/(1.+(a<0.?.75:.10)*sp);}float r=length(p),an=atan(p.y,p.x);float e=.30*n(vec2(an*2.2+3.,uT*1.6))+.16*n(vec2(an*5.,uT*2.6+7.));e*=.5+.5*smoothstep(-3.14,-2.6,an)*smoothstep(3.14,2.6,an);float d=uR*(.82+e)-r;if(d<-.30)discard;
   float in_=smoothstep(0.,.03,d),rim=exp(-abs(d-.03)*22.),glow=exp(-max(0.,-d)*9.)*.85*(1.-in_);float w=n(vec2(an*1.6+r*2.2-uT*1.2,r*3.-uT*.8));vec3 col=mix(vec3(.006,.002,.02),vec3(.16,.04,.50),smoothstep(.40,.9,w)*.8);col=mix(col,vec3(.80,.42,1.15),clamp(rim*1.5,0.,1.));float al=max(in_*.97,glow);if(in_<.5)col=vec3(.36,.10,.95);
   if(uE>.01){vec2 q=vec2(vP.x,-vP.y)/max(uR,.3)*1.05;float ey=min(eye(q,1.),eye(q,-1.));col=mix(col,vec3(1.1,.55,1.15),smoothstep(1.35,.95,ey)*uE);col=mix(col,vec3(1.25,1.05,1.25),smoothstep(.95,.6,ey)*uE);}
   gl_FragColor=vec4(col,al);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   }`}));m.renderOrder=1;G.add(m);return m},pool=[mk(),mk(),mk(),mk()];
  const NS=170,sm=new T.InstancedMesh(new T.IcosahedronGeometry(1,1),new T.MeshStandardMaterial({color:0x120428,emissive:0x3a10b0,emissiveIntensity:.55,roughness:.6}),NS);sm.frustumCulled=false;G.add(sm);
  const lamp=new T.PointLight(0x8a3cff,0,14,1.3);G.add(lamp);const Ls=S.children.filter(l=>l.isLight).map(l=>[l,l.intensity]),bg=S.background.clone(),dark=new T.Color(0x0a0638);let was=false;
  const mood=k=>{S.background.copy(bg).lerp(dark,k);S.fog.color.copy(S.background);for(const[l,i]of Ls)l.intensity=i*(1-.28*k)};
  const put=(m,x,z,r,t,e=0,dx=0,dz=0,y=.02)=>{m.visible=r>.02;m.position.set(x,y,z);const U=m.material.uniforms;U.uR.value=r;U.uT.value=t;U.uE.value=e;U.uD.value.set(dx,dz)};
  // events that throw drops of darkness: time, place, strength
  const EV=[[1.08,[A[0]-.75,A[1]+BACK*.85],1],[UP,Z,1.5],[RUP,A,1.1],[SINK+.16,Z,.8],[HOME,[0,0],1.1]];
  return t=>{const on=t<DUR+.15;G.visible=on;light(X.PARTS,on);if(!on){if(was){mood(0);was=false;if(g)g.root.visible=false}return}was=true;mood(ss(.3,.8,t)*(1-ss(4.3,4.85,t)));
    const w=way(t),w2=way(t-.03),mv=t>GO&&t<IN?1:0,vx=(w.x-w2.x)/.03,vz=(w.z-w2.z)/.03,L=[],T_=t+20;
    put(pool[0],A[0]-.75*ss(.8,1.05,t),A[1]+BACK*.85*ss(.8,1.05,t),1.95*ss(.42,.80,t)*(1-.55*ss(DIVE,GO+.1,t))*(t<GO+.02?1:0),T_);
    put(pool[1],w.x,w.z,(t>GO?1:0)*(t<IN+.02?1:0)*(1.45+.10*s(t*30)),T_,ss(GO,GO+.12,t),vx*.09,vz*.09,.03);
    put(pool[2],Z[0],Z[1],Math.max(.95*ss(.2,.4,t)*(1-ss(1.6,1.9,t)),1.95*ss(IN-.10,IN+.10,t)*(1-ss(LAND-.1,LAND+.25,t)),1.75*ss(SINK-.16,SINK,t)*(1-ss(SINK+.24,SINK+.42,t))),T_+3);
    put(pool[3],t<4?A[0]:0,t<4?A[1]:0,t<4?1.55*ss(RUP-.18,RUP,t)*(1-ss(RUP+.35,RUP+.6,t)):1.75*ss(HOME-.16,HOME,t)*(1-ss(4.5,4.8,t)),T_+7);
    // the rival
    if(g){const vis=t>.10&&t<GONE&&!(t>UP&&t<RUP);g.root.visible=vis;if(vis){const e={armR:[.05,0,.05],armL:[.05,0,-.05],foreR:[-.5,0,0],foreL:[-.5,0,0],head:[0,0,0],chest:[.04,0,0],legR:[0,0,-.08],legL:[0,0,.08]};let x=Z[0],z=Z[1],y=null,sc=ss(.10,.32,t),yaw=-.42;
      if(t<IN){e.chest[0]+=.04*s(t*5);const f=ss(1.3,1.6,t);e.head=[.55*f,.5*(1-f)*s(t*3),0];if(f>0){e.armR[2]-=.5*f;e.armL[2]+=.5*f}}
      else if(t<UP){const f=ss(IN,IN+.12,t),q=s(t*48);e.armR=[-2.7*f,0,-.35-.25*q*f];e.armL=[-2.7*f,0,.35-.25*q*f];e.head=[-.35*f,0,.1*q];y=-6.2*inn(IN-.05,UP,t)}
      else{x=A[0];z=A[1];yaw=2*PI*(1-out(RUP,2.95,t))+.35;const u=t-RUP,d=ss(2.85,3.05,t);y=t<RUP+.18?-6+7.1*out(RUP,RUP+.20,t):Math.max(0,1.1*(1-inn(RUP+.18,2.86,t)));if(t>2.86)y=null;const a=t*7;e.armR=[-2.4*(1-d)+.2*d,0,-.5-.25*d*s(a)];e.armL=[-2.4*(1-d)+.2*d,0,.5-.25*d*s(a)];e.head=[.30*d*s(a),0,.34*d*c(a)];e.chest=[.16*d*s(a),0,.16*d*c(a)];e.hips=[.05*d,0,-.10*d*c(a)];sc=1-ss(GONE-.14,GONE,t)}
      e.yaw=yaw;g.set(e,x,z,[sc+1e-3,sc+1e-3,sc+1e-3]);if(y!==null)g.root.position.y=y;g.root.updateMatrixWorld(true)}}
    // smoke: along the way, round the pools, and up with every exit
    if(t>GO&&t<IN+.5)for(let i=0;i<34;i++){const u=GO+(IN-GO)*(i+.5)/34,a=t-u;if(a<.13||a>.5)continue;const p=way(u),k=1-a/.42;L.push([p.x+.5*(rnd(i,1)-.5),.02,p.z+.5*(rnd(i,2)-.5),.20+.16*rnd(i,3),.25*(rnd(i,4)-.5),(.5+.8*rnd(i,5))*k+.15,.1,rnd(i,6),k*.95])}
    const ring=(x,z,r,k,n,h,q)=>{if(k>.03)for(let i=0;i<n;i++){const a=i/n*2*PI+rnd(i,q)*.4,f=Math.pow(Math.abs(s(t*3.2+i*1.7+q)),.6);L.push([x+c(a)*r,.02,z+s(a)*r*.96,(.30+.20*rnd(i,q+1))*(.5+.5*k),c(a)*.25,h*k*(.30+.62*f),s(a)*.2,rnd(i,q+2),k])}};
    ring(A[0]-.75*ss(.8,1.05,t),A[1]+BACK*.85*ss(.8,1.05,t),1.75,ss(.45,.8,t)*(1-ss(DIVE,DIVE+.22,t)),20,1.1,3);ring(Z[0],Z[1],1.75,ss(IN-.05,UP,t)*(1-ss(UP+.35,UP+.75,t)),24,1.2+2.2*Math.exp(-Math.max(0,t-UP)*5)*(t>UP-.05?1:0),5);ring(A[0],A[1],1.4,ss(RUP-.1,RUP,t)*(1-ss(RUP+.25,RUP+.55,t)),18,2.2,8);ring(Z[0],Z[1],1.5,ss(SINK-.1,SINK+.1,t)*(1-ss(SINK+.24,SINK+.45,t)),18,1.4,11);ring(0,0,1.5,ss(HOME-.1,HOME,t)*(1-ss(HOME+.2,HOME+.5,t)),20,2.4,14);
    // the rival leaves as smoke
    const q=t-GONE+.12;if(q>0&&q<.6)for(let i=0;i<26;i++){const a=2*PI*rnd(i,31),h=.4+4.6*rnd(i,32),k=1-q/.6;L.push([A[0]+c(a)*(.4+.9*q),h+.8*q,A[1]+.3+s(a)*.4,.30+.25*rnd(i,33),.5*c(a),.9+.7*rnd(i,34),.1,rnd(i,35),k*ss(0,.08,q)])}
    F.draw(L,t);
    for(let i=0;i<NS;i++){const[e,p,k]=EV[i%5],a=t-e-.03*rnd(i,1);let r=0;if(a>0&&a<1){const an=2*PI*rnd(i,2),q=(1+2.6*rnd(i,3))*k,vy=(3.5+6*rnd(i,4))*k;const y=vy*a-9*a*a;o.position.set(p[0]+c(an)*(.8+q*a),y,p[1]+s(an)*(.8+q*a));r=(.04+.09*rnd(i,5)*rnd(i,6)*2)*(1-ss(.5,.95,a))*(y>-.1?1:0);o.scale.set(r+1e-5,r*(1+.8*Math.min(1,Math.abs(vy-18*a)*.12))+1e-5,r+1e-5)}else{o.position.set(0,-9,0);o.scale.setScalar(1e-5)}o.updateMatrix();sm.setMatrixAt(i,o.matrix)}sm.instanceMatrix.needsUpdate=true;
    const b=EV.reduce((m,[e])=>Math.max(m,t>e?Math.exp(-(t-e)*5):0),0);lamp.position.set(mv?w.x:t<UP?A[0]:t<HOME?Z[0]:0,1.6,2.2);lamp.intensity=26*b+7*ss(.45,.8,t)*(1-ss(4.4,4.8,t))}}
// sound: a breath drawn in, a drop into water, a dark slide, a burst upwards, a cheeky chuckle
export function sound(){const{noise,tone}=synth(.8,7200);noise(.38,.70,260,1500,1.6,.45,.85);tone(.5,.6,70,150,.28);const plop=(a,k)=>{tone(a,.20,420,70,.7*k);tone(a+.05,.26,160,48,.75*k);noise(a,.30,900,180,.7,.7*k,.05)};plop(1.10,1);noise(GO,.70,220,900,2.2,.75,.5);noise(GO+.1,.6,2600,1300,5,.22,.5);tone(GO,.70,62,96,.4,'triangle');plop(IN+.05,.8);tone(UP-.02,.34,60,520,.55,'triangle');noise(UP,.42,300,3800,.8,1.,.18);plop(RUP,.55);noise(LAND,.14,240,70,.7,.9,.04);tone(LAND,.24,110,42,.7);for(let i=0;i<5;i++)tone(3.18+i*.115,.09,250-16*i,170-12*i,.24,'triangle');noise(GONE-.1,.5,1800,400,.8,.5,.15);plop(SINK+.12,.7);noise(HOME,.35,300,2800,.8,.7,.18);noise(4.6,.12,220,70,.7,.6,.04)}
export const cam=t=>({k:ss(0,.35,t)*(1-ss(4.4,DUR,t)),az:.12*s((t-1.2)*.8),y:8.6-3.4*ss(2.15,2.6,t),d:22.0-2.4*ss(2.7,3.2,t)*(1-ss(3.7,4.1,t)),tx:-.35*ss(.5,.8,t)*(1-ss(1.2,1.6,t))+.35*ss(2.7,3.2,t)*(1-ss(3.7,4.1,t)),ty:2.0,tz:0});
