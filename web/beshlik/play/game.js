(() => {
window.createImageBitmap = undefined;           // load model textures through <img> (no fetch of blob: URLs)
const T = THREE, $ = id => document.getElementById(id), rand = (a, b) => a + Math.random() * (b - a), cl = (v, a, b) => Math.max(a, Math.min(b, v));
const HW = 15, HL = 22, GW = 4.6, GH = 3.4;     // pitch half width / half length, goal half width / height
const R = new T.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.outputEncoding = T.sRGBEncoding; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
document.body.prepend(R.domElement);
const S = new T.Scene(); S.background = new T.Color(0x071233); S.fog = new T.Fog(0x071233, 70, 150);
const C = new T.PerspectiveCamera(46, 1, .5, 300);
function resize() { R.setSize(innerWidth, innerHeight); C.aspect = innerWidth / innerHeight; C.fov = C.aspect < .7 ? 54 : 42; C.updateProjectionMatrix(); }
addEventListener('resize', resize); resize();

S.add(new T.HemisphereLight(0xcfe0ff, 0x1c3a22, .75));
const sun = new T.DirectionalLight(0xffffff, .85); sun.position.set(14, 34, 12); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, { left: -26, right: 26, top: 30, bottom: -30 }); S.add(sun);

// ---------- pitch ----------
const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.anisotropy = 8; return t; };
const mesh = (geo, mat, x = 0, y = 0, z = 0, p = S) => { const m = new T.Mesh(geo, mat); m.position.set(x, y, z); p.add(m); return m; };
const lam = c => new T.MeshLambertMaterial({ color: c });
let crestImg;
function pitchTex() {
  return canvasTex(1024, 1500, (x, w, h) => {
    for (let i = 0; i < 12; i++) { x.fillStyle = i % 2 ? '#2f8f3f' : '#38a04a'; x.fillRect(0, i * h / 12, w, h / 12); }
    for (let i = 0; i < 9000; i++) { x.fillStyle = Math.random() < .5 ? '#ffffff10' : '#00000014'; x.fillRect(Math.random() * w, Math.random() * h, 2, 6); }
    x.strokeStyle = '#ffffffdd'; x.lineWidth = 7; x.strokeRect(14, 14, w - 28, h - 28);
    x.beginPath(); x.moveTo(14, h / 2); x.lineTo(w - 14, h / 2); x.stroke();
    x.beginPath(); x.arc(w / 2, h / 2, 150, 0, 7); x.stroke();
    for (const [y, d] of [[14, 1], [h - 14, -1]]) { x.strokeRect(w / 2 - 290, y, 580, d * 230); x.strokeRect(w / 2 - 180, y, 360, d * 90); }
    if (crestImg) { x.globalAlpha = .45; x.drawImage(crestImg, w / 2 - 120, h / 2 - 120, 240, 240); }
  });
}
const pitch = mesh(new T.PlaneGeometry(HW * 2, HL * 2), new T.MeshLambertMaterial({ color: 0xffffff })); pitch.rotation.x = -Math.PI / 2; pitch.receiveShadow = true;
const apron = mesh(new T.PlaneGeometry(120, 140), lam(0x1d2c4d), 0, -.05, 0); apron.rotation.x = -Math.PI / 2;

// ---------- ad boards, goals, stands, crowd, floodlights ----------
const adTex = canvasTex(1024, 64, (x, w, h) => { x.fillStyle = '#1F4FB8'; x.fillRect(0, 0, w, h); x.fillStyle = '#fff'; x.font = '900 28px system-ui'; x.textAlign = 'center';
  for (let i = 0; i < 4; i++) { x.fillStyle = i % 2 ? '#ffd23f' : '#fff'; x.fillText(i % 2 ? 'OXIRGI BESHLIK' : 'ZAMIN FK', 128 + i * 256, 46); } });
