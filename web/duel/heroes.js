// Our two heroes: light, team colour, crystal glints, and a player for the recorded moves.
import * as T from './vendor/three.js';
const GLINT = `
vec3 cH(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
vec4 cV(vec3 p){vec3 b=floor(p-.5);float a=9.,c=9.;vec3 id=vec3(0.);for(int i=0;i<8;i++){vec3 g=b+vec3(float(i&1),float((i>>1)&1),float((i>>2)&1)),h=cH(g),r=g+.15+.7*h-p;float d=dot(r,r);if(d<a){c=a;a=d;id=cH(g+17.);}else c=min(c,d);}return vec4(sqrt(c)-sqrt(a),id);}`;
function look(m, mask, ice) {
  m.envMapIntensity = ice ? .8 : .9; m.normalScale?.setScalar(1.15); const u = m.userData.u = { uM: { value: mask }, uP: { value: 0 } };
  m.customProgramCacheKey = () => ice ? 'ice' : 'stone'; m.onBeforeCompile = q => { Object.assign(q.uniforms, u); q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;');
    q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;uniform sampler2D uM;uniform float uP;' + GLINT).replace('#include <map_fragment>', `#include <map_fragment>
      float kit=texture2D(uM,vMapUv).r;` + (ice ? '' : `float lu=dot(diffuseColor.rgb,vec3(.25,.45,.30));diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.62,.010,.012)*(.45+3.6*lu),vec3(.85),smoothstep(.25,.6,min(diffuseColor.r,diffuseColor.g))),kit);`))
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      {vec3 V=normalize(vViewPosition);float fr=pow(1.-clamp(dot(normalize(normal),V),0.,1.),3.);` + (ice ? `float cr=(1.-kit)*smoothstep(.10,.30,diffuseColor.b-diffuseColor.r);vec4 a=cV(vO*3.+V*.35);float g=pow(clamp(dot(normalize(a.yzw*2.-1.),normalize(V+vec3(.3,.5,.2)))*.5+.5,0.,1.),18.);float ed=1.-smoothstep(0.,.05,a.x);
        diffuseColor.rgb=mix(diffuseColor.rgb,pow(diffuseColor.rgb,vec3(1.55,1.22,1.05))*(.66+.30*a.y),cr);totalEmissiveRadiance+=cr*(diffuseColor.rgb*vec3(.5,.8,1.)*(.05+.38*uP)+fr*vec3(.10,.36,.85)*(.8+1.1*uP)+g*vec3(.30,.60,1.)*(.30+.4*uP)+ed*vec3(.03,.10,.18));roughnessFactor=mix(roughnessFactor,.16,cr);` : `totalEmissiveRadiance*=1.-kit;totalEmissiveRadiance+=fr*vec3(.10,.16,.26)*(1.-kit*.9);`) + '}'); };
}
export async function load(progress) {
  const L = new T.GLTFLoader(), tl = new T.TextureLoader(), sum = {}, tot = 5.2e6, file = async (u, type) => { const r = await fetch(u); if (!r.ok) throw new Error(u + ' ' + r.status); const rd = r.body.getReader(), P = []; for (; ;) { const { done, value } = await rd.read(); if (done) break; P.push(value); sum[u] = (sum[u] || 0) + value.length; progress(Math.min(1, Object.values(sum).reduce((a, b) => a + b) / tot)); } return new Response(new Blob(P))[type](); };
  const [M, ...g] = await Promise.all([file('assets/moves.json', 'json'), file('assets/ice.glb', 'arrayBuffer'), file('assets/stone.glb', 'arrayBuffer')]); const out = {};
  for (const [i, h] of ['ice', 'stone'].entries()) { const s = (await L.parseAsync(g[i], '')).scene, mask = await tl.loadAsync(`assets/${h}_mask.webp`); mask.flipY = false; s.traverse(o => { if (o.isMesh) { o.frustumCulled = false; o.castShadow = o.receiveShadow = true; if (/open/i.test(o.name)) o.visible = false; if (o.material.name !== 'Number') { if (o.material.map) o.material.map.anisotropy = 8; if (!o.material.userData.u) look(o.material, mask, h === 'ice'); } } }); out[h] = new Hero(s, M[h], h === 'ice' ? .30 : .37); }
  return out;
}
const qa = new T.Quaternion(), qb = new T.Quaternion(), va = new T.Vector3(), vb = new T.Vector3();
export class Hero {
  constructor(s, M, k) { this.g = new T.Group(); this.k = k; s.scale.setScalar(k); this.g.add(s); this.s = s; this.M = M; this.run = M.run * k; this.hit = M.hit; this.B = {}; for (const b in M.clips.Run.q) this.B[b] = s.getObjectByName(b); this.t = 0; this.rate = 1; this.f = 1; this.from = null; this.play('Idle', 0); s.traverse(o => { if (o.isMesh && o.material.userData.u) this.u = o.material.userData.u; }); }
  dur(n) { return this.M.clips[n].n / 30; }
  play(n, fade = .16, t = 0, rate = 1, loop = /Idle|Run|Ready/.test(n)) { if (fade) { this.from = {}; for (const b in this.B) this.from[b] = this.B[b].quaternion.clone(); this.fp = {}; for (const b in this.M.clips[n].p) this.fp[b] = this.B[b].position.clone(); } this.c = n; this.t = t; this.rate = rate; this.loop = loop; this.fade = fade; this.f = fade ? 0 : 1; }
  step(dt) { this.t += dt * this.rate; if (this.f < 1) this.f = Math.min(1, this.f + dt / this.fade); this.pose(); }
  pose(c = this.M.clips[this.c], t = this.t, f = this.f) { let x = t * 30; const n = c.n; if (this.loop) x = ((x % n) + n) % n; else x = Math.max(0, Math.min(n - 1, x)); const i = Math.floor(x), j = this.loop ? (i + 1) % n : Math.min(n - 1, i + 1), u = x - i, e = f * f * (3 - 2 * f); for (const b in c.q) { qa.fromArray(c.q[b], i * 4); qb.fromArray(c.q[b], j * 4); qa.slerp(qb, u); this.B[b].quaternion.copy(f < 1 && this.from ? qb.copy(this.from[b]).slerp(qa, e) : qa); } for (const b in c.p) { va.fromArray(c.p[b], i * 3).lerp(vb.fromArray(c.p[b], j * 3), u); if (f < 1 && this.fp) va.lerpVectors(this.fp[b], vb.copy(va), e); this.B[b].position.copy(va); } }
  // travel inside a clip (only the strike has it), in metres, his own space
  travel(n, t) { const c = this.M.clips[n], x = Math.max(0, Math.min(c.n - 1, t * 30)), i = Math.floor(x), j = Math.min(c.n - 1, i + 1), u = x - i; return [0, 1].map(a => (c.path[i * 2 + a] * (1 - u) + c.path[j * 2 + a] * u) * this.k); }
  // where the tip of the boot is at a moment of a clip, his own space
  toe(n, t, bone = 'foot_R') { const c = this.M.clips[n], i = Math.round(t * 30), l = this.loop; this.loop = false; const keep = [this.t, this.f]; this.pose(c, t, 1); this.g.updateWorldMatrix(true, true); const v = new T.Vector3(0, .95, -.35); this.B[bone].localToWorld(v); this.g.worldToLocal(v); this.loop = l; return v; }
}
