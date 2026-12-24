// Iron — Polarity. He claps his fists: red field lines wake up and drag the ball to him. A second clap flips them blue and the ball is thrown away.
import * as T from 'three';
import {PI,cl,ss,out,inn,rnd,timeline,synth} from '../fx.js';
import {V,mix,s,c,sym,REST,bits,shock,dusk,thrown} from './kit.js';
export const DUR=4.9,HIT=.86,FREEZE=.07,FLIP=2.75;const warp=t=>t<HIT?t:t<HIT+FREEZE?HIT:t-FREEZE,Y=2.95,ZB=2.75,CATCH=2.15;
const st={leg:[-.32,-.2,-.24],shin:[.5,0,0],boot:[-.18,0,.14]};
const P={rest:REST,wide:sym({...st,hips:[-.05,0,0],chest:[-.16,0,0],head:[-.04,0,0],arm:[-.95,0,-1.15],fore:[-.7,0,.1]}),clap:sym({...st,hips:[.08,0,0],chest:[.12,0,0],head:[-.14,0,0],arm:[-1.12,0,.10],fore:[-.55,0,.62]}),
 pull:sym({...st,hips:[-.04,0,0],chest:[-.10,0,0],head:[-.02,0,0],arm:[-1.05,0,-.55],fore:[-.75,0,.35]}),push:sym({...st,hips:[.12,0,0],chest:[.10,0,0],head:[-.20,0,0],arm:[-1.42,0,-.22],fore:[-.10,0,0]}),win:sym({hips:[-.02,0,0],chest:[-.08,0,0],head:[-.05,0,0],arm:[-.25,0,-.62],fore:[-1.7,0,.4],leg:[-.06,-.15,-.14]})};
const at=timeline(P,[[0,'rest'],[.45,'wide',ss],[.62,'wide',ss],[HIT,'clap',inn],[1.12,'clap',ss],[1.4,'pull',out],[2.4,'pull',ss],[2.55,'wide',ss],[FLIP,'clap',inn],[FLIP+.1,'clap',ss],[FLIP+.24,'push',out],[3.55,'push',ss],[3.95,'win',ss],[4.5,'win',ss],[DUR,'rest',ss]]);
export const face=t=>({Jaw_Open:t>FLIP&&t<3.4?.8:.15,Brow_Angry:.7*(1-ss(3.6,4,t)),Smile:ss(3.7,4,t)*.8});
export function pose(t0){const t=warp(t0),o=at(t);o.hop=0;if(t>1.2&&t<2.5){const k=.02*s(t*60)*ss(1.2,1.5,t);o.chest[1]+=k;o.armR[0]+=k;o.armL[0]-=k}return o}
const far=r=>V(-5.6,r,4.2);
export function ballAt(t0,h,r){const t=warp(t0),m=V(0,Y,ZB);if(t<1.0){const p=far(r);return{p,scale:ss(.1,.35,t),spin:0}}
 if(t<CATCH){const k=inn(1.0,CATCH,t),p=far(r).lerp(m,k);p.y+=1.6*s(PI*k);p.x+=.35*s(k*14)*(1-k);return{p,scale:1,spin:-t*10}}
 if(t<FLIP){const j=.05*s(t*47),p=m.clone();p.x+=j;p.y+=.06*s(t*39);return{p,scale:1,spin:-CATCH*10-(t-CATCH)*4}}
 const f=t-FLIP,p=m.clone();p.z+=13*f+3*f*f;p.x+=5.8*f;p.y+=1.6*f-1.2*f*f;return f>.62?null:{p,scale:1,spin:-f*30,squash:1+.35*ss(0,.1,f)}}
