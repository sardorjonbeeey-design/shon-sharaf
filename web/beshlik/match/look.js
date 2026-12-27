// look.js: how the skin and the kit of the MATCH heroes answer the light (user, 2026-12-26). One step on top of the hero material: no new picture, no new mesh, no real lamp. Only heroes in LOOK get it; take one out and he is as before.
// skin: 1 how much lights itself, 2 how much takes stadium light, 3 how strong it mirrors the lamps, 4 how flat the pieces are cut, 5 how much the drawn bright lines glint, 6 roughness, 7 glow of the bright places
// deep / rim: colour in the middle and at the edge. is: where it is his element (eyes, teeth and brows stay calm); pq = paint, linear
export const LOOK={
  ice:{skin:[.54,1.05,.72,.28,.5,.40,0],deep:[.74,.92,1.03],rim:[1.12,1.10,1.05],is:'smoothstep(.10,.28,pq.b-pq.r)*smoothstep(.18,.34,pq.g)'},
  fire:{skin:[.72,.75,.10,0,.0,.60,.45],deep:[1.06,1.02,.95],rim:[1.05,.70,.50],is:'smoothstep(.05,.22,pq.r-pq.b)'},
  sand:{skin:[.54,1.05,.05,0,.10,.92,0],deep:[1.,.98,.94],rim:[1.06,1.03,.96],is:'smoothstep(.04,.16,pq.r-pq.b)'},
  tree:{skin:[.54,1.05,.07,0,.0,.55,0],deep:[.97,1.02,.94],rim:[1.08,1.12,.96],is:'1.-smoothstep(.40,.62,min(pq.r,min(pq.g,pq.b)))'},
  lightning:{skin:[.50,.95,.16,0,.15,.60,.25],deep:[.90,.88,1.],rim:[1.25,1.16,1.40],is:'1.-smoothstep(.40,.62,min(pq.r,min(pq.g,pq.b)))'},
  shadow:{skin:[.66,.70,.14,0,.25,.60,.55],deep:[.84,.76,.94],rim:[1.40,1.18,1.45],is:'1.-smoothstep(.45,.70,min(pq.r,min(pq.g,pq.b)))'},
  iron:{skin:[.36,.90,.95,.10,.25,.32,0],deep:[.90,.92,.96],rim:[1.08,1.10,1.14],is:'(1.-smoothstep(.55,.75,min(pq.r,min(pq.g,pq.b))))*(1.-smoothstep(.08,.25,pq.r-pq.b))'},
  stone:{skin:[.42,1.15,.05,.12,.0,.95,0],deep:[.94,.95,.98],rim:[1.06,1.06,1.04],is:'1.-smoothstep(.22,.45,pq.r-pq.b)'},
  water:{skin:[.62,.95,.55,0,.35,.24,0],deep:[.80,.95,1.03],rim:[1.14,1.12,1.06],is:'smoothstep(.04,.20,pq.b-pq.r)'},
  wind:{skin:[.60,.90,.32,0,.20,.45,.10],deep:[.88,.97,.98],rim:[1.12,1.10,1.10],is:'smoothstep(.02,.10,pq.g-pq.r)*smoothstep(.12,.30,pq.g)'}};
