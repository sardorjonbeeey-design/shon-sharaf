// Thunder — Three Places. He crouches and charges, strikes three spots as a bolt and leaves an afterimage at the first two. All three swap places twice, like the cup trick; only the real one has a shadow and the ball. Then the false ones burst.
import * as T from 'three';
import {TIP} from './touch.js';
import {PI,cl,ss,out,rnd,timeline,synth} from './fx.js';
import {bolts,jag,aura,ghost,lighten,light} from './bolts.js';
const s=Math.sin,c=Math.cos,V=(x,y,z)=>new T.Vector3(x,y,z);
export const DUR=4.75,HIT=1.45,FREEZE=0;
const SPOT=[[-2.1,-.8],[2.1,-.8],[0,.8],[0,0]],GO=.09,JUMP=[[.56,0],[.98,1],[1.36,2],[2.15,0],[2.64,1],[3.82,3]],BURST=3.14,START=3;
const NEXT=[[],[],[],[1,2],[2,0]];                                    // where the two false ones go at each swap
const G2=[-1,1,1],flipP=o=>{const q={};for(const k in o){const m=k.endsWith('R')?k.slice(0,-1)+'L':k.endsWith('L')?k.slice(0,-1)+'R':k;q[m]=o[k].map((v,i)=>i?-v:v)}return q};
const P={rest:{armR:[.05,0,.12],armL:[.05,0,-.12],foreR:[-.35,0,.1],foreL:[-.35,0,-.1]},
 crouch:{hips:[.42,0,0],chest:[.50,0,0],head:[-.72,0,0],legR:[-1.30,0,-.26],shinR:[1.62,0,0],bootR:[-.68,0,0],legL:[-1.02,0,.26],shinL:[1.55,0,0],bootL:[-.88,0,0],armR:[.85,0,-.70],foreR:[-.85,0,0],armL:[.85,0,.70],foreL:[-.85,0,0]},
 skidA:{hips:[.22,.25,-.16],chest:[.30,.20,-.12],head:[-.40,-.35,.16],legR:[-.35,0,-.78],shinR:[.12,0,0],bootR:[.10,0,.55],legL:[-1.15,0,.40],shinL:[1.60,0,0],bootL:[-.55,0,-.15],armR:[-.35,0,-1.55],foreR:[-.35,0,0],armL:[-.15,0,.55],foreL:[-.25,0,0]},
 ready:{hips:[-.04,.08,-.05],chest:[.02,.10,.03],head:[.04,-.14,.02],armR:[.10,0,-.72],foreR:[-.95,0,.2],armL:[.10,0,.72],foreL:[-.95,0,-.2],legL:[.02,.12,.12],shinL:[.05,0,0],bootL:[-.03,0,-.08]},
 point:{hips:[.02,.12,-.05],chest:[.14,.22,.03],head:[-.06,-.30,.10],armR:[-1.42,0,-.14],foreR:[-.12,0,0],armL:[.42,0,.78],foreL:[-1.55,0,-.55],legL:[-.04,.12,.14],shinL:[.05,0,0],bootL:[-.03,0,-.08]}};