const adMat = new T.MeshBasicMaterial({ map: adTex });
for (const [w, x, z, r] of [[HL * 2, -HW - .8, 0, Math.PI / 2], [HL * 2, HW + .8, 0, -Math.PI / 2], [HW * 2 + 1.6, 0, -HL - 3.4, 0]]) mesh(new T.PlaneGeometry(w, 1.1), adMat, x, .55, z).rotation.y = r;
const netTex = canvasTex(64, 64, x => { x.strokeStyle = '#fff'; x.lineWidth = 4; x.strokeRect(0, 0, 64, 64); });
netTex.wrapS = netTex.wrapT = T.RepeatWrapping;
const netMat = (a, b) => { const t = netTex.clone(); t.needsUpdate = true; t.repeat.set(a, b); return new T.MeshBasicMaterial({ map: t, transparent: true, opacity: .5, side: T.DoubleSide, depthWrite: false }); };
for (const s of [-1, 1]) {
  const post = lam(0xffffff);
  for (const x of [-GW, GW]) mesh(new T.CylinderGeometry(.13, .13, GH, 8), post, x, GH / 2, s * HL).castShadow = true;
  mesh(new T.CylinderGeometry(.13, .13, GW * 2 + .26, 8), post, 0, GH, s * HL).rotation.z = Math.PI / 2;
  mesh(new T.PlaneGeometry(GW * 2, GH), netMat(18, 7), 0, GH / 2, s * (HL + 2.2));
  mesh(new T.PlaneGeometry(GW * 2, 2.2), netMat(18, 4), 0, GH, s * (HL + 1.1)).rotation.x = Math.PI / 2;
  for (const x of [-GW, GW]) mesh(new T.PlaneGeometry(2.2, GH), netMat(4, 7), x, GH / 2, s * (HL + 1.1)).rotation.y = Math.PI / 2;
}
const seats = [];
function stand(cx, cz, len, rot, rows) {
  const g = new T.Group(); g.position.set(cx, 0, cz); g.rotation.y = rot; S.add(g);
  for (let r = 0; r < rows; r++) {
    mesh(new T.BoxGeometry(len, 1 + r, 1.5), lam(r % 2 ? 0x18306e : 0x142758), 0, (1 + r) / 2 - .2, -r * 1.5, g);
    for (let x = -len / 2 + .6; x < len / 2; x += .95) if (Math.random() < .9) { g.updateMatrixWorld(); seats.push(g.localToWorld(new T.Vector3(x, r + 1.15, -r * 1.5))); }
  }
  mesh(new T.BoxGeometry(len, .4, 2.5), lam(0x0b1533), 0, rows + 3.2, -rows * 1.5, g);
}
stand(0, -HL - 6, 42, 0, 8); stand(-HW - 4, -2, 50, Math.PI / 2, 6); stand(HW + 4, -2, 50, -Math.PI / 2, 6);
const fanCols = [0x1F4FB8, 0x1F4FB8, 0xffffff, 0x4d7fe0, 0xc62f3c, 0xffd23f].map(c => new T.Color(c));
const bodies = new T.InstancedMesh(new T.BoxGeometry(.55, .75, .4), lam(0xffffff), seats.length), heads = new T.InstancedMesh(new T.SphereGeometry(.23, 6, 5), lam(0xd9a47a), seats.length), M4 = new T.Matrix4();
seats.forEach((p, i) => bodies.setColorAt(i, fanCols[Math.floor(Math.random() * fanCols.length)])); S.add(bodies, heads);
function crowd(t, hype) { seats.forEach((p, i) => { const j = Math.max(0, Math.sin(t * (hype ? 11 : 2) + i * 1.7)) * (hype ? .55 : .07);
  M4.makeTranslation(p.x, p.y + j, p.z); bodies.setMatrixAt(i, M4); M4.makeTranslation(p.x, p.y + .58 + j, p.z); heads.setMatrixAt(i, M4); });
  bodies.instanceMatrix.needsUpdate = heads.instanceMatrix.needsUpdate = true; }
