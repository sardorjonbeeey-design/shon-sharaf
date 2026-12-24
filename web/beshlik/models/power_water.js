// Water — Tidal Ride. He dives head first into the pitch, comes back up on the crest of a rolling wave, sweeps a rival away and lands with a somersault, ball under his foot.
import * as T from 'three';
import {TIP} from './touch.js';
import {PI,cl,ss,out,inn,rnd,timeline,synth} from './fx.js';
import {rival,lighten,light} from './bolts.js';
const s=Math.sin,c=Math.cos,V=(x,y,z)=>new T.Vector3(x,y,z),mix=(a,b,k)=>a+(b-a)*k;
export const DUR=4.9,HIT=2.2,FREEZE=0;
const X0=-2.1,IN=-.75,RX=2.15,JUMPA=.52,WET=1.0,CREST=1.42,OFF=2.62,LAND=3.12,BACK=4.05,H=3.3;
const P={rest:{armR:[.05,0,.12],armL:[.05,0,-.12],foreR:[-.35,0,.1],foreL:[-.35,0,-.1]},
 hop:{hips:[.10,0,.10],chest:[.10,0,.06],legR:[-.85,0,-.15],shinR:[1.35,0,0],legL:[-.45,0,.25],shinL:[.95,0,0],armR:[.3,0,-.75],armL:[.3,0,.75],foreR:[-.6,0,0],foreL:[-.6,0,0]},
 load:{hips:[.45,0,0],chest:[.45,0,0],head:[-.55,0,0],legR:[-1.30,0,-.12],shinR:[1.60,0,0],bootR:[-.70,0,0],legL:[-1.30,0,.12],shinL:[1.60,0,0],bootL:[-.70,0,0],armR:[1.15,0,-.25],armL:[1.15,0,.25],foreR:[-.15,0,0],foreL:[-.15,0,0]},
 dive:{hips:[.05,0,0],chest:[.10,0,0],head:[-.10,0,0],legR:[.12,0,-.04],shinR:[.15,0,0],bootR:[.55,0,0],legL:[.02,0,.04],shinL:[.10,0,0],bootL:[.55,0,0],armR:[-2.95,0,.14],armL:[-2.95,0,-.14],foreR:[-.08,0,0],foreL:[-.08,0,0]},
 surf:{hips:[.22,-.35,-.10],chest:[.20,-.30,.10],head:[-.22,.35,.02],legR:[-.75,0,-.42],shinR:[1.10,0,0],bootR:[-.35,0,.30],legL:[-.75,0,.42],shinL:[1.10,0,0],bootL:[-.35,0,-.30],armR:[-.15,0,-1.45],foreR:[-.35,0,-.2],armL:[-.35,0,1.25],foreL:[-.40,0,.2]},
 tuck:{hips:[.55,0,0],chest:[.60,0,0],head:[.25,0,0],legR:[-1.95,0,-.10],shinR:[2.15,0,0],legL:[-1.95,0,.10],shinL:[2.15,0,0],armR:[-1.05,0,.15],armL:[-1.05,0,-.15],foreR:[-1.3,0,0],foreL:[-1.3,0,0]},
 land:{hips:[.30,0,0],chest:[.30,0,0],head:[-.45,0,0],legR:[-1.05,0,-.35],shinR:[1.35,0,0],bootR:[-.55,0,.2],legL:[-1.05,0,.35],shinL:[1.35,0,0],bootL:[-.55,0,-.2],armR:[.35,0,-1.05],armL:[.35,0,1.05],foreR:[-.4,0,0],foreL:[-.4,0,0]},
 brag:{hips:[-.04,.10,-.05],chest:[.02,.12,.03],head:[.04,-.12,.08],armR:[-1.25,0,-.55],foreR:[-.30,0,.1],armL:[.45,0,.78],foreL:[-1.55,0,-.75],legL:[-.02,.12,.12],shinL:[.05,0,0],bootL:[-.03,0,-.08]}};
let at=null;
export function use(o){for(const k of['legR','shinR','bootR'])P.brag[k]=o[k];
 at=timeline(P,[[0,'rest'],[.16,'hop',ss],[.32,'rest',ss],[JUMPA-.05,'load',ss],[JUMPA+.14,'dive',ss],[CREST-.25,'dive',ss],[CREST-.02,'surf',ss],[OFF-.08,'surf',ss],[OFF,'load',ss],[OFF+.16,'tuck',ss],[LAND-.16,'tuck',ss],[LAND,'land',ss],[LAND+.10,'land',ss],[LAND+.34,'brag',out],[BACK,'brag',ss],[4.25,'hop',ss],[4.5,'land',ss],[4.75,'rest',ss],[DUR,'rest',ss]])}
