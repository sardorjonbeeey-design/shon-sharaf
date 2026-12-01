// Seeded match result for the cup: node match.js "<HOME>" "<AWAY>" <seed>
// Scorers are drawn from the clubs' own XI, weighted by position, so the result is reproducible from the seed.
const fs = require("fs"), path = require("path");
const T = JSON.parse(fs.readFileSync(path.resolve(__dirname, "final_teams.json"), "utf8"));
const W = { ST: 34, LW: 16, RW: 16, CMC: 14, CML: 7, CMR: 7, LB: 2, RB: 2, CB1: 1, CB2: 1, GK: 0 };
const rng = s => () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296;
const club = n => { const c = T.find(t => t.club === n); if (!c) throw new Error("no club " + n); return c; };
const [H, A, SEED] = [process.argv[2], process.argv[3], +process.argv[4]];
// --award "<CLUB>:<username>": the club's most active fan on our page (Windsor comment count) is given one goal;
// only the minute comes from the seed, and the rule is announced in the video.
const AW = (process.argv.find(a => a.startsWith("--award=")) || "").slice(8);
const r = rng(SEED >>> 0);
const pick = c => { const pool = c.xi.filter(p => W[p.spot] > 0);
  const tot = pool.reduce((s, p) => s + W[p.spot], 0); let x = r() * tot;
  for (const p of pool) { x -= W[p.spot]; if (x <= 0) return p; } return pool[pool.length - 1]; };
const DRAW = process.argv.includes("--draw");                // final: 2:2 after 90', then penalties
const goals = DRAW ? 4 : 2 + Math.floor(r() * 4);              // 2..5 goals in the match
const mins = Array.from({ length: goals }, () => 3 + Math.floor(r() * 87)).sort((a, b) => a - b);
let hs = 0, as = 0; const log = [];
const sides = DRAW ? [true, true, false, false].map(x => [r(), x]).sort((a, b) => a[0] - b[0]).map(x => x[1]) : [];
for (const m of mins) {
  const home = DRAW ? sides.shift() : r() < 0.52; const c = club(home ? H : A), p = pick(c);
  if (home) hs++; else as++;
  log.push({ min: m, club: c.club, u: p.u, num: p.n, spot: p.spot, score: [hs, as] });
}
if (AW) {
  const [cn, un] = AW.split(":"); const c = club(cn), p = c.xi.find(x => x.u === un) || c.guests.find(x => x.u === un);
  if (!p) throw new Error("no such player: " + un);
  const guest = !c.xi.find(x => x.u === un);
  const m = guest ? 47 + Math.floor(r() * 40) : 20 + Math.floor(r() * 50);   // a guest comes on at 46', so he can only score after it
  if (DRAW) { const i = log.findIndex(g => g.club === c.club); log.splice(i, 1); c.club === H ? hs-- : as--; }   // draw stays 2:2: the award replaces one of the club's goals
  c.club === H ? hs++ : as++;
  log.push({ min: m, club: c.club, u: p.u, num: p.n, spot: p.spot, award: "eng faol muxlis", guest: !c.xi.find(x => x.u === un), score: null });
  log.sort((a, b) => a.min - b.min);
  let h2 = 0, a2 = 0;
  for (const g of log) { g.club === H ? h2++ : a2++; g.score = [h2, a2]; }
}
if (hs === as && !DRAW) {                                            // a semifinal needs a winner: one late goal
  const home = r() < 0.5, c = club(home ? H : A), p = pick(c), m = Math.min(90, mins[mins.length - 1] + 2 + Math.floor(r() * 6));
  home ? hs++ : as++; log.push({ min: m, club: c.club, u: p.u, num: p.n, spot: p.spot, score: [hs, as] });
}
let shootout = null;
if (hs === as) {                                            // level after 90': seeded penalty shootout from the cup engine
  const so = require("../27_Cup_Match_Engine/cup.js").buildShootout(H, A, SEED);
  const kicks = so.GOALS.filter(g => g.pen && g.ball && g.ball[2]).map(g => {
    const c = g.team === "Z" ? H : A, gkTeam = club(g.team === "Z" ? A : H);
    const saved = !g.scored && g.ball[2].to[0] === 51.4;
    return { n: g.minute - 90, club: c, u: g.handle, num: +g.num, scored: g.scored, saved, gk: saved ? gkTeam.xi.find(p => p.spot === "GK").u : undefined, score: g.after };
  });
  const saves = {}; kicks.filter(k => k.saved).forEach(k => saves[k.gk] = (saves[k.gk] || 0) + 1);
  shootout = { result: so.result, winner: so.result[0] > so.result[1] ? H : A, kicks, saves };
}
console.log(JSON.stringify({ seed: SEED, home: H, away: A, result: [hs, as], winner: shootout ? shootout.winner : (hs > as ? H : A), goals: log, shootout }, null, 1));
