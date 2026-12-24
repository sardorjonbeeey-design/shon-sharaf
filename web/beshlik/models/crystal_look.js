// Detailed ice: fracture planes and cells INSIDE the body (they shift as you turn it), glints, milky veils, bright cut edges. Works on skinned parts and on instanced crystals.
import * as T from 'three';
import {grade} from './grade.js';
export function iceEnv(R){const S=new T.Scene();S.add(new T.Mesh(new T.SphereGeometry(20,32,16),new T.MeshBasicMaterial({color:0x04113a,side:T.BackSide})));
  const q=(c,k,w,h,x,y,z)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(k),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);S.add(m)};
  q(0xffffff,9,5,9,-9,7,6);q(0xbfe8ff,6,2,12,9,3,5);q(0xffffff,7,8,3,0,12,-2);q(0x66c4ff,5,3,10,-8,1,-8);q(0xa9b8ff,4,6,2,7,8,-8);q(0x2f8dff,2,18,3,0,-9,0);q(0xffffff,8,1,7,3,2,11);
  const p=new T.PMREMGenerator(R),t=p.fromScene(S,.012).texture;p.dispose();return t}
export const GLSL=`
vec3 cH(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
float cN(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec2 e=vec2(0,1);return mix(mix(mix(cH(i).x,cH(i+e.yxx).x,f.x),mix(cH(i+e.xyx).x,cH(i+e.yyx).x,f.x),f.y),mix(mix(cH(i+e.xxy).x,cH(i+e.yxy).x,f.x),mix(cH(i+e.xyy).x,cH(i+e.yyy).x,f.x),f.y),f.z);}
// nearest crystal grain: x = distance to the wall between two grains, yzw = random of the grain
vec4 cV(vec3 p){vec3 b=floor(p-.5);float a=9.,c=9.;vec3 id=vec3(0.);for(int i=0;i<8;i++){vec3 g=b+vec3(float(i&1),float((i>>1)&1),float((i>>2)&1)),h=cH(g),r=g+.15+.7*h-p;float d=dot(r,r);if(d<a){c=a;a=d;id=cH(g+17.);}else c=min(c,d);}return vec4(sqrt(c)-sqrt(a),id);}
`;
// opt.s = grains per unit, opt.edge = geometry carries exact distances to its cut edges (attribute ed), opt.k = strength on painted skin
export function dress(m,o={}){const s=(o.s||2.2).toFixed(2),k=(o.k??1).toFixed(2);m.onBeforeCompile=q=>{(o.uniforms||(()=>{}))(q);
  q.vertexShader=q.vertexShader.replace('#include <common>',`#include <common>\nvarying vec3 vO;${o.edge?'attribute vec3 ed;varying vec3 vD;varying float vH,vW;':''}`).replace('#include <begin_vertex>',`#include <begin_vertex>\n${o.edge?'vD=ed*vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz));vH=position.y;vW=length(instanceMatrix[0].xyz);vO=mat3(instanceMatrix)*position+instanceMatrix[3].xyz*3.7;':'vO=position;'}`);if(o.vertex)q.vertexShader=o.vertex(q.vertexShader);
  q.fragmentShader=q.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 vO;${o.edge?'varying vec3 vD;varying float vH,vW;':''}${GLSL}`).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
  {vec3 P=-vViewPosition,px=dFdx(P),py=dFdy(P),ox=dFdx(vO),oy=dFdy(vO),V=normalize(vViewPosition),n0=normalize(cross(px,py)),r=refract(-V,n0,1./1.31);
   // the refracted view ray, carried over into the space the crystal is drawn in
   vec3 rt=r-dot(r,n0)*n0;float A=dot(px,px),Bq=dot(px,py),C=dot(py,py),E=dot(rt,px),F=dot(rt,py),D=max(A*C-Bq*Bq,1e-12);vec3 no=normalize(cross(ox,oy)+1e-9);vec3 d=((E*C-F*Bq)*ox+(F*A-E*Bq)*oy)/D+dot(r,n0)*no;
   float fr=pow(1.-clamp(dot(n0,V),0.,1.),3.),K=${k};
   vec4 a=cV(vO*${s}+d*.16),b=cV(vO*${s}*1.7+d*.75+5.);float fw=fwidth(a.x)+.012;
   float w1=1.-smoothstep(0.,fw+.030,a.x),w2=1.-smoothstep(0.,.06,b.x);
   vec3 ld=normalize(d+vec3(.001));float g1=pow(clamp(dot(normalize(a.yzw*2.-1.),ld)*.5+.5,0.,1.),14.),g2=pow(clamp(dot(normalize(b.yzw*2.-1.),ld)*.5+.5,0.,1.),24.);
   float veil=smoothstep(.52,.80,cN(vO*1.6+d*.5)*.65+cN(vO*6.+d*.6)*.35),sc=smoothstep(.93,1.,cN(vec3(dot(vO,vec3(23.,3.,9.)),dot(vO,vec3(1.,2.,-1.)),3.)));
   vec3 c=diffuseColor.rgb;c*=mix(1.,.62+.62*a.y,K);c*=mix(1.,.80+.34*b.z,K);
   c=mix(c,vec3(.55,.83,1.),K*(.38*w1+.22*w2*(1.-w1)));c=mix(c,vec3(.66,.88,1.),K*veil*.34);c+=K*sc*vec3(.05,.08,.10);
   ${o.edge?`c=mix(c*vec3(.30,.72,.95),c*vec3(1.15,1.12,1.02),smoothstep(0.,1.,vH));float e=min(vD.x,min(vD.y,vD.z)),ew=fwidth(e);float q0=clamp(vW*4.,.15,1.),ln=(1.-smoothstep(.003*q0,.008*q0+ew,e))*mix(.35,1.,q0),bev=1.-smoothstep(.0,.30*vW,e);
   float base=1.-smoothstep(-.05,.42,vH+.16*cN(vO*7.));float st=.5+.5*sin(vH*90.+6.*cN(vO*4.));c*=.93+.07*st;c=mix(c,vec3(.70,.88,1.),base*.62);c=mix(c,vec3(.86,.97,1.),bev*.22);c=mix(c,vec3(.80,.96,1.),ln*.8);totalEmissiveRadiance+=ln*vec3(.06,.16,.24);`:''}
   diffuseColor.rgb=c;vec3 rb=.6+.4*cos(6.283*(a.w+vec3(0.,.33,.67)+2.*fr));
   totalEmissiveRadiance+=K*(g1*vec3(.22,.46,.70)*.55+g2*mix(vec3(.8,.95,1.),rb,.45)*.55+fr*vec3(.10,.30,.60)*.8);
   ${o.glow?`{vec3 nn=normalize(vNormal);float rim=pow(1.-clamp(dot(nn,V),0.,1.),2.4),core=clamp(dot(nn,V),0.,1.);totalEmissiveRadiance+=${o.glow.toFixed(2)}*(rim*vec3(.26,.62,1.)*.95+pow(diffuseColor.rgb,vec3(1.25,1.08,.9))*vec3(.62,.98,1.45)*(.40+.22*core));diffuseColor.rgb*=vec3(.80,.97,1.08);diffuseColor.rgb*=1.-.34*${o.glow.toFixed(2)};}`:''} // light carried inside the ice: soft core, bright edge
   roughnessFactor=mix(roughnessFactor,.55,${o.edge?'max(base*.8,veil*.3)':'veil*.35'});}`);if(o.fragment)q.fragmentShader=o.fragment(q.fragmentShader);if(o.glow)grade(q,'ice')};
  m.customProgramCacheKey=()=>'ice'+s+k+(o.edge?1:0)+'g'+(o.glow||0)+(o.key||'');return m}