export function prepare(){return V(0,0,0)}
export function make(S,R,B,C,BR,X){const G=new T.Group();G.visible=false;S.add(G);const eve=dusk(S,0x090d28),RED=new T.Color(1.6,.10,.06),BLU=new T.Color(.06,.45,1.9),now=new T.Color();
 // field lines: loops of a real dipole around the fists, light running along them
 const NL=14,u={uT:{value:0},uC:{value:now},uA:{value:0},uD:{value:1}},LM=new T.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,side:2,vertexShader:'varying vec2 vU;varying vec3 vN,vP;void main(){vU=uv;vN=normalMatrix*normal;vec4 p=modelViewMatrix*vec4(position,1.);vP=p.xyz;gl_Position=projectionMatrix*p;}',fragmentShader:`uniform float uT,uA,uD;uniform vec3 uC;varying vec2 vU;varying vec3 vN,vP;void main(){float f=fract(vU.x*3.-uT*1.5*uD),b=pow(f,2.5),e=abs(dot(normalize(vN),normalize(-vP)));vec3 k=mix(uC,vec3(1.3),pow(b,4.)*.7);gl_FragColor=vec4(k,uA*(.22+.78*b)*(.35+.65*e));
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}),FG=new T.Group();FG.position.set(0,Y,1.5);G.add(FG);
 for(let i=0;i<NL;i++){const a=PI*2*(i%7)/7+(i>6?.45:0),L=i>6?2.9:4.6,pts=[];for(let j=0;j<=60;j++){const th=.30+(PI-.60)*j/60,r=L*s(th)*s(th);pts.push(V(r*c(th),r*s(th)*c(a),r*s(th)*s(a)*.8))}const m=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),72,i>6?.030:.036,6),LM);m.renderOrder=3;FG.add(m)}
 const fil=bits(G,new T.BoxGeometry(1,1,1),new T.MeshStandardMaterial({color:0xc7d0e2,metalness:.6,roughness:.3}),150),spark=bits(G,new T.OctahedronGeometry(1),new T.MeshBasicMaterial({color:0xffffff}),90,false),W=[0,1,2,3].map(()=>shock(G,[1,1,1])),lamp=new T.PointLight(0xff3020,0,14,1.4);lamp.position.set(0,Y,3);G.add(lamp);
 const core=[0,1,2].map(i=>{const m=new T.Mesh(new T.TorusGeometry(1,.035,10,90),new T.MeshBasicMaterial({transparent:true,depthWrite:false}));m.renderOrder=3;G.add(m);return m});
 // his own magnet changes colour with the field
 const mag=[];X.onload(()=>{for(const k of X.PARTS)if(k.material.customProgramCacheKey().startsWith("fourironhead"))mag.push(k)});
 return t0=>{const on=t0<DUR+.1;G.visible=on;if(!on){eve(0);for(const k of mag)if(k.material.userData.sw)k.material.userData.sw.value=0;return}const t=warp(t0),fl=ss(FLIP,FLIP+.08,t);now.copy(RED).lerp(BLU,fl);eve(ss(.2,.8,t)*(1-ss(4.1,4.8,t)));const A=ss(HIT,HIT+.25,t)*(1-ss(3.5,4.0,t));u.uT.value=t;u.uD.value=t<FLIP?1:-1;u.uA.value=A*.9;FG.visible=A>.01;const g=out(HIT,HIT+.5,t)*(1+.18*Math.exp(-Math.max(0,t-FLIP)*4)*(t>FLIP?1:0));FG.scale.setScalar(Math.max(.01,g));FG.rotation.x=t*.35;
  for(const k of mag)if(k.material.userData.sw)k.material.userData.sw.value=fl*(1-ss(4,4.6,t));
  core.forEach((m,i)=>{const pull=t<FLIP,v=pull?1-((t*1.1+i/3)%1):((t-FLIP)*1.7+i*.22);const a=pull?ss(1.0,1.3,t)*s(PI*v)*(1-ss(CATCH+.2,FLIP-.1,t)*.4):cl(1-v)*(v>0?1:0);m.visible=a>.01&&t<4;m.position.set(0,Y,pull?ZB-.6+3.2*v:ZB-.8+6*v);m.scale.setScalar(pull?.55+1.7*v:.5+2.6*v);m.material.color.copy(now);m.material.opacity=a});
  fil.begin();for(let i=0;i<150;i++){const a=2*PI*rnd(i,1),r0=2.4+4.2*rnd(i,2),k=ss(HIT+.1+.5*rnd(i,3),1.9+.4*rnd(i,4),t),x0=c(a)*r0,z0=s(a)*r0*.7+1.4,an=a+t*(1+rnd(i,5)),r=.75+.55*rnd(i,6),y=Y+(rnd(i,7)-.5)*1.5;let x=mix(x0,c(an)*r,k),z=mix(z0,ZB+s(an)*r*.7,k),yy=mix(.05,y,k);const f=t-FLIP;if(f>0){const w=f*(6+5*rnd(i,8));x+=c(an)*w;z+=s(an)*w*.6+w*.5;yy+=(rnd(i,9)-.3)*w*.7-5*f*f;yy=Math.max(.05,yy)}const z_=(.035+.03*rnd(i,10))*ss(.15,.5,t)*(1-ss(3.4,3.9,t));fil.put(x,yy,z,z_,z_*3.6,z_,k*t*3+i,i,k*t*2)}fil.end();
  spark.begin();for(const e of[HIT,FLIP])for(let i=0;i<45;i++){const a=t-e;if(a<=0||a>.5)continue;const an=2*PI*rnd(i,e),q=(2+5*rnd(i,5))*a;spark.put(c(an)*q,Y+s(an)*q-4*a*a,2.2+(rnd(i,6)-.3)*3*a,.05*(1-a*2),.13*(1-a*2),.05*(1-a*2),0,0,an-PI/2)}spark.m.material.color.copy(now).lerp(new T.Color(1.4,1.4,1.4),.5);spark.end();
  [HIT,HIT+.12,FLIP,FLIP+.12].forEach((e,i)=>W[i](0,.6,(i>1?8:5.5)*out(e,e+.7,t),t>e?.75*(1-ss(e,e+.7,t)):0));for(const w of W);lamp.color.copy(now);lamp.intensity=A*4+9*(t>HIT?Math.exp(-(t-HIT)*7):0)+10*(t>FLIP?Math.exp(-(t-FLIP)*7):0)}}
export function sound(){const{noise,tone}=synth(.8,7000);const clang=(a,k)=>{for(const f of[420,633,941,1377])tone(a,.7,f*k,f*k*.985,.20,'triangle');noise(a,.06,3000,1500,.8,.9,.03);tone(a,.25,130,50,.8)};clang(HIT,1);tone(1.0,1.6,62,150,.35,'sawtooth');noise(1.0,1.15,300,1500,3,.35,.8);tone(CATCH,.12,240,110,.5);clang(FLIP,1.35);tone(FLIP,.5,900,90,.4,'sawtooth');noise(FLIP,.5,900,3200,1,.6,.05)}
export const cam=t=>({k:ss(0,.35,t)*(1-ss(4.4,DUR,t)),az:mix(-.42,.40,ss(1.2,3.4,t)),y:4.2,d:mix(18.5,19.5,ss(1,2,t)),tx:-.3*(1-ss(2,2.8,t)),ty:2.9,tz:.5});