P.skidB=flipP(P.skidA);P.stand={...P.ready,legR:[-.10,-.12,-.16],shinR:[.12,0,0],bootR:[-.02,0,.06]};
// a lumpy little storm cloud
const PUFF=()=>{const g=new T.IcosahedronGeometry(1,5),P=g.attributes.position,v=new T.Vector3(),K=[...Array(13)].map((_,i)=>{const y=1-2*(i+.5)/13,a=i*2.4,r=Math.sqrt(1-y*y);return V(c(a)*r,y,s(a)*r)});for(let i=0;i<P.count;i++){v.fromBufferAttribute(P,i).normalize();let m=-1;for(const k of K)m=Math.max(m,k.dot(v));v.multiplyScalar(.62+.42*Math.sqrt(Math.max(0,1-Math.pow((1-m)/.24,2)))+.0);P.setXYZ(i,v.x,v.y,v.z)}g.computeVertexNormals();return g};
let at=null,ghA=null,ghB=null;
// the raised leg comes from his pose picture, where the sole was fitted onto the ball
export function use(o){for(const k of['legR','shinR','bootR'])P.ready[k]=P.point[k]=o[k];
 at=timeline(P,[[0,'rest'],[.38,'crouch',ss],[.60,'crouch',ss],[.64,'skidA',ss],[1.02,'skidA',ss],[1.06,'skidB',ss],[1.40,'skidB',ss],[1.44,'crouch',ss],[1.54,'crouch',ss],[1.86,'ready',ss],[3.12,'ready',ss],[3.34,'point',out],[3.86,'point',ss],[3.90,'crouch',ss],[4.02,'crouch',ss],[4.5,'rest',ss],[DUR,'rest',ss]]);
 ghA=timeline(P,[[0,'skidA'],[1.52,'skidA',ss],[1.86,'stand',ss],[9,'stand',ss]]);ghB=timeline(P,[[0,'skidB'],[1.52,'skidB',ss],[1.86,'stand',ss],[9,'stand',ss]])}
