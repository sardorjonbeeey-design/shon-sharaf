// Match rules, no graphics (GAME_LOGIC.md). 30 steps a second, no Math.random: same inputs, same match.
// Pitch: x from -20 to 20 (team 0 attacks +x), y from -13 to 13, z is height.
export const DT = 1 / 30, LX = 20, LY = 13, GY = 4, GZ = 2.6;
export const HEROES = {
  ice:       { name: 'Ice',     role: 'Midfielder', speed: 3, shot: 3, pass: 4, tackle: 2, charge: 60, power: 'Glass Pitch',   tip: 'Rivals near you slip and cannot tackle' },
  fire:      { name: 'Fire',    role: 'Striker',    speed: 3, shot: 5, pass: 2, tackle: 2, charge: 70, power: 'Comet Shot',    tip: 'With the ball: a very fast shot' },
  stone:     { name: 'Stone',   role: 'Keeper',     speed: 1, shot: 3, pass: 3, tackle: 5, charge: 60, power: 'Mountain',      tip: 'A wall closes your goal against low shots' },
  lightning: { name: 'Thunder', role: 'Striker',    speed: 5, shot: 3, pass: 2, tackle: 2, charge: 50, power: 'Three Places',  tip: 'With the ball: two copies fool the rivals' },
  water:     { name: 'Water',   role: 'Midfielder', speed: 4, shot: 2, pass: 3, tackle: 3, charge: 60, power: 'Tidal Ride',    tip: 'With the ball: ride 10 m, nobody can stop you' },
  wind:      { name: 'Wind',    role: 'Striker',    speed: 3, shot: 4, pass: 4, tackle: 1, charge: 60, power: 'Paper Ball',    tip: 'Right after your shot: bend it with the stick' },
  sand:      { name: 'Sand',    role: 'Defender',   speed: 3, shot: 2, pass: 3, tackle: 4, charge: 60, power: 'Quicksand',     tip: 'Pulls rivals and a loose ball to you' },
  shadow:    { name: 'Shadow',  role: 'Midfielder', speed: 4, shot: 2, pass: 4, tackle: 2, charge: 50, power: 'Swap',          tip: 'Swap places with the rival you face, and take his ball' },
  tree:      { name: 'Tree',    role: 'Keeper',     speed: 1, shot: 2, pass: 5, tackle: 4, charge: 60, power: 'Living Net',    tip: 'A net catches chips and passes' },
  iron:      { name: 'Iron',    role: 'Defender',   speed: 2, shot: 3, pass: 2, tackle: 5, charge: 70, power: 'Polarity',      tip: 'Pulls the ball to you, then pushes rivals away' },
};
export const isKeeper = h => HEROES[h].role === 'Keeper';
const LEVELS = { easy: { think: .5, fill: .6, run: .88, aim: 1.5, react: .38 }, normal: { think: .28, fill: .85, run: .96, aim: .75, react: .25 }, hard: { think: .14, fill: 1, run: 1, aim: .35, react: .17 } };
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, hyp = (x, y) => Math.sqrt(x * x + y * y), dist = (a, b) => hyp(a.x - b.x, a.y - b.y);
const unit = (x, y) => { const l = hyp(x, y) || 1; return [x / l, y / l]; };
// distance from point p to the segment a-b, and how far along it is (0..1)
const toLine = (p, a, b) => { const dx = b.x - a.x, dy = b.y - a.y, t = clamp(((p.x - a.x) * dx + (p.y - a.y) * dy) / (dx * dx + dy * dy || 1), 0, 1); return [hyp(p.x - a.x - dx * t, p.y - a.y - dy * t), t]; };

