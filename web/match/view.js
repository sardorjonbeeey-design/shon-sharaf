// Draws what core.js says and collects the player's orders. Simple shapes on purpose.
import * as T from './vendor/three.module.js';
import { createMatch, step, HEROES, DT, LX, LY, GY, GZ, autoAim, passTarget, swing, canPower, isKeeper } from './core.js';
const $ = id => document.getElementById(id), COL = { ice: '#8fdcff', fire: '#ff7a1a', stone: '#8b949c', lightning: '#6a3fc4', water: '#12a5e8', wind: '#9ff0dc', sand: '#e8b54a', shadow: '#3a1670', tree: '#4fae35', iron: '#b4bfcc' }, US = '#1f5bff', THEM = '#ff4a36';
const R = new T.WebGLRenderer({ canvas: $('c'), antialias: true }); R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap;
const S = new T.Scene(); S.background = new T.Color('#bfe6ff'); S.fog = new T.Fog('#bfe6ff', 60, 120); const cam = new T.PerspectiveCamera(42, 1, .1, 200);
S.add(new T.HemisphereLight('#ffffff', '#5a8f55', 1.7)); const sun = new T.DirectionalLight('#fff3d6', 2.3); sun.position.set(-14, 26, 12); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -26, right: 26, top: 20, bottom: -20, far: 70 }); S.add(sun);
const mat = (c, o) => new T.MeshStandardMaterial({ color: c, roughness: .75, ...o }), mesh = (g, m, p, x = 0, y = 0, z = 0) => { const a = new T.Mesh(g, m); a.position.set(x, y, z); a.castShadow = true; p && p.add(a); return a; };
const flat = (c, a = 1) => new T.MeshBasicMaterial({ color: c, transparent: a < 1, opacity: a, depthWrite: a === 1, side: T.DoubleSide });