const glow = canvasTex(64, 64, x => { const g = x.createRadialGradient(32, 32, 2, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(.25, '#fff9'); g.addColorStop(1, '#fff0'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
for (const x of [-24, 24]) for (const z of [-34, 14]) {
  mesh(new T.CylinderGeometry(.3, .4, 18, 6), lam(0x8892a8), x, 9, z);
  const s = new T.Sprite(new T.SpriteMaterial({ map: glow, blending: T.AdditiveBlending, depthWrite: false, fog: false })); s.scale.set(11, 11, 1); s.position.set(x, 18.5, z); S.add(s);
}

// ---------- ball ----------
const ballTex = canvasTex(256, 128, (x, w, h) => { x.fillStyle = '#fff'; x.fillRect(0, 0, w, h); x.fillStyle = '#101a38';
  for (let i = 0; i < 12; i++) { x.beginPath(); x.arc(16 + (i % 6) * 44 + (i > 5 ? 22 : 0), i > 5 ? 90 : 38, 13, 0, 7); x.fill(); } });
const ballM = mesh(new T.SphereGeometry(.42, 20, 14), new T.MeshLambertMaterial({ map: ballTex, emissive: 0x333333 })); ballM.castShadow = true;
const trail = Array.from({ length: 10 }, (_, i) => mesh(new T.SphereGeometry(.34 - i * .028, 8, 6), new T.MeshBasicMaterial({ color: 0xffd23f, transparent: true, opacity: .5 - i * .045, depthWrite: false })));

// ---------- players (real rigged model) ----------
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
const parse = s => new Promise((ok, no) => new T.GLTFLoader().parse(bytes(s), '', ok, no));
function recolour(mat, fn) {
  const m = mat.clone(), im = mat.map.image, c = document.createElement('canvas'); c.width = c.height = 1024;
  const x = c.getContext('2d'); x.drawImage(im, 0, 0, 1024, 1024); const d = x.getImageData(0, 0, 1024, 1024), a = d.data;
  for (let i = 0; i < a.length; i += 4) { const r = a[i], g = a[i + 1], b = a[i + 2]; if (b > 70 && b > r * 1.45 && b > g * 1.2) { const o = fn(b); a[i] = o[0]; a[i + 1] = o[1]; a[i + 2] = o[2]; } }
  x.putImageData(d, 0, 0);
  const t = mat.map.clone(); t.image = c; t.needsUpdate = true; m.map = t; if (m.emissiveMap) m.emissiveMap = t; return m;
}
const clone = src => {                          // skinned-mesh clone with its own skeleton
  const c = src.clone(true), map = new Map(), walk = (a, b) => { map.set(a, b); a.children.forEach((k, i) => walk(k, b.children[i])); }; walk(src, c);
  src.traverse(o => { if (o.isSkinnedMesh) { const m = map.get(o); m.skeleton = new T.Skeleton(o.skeleton.bones.map(b => map.get(b)), o.skeleton.boneInverses); m.bind(m.skeleton, o.bindMatrix); } });
  return c;
};
const label = (text, col) => { const s = new T.Sprite(new T.SpriteMaterial({ map: canvasTex(256, 64, x => { x.font = '900 34px system-ui'; const w = x.measureText(text).width + 30; x.fillStyle = col; x.beginPath(); x.rect(128 - w / 2, 8, w, 48); x.fill(); x.fillStyle = '#fff'; x.textAlign = 'center'; x.fillText(text, 128, 44); }), depthTest: false })); s.scale.set(3, .75, 1); return s; };
const P = [], SPOTS = [[0, 20.6, 'GK', 'Sardor'], [-7, 10, 'D', 'Jasur'], [7, 10, 'D', 'Aziz'], [-5, 2, 'A', 'Bekzod'], [4, 3, 'A', 'SIZ']];
async function load() {
  crestImg = await new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.src = CREST; }); $('crest').src = CREST;
  pitch.material.map = pitchTex(); pitch.material.needsUpdate = true;
  const g = await parse(PLAYER), w = await parse(WALK);
  let skin; g.scene.traverse(o => { if (o.isSkinnedMesh) skin = o; });
  const red = recolour(skin.material, b => [Math.min(255, b * 1.15), b * .16, b * .2]), gkA = recolour(skin.material, b => [b * .2, b * .85, b * .4]), gkB = recolour(skin.material, b => [b, b * .7, b * .1]);
  skin.material.emissive.setScalar(.45); red.emissive.setScalar(.45); gkA.emissive.setScalar(.45); gkB.emissive.setScalar(.45);
  g.scene.updateMatrixWorld(true);
  let top = -1e9, bot = 1e9; const v = new T.Vector3(); g.scene.traverse(o => { if (o.isBone) { o.getWorldPosition(v); top = Math.max(top, v.y); bot = Math.min(bot, v.y); } });
  const scale = 2.9 / (top - bot);
  const still = clip => { const c = clip.clone(); c.tracks.forEach(t => { if (/Hips\.position$/.test(t.name)) for (let i = 3; i < t.values.length; i += 3) { t.values[i] = t.values[0]; t.values[i + 2] = t.values[2]; } }); return c; };
  const run = still(g.animations[0]), walkC = still(w.animations[0]);
  for (const team of [0, 1]) SPOTS.forEach(([x, z, role, name], i) => {
    const model = clone(g.scene); model.scale.setScalar(scale); model.position.y = -bot * scale;
    model.traverse(o => { if (o.isSkinnedMesh) { o.frustumCulled = false; o.castShadow = true; o.material = role === 'GK' ? (team ? gkB : gkA) : team ? red : skin.material; } });
    const grp = new T.Group(); grp.add(model); S.add(grp);
    const ring = mesh(new T.RingGeometry(.85, 1.08, 28), new T.MeshBasicMaterial({ color: team ? 0xff4757 : 0x3d8bff, transparent: true, opacity: .9, depthWrite: false }), 0, .04, 0, grp); ring.rotation.x = -Math.PI / 2;
    const tag = label(team ? String(i + 1) : name, team ? '#c62f3c' : name === 'SIZ' ? '#e09a00' : '#1F4FB8'); tag.position.y = 3.65; grp.add(tag);
    const mx = new T.AnimationMixer(model), a = mx.clipAction(run), b = mx.clipAction(walkC); a.play(); b.play(); mx.setTime(Math.random());
    P.push({ team, i, role, name: team ? 'Raqib ' + (i + 1) : name, home: [x * (team ? -1 : 1), z * (team ? -1 : 1)], g: grp, mx, a, b, x: 0, z: 0, vx: 0, vz: 0, face: team ? 0 : Math.PI, stun: 0, hold: 0 });
  });
  reset(0); $('go').textContent = 'O‘YINNI BOSHLASH'; $('go').disabled = false;
}

// ---------- sound ----------
let ac, roar;
function audio() {
  if (ac) return ac.resume(); ac = new (window.AudioContext || window.webkitAudioContext)();
  const n = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate), d = n.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) d[i] = l = (l + .04 * (Math.random() * 2 - 1)) / 1.02;
  const src = ac.createBufferSource(); src.buffer = n; src.loop = true; roar = ac.createGain(); roar.gain.value = .25; src.connect(roar).connect(ac.destination); src.start();
}
function tone(f, d, v = .12, type = 'square', f2) { if (!ac) return; const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime; o.type = type; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d);
  g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.001, t + d); o.connect(g).connect(ac.destination); o.start(); o.stop(t + d); }

