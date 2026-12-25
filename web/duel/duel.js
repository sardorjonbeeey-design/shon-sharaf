// Ice against Stone: the attack, the camera, the controls.
import * as T from './vendor/three.js';
import { stadium, football, GZ, GW, GH } from './stadium.js';
import { load } from './heroes.js';
import { glass } from './ice.js';
import * as snd from './sound.js';
const $ = i => document.getElementById(i), Q = new URLSearchParams(location.search), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), V = (x, y, z) => new T.Vector3(x, y, z);
const coarse = matchMedia('(pointer:coarse)').matches, LOW = coarse, still = matchMedia('(prefers-reduced-motion:reduce)').matches;
const R = new T.WebGLRenderer({ canvas: $('c'), antialias: false, powerPreference: 'high-performance' }); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.12;
const S = new T.Scene(), cam = new T.PerspectiveCamera(45, 1, .08, 260); let ratio = Math.min(devicePixelRatio, LOW ? 1.6 : 1.75);
const rt = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: LOW ? 2 : 4 }), comp = new T.EffectComposer(R, rt); comp.addPass(new T.RenderPass(S, cam)); const bloom = new T.UnrealBloomPass(new T.Vector2(4, 4), .30, .5, 1.25); comp.addPass(bloom); comp.addPass(new T.OutputPass());
// last touch: soft corners, a little lens colour, grain, and blur towards the edges when the ball is struck
const grade = new T.ShaderPass({ uniforms: { tDiffuse: { value: null }, uB: { value: 0 }, uT: { value: 0 }, uF: { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `uniform sampler2D tDiffuse;uniform float uB,uT,uF;varying vec2 u;void main(){vec2 d=u-.5;float r=dot(d,d);vec3 c=vec3(0.);if(uB>.01){float w=0.;for(int i=0;i<9;i++){float k=1.-uB*.16*r*4.*float(i)/8.;c+=texture2D(tDiffuse,.5+d*k).rgb;w+=1.;}c/=w;}else{c=texture2D(tDiffuse,u).rgb;}vec2 o=d*r*.010;if(uB<=.01){c.r=mix(c.r,texture2D(tDiffuse,u+o).r,.8);c.b=mix(c.b,texture2D(tDiffuse,u-o).b,.8);}float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.10);c=mix(c*vec3(.93,.98,1.08),c*vec3(1.04,1.01,.95),smoothstep(.1,.8,l));c=c*c*(3.-2.*c)*.35+c*.65;c*=1.-r*.75;c+=(fract(sin(dot(u*vec2(917.,613.)+uT,vec2(12.9898,78.233)))*43758.5453)-.5)*.022;c=mix(c,vec3(.8,.93,1.),uF);gl_FragColor=vec4(c,1.);}` }); comp.addPass(grade);
const size = () => { const w = innerWidth, h = innerHeight; R.setPixelRatio(ratio); R.setSize(w, h, false); comp.setPixelRatio(ratio); comp.setSize(w, h); cam.aspect = w / h; }; addEventListener('resize', size);
const st = stadium(S, R, LOW), ball = football(), ice = glass(S, st.U, LOW); S.add(ball); size();
let A, B, G = null, tally = [0, 0], slowmo = 1; const bv = V(0, 0, 0), spin = V(1, 0, 0);

// ---------- controls
const held = {}, stick = { id: null, x: 0, y: 0 }, order = {}; let aim = null;
const dir = (ig = {}) => { const on = (...k) => k.some(c => held[c] && !ig[c]) ? 1 : 0; let x = on('KeyD', 'ArrowRight') - on('KeyA', 'ArrowLeft'), y = on('KeyW', 'ArrowUp') - on('KeyS', 'ArrowDown'); if (!x && !y) { x = stick.x; y = -stick.y; } const l = Math.hypot(x, y); return l > 1 ? [x / l, y / l] : [x, y]; };
const aimOn = id => { if (G?.s === 'play' && !aim && !G.pow) aim = { id, ign: { ...held }, x: -clamp(A.g.position.x * .35, -1, 1), y: .9, x0: 0, y0: 0, t: 0 }; }, aimOff = () => { if (!aim) return; order.shoot = [aim.x, aim.y]; aim = null; };
addEventListener('keydown', e => { if (e.repeat) return; if (e.code.startsWith('Arrow') || e.code === 'Space') e.preventDefault(); held[e.code] = 1; if (e.code === 'Space' || e.code === 'KeyK') { if (G?.s === 'end' && G.t > 1.6) G.next = true; else aimOn('k'); } if (e.code === 'KeyF' || e.code === 'KeyL') order.power = true; });
addEventListener('keyup', e => { delete held[e.code]; if (aim) delete aim.ign[e.code]; if ((e.code === 'Space' || e.code === 'KeyK') && aim?.id === 'k') aimOff(); }); addEventListener('blur', () => { for (const k in held) delete held[k]; });
const C = $('c'); let mouse = null; C.addEventListener('pointerdown', e => { if (G?.s === 'end' && G.t > 1.6) { G.next = true; return; } if (e.pointerType === 'mouse') { aimOn('m'); if (aim) { aim.x0 = e.clientX; aim.y0 = e.clientY; aim.bx = aim.x; aim.by = aim.y; C.setPointerCapture(e.pointerId); } return; } if (stick.id === null && e.clientX < innerWidth * .55) { Object.assign(stick, { id: e.pointerId, cx: e.clientX, cy: e.clientY }); C.setPointerCapture(e.pointerId); Object.assign($('stick').style, { left: e.clientX - 62 + 'px', top: e.clientY - 62 + 'px', bottom: 'auto' }); } });
C.addEventListener('pointermove', e => { if (aim?.id === 'm') return drag(e); if (e.pointerId !== stick.id) return; let x = (e.clientX - stick.cx) / 50, y = (e.clientY - stick.cy) / 50; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } stick.x = x; stick.y = y; $('knob').style.transform = `translate(${x * 40}px,${y * 40}px)`; });
const drag = e => { const k = coarse ? .034 : .014; aim.x = clamp(aim.bx + (e.clientX - aim.x0) * k, -3.7, 3.7); aim.y = clamp(aim.by - (e.clientY - aim.y0) * k, .17, 2.9); };
for (const n of ['pointerup', 'pointercancel']) C.addEventListener(n, e => { if (aim?.id === 'm') return aimOff(); if (e.pointerId !== stick.id) return; stick.id = null; stick.x = stick.y = 0; $('knob').style.transform = ''; $('stick').removeAttribute('style'); });
{ const s = $('shoot'); s.addEventListener('pointerdown', e => { aimOn(e.pointerId); if (aim) { Object.assign(aim, { x0: e.clientX, y0: e.clientY, bx: aim.x, by: aim.y }); s.setPointerCapture(e.pointerId); s.classList.add('down'); } }); s.addEventListener('pointermove', e => { if (aim && aim.id === e.pointerId) drag(e); }); for (const n of ['pointerup', 'pointercancel']) s.addEventListener(n, () => { s.classList.remove('down'); if (aim && aim.id !== 'k') aimOff(); }); $('power').addEventListener('pointerdown', () => order.power = true); }
const big = (a, b = '') => { const e = $('big'); e.textContent = a; if (b) { const s = document.createElement('small'); s.textContent = b; e.append(s); } if (a) e.classList.toggle('low', G?.s === 'end'); e.classList.toggle('on', !!a); }, tip = a => { if (a) $('tip').textContent = a; $('tip').classList.toggle('on', !!a); };

// ---------- one attack. Screen right is -x, because the camera looks along +z.
const R0 = .17, KEEP = GZ - .9;
function attack(first) {
  ice.stop(); G = { s: 'intro', t: 0, first, face: 0, sp: 0, kx: 0, used: false, stepN: 0, dive: null, touch: 0, len: first ? 6.4 : 1.7, kv: 0, kf: 0, lean: 0 }; aim = null; for (const k in order) delete order[k]; A.g.position.set(.6, 0, 6.5); A.g.rotation.y = 0; B.g.position.set(0, 0, KEEP); B.g.rotation.y = Math.PI; A.play('Idle', 0); B.play('Ready', 0); A.g.rotation.z = 0; B.face.hold = A.face.hold = 0; B.face.mood('watch'); A.face.mood('smirk'); ball.position.set(.6, R0, 7.35); bv.set(0, 0, 0); st.cheer = .12; big(''); $('power').classList.remove('used'); document.body.classList.add('film'); $('tally').textContent = `Goals ${tally[0]} of ${tally[1]}`; slowmo = 1; if (first) { setTimeout(() => G.s === 'intro' && big('Ice v Stone'), 200); B.face.mood('angry'); }
}
const toWorld = (v, h) => v.applyAxisAngle(V(0, 1, 0), h.g.rotation.y).add(h.g.position);
function strike([sx, sy]) { // sx, sy: where in the goal, as seen on screen
  const tx = -sx, g = G, p = A.g.position; g.s = 'shot'; g.t = 0; g.tx = tx; g.ty = sy; g.a0 = A.hit - .42; g.rate = 1.25; g.from = p.clone(); const yaw = Math.atan2(tx - p.x, GZ - p.z); g.yaw0 = A.g.rotation.y; g.yaw = yaw; const t0 = A.travel('Shot', g.a0), t1 = A.travel('Shot', A.hit); g.tr0 = t0; A.play('Shot', .12, g.a0, g.rate); A.g.rotation.z = 0; A.face.mood('effort'); B.face.mood('watch'); const toe = A.toe('Shot', A.hit).add(V(t1[0] - t0[0], 0, t1[1] - t0[1])).applyAxisAngle(V(0, 1, 0), yaw).add(p); g.at = V(toe.x, R0, toe.z).add(V(Math.sin(yaw), 0, Math.cos(yaw)).multiplyScalar(.10)); g.b0 = ball.position.clone(); g.hitT = .42 / g.rate; st.cheer = .3; snd.play.slow();
}
function launch() { // the ball leaves the boot; Stone reacts
  const g = G; g.gone = true; g.bt = 0; const d = V(g.tx - ball.position.x, 0, GZ - ball.position.z), far = Math.hypot(d.x, d.z), sp = 21, T_ = far / sp; bv.set(d.x / T_, (g.ty - ball.position.y + 4.9 * T_ * T_) / T_, d.z / T_); spin.set(bv.z, 0, -bv.x).normalize(); snd.play.kick(); g.blur = 1;
  const kz = B.g.position.z, tk = (kz - ball.position.z) / bv.z, bx = ball.position.x + bv.x * tk, by = ball.position.y + bv.y * tk - 4.9 * tk * tk; g.tk = tk; const dx = bx - B.g.position.x, side = dx > 0 ? 1 : -1, slip = ice.on && ice.t < 4.9, react = slip ? .16 : .20, ad = Math.abs(dx);
  // how far his hands get in the time he has (metres sideways)
  const reach = .55 + 2.35 * ss(0, .62, tk - react), inside = Math.abs(g.tx) < GW - .05 && g.ty < GH - .12; g.inside = inside; g.save = inside && by < 2.05 && (ad < (slip ? .95 : .62) || (!slip && ad < reach && by < 1.95)); g.dive = { t: -react, side, slip: slip && ad >= .95, mid: ad < (slip ? .95 : .62), go: clamp(ad - .95, .15, 1.55) * (g.save ? 1 : Math.min(1, reach / Math.max(ad, .1)) + .1), x0: B.g.position.x, bx, by };
}
function result(k) { const g = G; if (g.res) return; g.res = k; const good = k === 'goal'; A.face.mood(good ? 'joy' : 'shock', good ? 0 : .7); B.face.mood(good ? 'shock' : k === 'save' || k === 'smother' ? 'effort' : 'watch', .5); g.after = good ? 'angry' : 'proud'; tally[1]++; if (k === 'goal') { tally[0]++; snd.play.net(); snd.play.goal(); st.cheer = 1; } else { snd.play.miss(); st.cheer = .1; } g.rt = 0; $('tally').textContent = `Goals ${tally[0]} of ${tally[1]}`; }

function game(dt, real) {
  const g = G, a = A.g.position, k = B.g.position; g.t += dt; g.real = (g.real || 0) + real;
  if (g.s === 'intro') { if (g.t > g.len) { g.s = 'play'; g.t = 0; big(''); document.body.classList.remove('film'); snd.play.whistle(); st.cheer = .2; if (tally[1] === 0) tip(coarse ? 'Left thumb runs. Freeze, then hold Shoot and drag to aim.' : 'W A S D to run · F to freeze · hold Space and steer to aim, let go to shoot'); } }
  if (g.s === 'play') {
    const [x, y] = aim && aim.id === 'k' ? [0, .55] : dir();
    if (g.pow) { g.pow += dt; g.sp = damp(g.sp, 0, 9, dt); if (g.pow > .78 && !g.froze) { g.froze = true; const fz = a.z + .2; ice.start(clamp(a.x * .4, -1.5, 1.5), fz, GZ + .9 - fz); snd.play.ice(); g.shake = 1; g.flash = .5; st.cheer = .55; B.face.mood('shock', 1.6); } if (g.pow > 1.42) { g.pow = 0; A.play('Run', .2); } }
    else {
      if (order.power && !g.used) { g.used = true; g.pow = .001; $('power').classList.add('used'); A.play('Power', .1); A.g.rotation.z = 0; A.face.mood('shout', 1.5); snd.play.leap(); tip(''); }
      else if (order.shoot) { tip(''); strike(order.shoot); }
      const wish = Math.hypot(x, y), top = 4.55, sp = wish > .12 ? top * Math.min(1, wish + .1) : 0; g.sp = damp(g.sp, sp, 5, dt); if (wish > .12) { const w = Math.atan2(-x, y); let d = w - g.face; d = Math.atan2(Math.sin(d), Math.cos(d)); g.face += clamp(d, -5 * dt, 5 * dt); g.lw = clamp(d * 3, -1, 1); } else g.lw = 0; g.lean = damp(g.lean, -(g.lw || 0) * .20 * g.sp / top, 7, dt); A.g.rotation.z = g.lean;
      a.x = clamp(a.x + Math.sin(g.face) * g.sp * dt, -10, 10); a.z = clamp(a.z + Math.cos(g.face) * g.sp * dt, 1, GZ - 3.4); if (g.s === 'play' && !g.pow) { A.g.rotation.y = g.face; const c = g.sp > .5 ? 'Run' : 'Idle'; if (A.c !== c) A.play(c, .22); A.rate = c === 'Run' ? Math.max(.62, g.sp / A.run) : 1; A.face.mood(aim ? 'focus' : c === 'Run' ? 'run' : 'smirk'); }
    }
    for (const q in order) if (q !== 'shoot' || g.s === 'play') delete order[q];
    // the ball: a touch with every second step, it rolls ahead and slows down
    const f = V(Math.sin(g.face), 0, Math.cos(g.face)); if (g.s === 'play') { const ahead = V(ball.position.x - a.x, 0, ball.position.z - a.z), along = ahead.dot(f); if (g.sp > .5 && along < .62 && !g.pow) { bv.copy(f).multiplyScalar(g.sp * 1.42 + .5); snd.play.touch(); } if (along > .95) bv.multiplyScalar(Math.exp(-3.2 * dt)); const off = ahead.clone().addScaledVector(f, -along); ball.position.addScaledVector(off, -Math.min(1, dt * 9)); if (along < .5) ball.position.addScaledVector(f, (.5 - along) * Math.min(1, dt * 14)); bv.multiplyScalar(Math.exp(-(g.sp < .5 || g.pow ? 5 : 1.1) * dt)); ball.position.addScaledVector(bv, dt); ball.position.y = R0; const v = bv.length(); if (v > .1) roll(bv, v * dt); }
    const n = Math.floor(A.t / (A.dur('Run') / 2)); if (A.c === 'Run' && n !== g.stepN) { g.stepN = n; snd.play.step(); }
    // Stone narrows the angle and comes out when Ice gets close
    const near = Math.hypot(a.x - k.x, a.z - k.z), tx = clamp(a.x * .20, -1.5, 1.5), out = ss(13, 5, near) * 1.9; keeper(dt, tx, KEEP - out); B.g.rotation.y = Math.PI + Math.atan2(a.x - k.x, k.z - a.z) * -1;
    if (aim) { aim.t += real; if (aim.id === 'k') { const [ax, ay] = dir(aim.ign); aim.x = clamp(aim.x + ax * 4.4 * real, -3.7, 3.7); aim.y = clamp(aim.y + ay * 3.2 * real, .17, 2.9); } if (aim.t > 2.6) aimOff(); }
    if (near < 2.6 && !g.pow) { g.s = 'shot'; g.t = 9; g.gone = true; g.bt = 9; g.dive = { t: 0, side: ball.position.x > k.x ? 1 : -1, go: .5, x0: k.x, mid: false, smother: true }; aim = null; bv.set((Math.random() - .5) * 2, 0, -5); snd.play.save(); result('smother'); A.play('Sad', .3); }
  }
  if (g.s === 'shot' || g.s === 'end') {
    if (!g.gone) { const u = clamp(g.t / g.hitT, 0, 1), e = ss(0, .8, u); A.g.rotation.y = g.yaw0 + Math.atan2(Math.sin(g.yaw - g.yaw0), Math.cos(g.yaw - g.yaw0)) * e; ball.position.lerpVectors(g.b0, g.at, ss(0, .75, u)); roll(V(g.at.x - g.b0.x, 0, g.at.z - g.b0.z), dt * 1.2); if (g.t >= g.hitT) { ball.position.copy(g.at); launch(); } }
    if (A.c === 'Shot') { const tr = A.travel('Shot', A.t), d = V(tr[0] - g.tr0[0], 0, tr[1] - g.tr0[1]).applyAxisAngle(V(0, 1, 0), A.g.rotation.y); a.set(g.from.x + d.x, 0, g.from.z + d.z); }
    if (g.gone) flight(dt);
    if (g.dive) dive(dt);
    if (g.res) { g.rt += dt; if (g.rt > .7) { A.face.mood(g.res === 'goal' ? 'joy' : 'sad'); B.face.mood(g.dive?.slip ? (g.res === 'goal' ? 'sad' : 'proud') : g.after); } if (g.res !== 'goal' && A.c === 'Shot' && g.rt > .5) A.play('Sad', .4); if (g.res === 'goal' && A.c === 'Shot' && g.rt > .5) { g.party = true; A.play('Slide', 0, .12); A.g.rotation.y = 0; g.pz = a.z; g.s = 'end'; g.t = 0; } if (g.res !== 'goal' && g.s !== 'end' && g.rt > .9) { g.s = 'end'; g.t = 0; } }
    if (g.s === 'end') { if (g.party) { a.z = g.pz + 2.6 * (1 - Math.exp(-1.9 * g.t)); if (g.t > .25 && !g.said) { g.said = true; document.body.classList.add('film'); big('Goal!', 'Ice'); } } else if (!g.said) { g.said = true; big({ smother: 'Stone takes it', save: 'Saved!', post: 'Off the post!', wide: 'Wide' }[g.res], ''); } if (g.t > 2.9 && !g.cut2) { g.cut2 = true; big(''); } if (g.t > 1.8) tip(coarse ? 'Tap to attack again' : 'Space or click to attack again'); if (g.next || g.t > 8) { tip(''); attack(false); } }
  }
}
function keeper(dt, tx, tz) { // short heavy side steps, then a stop: never a slide
  const g = G, k = B.g.position, dx = tx - k.x, dz = tz - k.z, top = ice.on ? .45 : 1.7; if (Math.abs(dx) > .16) g.kgo = 1; if (Math.abs(dz) > .30) g.kgo2 = 1; if (Math.abs(dx) < .03) g.kgo = 0; if (Math.abs(dz) < .06) g.kgo2 = 0;
  g.kv = damp(g.kv, g.kgo ? clamp(dx * 5, -top, top) : 0, 9, dt); g.kf = damp(g.kf, g.kgo2 ? clamp(dz * 4, -top, top) : 0, 9, dt); k.x += g.kv * dt; k.z += g.kf * dt; const sx = Math.abs(g.kv), sz = Math.abs(g.kf), sp = Math.max(sx, sz), c = sp < .14 ? 'Ready' : sx >= sz * .8 ? (g.kv > 0 ? 'Step_R' : 'Step_L') : g.kf < 0 ? 'Step_F' : 'Step_B';
  if (B.c !== c && (g.kc = (g.kc || 0) + dt) > .06) { g.kc = 0; const t = /Step/.test(B.c) && /Step/.test(c) ? B.t : 0; B.play(c, .16, t); } B.rate = /Step/.test(B.c) ? clamp(sp / B.step_, .5, 2.2) : 1; const n = Math.floor(B.t / (B.dur(B.c) / 2)); if (/Step/.test(B.c) && n !== g.kn) { g.kn = n; snd.play.step(); }
}
function roll(v, d) { const l = Math.hypot(v.x, v.z); if (l < 1e-4) return; ball.quaternion.premultiply(new T.Quaternion().setFromAxisAngle(V(v.z / l, 0, -v.x / l), d / R0)); }
function flight(dt) {
  const g = G, p = ball.position, n = 4; g.bt += dt;
  for (let i = 0; i < n; i++) { const h = dt / n, z0 = p.z; bv.y -= 9.8 * h; p.addScaledVector(bv, h);
    if (p.y < R0) { p.y = R0; if (bv.y < -1) snd.play.touch(); bv.y = bv.y < -.6 ? -bv.y * .55 : 0; bv.x *= .985; bv.z *= .985; } if (p.y < R0 + .02) { const f = Math.exp(-h * .9); bv.x *= f; bv.z *= f; }
    if (!g.res && g.save && p.z > B.g.position.z - .42) { snd.play.save(); g.shake = .5; bv.set((g.dive.mid ? (Math.random() - .5) * 3 : g.dive.side * (3.5 + Math.random() * 2)), 2.4, -5.5); g.kick = g.bt; result('save'); }
    if (z0 < GZ && p.z >= GZ - R0) { const px = Math.abs(p.x) - GW, py = p.y - GH; if (!g.in) { if ((Math.abs(px - .06) < .21 && p.y < GH + .1) || (Math.abs(py - .06) < .2 && px < .1)) { snd.play.post(); g.shake = .6; p.z = GZ - R0 - .02; bv.z *= -.45; if (Math.abs(py - .06) < .2) bv.y = 3 * Math.sign(py || 1) * .6; else bv.x += Math.sign(p.x) * Math.sign(px - .06) * 3; result('post'); } else if (px < 0 && py < 0) { g.in = true; result('goal'); g.shake = .5; } else { g.out = true; } } }
    if (g.in) { const zn = st.netZ(p.y) + .28; if (p.z > zn) { p.z = zn; bv.z *= -.10; bv.x *= .35; bv.y *= .5; } if (Math.abs(p.x) > GW - .12) { p.x = Math.sign(p.x) * (GW - .12); bv.x *= -.2; } if (p.z > st.netZ(p.y) - .1) bv.z -= 7 * h; if (p.y > GH - .2 && bv.y > 0) bv.y *= -.2; bv.z = Math.max(bv.z, p.z < GZ + .5 ? -.1 : -9); }
    if (g.out && p.z > GZ + 5) { p.z = GZ + 5; bv.z *= -.3; bv.x *= .5; } if (p.z > GZ + .8 && !g.in && !g.res) result('wide'); }
  roll(bv, bv.length() * dt);
}
function dive(dt) {
  const d = G.dive, k = B.g.position; d.t += dt; if (d.t < 0) return; const S_ = d.side > 0 ? '_R' : '_L';   // he faces -z, so +x is his right
  if (!d.on) { d.on = true; if (d.slip) { B.play('Slip', .08, 0, 1.25); } else if (d.mid) { B.play('Block', .06, .08, 1.5); } else { B.play('Low' + S_, .07, .10, 1.55); B.blend('High' + S_, ss(.5, 1.7, d.by ?? .4)); } B.face.mood(d.slip ? 'shock' : 'effort', .8); }
  if (B.over && !d.slip && G.res) { // gets up: roars after a save, beats the ground after a goal
    if (/^(Low|High)/.test(B.c)) { if (G.res === 'goal') B.play('Rage' + S_, .12); else B.play('Up' + S_, .12, 0, 1.45); } else if (/^(Up|Block)/.test(B.c)) B.play(G.res === 'goal' ? 'Ready' : 'Roar', .15); else if (B.c === 'Roar') B.play('Ready', .3); }
  const c = B.t; if (d.mid || !/^(Low|High|Slip)/.test(B.c)) return; if (d.slip) { if (c > .6 && !d.b) { d.b = true; snd.play.bump(); G.shake = Math.max(G.shake || 0, .4); } k.x = d.x0 + d.side * .5 * ss(0, .7, c); k.z += .5 * dt * (1 - ss(.5, 1.2, c)); return; }
  B.g.rotation.y = damp(B.g.rotation.y, Math.PI, 14, dt); k.x = d.x0 + d.side * d.go * (.12 * ss(.05, .25, c) + .70 * ss(.24, .86, c) + .18 * ss(.86, 1.3, c)); if (c > .84 && !d.b) { d.b = true; snd.play.bump(); G.shake = Math.max(G.shake || 0, .35); }
}

// ---------- camera
const cp = V(0, 2, 0), cl_ = V(0, 1, 10); let fov = 45, cut = true;
function camera(dt) {
  const g = G, a = A.g.position, b = ball.position, tall = cam.aspect < 1, w = tall ? 1.35 : 1; let p, l, f = tall ? 60 : 44, kp = 6, kl = 9;
  if (g.s === 'intro') {
    if (g.first && g.t < 2.4) { const u = g.t / 2.4; p = V(1.5 - .9 * u, .95 + .2 * u, KEEP - 2.5 + .35 * u); l = V(0, 1.22, KEEP); f = tall ? 50 : 38; if (g.t < .05) cut = true; kp = kl = 30; }
    else if (g.first && g.t < 4.1) { const u = (g.t - 2.4) / 1.7; if (!g.c1) { g.c1 = cut = true; big(''); A.face.mood('focus'); } if (u > .55) A.face.mood('smirk'); p = V(a.x - .75 + .3 * u, 1.25, a.z + 2.1 - .35 * u); l = V(a.x, 1.42, a.z); f = tall ? 46 : 34; kp = kl = 30; }
    else { const t0 = g.first ? 4.1 : 0, u = ss(t0, g.len, g.t); if (!g.c2) { g.c2 = cut = true; big(''); } const an = (g.first ? 2.75 : 1.2) * (1 - u); p = V(a.x + Math.sin(Math.PI + an) * 3.4 * w, .95 + .55 * u, a.z + Math.cos(Math.PI + an) * 3.4 * w); l = V(a.x * (1 - .5 * u), 1.35 - .1 * u, a.z + 8 * u * u); kp = kl = 14; f = (tall ? 58 : 40) + 4 * u; }
  } else if (g.s === 'play') { const s = Math.sin(g.face * .55), c = Math.cos(g.face * .55), D = (g.pow ? 4.6 : aim ? 3.3 : 3.7) * w, sd = aim ? (tall ? .75 : 1.6) : tall ? .1 : .45; p = V(a.x - s * D + c * sd, (g.pow ? .95 : aim ? 2.0 : 1.55) * (tall ? 1.15 : 1), a.z - c * D); l = V(a.x * .45 + s * 3, g.pow ? 1.35 : 1.2, a.z + 7.5); if (aim) { l.set(a.x * .25, 1.15, GZ); f -= 7; } if (g.pow && g.pow < .75) l.set(a.x, 1.25, a.z + 1.6); kp = 5.5; }
  else if (g.s === 'shot') {
    if (g.res === 'smother') { p = V(a.x * .5 + 1.4, 1.5, a.z - 3.6); l = V(B.g.position.x, .8, B.g.position.z); }
    else if (!g.gone || g.bt < .10) { const at = g.at, sx = g.tx > at.x ? -1 : 1; p = V(at.x + sx * 1.9, .36, at.z - 2.2); l = V(at.x - sx * .15, .85, at.z + .9); f = tall ? 62 : 46; kp = 9; kl = 12; g.cs = sx; }
    else { const u = ss(.1, .5, g.bt); if (!g.res || g.rt < .45) { p = V(g.at.x + (b.x - g.at.x) * .55 + g.cs * (1.35 - .5 * u), .40 + .75 * u, Math.min(Math.max(g.at.z - .6, b.z - 3.4), KEEP - 4.2)); l = V(b.x * .7 + B.g.position.x * .3, b.y * .6 + .45 * u + .2, b.z + 2); kp = 9; kl = 10; } else { const sv = g.res === 'save'; p = cp.clone(); if (sv) p.z = KEEP - 4.6; l = sv ? V(B.g.position.x * .75 + clamp(b.x, -4, 4) * .25, .8, B.g.position.z) : V(b.x, Math.max(.5, b.y), b.z); kl = 5; } f = tall ? 62 : 50; }
  } else { // after the shot: first the one who won, then the one who lost
    const A1 = !!g.party, two = g.t > 2.9, onIce = A1 !== two, u = two ? g.t - 2.9 : g.t; if (g.c3 !== two) { g.c3 = two; cut = true; }
    if (onIce) { const y = A.g.rotation.y, q = A1 ? V(-1.35 + .22 * u, .72, 2.35 * w) : V(-.75 + .12 * u, 1.25, 2.3 * w); q.applyAxisAngle(V(0, 1, 0), A1 ? 0 : y); p = V(a.x, 0, a.z).add(q); l = V(a.x, A1 ? 1.0 : 1.28, a.z); f = tall ? 52 : A1 ? 40 : 38; }
    else { const k = B.g.position; p = V(k.x + 1.1 - .15 * u, .85, k.z - 3.0 * (tall ? 1.15 : 1)); l = V(k.x, g.dive?.slip || g.res === 'goal' ? .78 : 1.0, k.z); f = tall ? 58 : 44; } kp = 8; kl = 6; }
  if (cut) { cp.copy(p); cl_.copy(l); fov = f; cut = false; } cp.set(damp(cp.x, p.x, kp, dt), damp(cp.y, p.y, kp, dt), damp(cp.z, p.z, kp, dt)); cl_.set(damp(cl_.x, l.x, kl, dt), damp(cl_.y, l.y, kl, dt), damp(cl_.z, l.z, kl, dt)); fov = damp(fov, f, 6, dt); g.shake = damp(g.shake || 0, 0, 5, dt); const T_ = g.real || 0, sh = still ? 0 : g.shake * .07, hh = still ? 0 : .010;
  cam.position.set(cp.x + Math.sin(T_ * 1.7) * hh + Math.sin(T_ * 61) * sh, cp.y + Math.sin(T_ * 2.3) * hh + Math.sin(T_ * 53) * sh, cp.z); cam.lookAt(cl_); cam.fov = fov; cam.updateProjectionMatrix();
}
function advance(real) {
  const g = G; let want = 1; if (aim) want = .28; if (g.s === 'shot' && g.at) { if (!g.gone) want = g.t > g.hitT - .16 ? .22 : .8; else if (!g.res) want = g.bt < .09 ? .13 : g.tk - g.bt < .32 ? .38 : .85; else if (g.res !== 'smother') want = g.rt < .5 ? .36 : 1; } slowmo = damp(slowmo, want, 16, real); const dt = real * slowmo;
  game(dt, real); if (g.s === 'intro' || g.party || (g.s === 'end' && g.t > 2.9)) { A.look(cam.position); B.look(g.s === 'intro' && g.first && g.t < 2.4 ? cam.position : A.g.position.clone().setY(1.4)); } else { A.look(aim ? V(-aim.x, aim.y, GZ) : g.gone ? ball.position : V(B.g.position.x, 1, B.g.position.z)); B.look(ball.position); } A.face.update(real); B.face.update(real); A.step(dt); B.step(dt); ice.update(dt); const inNet = G.in ? ball.position : null; st.net(dt, inNet, R0); camera(real); st.update(real, cam, V((A.g.position.x + ball.position.x) / 2, 0, G.gone || G.first && G.t < 2.5 && G.s === 'intro' ? Math.min(KEEP, Math.max(ball.position.z, G.s === 'intro' ? KEEP : 0)) - 1 : A.g.position.z + 1.5)); if (G.party) st.update(0, cam, A.g.position);
  A.u.uP.value = damp(A.u.uP.value, g.pow ? .9 : ice.on ? .35 : 0, 6, dt); g.blur = damp(g.blur || 0, 0, 3.2, real); g.flash = damp(g.flash || 0, 0, 7, real); grade.uniforms.uB.value = still ? 0 : g.blur; grade.uniforms.uF.value = still ? 0 : g.flash * .6; grade.uniforms.uT.value = (g.real || 0) % 10; if (ice.on && ice.t > 5.2 && !g.sh) { g.sh = true; snd.play.shatter(); }
  const e = $('aim'); if (aim) { const v = V(-aim.x, aim.y, GZ).project(cam); e.style.transform = `translate(${(v.x * .5 + .5) * innerWidth}px,${(.5 - v.y * .5) * innerHeight}px)`; } e.classList.toggle('on', !!aim);
}
const draw = () => comp.render();
let last = 0, slow = 0, frames = 0; function frame(now) { requestAnimationFrame(frame); const dt = Math.min(.05, (now - last) / 1000 || 0); last = now; advance(dt); draw(); // weak device: fewer pixels, step by step
  frames++; slow = slow * .95 + (dt > .024 ? .05 : 0); if (frames > 60 && slow > .6 && ratio > .7) { ratio *= .85; frames = 0; slow = 0; size(); } }
load(p => { $('go').textContent = `Loading ${Math.round(p * 100)}%`; }).then(H => { A = H.ice; B = H.stone; S.add(A.g, B.g); attack(true); G.hold = true; cut = true; $('hud').style.opacity = 0; $('go').textContent = 'Play'; $('go').disabled = false; const t = Q.has('test');
  window.__d = { advance, draw, G: () => G, A, B, ball, ice, order, cam, setAim: a => aim = a, attack, tally, S, R, st, cut: () => cut = true }; if (t) { $('start').hidden = true; $('hud').style.opacity = 1; document.title = 'ready'; return; }
  let idle = 0; const wait = now => { if (!G.hold) return; requestAnimationFrame(wait); const dt = Math.min(.05, (now - last) / 1000 || 0); last = now; idle += dt; A.step(dt); B.step(dt); const u = idle * .12; cam.position.set(Math.sin(u) * 1.6 - (cam.aspect > 1 ? .9 : 0), .8, KEEP - 3.6); cam.lookAt(cam.aspect > 1 ? .7 : 0, cam.aspect > 1 ? .8 : .45, KEEP); cam.fov = cam.aspect < 1 ? 54 : 40; cam.updateProjectionMatrix(); st.update(dt, cam, V(0, 0, KEEP)); draw(); }; requestAnimationFrame(wait);
  $('go').onclick = () => { snd.start(); $('start').hidden = true; $('hud').style.opacity = 1; attack(true); cut = true; requestAnimationFrame(frame); }; }).catch(e => { $('go').textContent = 'Could not load'; console.error(e); });
