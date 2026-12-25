// Soft light around a hero, like in the pictures: his outline is blurred at two sizes and laid just BEHIND him, so it never washes out his face. Element parts glow fully, the kit a little.
import * as T from 'three';
// light colour of each hero (linear)
export const HUE={ice:[.05,.30,1.],fire:[1.,.17,.004],lightning:[.55,.27,.015],shadow:[.26,.03,1.],water:[.01,.36,1.],wind:[.03,.62,.40],sand:[.85,.36,.05],tree:[.16,.55,.05],stone:[.10,.25,.9],iron:[.08,.25,1.]};
const QV='varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}';
export const MIST={lightning:[.16,.07,.55]};
export function halo(R,S,C,color,parts,at,mist=color){
  const rt=()=>new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType}),A=rt(),B=rt(),N=rt(),D=rt(),E=rt(),tri=new T.PlaneGeometry(2,2),cam=new T.OrthographicCamera(-1,1,1,-1,0,1),qs=new T.Scene();
  const bm=new T.ShaderMaterial({uniforms:{t:{value:null},d:{value:new T.Vector2()}},vertexShader:QV,fragmentShader:'uniform sampler2D t;uniform vec2 d;varying vec2 vU;void main(){float s=0.,w=0.;for(int i=-7;i<=7;i++){float f=float(i),k=exp(-f*f/18.);s+=k*texture2D(t,vU+d*f).r;w+=k;}gl_FragColor=vec4(s/w,0.,0.,1.);}',depthTest:false,depthWrite:false}),bq=new T.Mesh(tri,bm);bq.frustumCulled=false;qs.add(bq);
  const u={n:{value:N.texture},w:{value:E.texture},c:{value:color},g:{value:mist},z:{value:.9},T_:{value:0},asp:{value:1},k:{value:1}};
  const q=new T.Mesh(tri,new T.ShaderMaterial({uniforms:u,transparent:false,depthTest:false,depthWrite:false,blending:T.AdditiveBlending,vertexShader:'uniform float z;varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,z,1.);}',
   fragmentShader:`uniform sampler2D n,w;uniform vec3 c,g;uniform float T_,asp,k;varying vec2 vU;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float v(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
   void main(){float a=texture2D(n,vU).r,b=texture2D(w,vU).r;vec2 p=vU*vec2(asp,1.)*7.;float m=v(p+vec2(T_*.10,-T_*.16))*.55+v(p*2.3-vec2(T_*.13,T_*.2))*.30+v(p*5.1)*.15;vec3 l=c*(a*a*1.5+a*.35)+mix(c,vec3(1.),.35)*pow(a,4.)*.7+mix(g,vec3(dot(g,vec3(.33))),.25)*b*(.08+1.9*smoothstep(.40,.80,m));gl_FragColor=vec4(l*k,1.);}`}));q.frustumCulled=false;q.renderOrder=-5;S.add(q); // drawn after the floor and before the hero, so he always covers it

  const wh=new T.MeshBasicMaterial({color:0xffffff,side:2,fog:false}),gr=new T.MeshBasicMaterial({color:0x4a4a4a,side:2,fog:false});let W=0,H=0;const sz=new T.Vector2(),p=new T.Vector3(),KIT=/^(Shirt|Sleeve|Iris|Lid|Lash|Lip|Collar|Cuff|Shorts|Stripe|Boot|Lace|Sole|Stud|Number|Star|Tongue|Eye|Brow|Teeth|Mouth|Waist|Hem)/;
  const pass=(src,dst,dx,dy)=>{bm.uniforms.t.value=src.texture;bm.uniforms.d.value.set(dx,dy);R.setRenderTarget(dst);R.render(qs,cam)};
  return t=>{R.getDrawingBufferSize(sz);const h=Math.min(320,sz.y>>2),w=Math.max(2,Math.round(h*sz.x/sz.y));if(w!==W||h!==H){W=w;H=h;for(const x of[A,B,N])x.setSize(w,h);for(const x of[D,E])x.setSize(w>>1,h>>1);u.asp.value=w/h}
   const ms=parts();q.visible=ms.length>0;if(!ms.length||window.NOHALO){q.visible=false;return}q.visible=false;const old=R.getRenderTarget(),bg=S.background,ov=S.overrideMaterial,ml=C.layers.mask,sh=R.shadowMap.autoUpdate,ac=R.autoClear;R.shadowMap.autoUpdate=false;S.background=null;R.setClearColor(0,1);
   for(const[m,name]of ms)if(!m.userData.halo){m.userData.halo=1;m.layers.enable(KIT.test(name)?6:5)}
   R.setRenderTarget(A);R.autoClear=false;R.clear();C.layers.set(5);const keep=ms.map(([m])=>m.material);for(const[m,name]of ms)m.material=m.userData.mask||(KIT.test(name)?gr:wh);S.overrideMaterial=null;R.render(S,C);C.layers.set(6);R.render(S,C);ms.forEach(([m],i)=>{m.material=keep[i]});C.layers.mask=ml;S.overrideMaterial=ov;S.background=bg;R.autoClear=true;
   const f=1/H*Math.min(1.6,Math.max(.5,C.zoom))*H/320;pass(A,B,f*.9*h/w,0);pass(B,N,0,f*.9);pass(N,D,f*5.*h/w,0);pass(D,E,0,f*5.);R.autoClear=ac;R.shadowMap.autoUpdate=sh;R.setRenderTarget(old);
   p.copy(at());const dir=C.getWorldDirection(new T.Vector3());p.addScaledVector(dir,1.7+3.4*Math.abs(dir.y)).project(C);u.z.value=Math.min(.9999,p.z);u.T_.value=t;q.visible=true}}