// ---------- match ----------
const B = { x: 0, y: .42, z: 0, vx: 0, vy: 0, vz: 0, owner: null, free: 0, last: null, shot: false };
let kickWait = 0, endTimer, state = 'menu', time, score, energy, card = null, walls = [], zones = [], goalT = 0, scorer, shots, shrink, pass;
const length = () => HL - (shrink ? 4 : 0);
function note(t) { $('note').textContent = t; clearTimeout(note.h); note.h = setTimeout(() => $('note').textContent = '', 2200); }
function reset(kick) {
  kickWait = 1.2; P.forEach(p => { p.x = p.home[0]; p.z = p.home[1]; p.vx = p.vz = 0; p.stun = 0; });
  Object.assign(B, { x: 0, y: .42, z: 0, vx: 0, vy: 0, vz: 0, owner: null, free: 0, shot: false }); pass = null;
  const k = P[kick ? 9 : 4]; if (k) { k.x = 0; k.z = kick ? -1 : 1; own(k); }
}
function own(p) { B.owner = p; B.last = p; B.shot = false; pass = null; p.hold = 0; }
function begin() {
  audio(); clearTimeout(endTimer); $('gol').className = ''; time = 90; score = [0, 0]; energy = 5; card = null; shots = 0; shrink = false;
  walls.forEach(w => S.remove(w.m)); zones.forEach(z => S.remove(z.m)); walls = []; zones = [];
  confetti.forEach(c => c.visible = false); zone('mud', rand(-8, 8), rand(-12, -6), 3, 1e9);
  $('menu').hidden = $('end').hidden = true; $('score').textContent = '0 : 0'; reset(0); state = 'play'; tone(1900, .35, .08, 'square'); note('Maydonni bosib pas bering!');
}
function zone(kind, x, z, r, life) {
  const m = mesh(new T.CircleGeometry(r, 32), new T.MeshBasicMaterial({ color: kind === 'ice' ? 0x9fe4ff : kind === 'mud' ? 0x6b4a2a : 0xffd23f, transparent: true, opacity: kind === 'mud' ? .55 : .5, depthWrite: false }), x, .06, z); m.rotation.x = -Math.PI / 2;
  zones.push({ kind, x, z, r, life, m, hit: false });
}
function kick(p, tx, tz, speed, lift) { const dx = tx - p.x, dz = tz - p.z, d = Math.hypot(dx, dz) || 1;
  Object.assign(B, { owner: null, vx: dx / d * speed, vz: dz / d * speed, vy: lift, free: .28, last: p }); p.face = Math.atan2(dx, dz); tone(160, .12, .2, 'triangle', 60); }
