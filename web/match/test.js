// node test.js: bots play whole matches without graphics; checks the rules and shows the balance
import { createMatch, step, HEROES } from './core.js';
const S = {}; let bad = 0, n = 0;
for (const level of ['easy', 'normal', 'hard']) {
  const T = { goals: 0, shots: 0, saves: 0, powers: 0, tackles: 0, passes: 0, draws: 0, golden: 0, left: 0, sec: 0, won0: 0 }, N = 120;
  for (let s = 1; s <= N; s++) {
    const m = createMatch({ me: null, level, seed: s }); let g = 0; while (!m.over && g++ < 9000) { step(m); for (const e of m.events) { if (e.type === 'tackle') T.tackles++; if (e.type === 'pass') T.passes++; if (e.type === 'power') (S[m.players[e.id].hero] ??= [0, 0, 0])[1]++; }
      const b = m.ball; if (![b.x, b.y, b.z, b.vx, ...m.players.flatMap(p => [p.x, p.y])].every(Number.isFinite) || Math.abs(b.y) > 13.1) bad++; }
    if (!m.over) bad++; n++; T.goals += m.score[0] + m.score[1]; T.shots += m.stats.shots[0] + m.stats.shots[1]; T.saves += m.stats.saves[0] + m.stats.saves[1]; T.powers += m.stats.powers[0] + m.stats.powers[1]; T.golden += m.golden; T.draws += m.score[0] === m.score[1]; T.won0 += m.score[0] > m.score[1]; T.sec += m.t;
    for (const p of m.players) { const q = S[p.hero] ??= [0, 0, 0]; q[0]++; q[2] += p.goals; }
  }
  console.log(level, Object.entries(T).map(([k, v]) => `${k} ${(v / N).toFixed(2)}`).join('  '));
}
console.log('per hero and match: powers, goals:', Object.entries(S).map(([k, [a, b, c]]) => `${k} ${(b / a).toFixed(1)}/${(c / a).toFixed(2)}`).join('  '));
const run = () => { const m = createMatch({ me: 'fire', seed: 5 }); for (let i = 0; i < 3000; i++) step(m, { x: Math.sin(i / 40), y: Math.cos(i / 33), pass: i % 90 === 0, shoot: i % 70 === 0, power: i % 50 === 0 }); return JSON.stringify([m.score, m.ball.x, m.players.map(p => p.x)]); };
// keeper powers: Stone's wall stops a low shot but not a chip; Tree's net catches a chip but not a low shot
const duel = (me, chip) => { const m = createMatch({ me, seed: 3 }); while (m.phase !== 'play') step(m); const q = m.me, b = m.ball; m.players.forEach(p => { if (p !== q) { p.out = true; p.x = 0; p.y = 30; } }); q.x = me === 'stone' ? -18 : -17; q.y = me === 'stone' ? -6 : 0; q.charge = 1; b.owner = null; b.by = m.players[5]; Object.assign(b, { x: 8, y: 12, vx: 0, vy: 0, kind: '' }); step(m, { power: true }); for (let i = 0; i < 14; i++) step(m); const fx = m.effects.map(e => e.type).join();
  Object.assign(b, { owner: null, x: -8, y: 2.5, z: 0, vx: chip ? -17 : -26, vy: 0, vz: chip ? 7.9 : 0, kind: 'shot', by: m.players[5], since: 1, bend: 0 }); for (let i = 0; i < 45 && m.phase === 'play' && b.owner !== q; i++) step(m); return fx + (m.score[1] ? ' goal' : ' stopped'); };
const D = [duel('stone', false), duel('stone', true), duel('tree', true), duel('tree', false)]; console.log('low/chip at Stone, chip/low at Tree:', D.join(' | ')); if (D.join() !== 'wall stopped,wall goal,net stopped,net goal') bad++;
console.log('matches', n, 'errors', bad, 'same inputs give the same match', run() === run()); if (bad) process.exit(1);
