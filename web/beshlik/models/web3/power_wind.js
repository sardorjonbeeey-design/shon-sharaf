// Wind — Paper Ball. He winks and blows over his open palm: the ball loses its weight, floats up and follows his finger through the air. One flick, and it darts away in a zigzag nobody can read.
import * as T from 'three';
import {PI,cl,ss,out,inn,rnd,timeline,synth} from '../fx.js';
import {V,mix,s,c,sym,REST,reach,ribbon,bits,shock,dusk} from './kit.js';
export const DUR=5.2,HIT=1.05,FREEZE=0;const BLOW=.62,TAKE=1.45,FLICK=3.35;
const st={leg:[-.10,-.12,-.12],shin:[.14,0,0]};
const P={rest:REST,palm:sym({...st,hips:[.02,-.10,0],chest:[.04,-.16,0],head:[.02,-.06,0],armR:[-1.0,0,.10],foreR:[-1.15,0,.35],armL:[.25,0,.55],foreL:[-1.2,0,-.5]}),
 inhale:sym({...st,hips:[-.04,-.10,0],chest:[-.18,-.16,0],head:[-.20,-.05,0],armR:[-1.0,0,.10],foreR:[-1.15,0,.35],armL:[.35,0,.6],foreL:[-1.2,0,-.5]}),
 blow:sym({...st,hips:[.14,-.05,0],chest:[.20,-.10,0],head:[.06,-.06,0],armR:[-1.05,0,.05],foreR:[-.95,0,.30],armL:[.5,0,.7],foreL:[-.9,0,-.3]}),
 lead:sym({hips:[0,0,0],chest:[-.06,0,0],head:[-.06,0,0],armL:[.15,0,.95],foreL:[-.5,0,-.1],legR:[.22,0,-.05],shinR:[.45,0,0],bootR:[.45,0,0],legL:[-.45,0,.08],shinL:[.95,0,0],bootL:[.35,0,0]}),
 wind:sym({...st,hips:[-.05,.35,0],chest:[-.12,.55,0],head:[0,-.65,0],armL:[-.6,0,.7],foreL:[-.4,0,0],legR:[.15,0,-.08],legL:[-.35,0,.1],shinL:[.5,0,0]}),
 flick:sym({hips:[.10,-.25,0],chest:[.12,-.40,0],head:[-.06,.45,0],armL:[.7,0,.75],foreL:[-.4,0,0],legR:[-.5,0,-.06],shinR:[.55,0,0],legL:[.30,0,.08],shinL:[.25,0,0],bootL:[.1,0,0]}),
 bow:sym({...st,hips:[.02,0,-.06],chest:[-.05,.12,.02],head:[.04,-.10,.10],armR:[-.2,0,-.6],foreR:[-1.95,0,.75],armL:[-.2,0,.6],foreL:[-1.95,0,-.75]})};