const range = p => Math.hypot(p.x, p.z - (p.team ? length() : -length()));
function shoot(p) {
  const d = range(p), err = rand(-1, 1) * (1.8 + d * .34);
  if (!p.team) shots++;
  kick(p, err, p.team ? length() : -length(), 30, rand(1.5, 4.5)); B.shot = true;
}
function passTo(p, m) { const lead = .35; kick(p, m.x + m.vx * lead, m.z + m.vz * lead, cl(Math.hypot(m.x - p.x, m.z - p.z) * 1.5 + 8, 13, 26), .8); pass = m; }
const near = (list, x, z) => list.reduce((a, b) => Math.hypot(b.x - x, b.z - z) < Math.hypot(a.x - x, a.z - z) ? b : a);
function openness(m) { return Math.min(...P.filter(o => o.team !== m.team).map(o => Math.hypot(o.x - m.x, o.z - m.z))); }

function ai(p, dt) {
  const dir = p.team ? 1 : -1, L = length(), o = B.owner;
  let tx = p.home[0], tz = p.home[1], sp = 5.4;
  if (p.role === 'GK') {
    tz = -dir * (L - 1.3); tx = cl(B.x * .55, -GW + .8, GW - .8); sp = p.team ? 8 : 8.5;
    if (o === p) { p.hold += dt; if (p.hold > .7) passTo(p, P.filter(m => m.team === p.team && m !== p).sort((a, b) => openness(b) - openness(a))[0]); return move(p, p.x, p.z, 0, dt); }
    if (!o && Math.hypot(B.x - p.x, B.z - p.z) < 5 && Math.hypot(B.vx, B.vz) < 9) { tx = B.x; tz = B.z; sp = 8; }
  } else if (o === p) {
    p.hold += dt; const press = openness(p);
    const block = P.find(e => e.team !== p.team && Math.hypot(e.x - p.x, e.z - p.z) < 4.5 && (e.z - p.z) * dir > 0);
    tx = cl(p.x * .7 + (block ? (block.x > p.x ? -5 : 5) : 0), -HW + 1, HW - 1); tz = dir * (L - 3); sp = 6.1;
    if (range(p) < (p.team ? 10 : 9) && p.hold > .5) return shoot(p);
    const mates = P.filter(m => m.team === p.team && m !== p && m.role !== 'GK').map(m => [openness(m) + (m.z - p.z) * dir * .5, m]).sort((a, b) => b[0] - a[0]);
    // your own players pass only under heavy pressure, so the choice stays with you
    if (p.hold > (p.team ? .9 : 2.4) && press < (p.team ? 3.2 : 1.9) && mates[0][0] > 2) return passTo(p, mates[0][1]);
  } else if (pass === p) { tx = B.x + B.vx * .2; tz = B.z + B.vz * .2; sp = 7; }
  else {
    const mine = P.filter(m => m.team === p.team && m.role !== 'GK'), chaser = near(mine, B.x + B.vx * .3, B.z + B.vz * .3);
    if ((!o || o.team !== p.team) && p === chaser) { tx = B.x + B.vx * .25; tz = B.z + B.vz * .25; sp = p.team ? 5.9 : 6.4; }
    else if (o && o.team === p.team) { tx = p.home[0] + Math.sin(time * .9 + p.i * 2) * 3; tz = cl(B.z + dir * (p.role === 'A' ? 9 : -5), -L + 4, L - 4); }
    else { const foes = P.filter(m => m.team !== p.team && m.role !== 'GK' && m !== o), mark = foes[(p.i - 1) % foes.length];
      tx = mark.x * .75 + B.x * .25; tz = cl(mark.z - dir * 2.2, -L + 3, L - 3); }
  }
  move(p, tx, tz, sp, dt);
}
function move(p, tx, tz, sp, dt) {
  for (const z of zones) if (Math.hypot(p.x - z.x, p.z - z.z) < z.r) { if (z.kind === 'ice' && p.team) sp = 0; if (z.kind === 'mud' && !p.team) sp *= .5; if (z.kind === 'speed' && !p.team) sp *= 1.55; }
  if (p.stun > 0) sp *= .15;
  const dx = tx - p.x, dz = tz - p.z, d = Math.hypot(dx, dz), v = d < .2 ? 0 : sp * Math.min(1, d / 1.5), k = Math.min(1, dt * 7);
  p.vx += ((d ? dx / d * v : 0) - p.vx) * k; p.vz += ((d ? dz / d * v : 0) - p.vz) * k; p.x += p.vx * dt; p.z += p.vz * dt;
  for (const q of P) if (q !== p) { const ex = p.x - q.x, ez = p.z - q.z, e = Math.hypot(ex, ez); if (e < 1.2 && e > .01) { p.x += ex / e * (1.2 - e) * .5; p.z += ez / e * (1.2 - e) * .5; } }
  for (const w of walls) if (Math.abs(p.x - w.x) < 3 && Math.abs(p.z - w.z) < .8) p.z = w.z + (p.z > w.z ? .8 : -.8);
  p.x = cl(p.x, -HW + .6, HW - .6); p.z = cl(p.z, -length() + .6, length() - .6);
  const speed = Math.hypot(p.vx, p.vz); if (speed > .8) { let a = Math.atan2(p.vx, p.vz) - p.face; a = Math.atan2(Math.sin(a), Math.cos(a)); p.face += a * Math.min(1, dt * 10); }
}