import {T} from '../models/arena/stage.js';
const GL={ice:[.15,.65,1.],fire:[1.,.30,.03],sand:[1.,.62,.12],tree:[.30,.95,.12],lightning:[1.,.80,.08],shadow:[.48,.14,1.],iron:[1.,.16,.16],stone:[.55,.95,.25],water:[.05,.70,1.],wind:[.35,1.,.80]};
const f=v=>v.toFixed(3),v3=a=>`vec3(${a.map(f)})`;
// the stadium as seen in a mirror, by formula: dark sky, the light boards all around, one lamp drawn four times by symmetry
const ENV=`vec3 yard(vec3 r){vec3 q=vec3(abs(r.x),r.y,abs(r.z));float l=max(dot(q,vec3(.640,.530,.556)),0.);return mix(vec3(.05,.13,.04),vec3(.07,.13,.34),smoothstep(-.15,.25,r.y))+vec3(.20,.42,1.)*smoothstep(.10,.0,abs(r.y-.06))*.26+vec3(1.,1.02,1.08)*(pow(l,60.)*2.6+pow(l,14.)*.42);}\n`;
// rewards of the hero's level (grow.js): gold number, glowing boots. Only colour. h.gift: x number, y boots, 0 or 1
const boxOf=(h,f)=>{const lo=[9,9,9],hi=[-9,-9,-9];for(const[n,q]of Object.entries(h.part)){if(!f(n,q))continue;const g=h.mesh[q.layer].geometry,P=g.attributes.position,I=g.index.array;for(let i=q.start;i<q.start+q.count;i++)[P.getX(I[i]),P.getY(I[i]),P.getZ(I[i])].forEach((v,c)=>{lo[c]=Math.min(lo[c],v);hi[c]=Math.max(hi[c],v)})}return[lo.map(v=>v-.004),hi.map(v=>v+.004)]};
// what the team wears (coins.js): shirt and boots, only our side. w = 1 on, 2 gold (mirrors the lamps)
export function dressUp(h,s,b){if(!h.kitc)return;const c=(u,x)=>{if(!x){u.value.set(0,0,0,0);return}const q=new T.Color(x.c);u.value.set(q.r,q.g,q.b,x.k===2?2:1)};if(h.kitk===(s&&s.id)+'|'+(b&&b.id))return;h.kitk=(s&&s.id)+'|'+(b&&b.id);c(h.kitc[0],s);c(h.kitc[1],b);c(h.kitc[2],s&&s.n?{c:s.n}:null)}
export function look(h){h.gift={value:new T.Vector2()};h.kitc=[0,1,2].map(()=>({value:new T.Vector4()}));const L=LOOK[h.k];if(!L)return;const num=boxOf(h,n=>/^Number/.test(n)),bt=boxOf(h,(n,q)=>q.layer==='Boots');for(const o of Object.values(h.mesh)){const m=o.material;if(m.userData.look)continue;m.userData.look=1;const was=m.onBeforeCompile,key=m.customProgramCacheKey.bind(m),[own,sun,mir,cut,line,rough,hot]=L.skin;
  m.onBeforeCompile=s=>{was(s);s.uniforms.gift=h.gift;s.uniforms.shirt=h.kitc[0];s.uniforms.boot=h.kitc[1];s.uniforms.numc=h.kitc[2];s.vertexShader='varying vec3 vO;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;');
    s.fragmentShader='uniform vec2 gift;uniform vec4 shirt;uniform vec4 boot;uniform vec4 numc;varying vec3 vO;\n'+ENV+s.fragmentShader.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
      if(vP>.5){vec3 dx=dFdx(vViewPosition),dy=dFdy(vViewPosition);vec3 fl=normalize(cross(dx,dy));float far=smoothstep(.030,.008,length(dx)); // small on the screen: calm
        if(dot(fl,normal)>.2)normal=normalize(mix(normal,fl,${f(cut)}*ice*far));}`)
     .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>\nfloat ice=0.;vec3 pq=diffuseColor.rgb;if(vP>.5)ice=${L.is};\nroughnessFactor=vP>.5?mix(.35,${f(rough)},ice):(vK>.5?.86:.42);`)
     .replace('#include <lights_physical_fragment>',`{vec3 V_=normalize(vViewPosition);float n_=clamp(dot(V_,normal),0.,1.),fr=pow(1.-n_,4.);vec3 rw=(vec4(reflect(-V_,normal),0.)*viewMatrix).xyz;
      if(vP>.5){vec3 pc=diffuseColor.rgb/.8;vec3 q=pc*mix(${v3(L.deep)},${v3(L.rim)},smoothstep(.15,.95,1.-n_));q=mix(pc,q,ice);totalEmissiveRadiance+=q*mix(.62,${f(own)},ice)-pc*.8;float ln=smoothstep(.45,.85,max(pq.r,max(pq.g,pq.b)))*ice;totalEmissiveRadiance+=pc*ln*${f(hot)};totalEmissiveRadiance+=yard(rw)*(.16+.84*fr+${f(line)}*ln)*${f(mir)}*mix(.25,1.,ice);diffuseColor.rgb=q*${f(sun)};}
      else{vec3 pc=diffuseColor.rgb/.95,p0=pc;float mx=max(pq.r,max(pq.g,pq.b)),mn=min(pq.r,min(pq.g,pq.b));bool bz=vO.z<${f(bt[1][2])};
      if(shirt.w>.5&&vK>.5&&!bz){float bl=smoothstep(.04,.16,pq.b-pq.r)*smoothstep(.35,.6,(pq.b-pq.r)/max(pq.b,.001));pc=mix(pc,shirt.rgb*clamp(pq.b*1.55,.30,1.15),bl);if(shirt.w>1.5)totalEmissiveRadiance+=bl*(yard(rw)*shirt.rgb*(.30+1.2*fr));}
      if(shirt.w>.5&&numc.w>.5&&!bz&&mn>.30&&all(greaterThan(vO,${v3(num[0])}))&&all(lessThan(vO,${v3(num[1])})))pc=numc.rgb;
      if(boot.w>.5&&bz){float wh=smoothstep(.22,.50,mn);pc=boot.rgb*mix(.34,clamp(mx*1.12,.2,1.05),wh);if(boot.w>1.5)totalEmissiveRadiance+=yard(rw)*boot.rgb*(.35+1.4*fr);}if(gift.x>.5&&(shirt.w<.5||numc.w<.5)&&min(pq.r,min(pq.g,pq.b))>.30&&all(greaterThan(vO,${v3(num[0])}))&&all(lessThan(vO,${v3(num[1])}))){pc=vec3(1.,.56,.03);totalEmissiveRadiance+=pc*(.12+.9*fr);}if(gift.y>.5&&vO.z<${f(bt[1][2])}){pc=mix(pc,pc*${v3(GL[h.k])},.72);totalEmissiveRadiance+=${v3(GL[h.k])}*(.16+1.1*fr);}totalEmissiveRadiance+=(pc-p0)*.60;float w=smoothstep(.0045,.0015,fwidth(vO.z));float th=vK*w*(sin(vO.x*330.)*sin(vO.z*330.)*.05);totalEmissiveRadiance+=pc*(.49-.60);totalEmissiveRadiance+=mix(yard(rw)*(.035+.5*fr),pc*fr*.22,step(.5,vK));diffuseColor.rgb=pc*(.94+th);}}\n#include <lights_physical_fragment>`)
     .replace('#include <opaque_fragment>',`outgoingLight=mix(outgoingLight,1.-.36*exp(-(outgoingLight-.64)/.36),step(.64,outgoingLight));\n#include <opaque_fragment>`)};
  m.customProgramCacheKey=()=>key()+'L'+h.k}}