// ---------- pitch
{
  const k = document.createElement('canvas'); k.width = 1600; k.height = 1040; const g = k.getContext('2d'); for (let i = 0; i < 10; i++) { g.fillStyle = i % 2 ? '#4fb04f' : '#45a347'; g.fillRect(i * 160, 0, 160, 1040); }
  g.strokeStyle = '#ffffffd9'; g.lineWidth = 6; g.strokeRect(6, 6, 1588, 1028); g.beginPath(); g.moveTo(800, 0); g.lineTo(800, 1040); g.stroke(); g.beginPath(); g.arc(800, 520, 150, 0, 7); g.stroke(); for (const s of [0, 1]) { g.strokeRect(s ? 1340 : 6, 270, 254, 500); g.beginPath(); g.arc(s ? 1400 : 200, 520, 7, 0, 7); g.fillStyle = '#fff'; g.fill(); }
  const t = new T.CanvasTexture(k); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; const f = new T.Mesh(new T.PlaneGeometry(LX * 2, LY * 2), mat('#ffffff', { map: t, roughness: 1 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; S.add(f);
  const out = new T.Mesh(new T.PlaneGeometry(200, 200), mat('#3a8a40', { roughness: 1 })); out.rotation.x = -Math.PI / 2; out.position.y = -.05; out.receiveShadow = true; S.add(out);
  const B = (w, d, x, z, c) => mesh(new T.BoxGeometry(w, .8, d), mat(c), S, x, .4, z); for (const s of [-1, 1]) { B(LX * 2 + .8, .3, 0, s * (LY + .2), '#ffffff'); for (const q of [-1, 1]) B(.3, LY - GY, s * (LX + .2), q * (GY + (LY - GY) / 2), s < 0 ? US : THEM); }
  for (const s of [-1, 1]) { const c = mat('#ffffff'), p = new T.CylinderGeometry(.09, .09, GZ, 10); for (const q of [-1, 1]) mesh(p, c, S, s * LX, GZ / 2, q * GY); const b = mesh(new T.CylinderGeometry(.09, .09, GY * 2, 10), c, S, s * LX, GZ, 0); b.rotation.x = Math.PI / 2;
    const net = new T.Mesh(new T.BoxGeometry(1.7, GZ, GY * 2, 6, 8, 24), new T.MeshBasicMaterial({ color: '#fff', wireframe: true, transparent: true, opacity: .35 })); net.position.set(s * (LX + .85), GZ / 2, 0); S.add(net); }
  const crowd = new T.InstancedMesh(new T.BoxGeometry(.7, .9, .6), mat('#ffffff'), 520), M = new T.Matrix4(), C = new T.Color(), P = ['#1f5bff', '#ffffff', '#ff4a36', '#ffd23f', '#2b3a4a', '#ff9d7a']; let n = 0; for (let row = 0; row < 5; row++) for (let i = 0; i < 52; i++) for (const s of [-1, 1]) { M.setPosition((i - 25.5) * .95 + (row % 2) * .4, .6 + row * .8, s * (LY + 2.4 + row * 1.1)); if (s > 0) M.setPosition((i - 25.5) * .95, -5, 60); crowd.setMatrixAt(n, M); crowd.setColorAt(n++, C.set(P[(i * 7 + row * 3) % 6])); } S.add(crowd);
}
// ---------- heroes from simple shapes
function head(h, p) {
  const c = mat(COL[h]), cone = (r, l, x, y, z, rx = 0, rz = 0, m = c) => { const a = mesh(new T.ConeGeometry(r, l, 6), m, p, x, y, z); a.rotation.set(rx, 0, rz); };
  if (h === 'iron') mesh(new T.BoxGeometry(.75, .6, .75), c, p); else if (h === 'stone') mesh(new T.DodecahedronGeometry(.42), c, p); else mesh(new T.SphereGeometry(.42, 18, 14), c, p);
  if (h === 'ice') for (const [x, z, a, b] of [[0, 0, 0, 0], [.25, 0, 0, -.6], [-.25, 0, 0, .6], [0, .25, .6, 0], [0, -.25, -.6, 0]]) cone(.2, .7, x, .42, z, a, b);
  if (h === 'fire') for (const [x, z, l] of [[0, 0, .95], [-.18, .16, .7], [-.18, -.16, .7], [.16, 0, .6]]) cone(.22, l, x, .5, z, 0, .25, mat('#ffb52e', { emissive: '#ff5a00', emissiveIntensity: .5 }));
  if (h === 'water') { const a = mesh(new T.TorusGeometry(.3, .16, 10, 16, 4), mat('#ffffff'), p, 0, .28, 0); a.rotation.y = 0; }
  if (h === 'lightning') { const y = mat('#ffd900', { emissive: '#ffb700', emissiveIntensity: .5 }); for (const s of [-1, 1]) cone(.13, .75, 0, .55, s * .28, s * .35, 0, y); for (const [x, z] of [[-.3, .2], [-.3, -.2], [.05, .35], [.05, -.35]]) mesh(new T.SphereGeometry(.24, 10, 8), c, p, x, .12, z); }
  if (h === 'wind') { for (let i = 0; i < 3; i++) { const a = mesh(new T.TorusGeometry(.2 + i * .06, .07, 8, 14, 4.5), c, p, -.1 * i, .35 + i * .1, 0); a.rotation.set(1.4, 0, i); } }
  if (h === 'sand') { const t = mat('#c98a2b'); for (let i = 0; i < 3; i++) { const a = mesh(new T.TorusGeometry(.36 - i * .08, .12, 8, 18), t, p, 0, .16 + i * .15, 0); a.rotation.x = Math.PI / 2 + .12 * (i - 1); } }
  if (h === 'shadow') { cone(.46, .95, -.08, .35, 0, 0, .25); }
  if (h === 'tree') { for (const [x, y, z] of [[0, .4, 0], [-.3, .25, .25], [-.3, .25, -.25], [.15, .35, .3], [.15, .35, -.3]]) mesh(new T.IcosahedronGeometry(.33, 0), mat('#3f9c2c'), p, x, y, z); mesh(new T.SphereGeometry(.09, 8, 6), mat('#e5281e'), p, .35, .4, .2); }
  if (h === 'iron') { const a = mesh(new T.TorusGeometry(.26, .11, 8, 16, Math.PI), mat('#e5281e'), p, 0, .62, 0); a.rotation.set(Math.PI, Math.PI / 2, 0); }
  const e = flat(h === 'shadow' ? '#ff6bf0' : '#101820'); for (const s of [-1, 1]) { const a = new T.Mesh(new T.SphereGeometry(.065, 8, 6), e); a.position.set(h === 'iron' ? .38 : .39, .04, s * .15); p.add(a); }
}
function label(text, bg) { const k = document.createElement('canvas'), g = k.getContext('2d'); k.width = 256; k.height = 64; g.font = '700 34px Rubik, sans-serif'; const w = Math.min(250, g.measureText(text).width + 28); g.fillStyle = bg; g.beginPath(); g.roundRect((256 - w) / 2, 6, w, 52, 14); g.fill(); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 128, 34); const t = new T.CanvasTexture(k); t.colorSpace = T.SRGBColorSpace; const s = new T.Sprite(new T.SpriteMaterial({ map: t, depthTest: false })); s.scale.set(1.9, .475, 1); return s; }
function build(p) {
  const g = new T.Group(), b = new T.Group(), big = p.hero === 'stone' || p.hero === 'iron' ? 1.2 : 1, kit = mat(p.team ? THEM : US), skin = mat(COL[p.hero]), white = mat('#ffffff'); g.add(b);
  mesh(new T.CapsuleGeometry(.33 * big, .42, 6, 14), kit, b, 0, 1.05, 0); mesh(new T.CylinderGeometry(.33 * big, .36 * big, .28, 14), white, b, 0, .72, 0); const h = new T.Group(); h.position.y = 1.82; b.add(h); head(p.hero, h);
  const limb = (z, y, r, l, m, boot) => { const a = new T.Group(); a.position.set(0, y, z); mesh(new T.CapsuleGeometry(r, l, 4, 8), m, a, 0, -l / 2, 0); if (boot) mesh(new T.BoxGeometry(.38, .17, .22), white, a, .08, -y + .09, 0); else mesh(new T.SphereGeometry(r * 1.45, 8, 6), m, a, 0, -l - .05, 0); b.add(a); return a; };
  const o = { g, b, h, legs: [limb(.18, .66, .1, .45, skin, 1), limb(-.18, .66, .1, .45, skin, 1)], arms: [limb(.44 * big, 1.32, .09 * big, .4, skin), limb(-.44 * big, 1.32, .09 * big, .4, skin)], ph: 0 };
  const ring = new T.Mesh(new T.RingGeometry(.55, .72, 32), flat(p.human ? '#ffffff' : p.team ? THEM : US, .9)); ring.rotation.x = -Math.PI / 2; ring.position.y = .02; g.add(ring);
  o.press = new T.Mesh(new T.RingGeometry(.8, .98, 32, 1, 0, .01), flat('#ffd23f')); o.press.rotation.x = -Math.PI / 2; o.press.position.y = .03; g.add(o.press); o.pk = -1;
  o.tag = label(p.human ? 'YOU' : p.h.name + ' · BOT', p.human ? '#10231a' : p.team ? '#c22f1ee0' : '#1846ccd0'); o.tag.position.y = 2.95; g.add(o.tag);
  if (p.human) { const a = mesh(new T.ConeGeometry(.24, .42, 4), flat('#ffd23f'), g, 0, 3.55, 0); a.rotation.x = Math.PI; o.arrow = a; a.castShadow = false; } S.add(g); return o;
}
const ball = new T.Group(); { const k = document.createElement('canvas'); k.width = 128; k.height = 64; const g = k.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 128, 64); g.fillStyle = '#1a1f2b'; for (const [x, y] of [[16, 32], [48, 14], [48, 50], [80, 32], [112, 14], [112, 50]]) { g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); } const t = new T.CanvasTexture(k); t.colorSpace = T.SRGBColorSpace; mesh(new T.SphereGeometry(.24, 18, 14), mat('#fff', { map: t }), ball); } S.add(ball);
const trail = [...Array(12)].map((_, i) => { const a = new T.Mesh(new T.SphereGeometry(.2 * (1 - i / 13), 8, 6), flat('#ffffff', .35)); a.visible = false; S.add(a); return a; });
const aimLine = new T.Mesh(new T.PlaneGeometry(1, .22).translate(.5, 0, 0).rotateX(-Math.PI / 2), flat('#ffd23f', .85)); aimLine.position.y = .05; aimLine.visible = false; S.add(aimLine);