// the wave: where its crest is, how high, how far it curls over
const wave=t=>({x:mix(IN-.9,3.1,Math.pow(cl((t-WET-.1)/1.75),1.25)),h:H*out(WET,WET+.45,t)*(1-ss(OFF+.02,OFF+.62,t)),curl:ss(WET+.25,OFF,t)});
const NP_=[[-3.5,0],[-2.5,.30],[-1.55,.70],[-.70,.96],[.05,1.0],[.42,.93],[.66,.74],[.62,.56],[.40,.50],[.24,.36],[.30,.16],[.62,.03],[1.15,0]],FL=[[-3.5,0],[-2.5,.30],[-1.55,.70],[-.70,.95],[0,1.0],[.20,.94],[.36,.80],[.46,.66],[.54,.52],[.64,.36],[.78,.20],[.98,.06],[1.3,0]];
const spin=(o,x,y,z,p,yaw)=>{o.pitch=p;o.yaw=yaw;o.x=x-2.7*s(p)*s(yaw);o.z=z-2.7*s(p)*c(yaw);o.abs=y-2.7*c(p)};
export function pose(t){const o=at(t),w=wave(t);o.hop=0;o.hide=false;o.yaw=0;o.x=0;o.z=0;
 if(t<JUMPA){o.x=X0*ss(0,.32,t);o.hop=.7*s(PI*cl(t/.32));o.yaw=1.15*ss(.10,.40,t)}
 else if(t<CREST-.28){const k=(t-JUMPA)/(WET-JUMPA),y=2.45+(k<.45?3.0*(1-Math.pow(1-k/.45,2)):3.0-10.8*Math.pow(k-.45,2)*1.55);spin(o,mix(X0,IN,Math.min(k,1.2)),y,0,2.92*ss(.10,.86,k),1.15);if(t>WET+.12)o.hide=true}
 else if(t<OFF){const up=ss(CREST-.28,CREST+.02,t);o.x=w.x-.35;o.z=.25;o.yaw=.72;o.hop=mix(-4.5,w.h*.985-.10+.05*s(t*11),up);o.lean=-.07*s(t*5);o.chest[2]+=.10*s(t*7);o.armR[2]-=.14*s(t*7);o.armL[2]-=.14*s(t*7)}
 else if(t<LAND){const k=(t-OFF)/(LAND-OFF),x0=wave(OFF).x;spin(o,mix(x0,0,ss(0,1,k)),mix(H+2.35,2.35,k)+7.6*k*(1-k),mix(.15,.5,k),2*PI*ss(.10,.93,k),mix(.72,0,ss(0,.5,k)));o.lean=0}
 else if(t<BACK){const e=Math.exp(-(t-LAND)*13)*c((t-LAND)*24);o.sc=[1+.14*e,1-.14*e,1+.14*e];o.z=.5;if(t>LAND+.35){o.armR[0]+=.10*s(t*9);o.head[1]+=.05*s(t*4)}}
 else o.z=.5*(1-ss(BACK,4.4,t)),o.hop=.55*s(PI*cl((t-BACK)/.36));
 return o}
export function ballAt(t,hit,r,m){const w=wave(t),sole=V(0,-.62,.22).applyMatrix4(m),p0=V(.35,r,1.0),sc=ss(.04,.24,t);if(t<.04)return null;const lip=V(w.x+1.25,Math.max(r,w.h*.80+r*.85),.62);
 if(t<CREST-.2){const k=ss(WET+.06,CREST-.2,t);const p=p0.clone().lerp(lip,k);p.y+=1.3*s(PI*k);return{p,scale:sc,spin:-6*k}}
 if(t<OFF)return{p:lip,scale:1,spin:-t*9};if(t<LAND+.34){const k=(t-OFF)/(LAND+.34-OFF),p=V(wave(OFF).x+1.25,0,.62).lerp(V(sole.x,0,sole.z),ss(0,1,k)*.9999);p.y=mix(H*.80+r*1.85,r,k)+8.2*k*(1-k);return{p,scale:1,spin:-t*9}}
 if(t<BACK)return{p:V(sole.x,r,sole.z),scale:1,spin:-(LAND+.34)*9};return{p:V(.0,r+.0,1.75),scale:1-ss(BACK,BACK+.3,t)+.001,spin:0}}