function step(dt) {
  time -= dt; energy = Math.min(10, energy + dt * .6);
  if (!shrink && time <= 30) { shrink = true; note('MAYDON TORAYDI · GOL ×2'); tone(300, .8, .15, 'sawtooth', 900); }
  if (time <= 0) return finish();
  zones = zones.filter(z => { z.life -= dt; if (z.life <= 0) S.remove(z.m); return z.life > 0; });
  walls = walls.filter(w => { w.life -= dt; if (w.life <= 0) S.remove(w.m); return w.life > 0; });
  if (kickWait > 0) { kickWait -= dt; time += dt; return; }
  P.forEach(p => { p.stun = Math.max(0, p.stun - dt); ai(p, dt); });
  const L = length();
  if (B.owner) {
    const o = B.owner; B.x = o.x + Math.sin(o.face) * .95; B.z = o.z + Math.cos(o.face) * .95; B.y = .42; B.vx = o.vx; B.vz = o.vz;
    if (o.role !== 'GK') for (const q of P) if (q.team !== o.team && q.stun <= 0 && Math.hypot(q.x - B.x, q.z - B.z) < 1.25 && Math.random() < dt * 2.6) { o.stun = .9; own(q); tone(90, .1, .2); break; }
  } else {
    B.free -= dt; B.x += B.vx * dt; B.z += B.vz * dt; B.y += B.vy * dt; B.vy -= 16 * dt;
    if (B.y < .42) { B.y = .42; B.vy = Math.abs(B.vy) > 2 ? -B.vy * .5 : 0; }
    const f = Math.exp(-dt * (B.y < .5 ? .75 : .15)); B.vx *= f; B.vz *= f;
    if (Math.abs(B.x) > HW - .4) { B.x = cl(B.x, -HW + .4, HW - .4); B.vx *= -.75; }
    for (const w of walls) if (Math.abs(B.x - w.x) < 3 && Math.abs(B.z - w.z) < .7 && B.y < 2.2) { B.vz = Math.abs(B.vz) * (B.z > w.z ? 1 : -1) * .7; B.z = w.z + (B.z > w.z ? .71 : -.71); tone(220, .1); }
    if (Math.abs(B.z) > L - .1) {
      const side = B.z > 0 ? 1 : -1;
      if (Math.abs(B.x) < GW - .2 && B.y < GH) return goal(side < 0 ? 0 : 1);
      B.z = side * (L - .1); B.vz *= -.55; if (B.shot) { note('Yonidan!'); B.shot = false; }
    }
    for (const p of P) {
      const d = Math.hypot(p.x - B.x, p.z - B.z), gk = p.role === 'GK';
      if (p.stun > 0 || (B.free > 0 && p === B.last) || d > (gk ? 2.3 : 1.15) || B.y > (gk ? 3.2 : 1.9) || (B.free > 0 && !gk)) continue;
      if (gk && B.shot && B.last.team !== p.team) {
        if (Math.random() < (p.team ? .86 : .84)) { own(p); note(p.team ? 'Darvozabon ushladi' : 'SARDOR SEYV! 🧤'); tone(500, .15); } else { p.stun = .25; B.vz *= -.45; B.vx += rand(-9, 9); B.shot = false; B.last = p; B.free = .2; }
      } else own(p);
      break;
    }
  }
}
function goal(team) {
  const pts = shrink ? 2 : 1; score[team] += pts; scorer = B.last; state = 'goal'; goalT = 0; shrinkNext = shrink;
  $('score').textContent = score.join(' : '); $('gol').innerHTML = `GOOOL!<small>${scorer.name}${pts > 1 ? ' · ×2' : ''}</small>`; $('gol').className = 'on';
  tone(220, 1.1, .12, 'sawtooth', 440); if (roar) { roar.gain.setTargetAtTime(1.4, ac.currentTime, .1); roar.gain.setTargetAtTime(.25, ac.currentTime + 1.8, .5); }
  burst(B.x, B.z);
}
let shrinkNext;
function finish() {
  state = 'end'; time = 0; tone(1900, .7, .1);
  $('res').textContent = score[0] > score[1] ? 'G‘ALABA! 🏆' : score[0] < score[1] ? 'MAG‘LUBIYAT' : 'DURANG';
  $('stat').innerHTML = `<b style="font-size:44px">${score.join(' : ')}</b><br>Zarbalaringiz: ${shots}`;
  endTimer = setTimeout(() => $('end').hidden = false, 700);
}
const confetti = Array.from({ length: 160 }, (_, i) => { const m = mesh(new T.PlaneGeometry(.3, .18), new T.MeshBasicMaterial({ color: [0xffd23f, 0xffffff, 0x3d8bff, 0xff4757][i % 4], side: T.DoubleSide })); m.visible = false; return m; });
function burst(x, z) { confetti.forEach(c => { c.visible = true; c.position.set(x + rand(-1, 1), 1, z); c.userData = { vx: rand(-6, 6), vy: rand(6, 16), vz: rand(-5, 5) }; }); }