export function createMatch({ me = 'ice', level = 'normal', seed = 1, length = 90 } = {}) {
  let r = seed * 7919 + 17; const rnd = () => (r = (r * 48271) % 2147483647) / 2147483647;
  const pick = (list, n, not = []) => { const a = list.filter(h => !not.includes(h)), o = []; while (o.length < n) o.push(a.splice(Math.floor(rnd() * a.length), 1)[0]); return o; };
  const field = Object.keys(HEROES).filter(h => !isKeeper(h));
  const mk = team => { const mine = team === 0 && me; const k = mine && isKeeper(me) ? me : pick(['stone', 'tree'], 1)[0]; const f = mine && !isKeeper(me) ? [me, ...pick(field, 2, [me])] : pick(field, 3); return [k, ...f]; };
  const m = { t: 0, clock: length, length, score: [0, 0], phase: 'kickoff', wait: 1.6, golden: false, over: false, effects: [], events: [], level, players: [], kick: 0, stats: { shots: [0, 0], saves: [0, 0], powers: [0, 0] },
    ball: { x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, owner: null, kind: '', by: null, since: 9, prev: null, bend: 0, bx: 0, by2: 0 } };
  for (const team of [0, 1]) mk(team).forEach((hero, i) => m.players.push({ id: m.players.length, team, hero, h: HEROES[hero], slot: i, keeper: i === 0, human: team === 0 && hero === me, x: 0, y: 0, vx: 0, vy: 0, fx: team ? -1 : 1, fy: 0, charge: 0, wind: 0, open: 0, stun: 0, slide: 0, slideCd: 0, ring: 0, safe: 0, held: 0, think: rnd() * .3, react: 0, ride: 0, act: '', actT: 0, goals: 0, assists: 0, saves: 0, want: 0, tx: 0, ty: 0, out: false }));
  m.me = m.players.find(p => p.human) || null; m.rnd = rnd; m.L = LEVELS[level];
  kickoff(m, 0); return m;
}
const say = (m, type, p, more) => m.events.push({ type, id: p ? p.id : -1, ...more });
const act = (p, a) => { p.act = a; p.actT = 0; };
const attack = p => p.team ? -1 : 1;                      // direction of attack
const active = p => !p.out && p.stun <= 0 && p.slide <= 0;

function kickoff(m, team) {
  const S = [[-18.6, 0], [-9, 0], [-4.5, -6], [-4.5, 6]];
  for (const p of m.players) { if (p.wind) p.charge = 1; const s = attack(p), [x, y] = S[p.slot]; Object.assign(p, { x: x * s, y, vx: 0, vy: 0, fx: s, fy: 0, stun: 0, slide: 0, ring: 0, wind: 0, open: 0, ride: 0, held: 0, safe: 0, want: 0, react: 0 }); if (p.act !== '') act(p, ''); }
  const mine = m.players.filter(p => p.team === team && !p.keeper), k = mine.find(p => p.human) || mine[1]; k.x = -.7 * attack(k); k.y = 0;
  m.effects = []; Object.assign(m.ball, { x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, owner: null, kind: '', bend: 0 }); take(m, k); k.safe = 1.2; m.phase = 'kickoff'; m.wait = 1.6;
}
function take(m, p) {
  const b = m.ball, shot = b.kind === 'shot' && b.by && b.by.team !== p.team;
  if (b.by && b.by.team === p.team && b.by !== p) b.prev = b.by; else if (!b.by || b.by.team !== p.team) b.prev = null;
  if (p.keeper && shot) { p.saves++; m.stats.saves[p.team]++; p.charge = Math.min(1, p.charge + .1); say(m, 'save', p); act(p, 'catch'); }
  Object.assign(b, { owner: p, z: 0, vx: 0, vy: 0, vz: 0, kind: '', bend: 0, by: p, since: 9 }); p.ring = 0; p.safe = Math.max(p.safe, .5); p.held = 0; p.want = 0; p.think = Math.max(p.think, .12);
}
function kick(m, p, dx, dy, speed, vz, kind) {
  const b = m.ball, [ux, uy] = unit(dx, dy); Object.assign(b, { owner: null, x: clamp(p.x + ux * .7, -LX + .1, LX - .1), y: p.y + uy * .7, z: .1, vx: ux * speed, vy: uy * speed, vz, kind, by: p, since: 0, bend: 0 }); p.fx = ux; p.fy = uy; p.ring = 0; act(p, kind === 'shot' ? 'shot' : 'pass'); say(m, kind, p);
}
export const shotSpeed = p => 20 + 2 * p.h.shot, passSpeed = p => 14 + 2 * p.h.pass;
export const nearestRival = (m, p) => Math.min(...m.players.filter(q => q.team !== p.team && !q.out).map(q => dist(p, q)));
export const swing = (m, p) => nearestRival(m, p) < 2 ? .2 * Math.sin(m.t * 6.5) : 0;    // pressure moves the aim
export function autoAim(m, p) { // the corner that is further from the keeper
  const k = m.players.find(q => q.team !== p.team && q.keeper), gx = LX * attack(p), s = k && !k.out && Math.abs(k.y) > .15 ? -Math.sign(k.y) : (p.y > 0 ? -1 : 1); return [gx - p.x, s * 3.1 - p.y];
}
function shoot(m, p, dx, dy, chip) {
  const a = swing(m, p), c = Math.cos(a), s = Math.sin(a); [dx, dy] = unit(dx * c - dy * s, dx * s + dy * c); let v = shotSpeed(p), vz = 0;
  if (chip) { v *= .7; const t = Math.max(.35, Math.abs(LX * attack(p) - p.x) / Math.max(4, Math.abs(dx) * v)); vz = Math.min(11, (2.1 + 7 * t * t) / t); }
  m.stats.shots[p.team]++; kick(m, p, dx, dy, v, vz, 'shot'); m.ball.chip = chip;
}
export function passTarget(m, p, dx, dy) {
  const [ux, uy] = unit(dx, dy); let best = null, bs = -9;
  for (const q of m.players) if (q.team === p.team && q !== p && !q.out) { const d = dist(p, q), dot = ((q.x - p.x) * ux + (q.y - p.y) * uy) / (d || 1), s = dot * 2 - d * .03 - (q.keeper ? .7 : 0); if (s > bs) { bs = s; best = q; } }
  return best;
}
function passTo(m, p, q) { const v = passSpeed(p), t = dist(p, q) / v, x = clamp(q.x + q.vx * t, -LX + 1, LX - 1), y = clamp(q.y + q.vy * t, -LY + .7, LY - .7); kick(m, p, x - p.x, y - p.y, v, 0, 'pass'); }
function lane(m, p, to) { // how free the line is: distance of the nearest rival to it
  let d = 9; for (const q of m.players) if (q.team !== p.team && !q.out) { const [l, t] = toLine(q, p, to); if (t > .05) d = Math.min(d, l + (t > .97 ? .4 : 0)); } return d;
}
function lose(m, p, q) { p.stun = .35; p.wind && cancel(m, p); act(p, 'lose'); q.charge = Math.min(1, q.charge + .1); take(m, q); m.ball.prev = null; say(m, 'tackle', q); }
function cancel(m, p) { p.wind = 0; p.charge = .5; say(m, 'cancel', p); }