// ---------- power effects
const FX = new Map(); function drawEffects() {
  for (const e of m.effects) { let o = FX.get(e); if (!o) { FX.set(e, o = new T.Group()); S.add(o); const disc = (r, c, a) => { const d = new T.Mesh(new T.CircleGeometry(r, 40), flat(c, a)); d.rotation.x = -Math.PI / 2; d.position.y = .025; o.add(d); return d; };
      if (e.type === 'ice') { disc(e.r, '#c9f3ff', .75); for (let i = 0; i < 14; i++) mesh(new T.ConeGeometry(.16, .5 + (i % 3) * .3, 5), mat('#aeeaff'), o, Math.cos(i * .449) * e.r, .25, Math.sin(i * .449) * e.r); }
      if (e.type === 'sand') { disc(e.r, '#d9a441', .8); o.spin = new T.Group(); for (let i = 0; i < 3; i++) { const a = new T.Mesh(new T.RingGeometry(1 + i, 1.25 + i, 30, 1, i * 2, 4.4), flat('#a8742a', .8)); a.rotation.x = -Math.PI / 2; a.position.y = .04; o.spin.add(a); } o.add(o.spin); }
      if (e.type === 'wall') for (let i = 0; i < 9; i++) for (let j = 0; j < 2; j++) mesh(new T.DodecahedronGeometry(.62), mat(j ? '#6fa34c' : '#8b949c'), o, 0, .5 + j * .95, -4 + i + (j ? .3 : 0));
      if (e.type === 'net') { const a = new T.Mesh(new T.SphereGeometry(e.r, 14, 8, 0, 7, 0, Math.PI / 2), new T.MeshBasicMaterial({ color: '#2f7d1f', wireframe: true })); o.add(a); disc(e.r, '#7ccb4f', .35); }
      if (e.type === 'fire') { const L = Math.hypot(e.x2 - e.x, e.y2 - e.y), n = Math.ceil(L / .8); for (let i = 0; i < n; i++) mesh(new T.ConeGeometry(.24, .9, 6), mat('#ff9a1f', { emissive: '#ff4a00', emissiveIntensity: .8 }), o, (e.x2 - e.x) * i / n, .4, (e.y2 - e.y) * i / n); }
      if (e.type === 'copies') { o.c = [1, -1].map(k => { const v = build({ ...m.players[e.id], human: m.players[e.id].human }); v.g.traverse(x => x.castShadow = false); if (v.arrow) v.arrow.visible = false; v.k = k; return v; }); }
      if (e.type === 'wave') { const a = mesh(new T.TorusGeometry(1, .4, 8, 20, Math.PI), mat('#2bb7f5', { transparent: true, opacity: .8 }), o, 0, 0, 0); o.wave = a; }
      if (e.type === 'push') o.ring = disc(e.r, '#e5281e', .4); if (e.type === 'swap') { disc(1, '#3a1670', .8); const b = disc(1, '#3a1670', .8); b.position.set(e.x2 - e.x, .03, e.y2 - e.y); } }
    o.position.set(e.x, 0, e.y); const q = 1 - e.t / e.full, s = Math.min(1, q * 8, e.t * 6 + .1); if (e.type === 'fire') o.scale.set(1, s, 1); else if (!o.c) o.scale.setScalar(Math.max(.01, e.type === 'push' ? q : s)); if (o.spin) o.spin.rotation.y += .12; const p = m.players[e.id]; if (o.wave) o.wave.rotation.y = -Math.atan2(p.fy, p.fx) + Math.PI / 2;
    if (o.c) for (const v of o.c) { const d = 2.2 * Math.min(1, q * 6); pose(v, p, p.x - p.fy * d * v.k, p.y + p.fx * d * v.k, 1 / 60); } }
  for (const [e, o] of FX) if (!m.effects.includes(e)) { S.remove(o); if (o.c) o.c.forEach(v => S.remove(v.g)); FX.delete(e); }
}
function pose(o, p, x, y, dt) { // simple moves by turning the shapes
  o.g.visible = !p.out; o.g.position.set(x, 0, y); const a = -Math.atan2(p.fy, p.fx); let d = a - o.b.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); o.b.rotation.y += d * Math.min(1, dt * 16); const v = Math.hypot(p.vx, p.vy), k = Math.min(1, v / 5); o.ph += v * dt * 2.3; const s = Math.sin(o.ph) * .95 * k, t = p.actT;
  let L = [s, -s], A = [-s, s], rz = -.13 * k, rx = 0, up = Math.abs(Math.cos(o.ph)) * .09 * k; const hit = q => Math.max(0, 1 - t / q);
  if (p.act === 'shot' || p.act === 'pass') { const h = hit(.35); L[0] = 1.5 * h + L[0] * (1 - h); A[1] = h; rz += .2 * h; } if (p.wind) { A = [2.7, 2.7]; up = .15; } if (p.slide > 0 && !p.keeper) { rz = 1.15; L = [.5, .1]; } if (p.act === 'down' && p.stun > 0) rz = 1.35; if (p.act === 'lose' && p.stun > 0) rz = -.5;
  if (p.act === 'dive' && t < .55) { const side = Math.sign(p.vy * p.fx - p.vx * p.fy) || 1; rx = side * 1.25 * Math.min(1, t * 9, (.55 - t) * 6); A = [2.9, 2.9]; } if (p.act === 'cheer') { up = Math.abs(Math.sin(t * 7)) * .55; A = [2.8, 2.8]; } if (p.act === 'sad') { rz = -.3; A = [.4, .4]; } if (p.act === 'catch' && t < .5) A = [1.4, 1.4]; if (p.keeper && !p.act && !v) A = [.5, .5];
  o.legs.forEach((l, i) => l.rotation.z = L[i]); o.arms.forEach((l, i) => l.rotation.z = A[i]); const e = Math.min(1, dt * 18); o.b.rotation.order = 'YXZ'; o.b.rotation.z += (rz - o.b.rotation.z) * e; o.b.rotation.x += (rx - o.b.rotation.x) * e; o.b.position.y = up + Math.abs(o.b.rotation.x) * .18 + Math.max(0, o.b.rotation.z) * .15; if (o.arrow) o.arrow.position.y = 3.5 + Math.sin(performance.now() / 180) * .1;
  const r = Math.round(p.ring * 24); if (r !== o.pk) { o.pk = r; o.press.geometry.dispose(); o.press.geometry = new T.RingGeometry(.8, 1, 32, 1, Math.PI / 2, Math.max(.001, r / 24 * Math.PI * 2)); o.press.visible = r > 0; }
}