const at=timeline(P,[[0,'rest'],[.35,'palm',ss],[.6,'inhale',ss],[.78,'blow',inn],[1.12,'blow',ss],[1.55,'lead',ss],[3.0,'lead',ss],[3.2,'wind',ss],[FLICK,'flick',inn],[3.65,'flick',ss],[4.05,'bow',ss],[4.75,'bow',ss],[DUR,'rest',ss]]);
// the path the ball flies while it follows the finger: a lying eight around him
const path=t=>{const a=(t-TAKE)*2*PI/1.75,k=ss(TAKE-.1,TAKE+.5,t);return V(2.5*s(a)*k,3.55+.95*s(a*2)*k+.35*k,2.35-1.0*(1-c(a))*k*.55)};
const palm=V(-.75,3.9,1.75);
let J=null;export const face=t=>{const w=ss(.12,.2,t)*(1-ss(.36,.46,t)),b=ss(.72,.8,t)*(1-ss(1.15,1.25,t));return{Jaw_Open:b*.25,Mouth_Narrow:b,Squint:b*.6,Blink:w,Smile:ss(1.4,1.8,t)*.7,Brow_Up:w*.8}};
export function pose(t){const o=at(t),fl=ss(1.25,1.7,t)*(1-ss(3.45,3.8,t));o.openR=t<1.2?ss(.1,.3,t):0;o.hop=fl*(1.0+.12*s(t*3.1));
 if(J&&t>1.2&&t<FLICK+.1){const k0=ss(1.25,1.6,t)*(1-ss(3.05,3.2,t)),b=t<TAKE?palm:path(t),k=k0,wl=ss(-.1,.9,b.x);for(const[S_,w]of[['R',1-wl],['L',wl]]){const q=k0*w,a=reach(J,S_,V(b.x-J['arm'+S_].pos[0],b.y-(J['arm'+S_].pos[1]+o.hop),b.z));o['arm'+S_]=o['arm'+S_].map((x,i)=>x+(a[i]-x)*q);o['fore'+S_]=o['fore'+S_].map(x=>x*(1-q*.85));o['open'+S_]=Math.max(o['open'+S_]||0,.55*q)}o.chest=[o.chest[0],o.chest[1]+.12*b.x*k,o.chest[2]];o.head=[o.head[0]-.05*(b.y-4)*k,o.head[1]+.16*b.x*k,o.head[2]]}
 if(t>FLICK-.1&&t<3.9){const k=ss(FLICK-.1,FLICK,t)*(1-ss(3.6,3.9,t));o.armR=o.armR.map((x,i)=>x+([-1.45,0,.05][i]-x)*k);o.foreR=o.foreR.map(x=>x*(1-k))}
 if(t>.9&&t<4)o.yaw=.12*s(t*1.7)*ss(.9,1.4,t)*(1-ss(3.6,4,t));return o}
export function ballAt(t,h,r){if(t<BLOW-.25)return{p:V(.0,r,1.9),scale:ss(0,.15,t),spin:0};const b0=V(0,r,1.9);
 if(t<TAKE){const k=ss(.80,TAKE,t),e=path(TAKE),p=b0.clone().lerp(e,k);p.x+=.5*s(k*PI*2)*(1-k);p.y+=.25*s(k*PI);return{p,scale:1,spin:-k*2+.1*s(t*30)*(t<.95&&t>.7?1:0)}}
 if(t<FLICK){return{p:path(Math.min(t,FLICK)),scale:1,spin:-2-(t-TAKE)*2.2}}
 const f=t-FLICK;if(f>.95)return null;const p=path(FLICK),k=Math.floor(f/.19),u=(f/.19)%1,z=i=>(i%2?-1:1)*(1.9+.3*i)*Math.min(1,i);const w=ss(0,1,u);p.x+=mix(z(k),z(k+1),w)*(k?1:.8);p.y+=(k%2?-1:1)*.35*w-.9*f;p.z+=9*f+2*f*f;return{p,scale:1,spin:-20*f}}