// ---------- powers
export function canPower(m, p) {
  if (p.charge < 1 || !active(p) || p.wind || m.phase !== 'play' || m.effects.some(e => e.team === p.team) || m.players.some(q => q.team === p.team && q.wind)) return false;
  const b = m.ball, has = b.owner === p;
  switch (p.hero) {
    case 'fire': case 'lightning': case 'water': return has;
    case 'stone': return p.x * attack(p) < -LX + 7;
    case 'tree': return p.x * attack(p) < 0;
    case 'wind': return !b.owner && b.by === p && b.kind === 'shot' && b.since < 1;
    case 'iron': return dist(p, b) < 8 && !has && !(b.kind === 'shot' && !b.owner) && !(b.owner && (b.owner.team === p.team || b.owner.keeper));
    case 'shadow': return !!swapTarget(m, p);
    default: return true;
  }
}
function swapTarget(m, p) { let best = null, bs = 0; for (const q of m.players) if (q.team !== p.team && !q.keeper && !q.out) { const d = dist(p, q), dot = ((q.x - p.x) * p.fx + (q.y - p.y) * p.fy) / (d || 1); if (d < 12 && dot > .5) { const s = dot + (m.ball.owner === q ? 1 : 0) - d * .02; if (s > bs) { bs = s; best = q; } } } return best; }
function startPower(m, p) { if (!canPower(m, p)) return; p.charge = 0; m.stats.powers[p.team]++; say(m, 'power', p, { name: p.h.power }); act(p, 'power'); if (p.hero === 'wind') { p.wind = 0; firePower(m, p); } else p.wind = .4; }
function firePower(m, p) {
  const b = m.ball, s = attack(p), add = (type, t, o) => m.effects.push({ type, team: p.team, id: p.id, x: p.x, y: p.y, t, full: t, ...o }); p.open = .5; say(m, 'effect', p);
  switch (p.hero) {
    case 'ice': add('ice', 3, { r: 5 }); break;
    case 'sand': add('sand', 3, { r: 4 }); break;
    case 'stone': add('wall', 2, { x: -s * (LX - .5), y: 0 }); break;
    case 'tree': add('net', 3, { r: 3.2 }); break;
    case 'lightning': add('copies', 2.5); break;
    case 'water': if (b.owner === p) { p.ride = .9; const [x, y] = unit(p.fx, p.fy); p.rx = x; p.ry = y; p.open = 0; add('wave', .9); } break;
    case 'wind': b.bend = 1.2; add('bend', 1.2); break;
    case 'fire': if (b.owner === p) { const [ax, ay] = p.aim || autoAim(m, p); const x = p.x, y = p.y; kick(m, p, ax, ay, 40, 0, 'shot'); m.stats.shots[p.team]++; b.chip = false; const [ux, uy] = unit(ax, ay), n = Math.min(26, Math.abs((LX * s - x) / (ux || .01))); add('fire', 2, { x, y, x2: x + ux * n, y2: y + uy * n }); } break;
    case 'shadow': { const q = swapTarget(m, p); if (q) { add('swap', .5, { x2: q.x, y2: q.y }); const had = b.owner === q; [p.x, q.x] = [q.x, p.x]; [p.y, q.y] = [q.y, p.y]; q.stun = .25; if (had) { take(m, p); b.prev = null; } } break; }
    case 'iron': if (!(b.owner && (b.owner.keeper || b.owner.team === p.team)) && dist(p, b) < 11) { if (b.owner) b.owner.stun = .3; take(m, p); b.prev = null; for (const q of m.players) if (q.team !== p.team && !q.out && dist(p, q) < 4.5) { const [x, y] = unit(q.x - p.x, q.y - p.y); q.x += x * 1.2; q.y += y * 1.2; q.vx = x * 12; q.vy = y * 12; q.stun = .4; } add('push', .5, { r: 4 }); } break;
  }
}