// ---------- orders: touch and keyboard
const held = {}, stick = { id: null, x: 0, y: 0, cx: 0, cy: 0 }, drag = { on: false, id: null, x: 0, y: 0, t: 0 }; let order = {}, portrait = false;
const world = (x, y) => portrait ? [-y, x] : [x, y];              // screen direction -> pitch direction
const move = () => { let x = (held.KeyD || held.ArrowRight ? 1 : 0) - (held.KeyA || held.ArrowLeft ? 1 : 0), y = (held.KeyS || held.ArrowDown ? 1 : 0) - (held.KeyW || held.ArrowUp ? 1 : 0); if (!x && !y) { x = stick.x; y = stick.y; } const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } return world(x, y); };
const aim = () => { const l = Math.hypot(drag.x, drag.y); return l > 22 ? world(drag.x / l, drag.y / l) : null; };
const release = () => { if (!drag.on) return; order.shoot = true; order.aim = aim(); order.chip = performance.now() - drag.t > 500; drag.on = false; drag.id = null; $('shoot').classList.remove('down'); };
addEventListener('keydown', e => { if (e.repeat || !m || $('hud').hidden) return; held[e.code] = 1; if (e.code === 'KeyJ') order.pass = true; if (e.code === 'KeyL') order.power = true; if (e.code === 'KeyK' && !drag.on) Object.assign(drag, { on: true, x: 0, y: 0, t: performance.now() }); if (e.code.startsWith('Arrow') || e.code === 'Space') e.preventDefault(); });
addEventListener('keyup', e => { delete held[e.code]; if (e.code === 'KeyK' && drag.id === null) release(); }); addEventListener('blur', () => { for (const k in held) delete held[k]; });
$('c').addEventListener('pointerdown', e => { if (!m || stick.id !== null || e.clientX > innerWidth * .62) return; Object.assign(stick, { id: e.pointerId, cx: e.clientX, cy: e.clientY }); $('c').setPointerCapture(e.pointerId); const s = $('stick').style; s.left = e.clientX - 62 + 'px'; s.top = e.clientY - 62 + 'px'; s.bottom = 'auto'; });
$('c').addEventListener('pointermove', e => { if (e.pointerId !== stick.id) return; let x = (e.clientX - stick.cx) / 52, y = (e.clientY - stick.cy) / 52; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } stick.x = x; stick.y = y; $('knob').style.transform = `translate(${x * 42}px,${y * 42}px)`; });
for (const n of ['pointerup', 'pointercancel']) $('c').addEventListener(n, e => { if (e.pointerId !== stick.id) return; stick.id = null; stick.x = stick.y = 0; $('knob').style.transform = ''; $('stick').removeAttribute('style'); });
$('pass').addEventListener('pointerdown', () => order.pass = true); $('power').addEventListener('pointerdown', () => order.power = true);
{ const s = $('shoot'); let x0, y0; s.addEventListener('pointerdown', e => { Object.assign(drag, { on: true, id: e.pointerId, x: 0, y: 0, t: performance.now() }); x0 = e.clientX; y0 = e.clientY; s.setPointerCapture(e.pointerId); s.classList.add('down'); }); s.addEventListener('pointermove', e => { if (e.pointerId === drag.id) { drag.x = e.clientX - x0; drag.y = e.clientY - y0; } }); s.addEventListener('pointerup', release); s.addEventListener('pointercancel', () => { drag.on = false; drag.id = null; s.classList.remove('down'); }); }
for (const id of ['pass', 'power', 'shoot']) $(id).addEventListener('contextmenu', e => e.preventDefault());