// ---------- input ----------
const ray = new T.Raycaster(), floor = new T.Plane(new T.Vector3(0, 1, 0), 0), hit = new T.Vector3();
const marker = mesh(new T.RingGeometry(.5, .75, 24), new T.MeshBasicMaterial({ color: 0xffd23f, transparent: true, depthWrite: false }), 0, .08, 0); marker.rotation.x = -Math.PI / 2; marker.visible = false;
const COST = { speed: 3, wall: 4, ice: 5 };
function tap(x, z) {
  if (state !== 'play') return;
  marker.position.set(x, .08, z); marker.visible = true; marker.userData.t = .6;
  if (card) {
    if (energy < COST[card]) return note('Energiya yetmaydi');
    energy -= COST[card];
    if (card === 'wall') { const m = mesh(new T.BoxGeometry(6, 1.8, .6), new T.MeshLambertMaterial({ color: 0xd07a2f, emissive: 0x3a1d05 }), x, .9, z); m.castShadow = true; walls.push({ x, z, m, life: 6 }); }
    else zone(card, x, z, card === 'ice' ? 4.5 : 5, card === 'ice' ? 3 : 5);
    tone(card === 'ice' ? 1200 : 600, .25, .1, 'sine', card === 'ice' ? 300 : 1400); card = null; return;
  }
  const o = B.owner; if (!o || o.team) return;
  const mates = P.filter(m => !m.team && m !== o); passTo(o, near(mates, x, z));
}
R.domElement.addEventListener('pointerdown', e => { ray.setFromCamera({ x: e.clientX / innerWidth * 2 - 1, y: 1 - e.clientY / innerHeight * 2 }, C); if (ray.ray.intersectPlane(floor, hit)) tap(cl(hit.x, -HW, HW), cl(hit.z, -HL, HL)); });
document.querySelectorAll('.c').forEach(b => b.onclick = () => { card = card === b.dataset.c ? null : b.dataset.c; if (card) note('Maydonni bosing'); });
$('shot').onclick = () => { const o = B.owner; if (state === 'play' && o && !o.team) { if (range(o) > 22) return note('Juda uzoq!'); shoot(o); } };
$('go').onclick = $('again').onclick = begin;