export function prepare(){return V(0,0,1.9)}
export function make(S,R,B,C,BR,X){J=X.J;const G=new T.Group();G.visible=false;S.add(G);const mint=[.35,1.15,1.05],eve=dusk(S,0x051c30),wr=[...Array(9)].map((_,i)=>ribbon(G,i%3?mint:[.9,1.2,1.2],i%3?.07:.045,70)),br=[...Array(6)].map(()=>ribbon(G,[.75,1.2,1.2],.06,50)),tr=[0,1,2].map(i=>ribbon(G,[[.3,1.1,1.],[.8,1.2,1.2],[.2,.8,1.1]][i],.085-.02*i,80)),zz=ribbon(G,[.7,1.25,1.2],.055,160),W=[0,1].map(()=>shock(G,[.6,1.2,1.15]));
 // feather-light paper bits that ride on the air
 const leaf=new T.PlaneGeometry(1,.62,4,1);{const p=leaf.attributes.position;for(let i=0;i<p.count;i++)p.setZ(i,.35*p.getX(i)**2);leaf.computeVertexNormals()}const pp=bits(G,leaf,new T.MeshStandardMaterial({color:0xeafffb,side:2,roughness:.8,emissive:0x4fd8c8,emissiveIntensity:.18}),70);
 return t=>{const on=t<DUR+.1;G.visible=on;if(!on){eve(0);return}eve(ss(.3,1.1,t)*(1-ss(4.4,5.1,t))*.9);
  const mouth=V(-.05,4.95,1.25);br.forEach((f,i)=>{const a=2*PI*i/6,k=(t-.72-.03*i)/.62;f(u=>{const r=.10+.55*u*s(u*7+i);return[mix(mouth.x,0,u)+c(a+u*7)*r,mix(mouth.y,.7,u*u)+s(a+u*7)*r*.6,mix(mouth.z,2.0,s(u*PI/2))+.15*s(u*9)]},cl(k,0,1.5),k>0&&k<1.5?.9:0,C,.5)});
  const A=ss(1.0,1.5,t)*(1-ss(3.7,4.3,t));wr.forEach((f,i)=>{const h=.5+i*.66,r=1.75+.55*s(i*1.9)+.25*s(t*2+i),sp=(i%2?1:.8)*2.4,ph=i*2.2+t*sp;f(u=>{const a=ph+u*4.4;return[c(a)*r*(1+.15*u),h+.5*u+.10*s(a*2),s(a)*r*.85]},((t*.9+i*.31)%1.5),A*.75,C,.7)});
  tr.forEach((f,i)=>{const a=ss(TAKE,TAKE+.3,t)*(1-ss(FLICK,FLICK+.35,t)),e=Math.min(t,FLICK);f(u=>{const q=path(Math.max(TAKE-.2,e-.75*(1-u))),w=u*13+t*4+i*2.1,r=.42*(1-u*.35);return[q.x+c(w)*r,q.y+s(w)*r,q.z-.05]},1.0,a,C,1)});
  const f0=t-FLICK;zz(u=>{const q=ballAt(FLICK+Math.min(.94,Math.max(0,f0))*u,null,BR);return q?[q.p.x,q.p.y,q.p.z]:[0,-5,0]},1.0,f0>0?1-ss(.7,1.15,f0):0,C,1);
  pp.begin();for(let i=0;i<70;i++){const a0=rnd(i,1)*2*PI,k=ss(.85+.5*rnd(i,2),1.7+.5*rnd(i,2),t),f=Math.max(0,t-FLICK),r=1.6+1.7*rnd(i,3),a=a0+t*(1.3+.9*rnd(i,4)),y=.3+k*(.4+5.6*rnd(i,5))+.25*s(t*3+i),z=(.05+.06*rnd(i,6))*k*(1-ss(.4+.5*rnd(i,7),1.0+.4*rnd(i,7),f));pp.put(c(a)*r*(1+f*.8),y,s(a)*r*.9+f*4*rnd(i,8),z,z,z,t*3+i,t*2+i*2,t*2.4)}pp.end();
  W[0](0,1.9,3.4*out(.95,1.6,t),t>.95?.6*(1-ss(.95,1.6,t)):0);W[1](0,1.2,5*out(FLICK,FLICK+.5,t),t>FLICK?.7*(1-ss(FLICK,FLICK+.5,t)):0)}}
export function sound(){const{noise,tone}=synth(.8,7400);noise(.38,.26,700,1500,1.2,.25,.7);noise(.72,.7,900,2600,.9,.7,.25);for(let i=0;i<7;i++)tone(1.05+.07*i,.5,620*Math.pow(1.122,[0,2,4,7,9,12,14][i]),622*Math.pow(1.122,[0,2,4,7,9,12,14][i]),.09);noise(1.3,2.0,420,900,1.4,.42,.5);noise(1.9,1.3,1200,600,2,.22,.5);noise(FLICK-.06,.26,1500,4200,.8,.8,.2);for(let i=0;i<5;i++){noise(FLICK+.19*i,.17,2600,1200,2.2,.5,.2);tone(FLICK+.19*i,.12,900+i*120,1500+i*120,.10)}tone(4.05,.5,1244,1244,.10)}
export const cam=t=>({k:ss(0,.35,t)*(1-ss(4.7,DUR,t)),az:mix(-.30,.22,ss(.9,3.6,t)),y:mix(5,4.4,ss(.6,1.4,t)),d:mix(15,18.6,ss(1.1,1.7,t)),tx:0,ty:mix(3.5,3.7,ss(1,1.6,t)),tz:.2});
