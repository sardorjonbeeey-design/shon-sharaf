// studio_options.js: four backgrounds to choose from for the page of one hero (2026-12-26). window.BG = 0 stadium at night, 1 photo studio, 2 world of his element, 3 match poster. To try: copy over match/studio.js and build to another file
import {T,Z,S,R,C,tick} from '../models/arena/stage.js';
const c=()=>({value:new T.Color()}),rt=new T.WebGLRenderTarget(512,256,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
const U={a:c(),m:c(),d:c(),tick,o:{value:new T.Vector2(.3,.55)},asp:{value:1},bg:{value:0},el:{value:0},hor:{value:.3},st:{value:rt.texture},num:{value:null}};
const back=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:U,vertexShader:'varying vec2 q;void main(){q=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`varying vec2 q;uniform vec3 a,m,d;uniform vec2 o;uniform float tick,asp,bg,el,hor;uniform sampler2D st,num;
float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}vec2 h2(vec2 p){return vec2(h(p),h(p+17.7));}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float fb(vec2 p){float s=0.,k=.5;for(int i=0;i<5;i++){s+=k*n2(p);p=p*2.03+3.1;k*=.5;}return s;}
vec3 sg(vec3 x){return pow(max(x,0.),vec3(1./2.2));}
void main(){vec2 v=(q-o)*(asp>1.?vec2(asp,1.):vec2(1.,1./asp));float r=length(v)/(asp>1.?1.:1.25);vec3 c;float fl=q.y-hor;
 if(bg<.5){ // the real stadium, out of focus
  vec3 s=vec3(0.);float up=smoothstep(-.32,.05,fl),R=mix(.004,.026,up),l=mix(.6,2.6,up);for(int i=0;i<16;i++){float t=float(i)*2.399,k=sqrt((float(i)+.5)/16.);s+=textureLod(st,q+vec2(cos(t)/max(asp,.5),sin(t))*R*k,l).rgb;}
  c=sg(s/16.);float g=dot(c,vec3(.3,.6,.1));c=mix(c,mix(vec3(g),m*1.5*g+a*.18*g,.75),.42*up+.12);c*=mix(.95,.62,up);c+=m*.30*exp(-r*r*7.)*up;c*=1.-.45*smoothstep(.45,1.2,r);}
 else if(bg<1.5){ // photo studio: one soft lamp behind, a dark shiny floor
  vec3 k=mix(d*.30,vec3(.012,.018,.045),.55);c=k+m*.62*exp(-r*r*5.5)+a*.20*exp(-r*r*22.);float cone=smoothstep(.34,.0,abs(v.x+.10*(v.y-.5))-.10*(1.-v.y))*smoothstep(-.4,.7,v.y);c+=a*.07*cone;
  if(fl<0.){float z=-fl;vec2 w=vec2(v.x,z);c=k*.9+m*.40*exp(-(w.x*w.x*5.+z*z*26.))+a*.20*exp(-(w.x*w.x*14.+z*z*120.));}c+=a*.10*exp(-abs(fl)*90.)*exp(-v.x*v.x*4.);c*=1.-.35*smoothstep(.5,1.3,r);}
 else if(bg<2.5){ // the world of his element, dark and deep
  vec3 k=d*.55;if(el<.5){vec2 p=v*3.2+vec2(3.,1.);p.x+=p.y*.35;vec2 i=floor(p);float b1=9.,b2=9.,id=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(x,y),e=g+h2(i+g)-fract(p);float D=dot(e*vec2(1.5,.8),e*vec2(1.5,.8));if(D<b1){b2=b1;b1=D;id=h(i+g);}else if(D<b2)b2=D;}
    float ed=smoothstep(.10,.0,sqrt(b2)-sqrt(b1));float lit=.35+.65*id;c=mix(k,m,lit*.75*exp(-r*1.3))+a*(.16*ed+.22*pow(id,5.))*exp(-r*1.5)+a*.35*exp(-r*r*9.);float sh=smoothstep(.02,.0,abs(fract(id*7.+tick*.05)-.5)-.0);c+=a*.10*sh*exp(-r*2.);}
  else{vec2 p=v*2.2;p.y-=tick*.22;float w=fb(p*1.3+vec2(0.,fb(p*1.8-tick*.10)*1.6)),f=smoothstep(.30,.95,w*1.55-.38*(v.y+.45));c=mix(k*.5,m*.85,f)+a*.75*smoothstep(.62,1.05,f*w*1.9)*exp(-r*.9);c=mix(c,m*.35+c*.7,.25);c+=m*.35*exp(-r*r*6.);}
  c=mix(c,c*.35+d*.12,smoothstep(.05,-.22,fl));}
 else{ // match poster: slabs and the number of the shirt
  c=mix(d*1.05,m*.92,smoothstep(-.7,.6,v.y+v.x*.3));float s=v.x*.94-v.y*.34;c=mix(c,m*1.12,smoothstep(.004,.0,abs(s)-.40));c=mix(c,mix(m,a,.30),smoothstep(.004,.0,abs(s+.03)-.27));c+=vec3(1.)*.06*smoothstep(.003,.0,abs(abs(s+.03)-.31)-.006);
  vec2 dt=fract((v*mat2(.94,.34,-.34,.94))*46.)-.5;c-=.05*smoothstep(.05,-.05,length(dt)-.34*smoothstep(.15,-.55,v.y));vec2 u=(v-vec2(.0,.03))/vec2(1.02,1.02)+.5;if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.)c=mix(c,vec3(1.),texture2D(num,u).a*.20);c*=1.-.25*smoothstep(.5,1.2,r);if(fl<0.)c*=mix(1.,.55,smoothstep(0.,-.16,fl));}
 if(bg<2.5)for(int i=0;i<2;i++){float s=float(i)*4.+8.;vec2 p=vec2(v.x*s,v.y*s-tick*(.18+.12*float(i)));vec2 f=floor(p);float n=h(f);vec2 w=fract(p)-vec2(.3+.4*h(f+3.1),.3+.4*h(f+7.7));c+=a*step(.86,n)*smoothstep(.07*n,.0,length(w))*.35*smoothstep(1.,.1,r);}
 c+=(h(gl_FragCoord.xy)-.5)*.012;gl_FragColor=vec4(c,1.);}`}));back.frustumCulled=false;back.renderOrder=-20;
const sha=new T.Mesh(new T.CircleGeometry(.9,40),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:U,vertexShader:'varying vec2 e;void main(){e=position.xy/.9;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 e;uniform vec3 a;uniform float bg;void main(){float r=length(e);float k=.62*pow(max(0.,1.-r),1.5);float g=bg>.5&&bg<2.5?.75*smoothstep(.05,.0,abs(r-.86)-.012):0.;gl_FragColor=vec4(a*g,max(k,g));}'}));sha.position.z=.012;
const box=new T.Group();box.add(sha);box.visible=back.visible=false;let hid=null,shot=0,all=null;const NUM={ice:10,fire:7};
export function open(k,col,x,keep){U.bg.value=window.BG||0;U.el.value=k==='fire'?1:0;box.position.set(x,0,0);['a','m','d'].forEach((n,i)=>U[n].value.set(col[i]).convertLinearToSRGB());{const e=document.createElement('canvas');e.width=e.height=512;const g=e.getContext('2d');g.font='italic 900 400px R';g.textAlign='center';g.textBaseline='middle';g.fillStyle='#fff';g.fillText(NUM[k]||'',245,270);U.num.value=new T.CanvasTexture(e)}
  shot=0;if(hid)return;if(!box.parent){Z.add(box);S.add(back)}hid=[];for(const o of[...S.children,...Z.children])if(o!==Z&&o!==box&&o!==back&&!o.isLight&&o.visible&&!keep.has(o)&&!(o.isPoints&&o.renderOrder===6)){hid.push(o);o.visible=false}box.visible=back.visible=true}
export function close(){if(!hid)return;for(const o of hid)o.visible=true;hid=null;box.visible=back.visible=false}
const v3=new T.Vector3();export const aim=(x,y,asp)=>{U.o.value.set(x,y);U.asp.value=asp;C.getWorldDirection(v3);const f=v3.clone();f.y=0;f.normalize().multiplyScalar(400).add(C.position);f.y=0;U.hor.value=f.project(C).y*.5+.5;
  if(U.bg.value<.5&&hid&&shot++===40){const V=Z.children.filter(o=>!hid.includes(o)&&o.visible);V.forEach(o=>o.visible=false);hid.forEach(o=>o.visible=true);box.visible=back.visible=false;R.setRenderTarget(rt);R.clear();R.render(S,C);R.setRenderTarget(null);hid.forEach(o=>o.visible=false);V.forEach(o=>o.visible=true);box.visible=back.visible=true}};