// ---------- sound
let AC; const tone = (f, t, type = 'sine', v = .15, to = f) => { if (!AC) return; const o = AC.createOscillator(), g = AC.createGain(), n = AC.currentTime; o.type = type; o.frequency.setValueAtTime(f, n); o.frequency.exponentialRampToValueAtTime(Math.max(20, to), n + t); g.gain.setValueAtTime(v, n); g.gain.exponentialRampToValueAtTime(.001, n + t); o.connect(g).connect(AC.destination); o.start(); o.stop(n + t); };
const SOUND = { pass: () => tone(210, .09, 'sine', .25, 90), shot: () => tone(260, .16, 'triangle', .4, 60), whistle: () => tone(2100, .3, 'square', .04), save: () => tone(150, .2, 'triangle', .4, 60), tackle: () => tone(120, .12, 'square', .1, 60), effect: () => tone(180, .5, 'sawtooth', .1, 900), post: () => tone(500, .12, 'triangle', .15, 300), wall: () => tone(90, .2, 'square', .15, 50), goal: () => [523, 659, 784, 1046].forEach((f, i) => setTimeout(() => tone(f, .35, 'triangle', .22), i * 110)), end: () => { tone(2100, .2, 'square', .04); setTimeout(() => tone(2100, .5, 'square', .04), 280); } };