// ---------- bots: they give the same orders as a person: {x, y, pass, shoot, chip, power, aim}
function bot(m, p, dt) {
  const b = m.ball, s = attack(p), L = m.L, o = { x: 0, y: 0 }, go = (x, y, near = .3) => { const dx = x - p.x, dy = y - p.y, d = hyp(dx, dy); if (d > near) { const k = Math.min(1, d / 1.2); [o.x, o.y] = unit(dx, dy); o.x *= k; o.y *= k; } };
  p.think -= dt; const now = p.think <= 0; if (now) p.think = L.think * (.8 + .4 * m.rnd());
  const mates = m.players.filter(q => q.team === p.team && q !== p && !q.out), rivals = m.players.filter(q => q.team !== p.team && !q.out), near = Math.min(...rivals.map(q => dist(p, q)));
  if (p.keeper) return keeper(m, p, o, go, now, rivals, mates);
  if (b.owner === p) {
    const gd = hyp(LX * s - p.x, p.y), aim = autoAim(m, p), wide = Math.abs(p.y) > 8 && gd < 6, corner = { x: LX * s, y: p.y + aim[1] };
    if (now) {
      if (p.hero === 'fire' && canPower(m, p) && gd < 24 && near > 1.8) { o.power = true; o.aim = aim; return o; }
      const free = lane(m, { ...p, team: p.team }, { x: LX * s * .93, y: corner.y * .95 });
      if (gd < 15 && !wide && (free > .9 && (gd < 11 || near < 3) || gd < 6.5)) { const e = L.aim * (m.rnd() * 2 - 1) - L.aim * .5 * Math.sign(corner.y); if (canPower(m, p) && p.hero === 'fire') o.power = true; else { o.shoot = true; o.aim = [aim[0], aim[1] + e]; const k = rivals.find(q => q.keeper); o.chip = !!k && Math.abs(k.x) < LX - 3.2 && gd > 6; } return o; }
      let best = null, bs = near < 2.4 ? .8 : 3.4;
      for (const q of mates) { if (q.keeper && near > 2) continue; const d = dist(p, q), f = lane(m, p, q), opn = Math.min(...rivals.map(z => dist(z, q))), v = (q.x - p.x) * s * .16 + Math.min(opn, 5) * .35 + Math.min(f, 3) * .7 - (f < 1 ? 4 : 0) - (q.keeper ? 2 : 0) - (d < 3 ? 2 : 0) + (q.want > 0 ? 3 : 0); if (v > bs) { bs = v; best = q; } }
      if (best && p.held > (near < 2.4 ? .45 : 1.3)) { o.passTo = best; return o; }
      if (near < 3.2 && p.hero !== 'fire' && canPower(m, p)) o.power = true;
    }
    let tx = LX * s * .9 - p.x, ty = clamp(-p.y, -5, 5) * .5; [tx, ty] = unit(tx, ty);
    for (const q of rivals) { const d = dist(p, q); if (d < 4) { const [ax, ay] = unit(p.x - q.x, p.y - q.y), side = Math.sign(tx * ay - ty * ax) || 1, w = (4 - d) / 4; tx += ax * w * .9 - ty * side * w * .9; ty += ay * w * .9 + tx * side * w * .5; } }
    if (Math.abs(p.y) > LY - 1.5) ty -= Math.sign(p.y) * .8; [o.x, o.y] = unit(tx, ty); return o;
  }
  if (p.hero === 'wind' && canPower(m, p)) { o.power = true; return o; }
  const loose = !b.owner, side = p.slot === 2 ? -1 : p.slot === 3 ? 1 : 0;
  if (loose || b.owner.team !== p.team) {
    const T = loose ? { x: clamp(b.x + b.vx * .35, -LX + .5, LX - .5), y: clamp(b.y + b.vy * .35, -LY + .5, LY - .5) } : spot(m, p, b.owner);
    const rank = q => dist(q, T) + ((q.x - T.x) * s > 0 && !loose ? 2 : 0), order = [p, ...mates.filter(q => !q.keeper && !q.human && active(q))].sort((a, c) => rank(a) - rank(c));
    const ours = loose && b.kind === 'pass' && b.by.team === p.team;
    if (now && p.charge >= 1 && !loose && b.owner && !b.owner.keeper) { const d = dist(p, b.owner), h = p.hero; if ((h === 'ice' && d < 4.2) || (h === 'sand' && d < 3.6) || (h === 'iron' && d < 7) || (h === 'shadow' && d < 11)) o.power = true; }
    if (order[0] === p || (ours && order[1] === p && false)) {
      if (!loose && b.owner.keeper) go(LX * s * .35, b.owner.y * .5 + side * 3); else { const lead = loose ? 0 : .18; go(T.x + (loose ? 0 : b.owner.vx * lead - s * .5), T.y + (loose ? 0 : b.owner.vy * lead), .15); if (now && !loose && m.level !== 'easy' && p.slideCd <= 0 && b.owner.safe <= 0) { const d = dist(p, b.owner); if (d > 1.6 && d < 2.7 && m.rnd() < (m.level === 'hard' ? .22 : .1)) { o.slide = true; o.aim = [b.owner.x + b.owner.vx * .22 - p.x, b.owner.y + b.owner.vy * .22 - p.y]; } } }
    } else if (p.slot === 1) { const gx = -LX * s; go(gx + (T.x - gx) * .45, T.y * .55); }
    else { const mk = rivals.filter(q => !q.keeper && q !== b.owner).sort((a, c) => (Math.abs(a.y - side * 6) - Math.abs(c.y - side * 6)))[0]; if (mk && !ours) go(mk.x - s * 1.4, mk.y * .9); else go(b.x + 5 * s, side * 6.5); }
    return o;
  }
  // our ball: open up
  const c = b.owner, bx = c.keeper ? -7 * s : c.x; let tx, ty; if (p.slot === 1) { tx = bx - 6 * s; ty = c.slot === 1 ? side : -c.y * .35; } else { tx = bx + (6.5 + (p.slot === 2 ? 1.5 : 0)) * s; ty = side * 6.3; }
  if (c.slot === p.slot) ty = 0; const f = rivals.reduce((a, q) => dist(q, { x: tx, y: ty }) < dist(a, { x: tx, y: ty }) ? q : a); if (dist(f, { x: tx, y: ty }) < 2.5) ty += Math.sign(ty - f.y || 1) * 1.8;
  go(clamp(tx, -LX + 3, LX - 4), clamp(ty, -LY + 1.5, LY - 1.5), .8); return o;
}
function spot(m, p, c) { // copies: a bot may run after the wrong one
  const e = m.effects.find(z => z.type === 'copies' && z.id === c.id); if (!e || p.id % 3 === 0) return c; const k = p.id % 3 === 1 ? 1 : -1; return { x: c.x - c.fy * 2.2 * k, y: c.y + c.fx * 2.2 * k };
}
function keeper(m, p, o, go, now, rivals, mates) {
  const b = m.ball, s = attack(p), gx = -LX * s;
  if (b.owner === p) { if (p.held > .9 && now) { const best = mates.map(q => [Math.min(lane(m, p, q), 3) + Math.min(...rivals.map(z => dist(z, q))) * .3 + (q.want > 0 ? 1.5 : 0), q]).sort((a, c) => c[0] - a[0])[0]; o.passTo = best[1]; } return o; }
  const toGoal = !b.owner && b.vx * s < -4 && hyp(b.vx, b.vy) > 9 && b.by && b.by.team !== p.team;
  if (toGoal) {
    p.react += DT; if (p.react < m.L.react) return o; const t = (p.x - b.x) / b.vx, y = b.y + b.vy * Math.max(0, t), z = b.z + b.vz * t - 7 * t * t;
    if (p.charge >= 1 && Math.abs(y) < 5 && (p.hero === 'stone' ? !b.chip && t < 1.2 && t > .42 : b.chip && t > .4)) o.power = true;
    if (Math.abs(y) < 5) { const dy = y - p.y; o.y = clamp(dy * 3, -1, 1); if (t < .32 && Math.abs(dy) > .9 && p.act !== 'dive') act(p, 'dive'); } return o;
  }
  p.react = 0; const T = b.owner || b, d = hyp(T.x - gx, T.y);
  if (!b.owner && d < 7 && hyp(b.vx, b.vy) < 9 && rivals.every(q => dist(q, b) > dist(p, b) - .4)) { go(b.x, b.y, .1); return o; }
  if (p.charge >= 1 && now && b.owner && b.owner.team !== p.team && d < (p.hero === 'stone' ? 9.5 : 12)) o.power = true;
  const [ux, uy] = unit(T.x - gx, T.y), out = clamp(d * .11, .9, 2.3); go(gx + ux * out, clamp(uy * out * 1.6, -2.9, 2.9), .12); return o;
}