// a natural six-sided crystal: uneven faces, uneven shoulders, an off-centre point; ed = distance to the left, right and shoulder edge
export function crystalGeo(seed){const rn=n=>{const x=Math.sin(seed*91.7+n*47.3)*43758.5;return x-Math.floor(x)},P=[],E=[],N=6,ring=[...Array(N)].map((_,i)=>{const a=(i+.55*(rn(i)-.5))/N*Math.PI*2,r=.86+.26*rn(i+9);return{x:Math.cos(a)*r,z:Math.sin(a)*r,y:.60+.20*rn(i+20)}}),ap=[.26*(rn(40)-.5),1,.26*(rn(41)-.5)];
  const tri=(a,b,c,ea,eb,ec)=>{P.push(...a,...b,...c);E.push(...ea,...eb,...ec)};
  for(let i=0;i<N;i++){const a=ring[i],b=ring[(i+1)%N],w=Math.hypot(a.x-b.x,a.z-b.z),t=.80,A0=[a.x,0,a.z],B0=[b.x,0,b.z],A1=[a.x*t,a.y,a.z*t],B1=[b.x*t,b.y,b.z*t];
    tri(A0,A1,B1,[0,w,a.y],[0,w*t,0],[w*t,0,0]);tri(A0,B1,B0,[0,w,a.y],[w*t,0,0],[w,0,b.y]);tri(A1,ap,B1,[0,w*t,0],[0,0,.3],[w*t,0,0])}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('ed',new T.Float32BufferAttribute(E,3));g.computeVertexNormals();return g}