// ---------- match on screen
let m = null, V = [], prev = [], acc = 0, last = 0, hero = 'ice', level = 'easy', msgT = 0, seed = 1; const look = new T.Vector3();
const keep = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch { return null; } };
const message = (a, b = '', t = 1.3) => { const e = $('msg'); e.textContent = a; if (b) { const s = document.createElement('small'); s.textContent = b; e.append(s); } e.classList.add('on'); msgT = t; };
const who = i => m.players[i].human ? 'You' : m.players[i].h.name;
function start(me) { V.forEach(o => S.remove(o.g)); for (const o of FX.values()) { S.remove(o); o.c && o.c.forEach(v => S.remove(v.g)); } FX.clear(); seed = Date.now() % 100000; m = createMatch({ me, level, seed }); V = m.players.map(build); snap(); acc = 0; order = {}; }
const snap = () => { prev = m.players.map(p => [p.x, p.y]); prev.b = [m.ball.x, m.ball.y, m.ball.z]; };
function play() { AC ??= new (window.AudioContext || window.webkitAudioContext)(); AC.resume(); $('menu').hidden = $('end').hidden = true; $('hud').hidden = false; start(hero); message(m.me.keeper ? 'You are the keeper' : 'Attack ' + (portrait ? '↑' : '→'), HEROES[hero].tip, 1.8); }
function menu() { $('hud').hidden = $('end').hidden = true; $('menu').hidden = false; start(null); }
function events() {
  for (const e of m.events) { if (!$('hud').hidden) SOUND[e.type]?.(); if ($('hud').hidden) continue;
    if (e.type === 'goal') message(e.team === 0 ? 'Goal!' : 'Rival goal', e.own ? 'Own goal' : who(e.id) + (e.assist >= 0 ? ' · pass by ' + who(e.assist) : ''), 2.2); if (e.type === 'power') message(e.name, who(e.id), .9); if (e.type === 'save') message('Save!', who(e.id), .7); if (e.type === 'golden') message('Next goal wins', '', 1.6); if (e.type === 'open') message('Keepers leave!', '', 1.6); if (e.type === 'end') setTimeout(finish, 900); }
  if (m.over && $('hud').hidden && !$('menu').hidden) start(null);
}
function finish() { const [a, b] = m.score; $('hud').hidden = true; $('end').hidden = false; $('res').textContent = a > b ? `You win ${a}:${b}` : a < b ? `You lose ${a}:${b}` : `Draw ${a}:${b}`; $('sub').textContent = `Shots ${m.stats.shots.join(':')} · saves ${m.stats.saves.join(':')} · powers ${m.stats.powers.join(':')}`; $('tab').innerHTML = '<tr><th>Your team</th><th>Goals</th><th>Passes to goal</th><th>Saves</th></tr>' + m.players.filter(p => !p.team).map(p => `<tr><td>${p.h.name}${p.human ? ' (you)' : ' · bot'}</td><td>${p.goals}</td><td>${p.assists}</td><td>${p.saves}</td></tr>`).join(''); }
function hud() { $('s0').textContent = m.score[0]; $('s1').textContent = m.score[1]; const c = Math.max(0, Math.ceil(m.clock)); $('clock').textContent = m.golden ? '+' + c : `${c / 60 | 0}:${String(c % 60).padStart(2, '0')}`; const p = m.me; if (!p) return; const has = m.ball.owner === p; $('power').style.setProperty('--p', p.charge * 100); $('power').classList.toggle('ready', canPower(m, p)); $('pass').textContent = has ? 'Pass' : 'Ask'; $('shoot').textContent = has ? 'Shoot' : p.keeper ? 'Dive' : 'Tackle'; }
function camera(dt) {
  const b = ball.position, me = m.me, q = me && me.keeper ? .75 : .35, f = me ? { x: b.x * (1 - q) + me.x * q, y: b.z * (1 - q) + me.y * q } : { x: b.x, y: b.z }, w = Math.max(.6, cam.aspect); let px, py, pz, lx, lz;
  if (portrait) { const h = 15.5 + Math.max(0, .62 - cam.aspect) * 14; lx = Math.max(-12, Math.min(13, f.x)) + 1.2; lz = f.y * .55; px = lx - h * .72; py = h; pz = lz; } else { const h = 12.5 + Math.max(0, 1.9 - w) * 5; lx = Math.max(-13, Math.min(13, f.x)); lz = f.y * .35; px = lx; py = h; pz = lz + h * 1.22; }
  if (me) { // never lose your own hero
    const c = (v, a, b) => Math.max(a, Math.min(b, v)), ax = portrait ? c(lx, me.x - 5, me.x + 5) : c(lx, me.x - 6.5 * Math.min(1.4, w / 1.6), me.x + 6.5 * Math.min(1.4, w / 1.6)), az = portrait ? c(lz, me.y - 2.6, me.y + 2.6) : c(lz, me.y - 4.5, me.y + 5); px += ax - lx; pz += az - lz; lx = ax; lz = az; }
  const k = 1 - Math.exp(-dt * 5); cam.position.x += (px - cam.position.x) * k; cam.position.y += (py - cam.position.y) * k; cam.position.z += (pz - cam.position.z) * k; look.x += (lx - look.x) * k; look.z += (lz - look.z) * k; look.y = .5; cam.lookAt(look);
}
function size() { R.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; portrait = cam.aspect < 1; cam.fov = portrait ? 50 : 40; cam.updateProjectionMatrix(); } addEventListener('resize', size); size();
function frame(now) {
  requestAnimationFrame(frame); let dt = Math.min(.1, (now - last) / 1000 || 0); last = now; acc += dt;
  while (acc >= DT) { acc -= DT; snap(); const [x, y] = move(), i = m.me ? { x, y, ...order } : {}; if (m.me && m.ball.by === m.me) m.bendInput = [x, y]; if (m.me?.hero === 'fire' && drag.on && aim()) i.aim = aim(); order = {}; step(m, i); events(); }
  const a = acc / DT, mix = (p, q) => Math.abs(q - p) > 3 ? q : p + (q - p) * a; m.players.forEach((p, i) => pose(V[i], p, mix(prev[i][0], p.x), mix(prev[i][1], p.y), dt));
  const b = m.ball, ox = ball.position.x, oz = ball.position.z; ball.position.set(mix(prev.b[0], b.x), mix(prev.b[2], b.z) + .24, mix(prev.b[1], b.y)); ball.rotation.z -= (ball.position.x - ox) * 3; ball.rotation.x += (ball.position.z - oz) * 3;
  const quick = b.kind === 'shot' && Math.hypot(b.vx, b.vy) > 14; for (let i = trail.length - 1; i > 0; i--) trail[i].position.copy(trail[i - 1].position); trail[0].position.copy(ball.position); trail.forEach(t => { t.visible = quick; t.material.color.set(m.effects.some(e => e.type === 'fire') ? '#ff7a1a' : '#ffffff'); });
  const p = m.me; aimLine.visible = !!(p && b.owner === p && drag.on); if (aimLine.visible) { const v = aim() || autoAim(m, p), an = Math.atan2(v[1], v[0]) + swing(m, p); aimLine.position.set(p.x, .05, p.y); aimLine.rotation.y = -an; aimLine.scale.set(aim() ? 13 : Math.hypot(v[0], v[1]), 1, performance.now() - drag.t > 500 ? 2.2 : 1); aimLine.material.color.set(performance.now() - drag.t > 500 ? '#ffffff' : '#ffd23f'); }
  if (msgT > 0 && (msgT -= dt) <= 0) $('msg').classList.remove('on'); drawEffects(); hud(); camera(dt); R.render(S, cam);
}
// ---------- menu
function choose(h) { hero = h; keep('hero', h); for (const b of $('heroes').children) b.setAttribute('aria-pressed', b.dataset.h === h); const q = HEROES[h]; $('info').innerHTML = `<p><b>${q.name}, ${q.role.toLowerCase()}.</b> ${q.power}: ${q.tip}.</p>` + ['speed', 'shot', 'pass', 'tackle'].map(k => `<div><span>${k[0].toUpperCase() + k.slice(1)}</span><u style="--v:${q[k]}"></u></div>`).join(''); }
$('heroes').innerHTML = Object.entries(HEROES).map(([k, q]) => `<button data-h="${k}"><i style="background:${COL[k]}"></i>${q.name}</button>`).join(''); $('heroes').onclick = e => { const b = e.target.closest('button'); b && choose(b.dataset.h); };
const setLevel = l => { level = l; keep('level', l); document.querySelectorAll('[data-l]').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === l)); }; document.querySelectorAll('[data-l]').forEach(b => b.onclick = () => setLevel(b.dataset.l));
{ const h = keep('hero'), l = keep('level'); choose(HEROES[h] ? h : 'ice'); setLevel(['easy', 'normal', 'hard'].includes(l) ? l : 'easy'); }
$('play').onclick = $('again').onclick = play; $('change').onclick = $('quit').onclick = menu; menu(); window.__match = () => m; window.__onScreen = () => { const v = new T.Vector3(m.me.x, 1, m.me.y).project(cam); return [v.x, v.y]; }; requestAnimationFrame(frame);