const slide=t=>[[JUMP[0][0]+GO,-1],[JUMP[1][0]+GO,1]].reduce((a,[u,d])=>t>u&&t<u+.36?d*.42*(out(u,u+.34,t)-1):a,0);
const slot=t=>{let q=START;for(const[u,p]of JUMP)if(t>=u+GO*.5)q=p;return q};
// stretched into a line when he leaves, wide when he lands
const body=(t,from=0,to=9)=>{let z=[1,1,1],on=true;for(const[u]of JUMP){if(u<from||u>to)continue;const a=t-u;if(a>=0&&a<GO){on=a<.030;const k=a/.03;z=[1-.8*k,1+.35*k,1-.8*k]}else if(a>=GO&&a<GO+.20){const k=(a-GO)/.20,e=Math.exp(-4*k)*c(k*9);z=[1+.38*e,1-.30*e,1+.38*e]}}return{z,on}};
const live=(o,t)=>{if(t>1.7&&t<3.8){const b=.03*s(t*7);o.chest[0]+=b;o.head[0]-=b;o.head[1]+=.10*s(t*3.4)}if(t>.38&&t<.60)o.chest[1]+=.03*s(t*95);return o};
export function pose(t){const o=live(at(t),t),p=SPOT[slot(t)],b=body(t);o.x=p[0]+slide(t);o.z=p[1];o.yaw=-p[0]*.10;o.hop=0;o.sc=b.z;o.hide=!b.on;return o}
export function ballAt(t,hit,r,m){const p=V(...TIP).applyMatrix4(m),k=ss(1.62,1.86,t)*(t<3.86?1:0),q=V(0,-.62,.22).applyMatrix4(m),b=body(t);if(!b.on||t<.02)return null;p.z+=r*.86;p.lerp(q,k);p.y=r;return{p,scale:Math.min(1,.2+b.z[1])*ss(.02,.2,t)*(1-ss(4.35,4.7,t)),spin:-t*1.5*(1-k),heat:.5+.5*ss(.1,.55,t)}}
export function prepare(){return V(SPOT[2][0],0,SPOT[2][1])}
export function make(S,Rr,B,C,BR,X){const G=new T.Group();G.visible=false;S.add(G);const Z=bolts(G,C,1500);let g=null;const o=new T.Object3D(),v=V(0,0,0);
  X.onload(async()=>{await lighten(X.PARTS);g=[ghost(S,X),ghost(S,X)]});
  // star-shaped scorch where the bolt lands
  const mk=()=>{const m=new T.Mesh(new T.PlaneGeometry(4.6,4.6).rotateX(-PI/2),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{uA:{value:0},uR:{value:0},uS:{value:0}},vertexShader:'varying vec2 vP;void main(){vP=position.xz/2.3;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`uniform float uA,uR,uS;varying vec2 vP;float h(float n){return fract(sin(n*127.1+uS*31.7)*43758.5);}void main(){float r=length(vP),a=atan(vP.y,vP.x)/6.28318+.5;float e=0.,g=0.;for(int i=0;i<11;i++){float f=float(i),a0=(f+.7*h(f))/11.,L=(.45+.55*h(f+20.))*uR,k=floor(r*9.),q=fract(r*9.);float w0=(h(f*7.+k)-.5)*.055,w1=(h(f*7.+k+1.)-.5)*.055,d=a-a0-mix(w0,w1,q);d=abs(d-floor(d+.5))*6.283*max(r,.08);float t=step(r,L)*(1.-r/max(L,.01));e=max(e,smoothstep(.030*t+.004,.006*t,d)*t);g=max(g,exp(-d*16.)*t);}float b=smoothstep(.42*uR,.0,r);vec3 col=mix(vec3(.02,.01,.06),vec3(1.,.66,.02),clamp(e*1.6+g*.9,0.,1.)*uA);col=mix(col,vec3(1.2,1.05,.45),e*uA);float al=max(max(e,g*.55)*uA,b*.55*min(1.,uA*1.6));if(al<.01)discard;gl_FragColor=vec4(col,al);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   }`}));m.position.y=.018;m.renderOrder=1;G.add(m);return m},marks=JUMP.map(mk);
  // storm puffs left by a bursting afterimage, and splinters of light
  const NP=84,pm=new T.InstancedMesh(PUFF(),new T.MeshStandardMaterial({color:0x4a3aa0,emissive:0x20146a,emissiveIntensity:.5,roughness:1}),NP);pm.frustumCulled=false;G.add(pm);
  const NS=300,sm=new T.InstancedMesh(new T.OctahedronGeometry(1,0),new T.MeshBasicMaterial({color:0xffffff}),NS);sm.frustumCulled=false;for(let i=0;i<NS;i++)sm.setColorAt(i,[new T.Color(1.1,.80,.04),new T.Color(1.2,1.1,.5),new T.Color(1.,.60,.0)][i%3]);G.add(sm);
  const lamp=new T.PointLight(0xffd64a,0,14,1.3);G.add(lamp);const Ls=S.children.filter(l=>l.isLight).map(l=>[l,l.intensity]),bg=S.background.clone(),dark=new T.Color(0x070823),lit=new T.Color(0x3a35a0);let was=false;
  const mood=(k,f)=>{S.background.copy(bg).lerp(dark,k).lerp(lit,f);S.fog.color.copy(S.background);for(const[l,i]of Ls)l.intensity=i*(1-.50*k+.5*f)};
  return t=>{const on=t<DUR+.15;G.visible=on;light(X.PARTS,on);if(!on){if(was){mood(0,0);was=false;if(g)g.forEach(q=>q.root.visible=false)}return}was=true;
    const L=[],hits=[],f0=JUMP.map(([u])=>t-u-GO).filter(a=>a>=0).map(a=>Math.exp(-a*11)).reduce((a,b)=>Math.max(a,b),0);mood(ss(.08,.5,t)*(1-ss(3.9,4.6,t)),.55*f0*(.6+.4*s(t*90)));
    // who stands where
    const gp=[0,1];if(t>=JUMP[3][0]+GO*.5){gp[0]=NEXT[3][0];gp[1]=NEXT[3][1]}if(t>=JUMP[4][0]+GO*.5){gp[0]=NEXT[4][0];gp[1]=NEXT[4][1]}
    if(g)g.forEach((q,i)=>{const born=JUMP[i+1][0]+.02,bd=body(t,JUMP[3][0]-.1,JUMP[4][0]+.1),x=t>=born&&t<BURST;q.root.visible=x&&bd.on;if(!q.root.visible)return;const p=SPOT[gp[i]],w=ss(BURST-.10,BURST,t),e=live((i?ghB:ghA)(t),t),fl=.05*Math.exp(-(t-born)*7)*s(t*120);e.yaw=-p[0]*.10;q.set(e,p[0]+fl+w*.10*s(t*160),p[1],[bd.z[0]*(1+.14*w),bd.z[1]*(1+.06*w),bd.z[2]*(1+.14*w)])});
    // the way he travels: one thick bolt from place to place, and one that falls from the sky
    const ch=ss(.05,.55,t)*(1-ss(.56,.60,t));JUMP.forEach(([u,to],j)=>{const a=t-u;if(a<0||a>.62)return;const fr=j?JUMP[j-1][1]:START,A=SPOT[fr],E=SPOT[to],al=(1-ss(.22,.55,a))*(a<.12||rnd(Math.floor(t*36),j)>.18?1:.35),st=j+.1*Math.floor(a*22),grow=cl(a/.06);
      const p0=V(A[0],1.7,A[1]),p1=V(E[0],1.1,E[1]),way=(p,q,k,w)=>{const l=jag(p,q,8,.62,k),n=Math.max(2,Math.ceil(l.length*grow));L.push({p:l.slice(0,n),w,a:al,taper:.15});for(let b=0;b<4;b++){const z=l[1+b*2];if(!z||1+b*2>=n)continue;const dr=V((rnd(b,k)-.5)*2.4,(rnd(b,k+1)-.45)*2.4,(rnd(b,k+2)-.5)*1.2);L.push({p:jag(z,z.clone().add(dr),5,.2,k+b),w:w*.42,a:al*.9,taper:.75})}};
      way(p0,p1,st,.34);if(j===3||j===4){const q=NEXT[j],o0=j===3?[0,1]:NEXT[3];for(let i=0;i<2;i++)way(V(SPOT[o0[i]][0],1.6,SPOT[o0[i]][1]),V(SPOT[q[i]][0],1.2,SPOT[q[i]][1]),st+9*i+5,.26)}
      if(a>=GO*.6){const top=V(E[0]+(rnd(j,3)-.5)*2.2,14.5,E[1]-.6),l=jag(top,V(E[0],.05,E[1]-.12),16,1.6,st+40);L.push({p:l,w:.42*(1-.5*ss(.1,.5,a)),a:al,taper:0});for(let b=0;b<5;b++){const z=l[2+b*2],sg=b%2?1:-1;L.push({p:jag(z,z.clone().add(V(sg*(.7+1.1*rnd(b,j)),-1.1-.8*rnd(b,j+1),.1)),5,.2,st+b),w:.15,a:al*.9,taper:.8})}}});
    // charging: sparks climb from the ground to his fists
    if(ch>.02)for(let i=0;i<9;i++){const f=Math.floor(t*20+i*.4),a=2*PI*rnd(i,f),r=.9+1.5*rnd(i,f+1);if(rnd(i,f+2)>ch+.15)continue;v.set(0,-.36,0).applyMatrix4(B[i%2?'fistR':'fistL'].matrixWorld);L.push({p:jag(V(c(a)*r,.03,s(a)*r*.8),v.clone(),7,.20,f+i),w:.13,a:ch,taper:.4})}
    const o0=body(t);if(o0.on)L.push(...aura(B,t,(.9+1.2*ss(.1,.5,t)*(1-ss(3.9,4.5,t))),13));
    if(g)g.forEach((q,i)=>{if(q.root.visible)L.push(...aura(q.b,t+3.3*i+1,t<1.45?1.6:1.05,13))});
    // the false ones burst
    const w=t-BURST;if(w>=0&&w<.4)for(let i=0;i<2;i++){const p=SPOT[NEXT[4][i]];for(let k=0;k<7;k++){const a=k/7*2*PI+i,f=Math.floor(t*28)+k,e=V(p[0]+c(a)*1.9*out(0,.12,w),2.7+s(a)*2.3*out(0,.12,w),p[1]+.4*(rnd(k,f)-.5));L.push({p:jag(V(p[0],2.7,p[1]),e,6,.26,f+i*7),w:.17,a:1-ss(.14,.4,w),taper:.6})}}
    Z.draw(L);
    marks.forEach((m,j)=>{const a=t-JUMP[j][0]-GO,p=SPOT[JUMP[j][1]];m.visible=a>=0&&a<1.3;if(!m.visible)return;m.position.x=p[0];m.position.z=p[1];const U=m.material.uniforms;U.uR.value=out(0,.12,a);U.uA.value=(1-ss(.15,1.25,a))*(.8+.2*s(t*70));U.uS.value=j+1});
    for(let i=0;i<NP;i++){const w2=w-.02*rnd(i,1),p=SPOT[NEXT[4][i%2]];let k=0;if(w2>0&&w2<.95){const h=.5+4.6*rnd(i,2),a=2*PI*rnd(i,3),e=out(0,.6,w2)*(.15+1.*rnd(i,4));o.position.set(p[0]+c(a)*(.45+e),h+.9*w2,p[1]+s(a)*(.35+.5*e));k=(.16+.42*rnd(i,5)*rnd(i,6)+.08)*out(0,.10,w2)*(1-ss(.18,.85,w2))}else o.position.set(0,-9,0);o.rotation.set(i,i*2,0);o.scale.setScalar(k+1e-5);o.updateMatrix();pm.setMatrixAt(i,o.matrix)}pm.instanceMatrix.needsUpdate=true;
    for(let i=0;i<NS;i++){const j=i%8,ev=j<6?[JUMP[j][0]+GO,SPOT[JUMP[j][1]],.2]:[BURST,SPOT[NEXT[4][j-6]],2.7],a=t-ev[0]-.02*rnd(i,1);let k=0;if(a>0&&a<.8){const an=2*PI*rnd(i,2),q=(2+6*rnd(i,3)),e=(1-Math.exp(-4*a))/4,vy=(j<6?2.5+6*rnd(i,4):(rnd(i,4)-.4)*7);v.set(c(an)*q,vy-11*a,s(an)*q);o.position.set(ev[1][0]+c(an)*q*e*1.6,Math.max(.03,ev[2]+vy*a-5.5*a*a),ev[1][1]+s(an)*q*e*1.6);k=(.018+.030*rnd(i,5))*(1-ss(.35,.8,a));o.quaternion.setFromUnitVectors(V(0,1,0),v.normalize())}else o.position.set(0,-9,0);o.scale.set(k+1e-5,k*3.4+1e-5,k+1e-5);o.updateMatrix();sm.setMatrixAt(i,o.matrix)}sm.instanceMatrix.needsUpdate=true;
    const lp=SPOT[slot(t)];lamp.position.set(lp[0],2.6,lp[1]+2.2);lamp.intensity=70*f0+12*ch*(.6+.4*s(t*80))+(w>0?50*Math.exp(-w*9):0)}}
// sound: a rising buzz, a crack and a low roll for every strike, a double pop, thunder that dies away
export function sound(){const{noise,tone}=synth(.8,7000);tone(.05,.52,60,240,.16,'sawtooth');noise(.05,.52,900,5200,2.5,.35,.9);JUMP.forEach(([u],j)=>{const a=u+GO*.5,k=j===2?1:j===5?.6:.78;noise(a,.05,6500,2600,.7,1.3*k,.04);noise(a+.015,.24,2600,320,.6,.9*k,.05);tone(a+.02,.42,120,34,.75*k);noise(a+.05,.9,220,70,.5,.75*k,.10)});for(const d of[0,.07]){noise(BURST+d,.12,3800,700,.8,.8,.05);tone(BURST+d,.2,300,70,.35,'triangle')}noise(BURST+.1,1.5,150,55,.5,.8,.15);for(let i=0;i<34;i++)noise(1.5+1.6*rnd(i,1),.012+.02*rnd(i,2),3000+4500*rnd(i,3),2200,4,.25+.7*rnd(i,4),.05)}
export const cam=t=>({k:ss(0,.40,t)*(1-ss(4.05,DUR,t)),az:.10*s((t-1.4)*.7),y:3.7,d:20.4-1.0*ss(3.1,3.5,t)*(1-ss(3.7,4.,t)),tx:.35*ss(3.1,3.5,t)*(1-ss(3.7,4.,t)),ty:2.75,tz:0});
