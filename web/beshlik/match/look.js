// look.js: how the skin and the kit of the MATCH heroes answer the light (user, 2026-12-26). One step on top of the hero material: no new picture, no new mesh, no real lamp. Only heroes in LOOK get it; take one out and he is as before.
// skin: 1 how much lights itself, 2 how much takes stadium light, 3 how strong it mirrors the lamps, 4 how flat the pieces are cut, 5 how much the drawn bright lines glint. deep / rim: colour in the middle and at the edge
export const LOOK={ice:{skin:[.50,1.05,.85,.28,.5],deep:[.74,.92,1.03],rim:[1.12,1.10,1.05]}};
const f=v=>v.toFixed(3),v3=a=>`vec3(${a.map(f)})`;
// the stadium as seen in a mirror, by formula: dark sky, the light boards all around, one lamp drawn four times by symmetry
const ENV=`vec3 yard(vec3 r){vec3 q=vec3(abs(r.x),r.y,abs(r.z));float l=max(dot(q,vec3(.640,.530,.556)),0.);return mix(vec3(.05,.13,.04),vec3(.07,.13,.34),smoothstep(-.15,.25,r.y))+vec3(.20,.42,1.)*smoothstep(.10,.0,abs(r.y-.06))*.55+vec3(1.,1.02,1.08)*(pow(l,60.)*2.6+pow(l,14.)*.42);}\n`;
export function look(h){const L=LOOK[h.k];if(!L)return;for(const o of Object.values(h.mesh)){const m=o.material;if(m.userData.look)continue;m.userData.look=1;const was=m.onBeforeCompile,key=m.customProgramCacheKey.bind(m),[own,sun,mir,cut,line]=L.skin;
  m.onBeforeCompile=s=>{was(s);s.vertexShader='varying vec3 vO;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;');
    s.fragmentShader='varying vec3 vO;\n'+ENV+s.fragmentShader.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
      float ice=0.;vec3 pq=diffuseColor.rgb;if(vP>.5){ice=smoothstep(.10,.28,pq.b-pq.r)*smoothstep(.18,.34,pq.g);vec3 dx=dFdx(vViewPosition),dy=dFdy(vViewPosition);vec3 fl=normalize(cross(dx,dy));float far=smoothstep(.030,.008,length(dx)); // small on the screen: calm
        if(dot(fl,normal)>.2)normal=normalize(mix(normal,fl,${f(cut)}*ice*far));}`)
     .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>\nroughnessFactor=vP>.5?.30:(vK>.5?.86:.42);`)
     .replace('#include <lights_physical_fragment>',`{vec3 V_=normalize(vViewPosition);float n_=clamp(dot(V_,normal),0.,1.),fr=pow(1.-n_,4.);vec3 rw=(vec4(reflect(-V_,normal),0.)*viewMatrix).xyz;
      if(vP>.5){vec3 pc=diffuseColor.rgb/.8;vec3 q=pc*mix(${v3(L.deep)},${v3(L.rim)},smoothstep(.15,.95,1.-n_));q=mix(pc,q,ice);totalEmissiveRadiance+=q*mix(.62,${f(own)},ice)-pc*.8;float ln=smoothstep(.50,.85,pq.g)*ice;totalEmissiveRadiance+=yard(rw)*(.16+.84*fr+${f(line)}*ln)*${f(mir)}*mix(.25,1.,ice);diffuseColor.rgb=q*${f(sun)};}
      else{vec3 pc=diffuseColor.rgb/.95;float w=smoothstep(.0045,.0015,fwidth(vO.z));float th=vK*w*(sin(vO.x*330.)*sin(vO.z*330.)*.05);totalEmissiveRadiance+=pc*(.44-.60);totalEmissiveRadiance+=mix(yard(rw)*(.035+.5*fr),pc*fr*.22,step(.5,vK));diffuseColor.rgb=pc*(.94+th);}}\n#include <lights_physical_fragment>`)
     .replace('#include <opaque_fragment>',`outgoingLight=mix(outgoingLight,1.-.36*exp(-(outgoingLight-.64)/.36),step(.64,outgoingLight));\n#include <opaque_fragment>`)};
  m.customProgramCacheKey=()=>key()+'L'+h.k}}