// ---------- frame ----------
let last = 0, clock = 0; const look = new T.Vector3(0, 0, -2), camT = new T.Vector3();
function frame(ms) {
  requestAnimationFrame(frame);
  const dt = Math.min(.05, (ms - last) / 1000 || 0); last = ms; clock += dt; draw(dt);
}
function draw(dt) {
  if (state === 'play') step(dt);
  else if (state === 'goal') { goalT += dt; if (goalT > 3) { $('gol').className = ''; confetti.forEach(c => c.visible = false); reset(scorer.team ? 0 : 1); state = 'play'; if (time <= 0) finish(); } }
  P.forEach(p => {
    const sp = Math.hypot(p.vx, p.vz), moving = state === 'play' ? sp : 0, w = cl((moving - 1) / 3, 0, 1);
    p.a.setEffectiveWeight(w); p.b.setEffectiveWeight(1 - w); p.a.timeScale = cl(moving / 5, .7, 1.4); p.b.timeScale = moving > .5 ? 1 : .25;
    p.mx.update(dt); p.g.position.set(p.x, state === 'goal' && p.team === scorer.team ? Math.abs(Math.sin(goalT * 8 + p.i)) * .9 : 0, p.z); p.g.children[0].rotation.y = p.face;
    const has = B.owner === p; p.g.children[2].visible = state !== 'goal'; p.g.children[1].scale.setScalar(has ? 1.35 + Math.sin(clock * 9) * .12 : 1); p.g.children[1].material.opacity = has ? 1 : .65;
  });
  ballM.position.set(B.x, B.y, B.z); ballM.rotation.x += B.vz * dt * 2; ballM.rotation.z -= B.vx * dt * 2;
  const fast = !B.owner && Math.hypot(B.vx, B.vz) > 17;
  for (let i = trail.length - 1; i >= 0; i--) { trail[i].position.copy(i ? trail[i - 1].position : ballM.position); trail[i].visible = fast; }
  confetti.forEach(c => { if (!c.visible) return; const u = c.userData; u.vy -= 14 * dt; c.position.x += u.vx * dt; c.position.y = Math.max(.1, c.position.y + u.vy * dt); c.position.z += u.vz * dt; u.vx *= .99; c.rotation.x += dt * 9; c.rotation.y += dt * 7; });
  walls.forEach(w => w.m.scale.y = Math.min(1, w.m.scale.y + dt * 6));
  if (marker.visible) { marker.userData.t -= dt; marker.material.opacity = marker.userData.t / .6; marker.visible = marker.userData.t > 0; }
  sidelines(); crowd(clock, state === 'goal');
  // camera: broadcast view from behind your goal, close orbit on the scorer after a goal
  const tall = C.aspect < .7;
  if (state === 'goal') { const a = goalT * .7 - .6; camT.set(scorer.x + Math.sin(a) * 14, 6, scorer.z + Math.cos(a) * 14); C.position.lerp(camT, Math.min(1, dt * 4)); look.lerp(camT.set(scorer.x, 2, scorer.z), Math.min(1, dt * 8)); }
  else if (state === 'menu') { camT.set(Math.sin(clock * .15) * 20, 11, 26); C.position.lerp(camT, Math.min(1, dt * 2 || 1)); look.set(0, 1, -4); }
  else { const fz = cl(B.z * .55, -9, 9); camT.set(B.x * .22, tall ? 23 : 19, fz + (tall ? 22 : 23)); C.position.lerp(camT, Math.min(1, dt * 3)); look.lerp(camT.set(B.x * .3, 0, fz - 1), Math.min(1, dt * 4)); }
  C.lookAt(look);
  if (time !== undefined) { const s = Math.ceil(Math.max(0, time)); $('time').textContent = Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); $('en').firstChild.style.width = energy * 10 + '%';
    document.querySelectorAll('.c').forEach(b => { b.classList.toggle('on', card === b.dataset.c); b.classList.toggle('no', energy < COST[b.dataset.c]); }); $('shot').classList.toggle('no', !(B.owner && !B.owner.team)); }
  R.render(S, C);
}
let lines;
function sidelines() {                            // glowing limit lines while the pitch is shrunk
  if (!lines) lines = [-1, 1].map(s => mesh(new T.BoxGeometry(HW * 2, .12, .35), new T.MeshBasicMaterial({ color: 0xff4757 }), 0, .08, s * (HL - 4)));
  lines.forEach(l => l.visible = !!shrink && state !== 'menu');
}
window.__g = { begin, tap, shoot: () => $('shot').click(), B, P, get: () => ({ state, time, score }), sim: s => { for (let i = 0; i < s * 30; i++) { if (state === 'play') step(1 / 30); else if (state === 'goal') { state = 'play'; reset(scorer.team ? 0 : 1); } } } };
load().then(() => requestAnimationFrame(frame)).catch(e => { $('go').textContent = 'Yuklanmadi'; console.error(e); });
})();