// ---------- one step
export function step(m, input = {}) {
  const dt = DT, b = m.ball; m.events = []; if (m.over) return m; m.t += dt;
  for (const p of m.players) p.actT += dt;
  if (m.phase === 'goal') { m.wait -= dt; move(m, dt, {}); if (m.wait <= 0) { if (m.golden) return end(m); kickoff(m, m.kick); } return m; }
  if (m.phase === 'kickoff') { m.wait -= dt; if (m.wait <= 0) { m.phase = 'play'; say(m, 'whistle'); } return m; }
  m.clock -= dt;
  if (!m.golden && m.clock <= 0) { if (m.score[0] !== m.score[1]) return end(m); m.golden = true; m.clock = 40; say(m, 'golden'); }
  if (m.golden) { if (m.clock <= 20 && !m.open) { m.open = true; say(m, 'open'); for (const p of m.players) if (p.keeper && !p.human) { if (b.owner === p) { b.owner = null; b.by = null; } p.out = true; p.x = -LX * attack(p); p.y = LY + 3; } } if (m.clock <= 0) return end(m); }
  move(m, dt, input); physics(m, dt); return m;
}
function end(m) { m.over = true; m.phase = 'over'; m.clock = Math.max(0, m.clock); say(m, 'end'); return m; }
function move(m, dt, input) {
  const b = m.ball, fast = m.golden || m.clock <= 30 ? 2 : 1;
  for (const p of m.players) {
    if (p.out) continue;
    for (const k of ['open', 'stun', 'slideCd', 'safe', 'want', 'ride']) p[k] = Math.max(0, p[k] - dt);
    if (m.phase === 'play') p.charge = Math.min(1, p.charge + dt / p.h.charge * fast);
    if (b.owner === p) p.held += dt;
    let o = m.phase !== 'play' ? { x: 0, y: 0 } : p.human ? input : bot(m, p, dt); const has = b.owner === p;
    if (p.slide > 0) { p.slide -= dt; if (p.slide <= 0) { if (p.slideWon) p.stun = .1; else { p.stun = p.keeper ? .35 : .8; act(p, 'down'); } } p.x += p.vx * dt; p.y += p.vy * dt; bounds(p); continue; }
    if (p.wind > 0) { p.wind -= dt; p.vx *= .8; p.vy *= .8; if (p.wind <= 0) { p.wind = 0; firePower(m, p); } p.x += p.vx * dt; p.y += p.vy * dt; bounds(p); continue; }
    if (p.stun > 0) { p.vx *= .86; p.vy *= .86; p.x += p.vx * dt; p.y += p.vy * dt; bounds(p); continue; }
    if (p.ride > 0) { p.vx = p.rx * 11; p.vy = p.ry * 11; p.x += p.vx * dt; p.y += p.vy * dt; bounds(p); for (const q of m.players) if (q.team !== p.team && !q.out && dist(p, q) < 1.7) { const [x, y] = unit(q.x - p.x, q.y - p.y); q.vx = x * 9; q.vy = y * 9; q.stun = .5; } if (p.human && has && (o.shoot || o.pass)) p.ride = 0; else continue; }
    p.aim = o.aim;
    if (o.power) startPower(m, p); if (p.wind > 0) continue;
    if (has) { if (o.passTo) passTo(m, p, o.passTo); else if (o.pass) { const q = passTarget(m, p, o.x || p.fx, o.y || (o.x ? 0 : p.fy)); if (q) passTo(m, p, q); } else if (o.shoot) { const a = o.aim || autoAim(m, p); shoot(m, p, a[0], a[1], o.chip); } }
    else { if (o.pass) { p.want = 1.2; say(m, 'ask', p); } if ((o.slide || o.shoot) && p.slideCd <= 0) { const [x, y] = o.aim ? unit(o.aim[0], o.aim[1]) : unit(o.x || p.fx, o.y || (o.x ? 0 : p.fy)); p.fx = x; p.fy = y; p.vx = x * 11; p.vy = y * 11; p.slide = .28; p.slideCd = 1.6; p.slideWon = false; act(p, p.keeper ? 'dive' : 'slide'); continue; } }
    let vmax = (5 + .4 * p.h.speed) * (b.owner === p ? .9 : 1) * (p.human ? 1 : m.L.run) * (p.open > 0 ? .4 : 1); if (p.keeper && !p.human && !b.owner) vmax = 6; if (b.owner === p && p.keeper) vmax *= .4;
    let ix = o.x || 0, iy = o.y || 0; const l = hyp(ix, iy); if (l > 1) { ix /= l; iy /= l; } const icy = m.effects.some(e => e.type === 'ice' && e.team !== p.team && dist(p, e) < e.r), k = 1 - Math.exp(-dt * (icy ? .5 : 11));
    p.vx += (ix * vmax - p.vx) * k; p.vy += (iy * vmax - p.vy) * k; if (l > .15 && !icy) { const [x, y] = unit(ix, iy), q = 1 - Math.exp(-dt * 14); [p.fx, p.fy] = unit(p.fx + (x - p.fx) * q + 1e-4, p.fy + (y - p.fy) * q); }
    for (const e of m.effects) if (e.type === 'sand' && e.team !== p.team) { const d = dist(p, e); if (d < e.r && d > .3) { p.vx += (e.x - p.x) / d * 26 * dt; p.vy += (e.y - p.y) / d * 26 * dt; p.vx *= .9; p.vy *= .9; } }
    const ox = p.x, oy = p.y; p.x += p.vx * dt; p.y += p.vy * dt;
    for (const e of m.effects) if (e.type === 'fire' && e.team !== p.team && !p.keeper) { const [d] = toLine(p, e, { x: e.x2, y: e.y2 }); if (d < .7) { const c = Math.sign((e.x2 - e.x) * (oy - e.y) - (e.y2 - e.y) * (ox - e.x)) || 1, [ux, uy] = unit(e.x2 - e.x, e.y2 - e.y); p.x += -uy * c * (.72 - d); p.y += ux * c * (.72 - d); } }
    bounds(p);
  }
  const P = m.players; for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const a = P[i], c = P[j]; if (a.out || c.out) continue; const d = dist(a, c); if (d < .9 && d > 0) { const x = (a.x - c.x) / d * (.9 - d) / 2, y = (a.y - c.y) / d * (.9 - d) / 2; a.x += x; a.y += y; c.x -= x; c.y -= y; } }
}
function bounds(p) { p.x = clamp(p.x, -LX + .4, LX - .4); p.y = clamp(p.y, -LY + .4, LY - .4); }
function physics(m, dt) {
  const b = m.ball; for (const e of m.effects) e.t -= dt; for (const e of m.effects) if (e.type === 'copies' || e.type === 'wave') { const p = m.players[e.id]; if (b.owner !== p) e.t = 0; e.x = p.x; e.y = p.y; } m.effects = m.effects.filter(e => e.t > 0);
  const slideHit = q => q.slide > 0 && !q.slideWon && dist(q, b) < 1.15 && b.z < 1;
  if (b.owner) {
    const p = b.owner; b.x = clamp(p.x + p.fx * .7, -LX + .1, LX - .1); b.y = clamp(p.y + p.fy * .7, -LY + .15, LY - .15); b.z = 0; b.vx = p.vx; b.vy = p.vy; if (p.keeper || p.ride > 0) return;
    for (const q of m.players) if (q.team !== p.team && slideHit(q) && p.safe <= 0) { q.slideWon = true; lose(m, p, q); return; }
    let sum = 0, who = null, top = 0; for (const q of m.players) if (q.team !== p.team && active(q) && !q.wind && dist(p, q) < 1.5 && !m.effects.some(e => e.type === 'ice' && e.team !== q.team && dist(q, e) < e.r)) { const f = 1 / (1.2 - .15 * (q.h.tackle - 3)) * (q.human ? 1 : m.L.fill); sum = sum ? sum + f * .4 : f; if (f > top) { top = f; who = q; } }
    if (who && p.safe <= 0) { p.ring += sum * dt; if (p.ring >= 1) lose(m, p, who); } else p.ring = Math.max(0, p.ring - dt * 1.2); return;
  }
  const N = 5, h = dt / N; b.since += dt;
  if (b.bend > 0) { b.bend -= dt; const p = b.by, i = m.bendInput || [0, 0]; let ax, ay; if (p.human) [ax, ay] = i; else { const k = m.players.find(q => q.team !== p.team && q.keeper); ax = 0; ay = Math.sign(3 * (k && k.y > b.y ? -1 : 1) - b.y); } b.vx += ax * 34 * dt; b.vy += ay * 34 * dt; }
  for (const e of m.effects) if (e.type === 'sand' && b.z < 1) { const d = dist(b, e); if (d < e.r && d > .2) { b.vx = b.vx * .9 + (e.x - b.x) / d * 1.6; b.vy = b.vy * .9 + (e.y - b.y) / d * 1.6; } }
  for (let i = 0; i < N; i++) {
    b.x += b.vx * h; b.y += b.vy * h; b.z += b.vz * h; if (b.z > 0 || b.vz > 0) b.vz -= 14 * h; if (b.z <= 0) { b.z = 0; b.vz = b.vz < -2 ? -b.vz * .5 : 0; }
    const f = Math.exp(-h * (b.z > .05 ? .1 : b.kind === 'shot' ? .35 : .6)); b.vx *= f; b.vy *= f;
    if (Math.abs(b.y) > LY - .15) { b.y = Math.sign(b.y) * (LY - .15); b.vy *= -.7; }
    const w = m.effects.find(e => e.type === 'wall' && Math.sign(e.x) === Math.sign(b.x)); if (w && b.z < 1.7 && Math.abs(b.y) < 4.4 && Math.abs(b.x) > Math.abs(w.x) - .3 && b.vx * w.x > 0) { b.x = w.x - Math.sign(w.x) * .32; b.vx *= -.45; b.kind = ''; say(m, 'wall'); }
    if (Math.abs(b.x) > LX) { if (Math.abs(b.y) < GY && b.z < GZ) return goal(m, b.x > 0 ? 0 : 1); b.x = Math.sign(b.x) * (LX - .02); b.vx *= -.6; b.kind = ''; say(m, 'post'); }
    const speed = hyp(b.vx, b.vy), net = m.effects.find(e => e.type === 'net' && e.team !== (b.by ? b.by.team : -1) && dist(b, e) < e.r && (b.z > .6 || b.kind === 'pass'));
    if (net) { const p = m.players[net.id]; take(m, p); return; }
    let got = null, gd = 9;
    for (const p of m.players) {
      if (p.out || (p === b.by && b.since < .35) || (p.stun > 0 && p.slide <= 0) || p.wind > 0) continue; const d = dist(p, b), own = b.by && b.by.team === p.team;
      if (b.kind === 'shot' && own && b.since < .6) continue; const reach = p.keeper ? (b.kind === 'shot' ? (b.z > 1.3 ? .9 : 1.2) : 1) : p.slide > 0 ? 1.1 : b.kind === 'shot' ? .5 : .8, top = p.keeper ? 2.4 : 1.3;
      if (d < reach && b.z < top && d < gd) { gd = d; got = p; }
    }
    if (got) { if (b.kind === 'shot' && !got.keeper && speed > 15 && got.slide <= 0) { const [x, y] = unit(b.x - got.x, b.y - got.y); b.vx = x * speed * .35; b.vy = y * speed * .35; b.kind = ''; b.bend = 0; b.by = got; b.since = .2; say(m, 'block', got); return; } if (got.slide > 0) got.slideWon = true; if (got.keeper && b.kind === 'shot' && gd > .7) act(got, 'dive'); take(m, got); return; }
  }
}
function goal(m, team) {
  const b = m.ball, p = b.by, own = !p || p.team !== team; m.score[team]++; m.phase = 'goal'; m.wait = 2.6; m.kick = 1 - team; b.vx *= .1; b.vy *= .1; b.kind = ''; b.bend = 0; let a = null;
  if (!own) { p.goals++; p.charge = Math.min(1, p.charge + .1); if (b.prev && b.prev !== p && b.prev.team === team) { a = b.prev; a.assists++; a.charge = Math.min(1, a.charge + .1); } }
  for (const q of m.players) { q.vx = q.vy = 0; q.wind = 0; q.slide = 0; q.ride = 0; act(q, q.team === team ? 'cheer' : 'sad'); } say(m, 'goal', p, { team, own, assist: a ? a.id : -1 });
}