export function prepare(){return V(RX,0,0)}
const NU=64,NV=52;
export function make(S,Rr,B,C,BR,X){const G=new T.Group();G.visible=false;S.add(G);let g=null;const v=V(0,0,0),o=new T.Object3D(),time={value:0};
  X.onload(async()=>{await lighten(X.PARTS);g=rival(S,X)});
  const geo=new T.PlaneGeometry(1,1,NU,NV),pos=geo.attributes.position,FA=new T.BufferAttribute(new Float32Array(pos.count),1);geo.setAttribute('aF',FA);const wm=new T.MeshStandardMaterial({color:0xffffff,roughness:.12,metalness:0,side:2,emissive:0x0a5cc0,emissiveIntensity:.35});
  wm.onBeforeCompile=q=>{q.uniforms.uT=time;q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nattribute float aF;varying float vF;varying vec2 vQ;varying vec3 vW;').replace('#include <begin_vertex>','#include <begin_vertex>\nvF=aF;vQ=uv;vW=position;');
   q.fragmentShader=q.fragmentShader.replace('#include <common>',`#include <common>\nvarying float vF;varying vec2 vQ;varying vec3 vW;uniform float uT;float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}`)
   .replace('#include <color_fragment>',`float st=n2(vec2(vW.z*2.6+.6*n2(vQ*6.),vQ.x*9.-uT*3.))*.6+n2(vec2(vW.z*6.,vQ.x*18.-uT*5.))*.4;float hy=clamp(vW.y/2.6,0.,1.);vec3 wc=mix(vec3(.0,.13,.55),vec3(.0,.42,.92),hy);wc=mix(wc,vec3(.10,.72,1.),smoothstep(.45,.80,st)*(.35+.65*hy));float ed=1.-smoothstep(0.,.05,abs(st-.55));wc+=vec3(.10,.30,.34)*ed*.6;float fm=smoothstep(.42,.58,vF+.55*(n2(vec2(vW.z*4.2,vQ.x*16.-uT*2.))-.5)+.35*(n2(vec2(vW.z*11.,vQ.x*42.))-.5));wc=mix(wc,vec3(.90,.97,1.),fm);diffuseColor.rgb=wc;`)
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance=diffuseColor.rgb*(.22+.18*fm);')};
  const W=new T.Mesh(geo,wm);W.frustumCulled=false;W.castShadow=true;G.add(W);
  const prof=(P,u)=>{const f=u*(P.length-1),i=Math.min(P.length-2,Math.floor(f)),k=f-i,a=P[Math.max(0,i-1)],b=P[i],d=P[i+1],e=P[Math.min(P.length-1,i+2)],q=j=>.5*(2*b[j]+(d[j]-a[j])*k+(2*a[j]-5*b[j]+4*d[j]-e[j])*k*k+(3*b[j]-a[j]-3*d[j]+e[j])*k*k*k);return[q(0),q(1)]},TA=[],TB=[];for(let i=0;i<=NU;i++){TA.push(prof(FL,i/NU));TB.push(prof(NP_,i/NU))}
  // a flat sheet of water with a foamy rim: where he dives in, under the wave, and where it runs out
  const pool=()=>{const m=new T.Mesh(new T.PlaneGeometry(9,9).rotateX(-PI/2),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{uR:{value:0},uA:{value:0},uT:time},vertexShader:'varying vec2 vP;void main(){vP=position.xz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`uniform float uR,uA,uT;varying vec2 vP;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}void main(){float r=length(vP),q=n(vP*1.3+uT*.3)*.5+n(vP*3.1-uT*.4)*.25;float d=uR*(.72+.45*q)-r;if(d<0.||uA<.01)discard;float rp=.5+.5*sin(r*7.-uT*14.);vec3 col=mix(vec3(.02,.36,.85),vec3(.20,.78,1.),smoothstep(.45,.75,n(vP*2.4+uT*.7))*.8+.2*rp);float rim=1.-smoothstep(.04,.17,d);col=mix(col,vec3(.93,.98,1.),rim);col+=vec3(.25)*smoothstep(.80,.9,n(vP*5.+uT));gl_FragColor=vec4(col,uA*mix(.72,1.,rim));
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   }`}));m.position.y=.02;m.renderOrder=1;G.add(m);return m},A=pool(),D=pool();
  const drop=new T.SphereGeometry(1,14,10),ND=300,dm=new T.InstancedMesh(drop,new T.MeshStandardMaterial({color:0x2fb8ff,emissive:0x0a7ae0,emissiveIntensity:.45,roughness:.05}),ND),NF=150,fm=new T.InstancedMesh(new T.IcosahedronGeometry(1,2),new T.MeshStandardMaterial({color:0xf2faff,emissive:0x9fd8ff,emissiveIntensity:.28,roughness:.8}),NF);dm.frustumCulled=fm.frustumCulled=false;G.add(dm,fm);
  const lamp=new T.PointLight(0x48c8ff,0,15,1.3);G.add(lamp);let was=false;const bg=S.background.clone(),deep=new T.Color(0x04206a);
  const zw=2.15,env=z=>Math.pow(Math.max(0,1-Math.pow(Math.abs(z)/zw,2.4)),.75);
  // splashes: time, x, z, strength, width of the crown
  const EV=[[WET-.03,IN,0,1.35,.55],[CREST-.2,IN-.2,.3,.8,.9],[HIT,RX,.2,1.35,.6],[OFF+.38,3.0,.2,1.0,1.1],[LAND,0,.5,.75,.7]];
  return t=>{const on=t<DUR+.15;G.visible=on;light(X.PARTS,on);if(!on){if(was){S.background.copy(bg);S.fog.color.copy(bg);was=false;if(g)g.root.visible=false}return}was=true;time.value=t;const md=ss(.3,.9,t)*(1-ss(4.1,4.8,t));S.background.copy(bg).lerp(deep,md);S.fog.color.copy(S.background);
    const w=wave(t);W.visible=w.h>.03;
    if(W.visible){const cu=w.curl;for(let j=0;j<=NV;j++){const z=(j/NV*2-1)*zw,e=env(z),hz=w.h*e*(1+.035*s(z*5+t*9)),lag=-.55*Math.pow(Math.abs(z)/zw,2)*1.2;for(let i=0;i<=NU;i++){const a=TA[i],b=TB[i],k=cu*ss(.15,.75,e),px=mix(a[0],b[0],k),py=mix(a[1],b[1],k),n=j*(NU+1)+i,sc=.45+.55*w.h/H,rp=.045*s(z*7.+i*.55-t*13)*e;pos.setXYZ(n,w.x+lag+px*sc*(px>0?1.45*(.35+.65*e):1.),Math.max(.012,py*hz+rp*py),z*(1+.06*py));const u=i/NU,lp=Math.exp(-Math.pow((u-.50)/.085,2)),toe=ss(.86,.99,u),ed=1-ss(.02,.42,e);FA.setX(n,Math.max(lp*(.55+.45*k),toe*.62,ed*.42,.30*ss(.20,.0,u)))}}pos.needsUpdate=true;FA.needsUpdate=true;geo.computeVertexNormals()}
    const pa=(m,x,z,r,a)=>{m.visible=a>.01;m.position.x=x;m.position.z=z;m.material.uniforms.uR.value=r;m.material.uniforms.uA.value=a};
    pa(A,IN,.1,2.3*out(WET-.04,WET+.5,t),ss(WET-.04,WET+.04,t)*(1-ss(1.7,2.3,t)));pa(D,mix(2.1,1.2,ss(OFF+.3,3.3,t)),.3,3.3*out(OFF+.18,OFF+.95,t),ss(OFF+.18,OFF+.32,t)*(1-ss(3.45,4.15,t)));
    if(g){const vis=t>.08&&t<3.2;g.root.visible=vis;if(vis){const e={armR:[.05,0,.05],armL:[.05,0,-.05],foreR:[-.5,0,0],foreL:[-.5,0,0],head:[0,-.2,0],chest:[.04,0,0],legR:[0,0,-.08],legL:[0,0,.08]};const f=ss(1.25,1.5,t),k=cl((t-HIT)/1.0),q=s(t*40);e.head=[-.25*f,-.2-.35*f,0];e.armR=[.05-1.5*f,0,.05-.35*f];e.armL=[.05-1.5*f,0,-.05+.35*f];e.hips=[-.12*f,0,0];e.yaw=-.75;let sc=ss(.08,.28,t);
      if(k>0){e.armR=[-2.4,0,-.6-.3*q];e.armL=[-2.4,0,.6-.3*q];e.legR=[-.6-.4*q,0,-.3];e.legL=[-.6+.4*q,0,.3];e.shinR=[.6,0,0];e.shinL=[.6,0,0];sc=1-ss(.86,1,k)}
      g.set(e,RX-3.6*k,-.3-1.9*ss(0,.3,k),[sc+1e-3,sc+1e-3,sc+1e-3]);if(k>0){g.root.position.y=17*k*(1-k)+.2;g.root.rotation.z=5.2*k}g.root.updateMatrixWorld(true)}}
    let n=0;const add=(M,x,y,z,r,l=1,d=null)=>{o.position.set(x,y,z);if(d)o.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());else o.quaternion.identity();o.scale.set(r+1e-5,r*l+1e-5,r+1e-5);o.updateMatrix();M.setMatrixAt(n++,o.matrix)};
    for(let i=0;i<ND;i++){if(i<235){const[e,x,z,k,wd]=EV[i%5],a=t-e-.05*rnd(i,1),L_=.95;if(a>0&&a<L_){const an=2*PI*rnd(i,2),q=(.8+2.4*rnd(i,3))*k,vy=(4.5+6.5*rnd(i,4))*k,y=.05+vy*a-9.5*a*a,r=(.05+.13*rnd(i,5)*rnd(i,6))*(1-ss(.7,.95,a))*(y>0?1:0);v.set(c(an)*q,vy-19*a,s(an)*q);add(dm,x+c(an)*(wd+q*a),y,z+s(an)*(wd+q*a),r,1+.10*Math.min(9,v.length()),v.clone())}else add(dm,0,-9,0,0)}
      else{const u=(t*1.6+rnd(i,7))%1,f=Math.floor(t*1.6+rnd(i,7));if(w.h>.6){const z=(rnd(i,f)*2-1)*1.4,x=w.x+.4+1.6*u*rnd(i,f+1),y=w.h*env(z)*.98+1.5*u*rnd(i,f+2)-2.2*u*u;add(dm,x,y,z,(.04+.07*rnd(i,f+3))*(1-u),1.4)}else add(dm,0,-9,0,0)}}dm.instanceMatrix.needsUpdate=true;
    n=0;for(let i=0;i<NF;i++){const z=((i+.5)/NF*2-1)*1.7,e=env(z),k=w.h*e,hh=w.curl*ss(.15,.75,e),j=29+Math.floor(9*rnd(i,1)),a=TA[j],b=TB[j],px=mix(a[0],b[0],hh),py=mix(a[1],b[1],hh),sc=.45+.55*w.h/H;if(k>.35)add(fm,w.x-.66*Math.pow(Math.abs(z)/zw,2)+px*sc*(px>0?1.45*(.35+.65*e):1),py*k+.04+.04*s(t*14+i),z*(1+.06*py),(.07+.15*rnd(i,2))*(.6+.4*s(t*9+i*2.1))*Math.min(1,k));else add(fm,0,-9,0,0)}fm.instanceMatrix.needsUpdate=true;
    const bst=EV.reduce((m,[e])=>Math.max(m,t>e?Math.exp(-(t-e)*5):0),0);lamp.position.set(t<OFF?w.x:0,3.2,3.);lamp.intensity=(10*ss(WET,WET+.4,t)*(1-ss(3.,3.6,t))+11*bst)}}
// sound: a spring, a deep plunge, the roll and roar of a wave, a slap, the break, drops running off
export function sound(){const{noise,tone}=synth(.8,7200);tone(JUMPA-.05,.22,170,420,.32,'triangle');noise(JUMPA+.02,.42,500,1900,1.1,.4,.5);const splash=(a,k)=>{noise(a,.10,3200,1200,.6,1.*k,.04);noise(a+.03,.75,1700,380,.5,.8*k,.06);tone(a,.30,190,44,.75*k)};splash(WET-.02,1);noise(WET+.1,1.65,110,300,.5,1.,.55);noise(WET+.2,1.6,700,2400,.7,.55,.7);tone(WET+.1,1.5,46,72,.42,'triangle');splash(HIT,.85);tone(HIT+.04,.30,520,980,.16,'triangle');noise(OFF+.18,1.1,2600,500,.5,1.,.12);tone(OFF+.2,.6,90,36,.55);noise(LAND,.14,260,70,.7,.9,.04);tone(LAND,.22,120,42,.65);splash(LAND+.01,.4);for(let i=0;i<16;i++){const a=3.3+1.1*rnd(i,1),f=700+1500*rnd(i,2);tone(a,.07,f,f*1.7,.09)}}
export const cam=t=>({k:ss(0,.35,t)*(1-ss(4.4,DUR,t)),az:-.16+.10*s((t-1.2)*.9),y:4.9+.6*ss(1.,1.6,t)*(1-ss(2.9,3.4,t)),d:21.4+2.9*ss(.9,1.4,t)*(1-ss(2.8,3.3,t))-2.0*ss(3.,3.4,t),tx:.35*ss(1.2,1.8,t)*(1-ss(2.6,3.1,t)),ty:2.6+1.15*ss(1.,1.5,t)*(1-ss(2.8,3.2,t)),tz:0});
