/* ZAMIN FK — walk mode (test copy only).
 * Adds a third-person, landscape mobile-game walk to the live stadium page:
 * floating left joystick, right-side drag to look, run / jump / camera buttons,
 * real doorways in the facade, a ground-floor concourse and tunnels (vomitories)
 * from the concourse into the stands and down to the pitch.
 * The page's own data, seats, fans and city stay exactly as on the live page.
 * Loaded as a classic script before the page module; the module calls
 *   ZFKWalk.plan(...)  while it builds the stadium (to leave real openings),
 *   ZFKWalk.door(...)  for every entrance door,
 *   ZFKWalk.init(api)  once the scene exists, and
 *   ZFKWalk.tick(dt)   every frame while walking (instead of the orbit controls). */
(function () {
  "use strict";
  const W = { active: false };
  window.ZFKWalk = W;

  // ---------------------------------------------------------------- constants
  const VW = 3.6;            // tunnel (vomitory) clear width
  const KV = 6;              // first stand row that runs over the tunnel roof
  const TUN_CEIL = 3.2;      // tunnel ceiling
  const CONC_FLOOR = 0.6;    // concourse floor (same level as the entrance steps)
  const STEP = 0.75;         // highest ledge you walk up without jumping
  const BODY = 1.8, RAD = 0.32;
  const WALK_V = 3.4, RUN_V = 7.0, JUMP_V = 6.8, GRAV = 21;
  const INF = 1e9;

  let P = null;              // stadium plan (wall line, gates, tunnels)

  // ---------------------------------------------------------------- stadium plan
  // called from inside the stadium architecture block, before the facade / slab are swept
  W.plan = function (o) {
    const { a, b, r, len, sA, sB, GAP, H1, HM, HW, R } = o;
    const wrap = s => ((s % len) + len) % len;
    const nb = Math.round((sB - sA) / 6.4), bay = (sB - sA) / nb, ng = Math.max(1, Math.round(2 * GAP / bay));
    const roofS = Array.from({ length: nb + 1 }, (_, i) => sA + i * bay);
    const pierS = [...roofS, ...Array.from({ length: ng - 1 }, (_, i) => sB + (i + 1) * 2 * GAP / ng)];
    const gates = [], piers = [];
    pierS.forEach((s, k) => {                         // same rule as the page: every third bay is an entrance
      piers.push(wrap(s));
      const sm = s + (k < nb ? bay : 2 * GAP / ng) / 2, w = (k < nb ? bay : 2 * GAP / ng) - 0.8;
      if (k === nb) return;
      if (k % 3 === 1) gates.push({ s: wrap(sm), w, half: (w - 1.2) / 2, open: 0, doors: [] });
    });
    const hx = a - r, hz = b - r, q = Math.PI * r / 2;
    const straights = [                               // [s0, s1, outward normal, tangent(+s)]
      { s0: hx + q, s1: hx + q + 2 * hz, n: [1, 0], t: [0, -1], name: "E" },
      { s0: hx + 2 * q + 2 * hz, s1: 3 * hx + 2 * q + 2 * hz, n: [0, -1], t: [-1, 0], name: "N" },
      { s0: 3 * hx + 3 * q + 2 * hz, s1: 3 * hx + 3 * q + 4 * hz, n: [-1, 0], t: [0, 1], name: "W" },
    ];
    const onStraight = (s, m) => {
      const S = s > len / 2 ? s - len : s;               // south straight runs through s = 0
      if (Math.abs(S) <= hx - m && Math.abs(S) >= m) return { n: [0, 1], t: [1, 0], name: "S" };
      for (const st of straights) if (s >= st.s0 + m && s <= st.s1 - m) return st;
      return null;
    };
    const voms = [];
    let alt = 0;
    for (const g of gates) {
      const st = onStraight(g.s, VW / 2 + 3);
      if (!st) { alt = 0; continue; }
      if (st.name === "N" && Math.abs(g.s - len / 2) < GAP + 4) continue;   // LED screen in the north centre
      if (alt++ % 2) continue;                                              // a tunnel at every second entrance
      voms.push({ s: g.s, n: st.n, t: st.t, side: st.name, gate: g });
      g.vom = true;
    }
    const cutRanges = (ranges, s0, s1) => {             // [s0, s1] minus ranges (each within [0, len])
      const rs = ranges.slice().sort((p, q2) => p[0] - q2[0]);
      const out = []; let cur = s0;
      for (const [x0, x1] of rs) { if (x1 <= cur || x0 >= s1) continue; if (x0 > cur) out.push([cur, x0]); cur = Math.max(cur, x1); }
      if (cur < s1) out.push([cur, s1]);
      return out;
    };
    const split = (c, h) => { const x0 = wrap(c - h), x1 = x0 + 2 * h; return x1 <= len ? [[x0, x1]] : [[x0, len], [0, x1 - len]]; };
    const vomR = voms.flatMap(v => split(v.s, VW / 2));
    const gateR = gates.flatMap(g => split(g.s, g.half));
    P = { a, b, r, len, hx, hz, q, H1, HM, HW, R, gates, piers, voms, bay, rhoW: 10 + R * 0.95, kiosks: [],
      vomPieces: (s0, s1) => cutRanges(vomR, s0, s1),
      gatePieces: (s0, s1) => cutRanges(gateR, s0, s1), gateRanges: gateR };
    return P;
  };
  W.door = function (mesh, idx, sm, w) {
    if (!P) return;
    const s = ((sm % P.len) + P.len) % P.len;
    const g = P.gates.find(x => Math.abs(x.s - s) < 0.01);
    if (g) g.doorRef = { mesh, idx };
  };

  // wall-line arc parameter (same parameterisation as rrPoint on the outer wall line) and distance from the core rectangle
  function sOf(x, z) {
    const { hx, hz, q, r, len } = P;
    if (Math.abs(x) <= hx && z > 0) return x >= 0 ? x : len + x;
    if (Math.abs(z) <= hz && x > 0) return hx + q + (hz - z);
    if (Math.abs(x) <= hx && z < 0) return hx + 2 * q + 2 * hz + (hx - x);
    if (Math.abs(z) <= hz && x < 0) return 3 * hx + 3 * q + 2 * hz + (z + hz);
    if (x > 0 && z > 0) return hx + r * Math.atan2(x - hx, z - hz) * (1);
    if (x > 0 && z < 0) return hx + q + 2 * hz + r * Math.atan2(-(z + hz), x - hx);
    if (x < 0 && z < 0) return 3 * hx + 2 * q + 2 * hz + r * Math.atan2(-(x + hx), -(z + hz));
    return 3 * hx + 3 * q + 4 * hz + r * Math.atan2(z - hz, -(x + hx));
  }
  function rhoOf(x, z) {
    const qx = Math.abs(x) - P.hx, qz = Math.abs(z) - P.hz;
    return Math.hypot(Math.max(qx, 0), Math.max(qz, 0)) + Math.min(Math.max(qx, qz), 0);
  }
  const sDist = (s1, s2) => { const d = Math.abs(s1 - s2) % P.len; return Math.min(d, P.len - d); };
  function vomAt(x, z, s, extra = 0) {
    for (const v of P.voms) {
      const u = v.t[0] * x + v.t[1] * z, uc = v.t[0] * v.cx + v.t[1] * v.cz;   // straights: corridor measured along the tangent
      const nn = v.n[0] * x + v.n[1] * z;
      if (nn > 0 && Math.abs(u - uc) <= VW / 2 + extra && sDist(s, v.s) < VW) return v;
    }
    return null;
  }
  function gateAt(s, half) { for (const g of P.gates) if (sDist(s, g.s) <= half(g)) return g; return null; }
  const rowTop = k => 0.84 + 0.48 * k;
  function tunnelFloor(rho) {
    const rk = 10 + KV * 0.95 - 0.475, re = P.rhoW + 0.4;
    return rho <= rk ? 0 : Math.min(CONC_FLOOR, CONC_FLOOR * (rho - rk) / (re - rk));
  }
  function concCeil(d) { return P.H1 - 0.7 * (Math.min(3.9, Math.max(0.4, d)) - 0.4) / 3.5; }

  // open vertical intervals [floor, ceiling] of the stadium at (x, z); null = outside the stadium (plain ground)
  const OPEN0 = [[0, INF]];
  function stadiumCol(x, z) {
    const rho = rhoOf(x, z);
    if (rho < 9.125) return OPEN0;
    const d = rho - P.rhoW;
    if (d > 5.6) return null;
    const s = sOf(x, z), v = vomAt(x, z, s);
    if (rho < 9.525) return v ? OPEN0 : [[1.3, INF]];                         // pitch-side parapet
    if (d < -0.4) {                                                            // terraces
      const k = Math.max(0, Math.min(P.R - 1, Math.round((rho - 10) / 0.95)));
      const T = rowTop(k);
      if (!v) return [[T, INF]];
      const fl = tunnelFloor(rho);
      if (k < KV) return [[fl, INF]];
      return [[fl, TUN_CEIL], [T, INF]];
    }
    if (d < 0.4) return v ? [[tunnelFloor(rho), TUN_CEIL]] : [[P.HW, INF]];    // outer wall of the bowl
    if (d < 4.0) {                                                             // concourse
      for (const k of P.kiosks) if (sDist(s, k.s) < k.hw && d < k.d1 + RAD * 0.5) return [[k.top, INF]];
      return [[CONC_FLOOR, concCeil(d)]];
    }
    for (const ps of P.piers) if (sDist(s, ps) < 0.45 && d < 4.75) return [[INF, INF]];
    if (d < 4.55) {                                                            // facade: only the open doorways
      const g = gateAt(s, g => g.half);
      return g && g.open > 0.55 ? [[CONC_FLOOR, 3.5]] : [[INF, INF]];
    }
    const g = gateAt(s, g => g.half + 0.3);                                    // entrance steps
    return g ? [[CONC_FLOOR, INF]] : OPEN0;
  }

  // ---------------------------------------------------------------- city colliders (2D shapes with a height)
  const CELL = 20, grid = new Map();
  const key = (i, j) => i * 100003 + j;
  function addShape(sh) {
    const i0 = Math.floor(sh.x0 / CELL), i1 = Math.floor(sh.x1 / CELL), j0 = Math.floor(sh.z0 / CELL), j1 = Math.floor(sh.z1 / CELL);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const k = key(i, j); let a = grid.get(k); if (!a) grid.set(k, a = []); a.push(sh); }
  }
  function polyShape(ring, top, bottom = 0) {
    let x0 = INF, x1 = -INF, z0 = INF, z1 = -INF;
    for (const [x, z] of ring) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
    addShape({ kind: "poly", ring, top, bottom, x0, x1, z0, z1 });
  }
  function segShape(x1, z1, x2, z2, th, top) {
    addShape({ kind: "seg", x1, z1, x2, z2, th, top, bottom: 0, x0: Math.min(x1, x2) - th, x1b: 0, z0: Math.min(z1, z2) - th, x1: Math.max(x1, x2) + th, z1: Math.max(z1, z2) + th, ax: x1, az: z1, bx: x2, bz: z2 });
  }
  function boxShape(cx, cz, hx, hz, top, bottom = 0, ry = 0) {
    const c = Math.cos(ry), s = Math.sin(ry), pts = [[-hx, -hz], [hx, -hz], [hx, hz], [-hx, hz]].map(([u, v]) => [cx + u * c + v * s, cz - u * s + v * c]);
    polyShape(pts, top, bottom);
  }
  function inPoly(ring, x, z) {
    let ins = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [xi, zi] = ring[i], [xj, zj] = ring[j];
      if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) ins = !ins;
    }
    return ins;
  }
  function segDist(sh, x, z) {
    const dx = sh.bx - sh.ax, dz = sh.bz - sh.az, L2 = dx * dx + dz * dz || 1;
    const t = Math.max(0, Math.min(1, ((x - sh.ax) * dx + (z - sh.az) * dz) / L2));
    return Math.hypot(x - sh.ax - dx * t, z - sh.az - dz * t);
  }
  function shapesAt(x, z) { return grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL))) || []; }
  function hits(sh, x, z) { return sh.kind === "poly" ? inPoly(sh.ring, x, z) : sh.kind === "circ" ? Math.hypot(x - sh.cx, z - sh.cz) < sh.rr : segDist(sh, x, z) < sh.th; }

  // the open intervals at one point: stadium (analytic) + city solids cut out of them
  const DYN = [];                              // moving people and cars near the player, rebuilt every frame
  function column(x, z) {
    if (Math.abs(x) > WORLD_LIM || Math.abs(z) > WORLD_LIM) return [];
    let col = stadiumCol(x, z) || OPEN0;
    const sh = shapesAt(x, z);
    if (!sh.length && !DYN.length) return col;
    for (const s of DYN.length ? sh.concat(DYN) : sh) {
      if (!hits(s, x, z)) continue;
      const out = [];
      for (const [f, c] of col) {             // remove [bottom, top] from each interval
        if (s.top <= f || s.bottom >= c) { out.push([f, c]); continue; }
        if (s.bottom > f) out.push([f, s.bottom]);
        if (s.top < c) out.push([Math.max(f, s.top), c]);
      }
      col = out;
    }
    return col;
  }
  // floor you can be standing on at height y (walking up at most STEP); null = no room
  function floorAt(x, z, y, up = STEP) {
    let best = null;
    for (const [f, c] of column(x, z)) {
      if (f > y + up) continue;
      const base = Math.max(f, Math.min(y, c - BODY));
      if (c - base < BODY - 0.02) continue;
      if (best === null || f > best) best = f;
    }
    return best;
  }
  function freeAt(x, z, y, up = 0.02) {        // body fits at height y (a ledge up to `up` above counts as a step)
    for (const [f, c] of column(x, z)) if (f <= y + up && c >= Math.max(f, y) + BODY - 0.05) return true;
    return false;
  }
  function pointFree(x, y, z) { for (const [f, c] of column(x, z)) if (y >= f + 0.05 && y <= c - 0.05) return true; return false; }

  // ---------------------------------------------------------------- scene additions
  let A = null, THREE = null, WORLD_LIM = 1400;
  function boxGeo(list) {                      // list: [cx, cy, cz, hx, hy, hz, ry, (nAxis)] -> one merged BufferGeometry
    const pos = [], nrm = [];
    const F = [[[1, 0, 0], [0, 1, 0], [0, 0, 1]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [[0, 1, 0], [0, 0, 1], [1, 0, 0]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [0, 1, 0], [1, 0, 0]]];
    for (const [cx, cy, cz, hx, hy, hz, ry = 0] of list) {
      const c = Math.cos(ry), s = Math.sin(ry), h = [hx, hy, hz];
      const tr = (v) => [cx + v[0] * c + v[2] * s, cy + v[1], cz - v[0] * s + v[2] * c];
      for (const [n, u, w] of F) {
        const cen = n.map((k, i) => k * h[i]), U = u.map((k, i) => k * h[i]), V = w.map((k, i) => k * h[i]);
        const q = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([p, qq]) => tr(cen.map((k, i) => k + U[i] * p + V[i] * qq)));
        const nn = tr(n).map((k, i) => k - [cx, cy, cz][i]);
        // keep the winding facing outwards
        const e1 = q[1].map((k, i) => k - q[0][i]), e2 = q[2].map((k, i) => k - q[0][i]);
        const cr = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]];
        const order = cr[0] * nn[0] + cr[1] * nn[1] + cr[2] * nn[2] > 0 ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2];
        for (const k of order) { pos.push(...q[k]); nrm.push(...nn); }
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("normal", new THREE.Float32BufferAttribute(nrm, 3));
    return g;
  }
  function ringGeo(d0, d1, y, n) {             // flat ring between two offsets of the wall line
    const pos = [], nrm = [];
    for (let i = 0; i < n; i++) {
      const p0 = A.rrPoint(P.a, P.b, P.r, i / n * P.len), p1 = A.rrPoint(P.a, P.b, P.r, (i + 1) / n * P.len);
      const q = [[p0, d0], [p1, d0], [p1, d1], [p0, d1]].map(([p, d]) => [p[0] + p[2] * d, y, p[1] + p[3] * d]);
      for (const k of [0, 2, 1, 0, 3, 2]) { pos.push(...q[k]); nrm.push(0, 1, 0); }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("normal", new THREE.Float32BufferAttribute(nrm, 3));
    return g;
  }
  function textTex(txt, bg, fg, w = 256, h = 64) {
    const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
    x.fillStyle = bg; x.fillRect(0, 0, w, h); x.fillStyle = fg; x.font = "900 " + Math.round(h * 0.56) + "px Montserrat, Arial, sans-serif";
    x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(txt, w / 2, h / 2 + 2);
    const t = new THREE.CanvasTexture(c); t.anisotropy = 4; return t;
  }

  function buildStadiumBits() {
    const { scene } = A;
    const lam = c => new THREE.MeshLambertMaterial({ color: c });
    const conc = [], dark = [], floor = [], light = [], navy = [];
    // tunnels
    const rhoK = 10 + KV * 0.95 - 0.475, rEnd = P.rhoW + 0.4;
    P.voms.forEach((v, vi) => {
      const at = (rho, u) => [v.cx + v.n[0] * rho + v.t[0] * u, v.cz + v.n[1] * rho + v.t[1] * u];
      const ry = Math.atan2(v.n[0], v.n[1]);                         // box local z = normal, x = tangent
      const B = (arr, rho0, rho1, u0, u1, y0, y1) => { const [x, z] = at((rho0 + rho1) / 2, (u0 + u1) / 2); arr.push([x, (y0 + y1) / 2, z, Math.abs(u1 - u0) / 2, (y1 - y0) / 2, Math.abs(rho1 - rho0) / 2, ry]); };
      for (const sd of [-1, 1]) {
        const u0 = sd * VW / 2, u1 = sd * (VW / 2 + 0.3);
        B(conc, 9.125, 9.525, u0, u1, 0, 1.3);
        for (let k = 0; k < P.R; k++) {
          const r0 = 10 + k * 0.95 - 0.475, r1 = r0 + 0.95;
          B(conc, r0, r1, u0, u1, 0, k < KV ? rowTop(k) : rowTop(k) - 0.48);
        }
        B(conc, P.rhoW - 0.4, rEnd, u0, u1, 0, TUN_CEIL + 0.25);
      }
      // floor: flat to the pitch, then a gentle ramp up to the concourse
      const N = 10;
      for (let i = 0; i < N; i++) {
        const r0 = rhoK + (rEnd - rhoK) * i / N, r1 = rhoK + (rEnd - rhoK) * (i + 1) / N, yf = tunnelFloor((r0 + r1) / 2);
        B(floor, r0, r1, -VW / 2, VW / 2, yf - 0.6, yf);
      }
      B(floor, 9.125, rhoK, -VW / 2, VW / 2, -0.6, 0.005);
      B(dark, rhoK, rEnd, -VW / 2 - 0.3, VW / 2 + 0.3, TUN_CEIL, TUN_CEIL + 0.25);   // tunnel roof
      for (let rr = rhoK + 1.2; rr < rEnd - 0.5; rr += 2.4) B(light, rr - 0.6, rr + 0.6, -0.2, 0.2, TUN_CEIL - 0.03, TUN_CEIL);
      // hole in the outer wall: jambs + lintel up to the wall top
      const hs = P.wallHoles[vi];
      if (hs) {
        const toU = s => (s - v.s);                                    // straight: s runs along +t
        B(navy, P.rhoW - 0.4, P.rhoW + 0.4, toU(hs[0]), -VW / 2 - 0.3, 0, P.HW);
        B(navy, P.rhoW - 0.4, P.rhoW + 0.4, VW / 2 + 0.3, toU(hs[1]), 0, P.HW);
        B(navy, P.rhoW - 0.4, P.rhoW + 0.4, -VW / 2 - 0.3, VW / 2 + 0.3, TUN_CEIL + 0.25, P.HW);
      }
      // sector sign over the tunnel, on the concourse side
      const letter = "ABCDEFGHIJKLMNOP"[vi % 16];
      const sign = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.65), new THREE.MeshBasicMaterial({ map: textTex("SEKTOR " + letter, "#FFD23F", "#0D2557") }));
      const [sx, sz] = at(P.rhoW + 0.42, 0); sign.position.set(sx, TUN_CEIL + 0.75, sz); sign.rotation.y = ry; scene.add(sign);
      const sign2 = sign.clone(); const [tx, tz] = at(rhoK - 0.02, 0); sign2.position.set(tx, TUN_CEIL + 0.4, tz); sign2.rotation.y = ry + Math.PI; scene.add(sign2);
    });
    // concourse floor ring + ceiling light dashes
    const fl = new THREE.Mesh(ringGeo(0.38, 4.27, CONC_FLOOR, 720), new THREE.MeshLambertMaterial({ color: 0x9b9fa6, side: THREE.DoubleSide })); scene.add(fl);
    for (let i = 0; i < 180; i++) {
      const s = (i + 0.5) / 180 * P.len, p = A.rrPoint(P.a, P.b, P.r, s), y = concCeil(2.2) - 0.06;
      light.push([p[0] + p[2] * 2.2, y, p[1] + p[3] * 2.2, 0.15, 0.03, 0.15, 0]);
      if (i % 3 === 0) light.push([p[0] + p[2] * 2.2, y, p[1] + p[3] * 2.2, 0.9, 0.03, 0.12, Math.atan2(p[2], p[3]) + Math.PI / 2]);
    }
    // kiosks against the inner wall, half way between entrances
    P.kiosks = [];
    const names = ["CHOY", "SOMSA", "OSH", "MUZQAYMOQ", "FAN SHOP", "SHARBAT"], cols = [0xd94848, 0x1F4FB8, 0x2e9e4f, 0xFFD23F, 0x0D2557, 0xf08a24];
    let ki = 0;
    for (let i = 0; i < P.gates.length; i += 2) {
      const g = P.gates[i], s = ((g.s + P.bay * 1.5) % P.len);
      if (P.voms.some(v => sDist(v.s, s) < 6) || P.gates.some(x => sDist(x.s, s) < x.half + 2)) continue;
      const p = A.rrPoint(P.a, P.b, P.r, s), ry = Math.atan2(p[2], p[3]), d = 1.0, cx = p[0] + p[2] * d, cz = p[1] + p[3] * d;
      const k = ki++ % names.length;
      const grp = new THREE.Group(); grp.position.set(cx, CONC_FLOOR, cz); grp.rotation.y = ry;
      const body = new THREE.Mesh(new THREE.BoxGeometry(2.6, 1.1, 1.1), lam(0xf4f6f9)); body.position.y = 0.55; grp.add(body);
      const top = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.12, 1.3), lam(cols[k])); top.position.y = 1.16; grp.add(top);
      const back = new THREE.Mesh(new THREE.BoxGeometry(2.6, 1.3, 0.12), lam(cols[k])); back.position.set(0, 1.8, -0.5); grp.add(back);
      const sg = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 0.6), new THREE.MeshBasicMaterial({ map: textTex(names[k], "#0D2557", "#FFD23F") }));
      sg.position.set(0, 2.15, -0.43); grp.add(sg);
      A.scene.add(grp);
      P.kiosks.push({ s, hw: 1.4 + RAD, d1: d + 0.55, top: CONC_FLOOR + 1.22 });
    }
    const add = (arr, mat) => { if (arr.length) A.scene.add(new THREE.Mesh(boxGeo(arr), mat)); };
    add(conc, new THREE.MeshLambertMaterial({ color: 0xc9cdd4, emissive: 0x1d2026, side: THREE.DoubleSide }));
    add(dark, new THREE.MeshLambertMaterial({ color: 0x5a6070, emissive: 0x15181e, side: THREE.DoubleSide }));
    add(floor, new THREE.MeshLambertMaterial({ color: 0x7c8088, emissive: 0x16181c, side: THREE.DoubleSide }));
    add(navy, new THREE.MeshLambertMaterial({ color: 0x0D2557, side: THREE.DoubleSide }));
    add(light, new THREE.MeshBasicMaterial({ color: 0xfff3d6 }));
  }

  // hide the seats, fans and outer-wall blocks that stand where a tunnel now runs (data and seat numbers are untouched)
  function openTunnels() {
    const Z = new THREE.Matrix4().makeScale(0, 0, 0);
    const [bodies, heads, shorts, legs, arms, hands, shoes, hair, afro] = A.FAN_MESHES;
    const one = [bodies, heads, shorts, hair, afro], two = [legs, arms, hands, shoes];
    A.seats.forEach((st, i) => {
      if (st.ring >= KV) return;
      const s = sOf(st.x, st.z), v = vomAt(st.x, st.z, s, 0.31);
      if (!v) return;
      st.hiddenByTunnel = true;
      A.steps.setMatrixAt(i, Z); A.chairs.setMatrixAt(i, Z);
      if (A.chairBacks) A.chairBacks.setMatrixAt(i, Z);
      if (A.chairArms) { A.chairArms.setMatrixAt(i * 2, Z); A.chairArms.setMatrixAt(i * 2 + 1, Z); }
      if (st.fi != null) { for (const m of one) m.setMatrixAt(st.fi, Z); for (const m of two) { m.setMatrixAt(st.fi * 2, Z); m.setMatrixAt(st.fi * 2 + 1, Z); } }
    });
    [A.steps, A.chairs, A.chairBacks, A.chairArms, ...A.FAN_MESHES].forEach(m => { if (m) m.instanceMatrix.needsUpdate = true; });
    P.wallHoles = [];
    const wl = window.__zfkWall;
    if (wl) {
      const segL = wl.len / wl.n;
      P.voms.forEach((v, vi) => {
        let lo = INF, hi = -INF;
        for (let i = 0; i < wl.n; i++) {
          const s = (i + 0.5) * segL;
          if (sDist(s, v.s) < VW / 2 + 0.3 + 1.03) { wl.wall.setMatrixAt(i, Z); let ss = s; if (ss - v.s > wl.len / 2) ss -= wl.len; if (v.s - ss > wl.len / 2) ss += wl.len; lo = Math.min(lo, ss - 1.03); hi = Math.max(hi, ss + 1.03); }
        }
        P.wallHoles[vi] = lo < hi ? [lo, hi] : null;
      });
      wl.wall.instanceMatrix.needsUpdate = true;
    }
  }

  // sliding entrance doors (two glass leaves per entrance)
  let leaves = null;
  const Mtx = () => new THREE.Matrix4();
  function buildDoors() {
    const n = P.gates.length;
    leaves = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshPhongMaterial({ color: 0x1b3552, specular: 0x9fc0e6, shininess: 70, transparent: true, opacity: 0.82 }), n * 2);
    P.gates.forEach(g => { if (g.doorRef) g.doorRef.mesh.setMatrixAt(g.doorRef.idx, new THREE.Matrix4().makeScale(0, 0, 0)); });
    P.gates.forEach(g => { if (g.doorRef) g.doorRef.mesh.instanceMatrix.needsUpdate = true; });
    leaves.frustumCulled = false; A.scene.add(leaves);
    updateDoors(0, true);
  }
  const _q = { set: false };
  function updateDoors(dt, force) {
    if (!leaves) return;
    const M = Mtx(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
    let dirty = force;
    P.gates.forEach((g, gi) => {
      const p = A.rrPoint(P.a, P.b, P.r, g.s);
      const want = me ? (Math.hypot(me.x - (p[0] + p[2] * 4.1), me.z - (p[1] + p[3] * 4.1)) < 7 ? 1 : 0) : 0;
      const o = g.open + Math.sign(want - g.open) * Math.min(Math.abs(want - g.open), dt * 2.2);
      if (o === g.open && !force) return;
      g.open = o; dirty = true;
      const half = g.half, lw = half;                               // each leaf covers half of the doorway
      for (const sd of [-1, 1]) {
        const off = sd * (lw / 2 + o * lw * 0.92);
        const s2 = g.s + off, pp = A.rrPoint(P.a, P.b, P.r, ((s2 % P.len) + P.len) % P.len);
        Q.setFromAxisAngle(UP, Math.atan2(pp[2], pp[3]));
        M.compose(V.set(pp[0] + pp[2] * 4.06, 0.6 + 1.45, pp[1] + pp[3] * 4.06), Q, S.set(lw - 0.04, 2.9, 0.12));
        leaves.setMatrixAt(gi * 2 + (sd > 0 ? 1 : 0), M);
      }
    });
    if (dirty) leaves.instanceMatrix.needsUpdate = true;
  }

  const inStadium = (x, z) => rhoOf(x, z) < P.rhoW + 6;
  function circShape(cx, cz, rr, top, bottom = 0) { addShape({ kind: "circ", cx, cz, rr, top, bottom, x0: cx - rr, x1: cx + rr, z0: cz - rr, z1: cz + rr }); }
  function buildCityColliders() {
    const map = A.MAP;
    const CLR = (x, z) => Math.abs(x) < A.OUT_A + 48 && Math.abs(z) < A.OUT_B + 42;
    if (map && map.buildings) map.buildings.forEach(([kind, lv, f]) => {     // real buildings (houses on lots are drawn as fences, collided below)
      const ring = []; for (let i = 0; i < f.length; i += 2) ring.push([f[i], f[i + 1]]);
      if (ring.some(([x, z]) => CLR(x, z)) || (kind === "house" && lv <= 2)) return;
      polyShape(ring, lv ? lv * 3.1 : kind === "flat" ? 12.4 : kind === "school" ? 9.3 : kind === "mosque" ? 8 : kind === "house" ? 4 : 6.5);
    });
    // every instanced town item (fences, hedges, trunks, poles, benches, bins, planters...) at its real size
    let n = 0;
    for (const { geo, items } of window.__zfkInst || []) {
      if (!geo.boundingBox) geo.computeBoundingBox();
      const bb = geo.boundingBox; if (!bb || bb.isEmpty()) continue;
      for (const t of items) {
        const sx = t[3] * (bb.max.x - bb.min.x), sy = t[4] * (bb.max.y - bb.min.y), sz = t[5] * (bb.max.z - bb.min.z);
        const y0 = t[1] + t[4] * bb.min.y, y1 = t[1] + t[4] * bb.max.y;
        if (sy < 0.25 || y0 > 2.1 || y1 < 0.3 || sx * sz > 300 || inStadium(t[0], t[2])) continue;   // flat paint, tree crowns, lamp heads, big pads
        const cx = t[0] + t[3] * (bb.min.x + bb.max.x) / 2, cz = t[2] + t[5] * (bb.min.z + bb.max.z) / 2;
        if (sx < 0.6 && sz < 0.6) circShape(cx, cz, Math.max(sx, sz) / 2 + 0.05, y1, Math.max(0, y0));
        else boxShape(cx, cz, sx / 2, sz / 2, y1, Math.max(0, y0), t[6] || 0);
        n++;
      }
    }
    // tree trunks (the Kenney trees that replace the instanced ones stand on the same spots)
    const tr = A.trees; if (tr) for (const [x, z] of [...(tr.pop || []), ...(tr.round || [])]) if (!inStadium(x, z)) circShape(x, z, 0.38, 3.2);
    // fans standing in their seats: walk round them or step to the next row
    for (const st of A.seats) if (st.fan && !st.hiddenByTunnel) circShape(st.x, st.z, 0.2, st.y + 1.75, st.y + 0.05);
    // goal posts and crossbars
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) circShape(sx * A.PW / 2, sz * 3.66, 0.12, 2.52);
    for (const sx of [-1, 1]) addShape({ kind: "seg", ax: sx * A.PW / 2, az: -3.66, bx: sx * A.PW / 2, bz: 3.66, th: 0.1, top: 2.52, bottom: 2.36, x0: sx * A.PW / 2 - 1, x1: sx * A.PW / 2 + 1, z0: -5, z1: 5 });
    return n;
  }
  const dynShapes = new Set();
  let dynSig = "";
  function refreshDynamic() {                        // fan homes and club buildings arrive from the server later
    let list = [];
    try { list = [...(A.homes || []), ...(A.hq || [])]; } catch (e) { return; }
    const props = window.__zfkProps || [];
    const sig = list.length + ":" + props.length + ":" + list.map(o => o.uuid).join(",");
    if (sig === dynSig) return; dynSig = sig;
    for (const [k, a] of grid) grid.set(k, a.filter(s => !dynShapes.has(s)));
    dynShapes.clear();
    const b = new THREE.Box3();
    // one box per visible mesh, not per building group: a club plot with a crane must not become one 22 m block
    for (const g of list) {
      if (!g || !g.visible) continue;
      g.updateMatrixWorld(true);
      g.traverseVisible(o => {
        if (!o.isMesh || o.isSprite || !o.geometry) return;
        b.setFromObject(o); if (b.isEmpty()) return;
        const h = b.max.y - b.min.y, w = b.max.x - b.min.x, d = b.max.z - b.min.z;
        if (h < 0.25 || b.min.y > 2.1 || b.max.y < 0.3 || w * d > 900) return;     // flat slabs, signs and beams overhead
        const sh = { kind: "poly", ring: [[b.min.x, b.min.z], [b.max.x, b.min.z], [b.max.x, b.max.z], [b.min.x, b.max.z]], top: b.max.y, bottom: Math.max(0, b.min.y), x0: b.min.x, x1: b.max.x, z0: b.min.z, z1: b.max.z };
        dynShapes.add(sh); addShape(sh);
      });
    }
    for (const { n, o } of props) {                // kaykit street props, loaded after the page
      b.setFromObject(o); if (b.isEmpty() || inStadium(o.position.x, o.position.z)) continue;
      const cx = (b.min.x + b.max.x) / 2, cz = (b.min.z + b.max.z) / 2, w = b.max.x - b.min.x, d = b.max.z - b.min.z;
      let sh;
      if (/light|hydrant|trash/.test(n)) sh = { kind: "circ", cx: o.position.x, cz: o.position.z, rr: /hydrant|trash/.test(n) ? 0.35 : 0.25 };
      else if (n === "watertower") sh = { kind: "circ", cx, cz, rr: Math.min(w, d) * 0.4 };
      else sh = { kind: "poly", ring: [[b.min.x, b.min.z], [b.max.x, b.min.z], [b.max.x, b.max.z], [b.min.x, b.max.z]] };
      Object.assign(sh, { top: b.max.y, bottom: 0, x0: b.min.x, x1: b.max.x, z0: b.min.z, z1: b.max.z });
      dynShapes.add(sh); addShape(sh);
    }
  }
  // moving people and cars around the player (circles for people, capsules for cars)
  const Bx = () => new THREE.Box3();
  let carHalf = null;
  function gatherMovers() {
    DYN.length = 0;
    const near = (o, r) => o && o.visible !== false && Math.abs(o.position.x - me.x) < r && Math.abs(o.position.z - me.z) < r;
    const person = (x, z, rr, h) => DYN.push({ kind: "circ", cx: x, cz: z, rr, top: me.y + h, bottom: -1, mover: true });
    const car = (o) => {
      const ry = o.rotation.y, fx = Math.sin(ry), fz = Math.cos(ry), L = 1.55;    // Kenney cars are fitted to 4.4 m long, ~1.9 m wide
      DYN.push({ kind: "seg", ax: o.position.x - fx * L, az: o.position.z - fz * L, bx: o.position.x + fx * L, bz: o.position.z + fz * L, th: 0.95, top: 1.6, bottom: -1, mover: true });
    };
    try {
      for (const w of A.walkers || []) if (near(w.o, 12)) person(w.o.position.x, w.o.position.z, 0.3, 1.85);
      for (const r of A.residents || []) if (near(r.o, 14)) { if (r.drive) car(r.o); else person(r.o.position.x, r.o.position.z, 0.32, 2); }
      for (const q of A.squad || []) if (near(q.g, 12)) person(q.g.position.x, q.g.position.z, 0.42, 2.8);
      for (const c of A.cars || []) if (near(c, 14)) car(c);
    } catch (e) {}
  }
  function pushOut() {                              // if something moved into you, step aside instead of getting stuck
    for (const s of DYN) {
      let dx, dz, d, need;
      if (s.kind === "circ") { dx = me.x - s.cx; dz = me.z - s.cz; d = Math.hypot(dx, dz); need = s.rr + RAD + 0.02; }
      else { const ex = s.bx - s.ax, ez = s.bz - s.az, L2 = ex * ex + ez * ez || 1, t = Math.max(0, Math.min(1, ((me.x - s.ax) * ex + (me.z - s.az) * ez) / L2));
        dx = me.x - (s.ax + ex * t); dz = me.z - (s.az + ez * t); d = Math.hypot(dx, dz); need = s.th + RAD + 0.02; }
      if (d < need && d > 1e-4) { const k = (need - d) / d; const ox = me.x, oz = me.z; me.x += dx * k; me.z += dz * k; if (floorAt(me.x, me.z, me.y) === null) { me.x = ox; me.z = oz; } }
    }
  }

  // ---------------------------------------------------------------- player
  let me = null;                                     // { x, y, z, vy, ground, face }
  let rig = null, mixer = null, acts = {};
  let rigTries = 0;
  function loadPlayer() {
    // prefer the page's own squad rig: same model, shirt printed with the player's name and number
    const RIG = A.RIG;
    if (RIG && A.makeRig) {
      if (!RIG.base) { try { A.loadRig(); } catch (e) {} if (rigTries++ < 40) return setTimeout(loadPlayer, 500); }
      else {
        const u = A.TG_USER, name = String((u && (u.first_name || u.username)) || "ZAMIN").toUpperCase().slice(0, 12);
        const r = A.makeRig(name, "10", false);
        rig = new THREE.Group(); rig.add(r.root); A.scene.add(rig);
        mixer = r.mx; acts.run = r.run; acts.walk = r.walk;
        acts.idle = mixer.clipAction(RIG.walk.clone()); acts.idle.play(); acts.idle.timeScale = 0; acts.idle.time = 0;
        acts.run.setEffectiveWeight(0); acts.walk.setEffectiveWeight(0); acts.idle.setEffectiveWeight(1);
        if (W.active) hint(T.hint);
        return;
      }
    }
    if (!THREE.GLTFLoader) return;
    const ld = new THREE.GLTFLoader();
    ld.load("models/player/player.glb", gl => {
      const root = gl.scene; let mesh = null;
      root.traverse(o => { if (o.isSkinnedMesh) mesh = o; o.frustumCulled = false; });
      if (mesh && mesh.material && mesh.material.emissive) { mesh.material = mesh.material.clone(); mesh.material.emissive.setScalar(0.85); }
      ld.load("models/player/player_walk.glb", w => {
        rig = new THREE.Group(); rig.add(root); A.scene.add(rig);
        mixer = new THREE.AnimationMixer(root);
        acts.run = mixer.clipAction(gl.animations[0]); acts.walk = mixer.clipAction(w.animations[0]);
        acts.idle = mixer.clipAction(w.animations[0].clone()); acts.idle.timeScale = 0; acts.idle.time = 0;
        for (const k in acts) { acts[k].play(); acts[k].setEffectiveWeight(k === "idle" ? 1 : 0); }
        if (W.active) hint(T.hint);
      }, undefined, e => console.warn("walk anim:", e));
    }, undefined, e => console.warn("player model:", e));
  }

  // ---------------------------------------------------------------- soft shadows under the player and the ball
  let shadowMat = null;
  function blob(size) {
    if (!shadowMat) {
      const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d");
      const g = x.createRadialGradient(32, 32, 2, 32, 32, 31); g.addColorStop(0, "rgba(0,0,0,.55)"); g.addColorStop(1, "rgba(0,0,0,0)");
      x.fillStyle = g; x.fillRect(0, 0, 64, 64);
      shadowMat = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 });
    }
    const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), shadowMat); m.rotation.x = -Math.PI / 2; m.renderOrder = 3; A.scene.add(m); return m;
  }

  // ---------------------------------------------------------------- the ball: dribble, kick, score
  const BR = 0.11;
  let ball = null, ballShadow = null, goalT = 0;
  const bv = { x: 0, y: 0, z: 0 };
  function buildBall() {
    const c = document.createElement("canvas"); c.width = 256; c.height = 128; const x = c.getContext("2d");
    x.fillStyle = "#f4f4f4"; x.fillRect(0, 0, 256, 128); x.fillStyle = "#1a1d24";
    for (let i = 0; i < 12; i++) { const px = (i % 6) * 43 + (i > 5 ? 21 : 0), py = i > 5 ? 88 : 36; x.beginPath(); for (let k = 0; k < 5; k++) { const a = k / 5 * Math.PI * 2 - Math.PI / 2; x.lineTo(px + Math.cos(a) * 12, py + Math.sin(a) * 15); } x.fill(); }
    ball = new THREE.Mesh(new THREE.SphereGeometry(BR, 20, 14), new THREE.MeshLambertMaterial({ map: new THREE.CanvasTexture(c) }));
    ball.position.set(0, BR, 0); A.scene.add(ball);
    ballShadow = blob(0.5);
    // goal nets so a goal looks like a goal
    const nc = document.createElement("canvas"); nc.width = nc.height = 32; const nx = nc.getContext("2d");
    nx.strokeStyle = "rgba(255,255,255,.95)"; nx.lineWidth = 3; nx.strokeRect(1.5, 1.5, 29, 29);
    const netTex = new THREE.CanvasTexture(nc); netTex.wrapS = netTex.wrapT = THREE.RepeatWrapping; netTex.anisotropy = 4;
    const netMat = (w, h) => { const t = netTex.clone(); t.needsUpdate = true; t.repeat.set(w / 0.14, h / 0.14);
      return new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: 0.12, depthWrite: false, side: THREE.DoubleSide, opacity: 0.85 }); };
    for (const sx of [-1, 1]) {
      const g = new THREE.Group(); g.position.x = sx * A.PW / 2;
      const back = new THREE.Mesh(new THREE.PlaneGeometry(7.32, 2.44), netMat(7.32, 2.44)); back.position.set(sx * 2, 1.22, 0); back.rotation.y = Math.PI / 2; g.add(back);
      const top = new THREE.Mesh(new THREE.PlaneGeometry(2, 7.32), netMat(2, 7.32)); top.rotation.x = -Math.PI / 2; top.position.set(sx * 1, 2.44, 0); g.add(top);
      for (const sz of [-1, 1]) { const side = new THREE.Mesh(new THREE.PlaneGeometry(2, 2.44), netMat(2, 2.44)); side.position.set(sx * 1, 1.22, sz * 3.66); g.add(side); }
      A.scene.add(g);
    }
  }
  function inGoal(x, y, z) { const gx = Math.abs(x) - A.PW / 2; return gx > -0.25 && gx < 2.4 && Math.abs(z) < 3.95 && y < 2.75; }   // goal frame + net, with a margin
  function ballFree(x, y, z) {                         // inside the goal nets the ball stops at the net
    const gx = Math.abs(x) - A.PW / 2;
    if (gx > 0 && gx < 2.4 && Math.abs(z) < 3.9 && y < 2.6) { if (gx > 2 || Math.abs(z) > 3.66 || y > 2.44) return false; return true; }
    return pointFree(x, Math.max(y, 0.06), z);
  }
  function ballFloor(x, z, y) { const f = floorAt(x, z, y, 0.2); return f === null ? 0 : f; }
  function tickBall(dt, mvx, mvz) {
    if (!ball) return;
    const sub = 3, h = dt / sub;
    for (let k = 0; k < sub; k++) {
      bv.y -= 9.8 * h;
      const nx = ball.position.x + bv.x * h, nz = ball.position.z + bv.z * h, ny = ball.position.y + bv.y * h;
      if (!ballFree(nx, ny, ball.position.z)) bv.x *= -0.55; else ball.position.x = nx;
      if (!ballFree(ball.position.x, ny, nz)) bv.z *= -0.55; else ball.position.z = nz;
      const fl = ballFloor(ball.position.x, ball.position.z, ball.position.y);
      if (ny - BR <= fl) { ball.position.y = fl + BR; if (bv.y < -1.2) { bv.y *= -0.55; sound.bounce(Math.min(1, -bv.y / 8)); } else bv.y = 0; const fr = Math.exp(-1.6 * h); bv.x *= fr; bv.z *= fr; }
      else ball.position.y = ny;
    }
    // roll
    const sp = Math.hypot(bv.x, bv.z);
    if (sp > 0.01) { const ax = new THREE.Vector3(bv.z, 0, -bv.x).normalize(); ball.rotateOnWorldAxis(ax, sp * dt / BR); }
    // the player dribbles the ball by running into it
    const dx = ball.position.x - me.x, dz = ball.position.z - me.z, d = Math.hypot(dx, dz);
    if (d < RAD + BR + 0.12 && ball.position.y - me.y < 0.9 && d > 1e-4) {
      const ux = dx / d, uz = dz / d, push = Math.max(0, mvx * ux + mvz * uz);
      ball.position.x = me.x + ux * (RAD + BR + 0.12); ball.position.z = me.z + uz * (RAD + BR + 0.12);
      if (push > 0.2) { bv.x = ux * push * 1.35 + mvx * 0.25; bv.z = uz * push * 1.35 + mvz * 0.25; }
    }
    if (ui.kick) ui.kick.classList.toggle("show", d < 2.2 && ball.position.y - me.y < 1.2);
    // goal: the whole ball over the line, between the posts, under the bar
    if (goalT <= 0 && Math.abs(ball.position.x) > A.PW / 2 + BR && Math.abs(ball.position.z) < 3.66 && ball.position.y < 2.44) { goalT = 3.2; goal(); }
    if (goalT > 0 && (goalT -= dt) <= 0) { ball.position.set(0, BR + 0.5, 0); bv.x = bv.y = bv.z = 0; }
    if (Math.abs(ball.position.x) > 400 || Math.abs(ball.position.z) > 400 || ball.position.y < -3) { ball.position.set(0, BR, 0); bv.x = bv.y = bv.z = 0; }
    ballShadow.position.set(ball.position.x, ballFloor(ball.position.x, ball.position.z, ball.position.y) + 0.02, ball.position.z);
  }
  function kick() {
    if (!ball) return;
    const dx = ball.position.x - me.x, dz = ball.position.z - me.z, d = Math.hypot(dx, dz);
    if (d > 2.2) return;
    // shoot where the camera looks (aim with the right thumb), like mobile football games
    const fx = -Math.sin(yaw), fz = -Math.cos(yaw), pow = (inp.run || inp.sprintLock) ? 24 : 17;
    me.face = Math.atan2(fx, fz);
    bv.x = fx * pow; bv.z = fz * pow; bv.y = pow * 0.32;
    if (d < 0.9) { ball.position.x = me.x + fx * 0.6; ball.position.z = me.z + fz * 0.6; }
    sound.kick();
  }
  function goal() {
    sound.cheer();
    if (!ui.goal) return;
    ui.goal.classList.remove("show"); void ui.goal.offsetWidth; ui.goal.classList.add("show");
  }

  // ---------------------------------------------------------------- sound (made in the browser, no files)
  const sound = (() => {
    let ctx = null, master = null, crowd = null, noise = null, on = true;
    try { on = localStorage.getItem("zfk_walk_snd") !== "0"; } catch (e) {}
    const mkNoise = () => { const b = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; l = (l + 0.02 * w) / 1.02; d[i] = l * 3.5 + w * 0.08; } return b; };
    function start() {
      if (ctx) { if (ctx.state === "suspended") ctx.resume(); return; }
      const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
      ctx = new AC(); master = ctx.createGain(); master.gain.value = on ? 1 : 0; master.connect(ctx.destination);
      noise = mkNoise();
      const src = ctx.createBufferSource(); src.buffer = noise; src.loop = true;
      const bp = ctx.createBiquadFilter(); bp.type = "bandpass"; bp.frequency.value = 650; bp.Q.value = 0.5;
      crowd = ctx.createGain(); crowd.gain.value = 0;
      src.connect(bp); bp.connect(crowd); crowd.connect(master); src.start();
    }
    function burst(dur, freq, gain, type = "lowpass") {
      if (!ctx || !on) return;
      const s = ctx.createBufferSource(); s.buffer = noise; const f = ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq;
      const g = ctx.createGain(), t = ctx.currentTime; g.gain.setValueAtTime(gain, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
      s.connect(f); f.connect(g); g.connect(master); s.start(t, Math.random() * 1.5, dur + 0.05);
    }
    function thump(freq, gain, dur) {
      if (!ctx || !on) return;
      const o = ctx.createOscillator(), g = ctx.createGain(), t = ctx.currentTime; o.frequency.setValueAtTime(freq, t); o.frequency.exponentialRampToValueAtTime(freq * 0.5, t + dur);
      g.gain.setValueAtTime(gain, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur); o.connect(g); g.connect(master); o.start(t); o.stop(t + dur + 0.02);
    }
    return {
      start,
      toggle() { on = !on; try { localStorage.setItem("zfk_walk_snd", on ? "1" : "0"); } catch (e) {} if (master) master.gain.value = on ? 1 : 0; return on; },
      get on() { return on; },
      crowd(level) { if (crowd) crowd.gain.setTargetAtTime(level, ctx.currentTime, 0.4); },
      step(hard, run) { burst(run ? 0.07 : 0.06, hard ? 1800 : 900, run ? 0.22 : 0.15); },
      kick() { thump(140, 0.7, 0.14); burst(0.05, 2500, 0.25, "highpass"); },
      bounce(k) { thump(110, 0.25 * k, 0.08); },
      cheer() { if (!crowd || !on) return; const t = ctx.currentTime; crowd.gain.cancelScheduledValues(t); crowd.gain.setValueAtTime(crowd.gain.value, t); crowd.gain.linearRampToValueAtTime(1.1, t + 0.35); crowd.gain.setTargetAtTime(0.25, t + 1.2, 1.2); },
      stop() { if (ctx && ctx.state === "running") ctx.suspend(); },
    };
  })();

  // ---------------------------------------------------------------- automatic quality for the phone's speed
  const Q = { levels: [], i: 0, acc: 0, n: 0, good: 0 };
  function setupQuality() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    Q.levels = [Math.min(dpr, 1.5), Math.min(dpr, 1.25), Math.min(dpr, 1.0), 0.85, 0.7].filter((v, i, a) => a.indexOf(v) === i);
    Q.i = 0; applyQuality();
  }
  function applyQuality() { try { A.renderer.setPixelRatio(Q.levels[Q.i]); A.renderer.setSize(innerWidth, innerHeight, false); } catch (e) {} }
  function tickQuality(dt) {
    Q.acc += dt; Q.n++;
    if (Q.acc < 2) return;
    const fps = Q.n / Q.acc; Q.acc = 0; Q.n = 0;
    if (fps < 40 && Q.i < Q.levels.length - 1) { Q.i++; Q.good = 0; applyQuality(); if (LOOK.on && Q.i >= 3 && LOOK.shadows) setShadows(false); }
    else if (fps > 57 && Q.i > 0 && ++Q.good >= 3) { Q.i--; Q.good = 0; applyQuality(); }
  }

  // ---------------------------------------------------------------- input
  const inp = { jx: 0, jy: 0, run: false, jump: false, sprintLock: false };
  let yaw = 0, pitch = 0.18, camMode = "tps", camDist = 4.2, camCur = 4.2;
  const ui = {};
  const LANG = (() => { try { return localStorage.getItem("zfk_lang") || "uz"; } catch (e) { return "uz"; } })();
  const TX = {
    uz: { title: "ZAMIN FK — 3D", start: "▶ O‘YNASH", rot: "Telefonni yotqizib ushlang", hint: "Chap: yurish · O‘ng: qarash", load: "Yuklanmoqda…", orbit: "Xarita", tip: "Kirish eshiklari stadion atrofida. Tunnel sizni maydonga olib chiqadi." },
    ru: { title: "ZAMIN FK — 3D", start: "▶ ИГРАТЬ", rot: "Поверните телефон горизонтально", hint: "Слева: ходьба · Справа: обзор", load: "Загрузка…", orbit: "Карта", tip: "Входы — вокруг стадиона. Тоннель ведёт на поле." },
    en: { title: "ZAMIN FK — 3D", start: "▶ PLAY", rot: "Turn your phone sideways", hint: "Left: move · Right: look", load: "Loading…", orbit: "Map", tip: "Entrances are all around the stadium. Tunnels lead down to the pitch." },
  }[LANG] || null;
  const T = TX || { title: "ZAMIN FK — 3D", start: "▶ O‘YNASH", rot: "Telefonni yotqizib ushlang", hint: "Chap: yurish · O‘ng: qarash", load: "Yuklanmoqda…", orbit: "Xarita", tip: "" };

  const svg = (b) => '<svg viewBox="0 0 24 24" width="58%" height="58%" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">' + b + '</svg>';
  const ICON = {
    jump: svg('<path d="M12 20V6"/><path d="M5.5 12.5 12 6l6.5 6.5"/><path d="M5 3h14"/>'),
    run: svg('<circle cx="14.5" cy="4" r="1.9" fill="currentColor" stroke="none"/><path d="M6 21l3.2-5.2 3.3 2.2L14 13"/><path d="M9.2 9.5 12 8l3 3 3.2.8"/><path d="M14 13l-2-5"/><path d="M8 13.2 5 12"/>'),
    cam: svg('<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z"/><circle cx="12" cy="12" r="3"/>'),
  };
  function el(tag, id, parent, html) { const e = document.createElement(tag); if (id) e.id = id; if (html != null) e.innerHTML = html; (parent || document.body).appendChild(e); return e; }
  function buildUI() {
    const css = `
#walk{position:fixed;inset:0;z-index:50;pointer-events:none;user-select:none;-webkit-user-select:none;font-family:Montserrat,Arial,sans-serif;color:#fff;-webkit-tap-highlight-color:transparent}
#walk .zone{position:absolute;top:0;bottom:0;pointer-events:auto;touch-action:none}
#wagain{position:absolute;left:50%;top:calc(env(safe-area-inset-top) + 12px);transform:translateX(-50%);display:none;pointer-events:auto;font:900 15px Montserrat,Arial,sans-serif;color:#0D2557;background:#FFD23F;border:0;border-radius:16px;padding:10px 18px;box-shadow:0 6px 18px rgba(0,0,0,.35)}
#walk.left #wagain{display:block}
#wjz{left:0;width:46%}#wlz{right:0;width:54%}
#wjb{position:absolute;width:128px;height:128px;margin:-64px 0 0 -64px;border-radius:50%;background:rgba(255,255,255,.10);border:2px solid rgba(255,255,255,.35);display:none;pointer-events:none;box-shadow:0 0 0 1px rgba(0,0,0,.15)}
#wjk{position:absolute;left:50%;top:50%;width:58px;height:58px;margin:-29px 0 0 -29px;border-radius:50%;background:rgba(255,255,255,.55);box-shadow:0 2px 10px rgba(0,0,0,.35)}
#wjb.sprint{border-color:#FFD23F}#wjb.sprint #wjk{background:#FFD23F}
#wjr{position:absolute;left:calc(env(safe-area-inset-left) + 70px);bottom:calc(env(safe-area-inset-bottom) + 34px);width:110px;height:110px;margin:0;border-radius:50%;border:2px dashed rgba(255,255,255,.28);pointer-events:none}
.wb{position:absolute;border-radius:50%;background:rgba(13,37,87,.55);border:2px solid rgba(255,255,255,.45);color:#fff;font:900 13px Montserrat,Arial,sans-serif;display:flex;align-items:center;justify-content:center;text-align:center;pointer-events:auto;backdrop-filter:blur(2px)}
.wb:active,.wb.on{background:rgba(255,210,63,.85);color:#0D2557;border-color:#FFD23F}
#wjump{width:84px;height:84px;right:calc(env(safe-area-inset-right) + 30px);bottom:calc(env(safe-area-inset-bottom) + 34px);font-size:30px}
#wrun{width:62px;height:62px;right:calc(env(safe-area-inset-right) + 128px);bottom:calc(env(safe-area-inset-bottom) + 30px);font-size:24px}
#wcam{width:50px;height:50px;right:calc(env(safe-area-inset-right) + 46px);bottom:calc(env(safe-area-inset-bottom) + 132px);font-size:20px}
#wtop{position:absolute;top:calc(env(safe-area-inset-top) + 10px);right:calc(env(safe-area-inset-right) + 12px);display:flex;gap:8px}
#wtop button{pointer-events:auto;font:900 12px Montserrat,Arial,sans-serif;color:#fff;background:rgba(13,37,87,.75);border:2px solid rgba(255,255,255,.35);border-radius:14px;padding:8px 12px}
#wmap{position:absolute;left:calc(env(safe-area-inset-left) + 10px);top:calc(env(safe-area-inset-top) + 10px);width:118px;height:118px;border-radius:50%;border:2px solid rgba(255,255,255,.5);background:rgba(10,23,48,.55);pointer-events:none}
#wstart{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;background:radial-gradient(circle at 50% 40%,rgba(31,79,184,.55),rgba(10,23,48,.92));pointer-events:auto;text-align:center;padding:20px}
#wstart h1{margin:0;font-size:34px;font-weight:900;letter-spacing:1px}#wstart p{margin:0;color:#cfdcff;font-size:14px;font-weight:700}
#wstart button{font:900 20px Montserrat,Arial,sans-serif;color:#0D2557;background:#FFD23F;border:0;border-radius:18px;padding:16px 38px;box-shadow:0 8px 24px rgba(0,0,0,.35)}
#wrot{position:absolute;inset:0;display:none;align-items:center;justify-content:center;flex-direction:column;gap:14px;background:rgba(10,23,48,.94);font-weight:900;font-size:18px;text-align:center;padding:24px;pointer-events:auto}
#wrot .ph{width:54px;height:92px;border:4px solid #fff;border-radius:12px;animation:wrot 1.8s ease-in-out infinite}
@keyframes wrot{0%,30%{transform:rotate(0)}60%,100%{transform:rotate(-90deg)}}
@media (orientation:portrait){#walk.playing #wrot{display:flex}}
#whint{position:absolute;left:50%;top:calc(env(safe-area-inset-top) + 12px);transform:translateX(-50%);background:rgba(13,37,87,.75);border-radius:14px;padding:7px 14px;font-weight:700;font-size:12px;white-space:nowrap;pointer-events:none;transition:opacity .6s}
#walk:not(.playing) .hud{display:none}
#wkick{width:76px;height:76px;right:calc(env(safe-area-inset-right) + 122px);bottom:calc(env(safe-area-inset-bottom) + 104px);font-size:34px;display:none}
#wkick.show{display:flex;animation:wpop .25s ease-out}
@keyframes wpop{from{transform:scale(.6)}to{transform:scale(1)}}
#wgoal{position:absolute;left:50%;top:38%;transform:translate(-50%,-50%) scale(.4);font:900 64px Montserrat,Arial,sans-serif;color:#FFD23F;text-shadow:0 4px 0 #0D2557,0 0 30px rgba(255,210,63,.6);opacity:0;pointer-events:none;letter-spacing:4px}
#wgoal.show{animation:wgoal 2.6s ease-out}
@keyframes wgoal{0%{opacity:0;transform:translate(-50%,-50%) scale(.4)}12%{opacity:1;transform:translate(-50%,-50%) scale(1.15)}22%{transform:translate(-50%,-50%) scale(1)}80%{opacity:1}100%{opacity:0;transform:translate(-50%,-60%) scale(1)}}
body.walking > :not(#c):not(#walk):not(script){display:none !important}`;
    el("style", null, document.head, css);
    const root = el("div", "walk");
    ui.root = root;
    ui.jz = el("div", "wjz", root); ui.jz.className = "zone hud";
    ui.lz = el("div", "wlz", root); ui.lz.className = "zone hud";
    ui.ring = el("div", "wjr", root); ui.ring.className = "hud";
    ui.jb = el("div", "wjb", root); ui.jk = el("div", "wjk", ui.jb);
    ui.map = el("canvas", "wmap", root); ui.map.className = "hud"; ui.map.width = ui.map.height = 236;
    ui.jump = el("div", "wjump", root, ICON.jump); ui.jump.className = "wb hud";
    ui.run = el("div", "wrun", root, ICON.run); ui.run.className = "wb hud";
    ui.cam = el("div", "wcam", root, ICON.cam); ui.cam.className = "wb hud";
    ui.top = el("div", "wtop", root); ui.top.className = "hud";
    ui.snd = el("button", null, ui.top, sound.on ? "🔊" : "🔇");
    ui.exit = el("button", null, ui.top, "🗺 " + T.orbit);
    ui.kick = el("div", "wkick", root, "⚽"); ui.kick.className = "wb hud";
    ui.goal = el("div", "wgoal", root, "GOL!"); ui.goal.className = "hud";
    ui.hint = el("div", "whint", root, T.hint); ui.hint.className = "hud";
    ui.start = el("div", "wstart", root, `<h1>${T.title}</h1><p>${T.tip}</p><button id="wgo">${T.start}</button><p>${T.hint}</p>`);
    ui.rot = el("div", "wrot", root, `<div class="ph"></div><div>${T.rot}</div>`);
    ui.again = el("button", "wagain", root, T.start);
    bindInput();
  }
  let hintT = 0;
  function hint(t) { if (!ui.hint) return; if (t) { ui.hint.textContent = t; ui.hint.style.opacity = 1; hintT = 4; } }

  function bindInput() {
    const J = { id: null, x0: 0, y0: 0 }, L = { id: null, x: 0, y: 0 };
    const R = 56;
    ui.jz.addEventListener("pointerdown", e => {
      if (J.id !== null) return; J.id = e.pointerId; J.x0 = e.clientX; J.y0 = e.clientY;
      ui.jb.style.display = "block"; ui.jb.style.left = J.x0 + "px"; ui.jb.style.top = J.y0 + "px"; ui.ring.style.display = "none";
      ui.jk.style.transform = ""; try { ui.jz.setPointerCapture(e.pointerId); } catch (x) {}
      e.preventDefault();
    });
    ui.lz.addEventListener("pointerdown", e => { if (L.id !== null) return; L.id = e.pointerId; L.x = e.clientX; L.y = e.clientY; try { ui.lz.setPointerCapture(e.pointerId); } catch (x) {} e.preventDefault(); });
    const move = e => {
      if (e.pointerId === J.id) {
        let dx = e.clientX - J.x0, dy = e.clientY - J.y0; const m = Math.hypot(dx, dy);
        // the base follows the thumb when it slides past the edge, like in mobile shooters
        if (m > R * 1.6) { const k = (m - R * 1.6) / m; J.x0 += dx * k; J.y0 += dy * k; dx = e.clientX - J.x0; dy = e.clientY - J.y0; ui.jb.style.left = J.x0 + "px"; ui.jb.style.top = J.y0 + "px"; }
        const mm = Math.min(1, Math.hypot(dx, dy) / R), ang = Math.atan2(dy, dx), cl = Math.min(Math.hypot(dx, dy), R);
        ui.jk.style.transform = `translate(${Math.cos(ang) * cl}px,${Math.sin(ang) * cl}px)`;
        inp.jx = Math.cos(ang) * mm; inp.jy = -Math.sin(ang) * mm;
        inp.sprintLock = Math.hypot(dx, dy) > R * 1.35 && -dy > Math.abs(dx);     // push far up = sprint
        ui.jb.classList.toggle("sprint", inp.sprintLock || inp.run);
      } else if (e.pointerId === L.id) {
        const dx = e.clientX - L.x, dy = e.clientY - L.y; L.x = e.clientX; L.y = e.clientY;
        const k = 2.6 / Math.max(320, Math.min(innerWidth, innerHeight));
        yaw -= dx * k; pitch = Math.max(-0.75, Math.min(1.1, pitch + dy * k * 0.8));
      }
    };
    const up = e => {
      if (e.pointerId === J.id) { J.id = null; inp.jx = inp.jy = 0; inp.sprintLock = false; ui.jb.style.display = "none"; ui.ring.style.display = ""; ui.jb.classList.remove("sprint"); }
      if (e.pointerId === L.id) L.id = null;
    };
    for (const z of [ui.jz, ui.lz]) { z.addEventListener("pointermove", move); z.addEventListener("pointerup", up); z.addEventListener("pointercancel", up); }
    const tapBtn = (b, f) => b.addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); f(); });
    tapBtn(ui.jump, () => { inp.jump = true; });
    tapBtn(ui.kick, () => kick());
    ui.snd.addEventListener("click", () => { ui.snd.textContent = sound.toggle() ? "🔊" : "🔇"; });
    tapBtn(ui.run, () => { inp.run = !inp.run; ui.run.classList.toggle("on", inp.run); });
    tapBtn(ui.cam, () => { camMode = camMode === "tps" ? "fps" : "tps"; ui.cam.classList.toggle("on", camMode === "fps"); if (rig) rig.visible = camMode === "tps"; });
    ui.exit.addEventListener("click", () => W.stop());
    ui.root.querySelector("#wgo").addEventListener("click", () => W.start());
    ui.again.addEventListener("click", () => W.start());
    // keyboard for testing on a computer
    const K = {};
    addEventListener("keydown", e => { if (!W.active) return; K[e.code] = true; if (e.code === "Space") inp.jump = true; if (e.code === "ShiftLeft") inp.run = true; if (e.code === "KeyF") kick(); if (e.code === "KeyV") ui.cam.dispatchEvent(new PointerEvent("pointerdown")); kb(); });
    addEventListener("keyup", e => { K[e.code] = false; if (e.code === "ShiftLeft") inp.run = false; kb(); });
    const kb = () => { if (J.id !== null) return; inp.jx = (K.KeyD || K.ArrowRight ? 1 : 0) - (K.KeyA || K.ArrowLeft ? 1 : 0); inp.jy = (K.KeyW || K.ArrowUp ? 1 : 0) - (K.KeyS || K.ArrowDown ? 1 : 0); const m = Math.hypot(inp.jx, inp.jy); if (m > 1) { inp.jx /= m; inp.jy /= m; } };
  }

  // ---------------------------------------------------------------- start / stop
  let saved = null;
  W.start = function () {
    if (!A) return;
    W.active = true; document.body.classList.add("walking"); ui.root.classList.add("playing"); ui.root.classList.remove("left"); ui.start.style.display = "none";
    A.controls.enabled = false;
    saved = saved || { near: A.camera.near, fov: A.camera.fov };
    A.camera.near = 0.08; A.camera.fov = 62; A.camera.updateProjectionMatrix();
    const de = document.documentElement;
    try {
      const TG = A.TG;
      if (TG) {
        try { TG.disableVerticalSwipes && TG.disableVerticalSwipes(); } catch (e) {}
        try { TG.requestFullscreen && TG.requestFullscreen(); } catch (e) {}
      }
      else if (de.requestFullscreen) de.requestFullscreen({ navigationUI: "hide" }).then(() => screen.orientation && screen.orientation.lock && screen.orientation.lock("landscape").catch(() => {})).catch(() => {});
    } catch (e) {}
    if (!rig) hint(T.load); else hint(T.hint);
    sound.start();
    window.__zfkWalkOn = true; window.__zfkNoBloom = !/[?&]time=night/.test(location.search);   // by day the bloom pass is almost invisible but costs a lot on phones
    setupQuality();
    try { applyLook(); } catch (e) { console.error("look", e); }
  };
  W.stop = function () {
    W.active = false; document.body.classList.remove("walking"); ui.root.classList.remove("playing"); ui.root.classList.add("left");
    A.controls.enabled = true;
    if (saved) { A.camera.near = saved.near; A.camera.fov = saved.fov; A.camera.updateProjectionMatrix(); }
    A.controls.target.set(me.x, 0, me.z); A.camera.position.set(me.x + 90, 70, me.z + 110);
    try { if (document.fullscreenElement) document.exitFullscreen(); } catch (e) {}
    sound.stop(); window.__zfkNoBloom = false; window.__zfkWalkOn = false;
    try { if (LOOK.on) setShadows(false); } catch (e) {}
    try { A.renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); A.renderer.setSize(innerWidth, innerHeight, false); } catch (e) {}
  };


  // ---------------------------------------------------------------- realistic look (walk only; the live page keeps its own)
  // Textures were made in Blender (procedural grass, concrete and track, baked to images) and ship in walk-assets/.
  W.assetV = "__ASSETV__";
  const LOOK = { on: false, sun: null, hemi: null, shadows: false, sunDir: null, lastSunPos: null, done: false };
  const ASSET = (n) => "walk-assets/" + n + "?v=" + (W.assetV || "1");
  function loadTex(n, rep) { const t = new THREE.TextureLoader().load(ASSET(n)); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (rep) t.repeat.set(rep[0], rep[1]); return t; }
  function pitchCanvas() {                                   // sharp lines and mowing stripes (the live texture is 10 cm per pixel)
    const PW = A.PW, PH = A.PH, M = 2, S = 18, w = Math.round((PW + 2 * M) * S), h = Math.round((PH + 2 * M) * S);
    const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
    const X = (m) => (m + PW / 2 + M) * S, Y = (m) => (m + PH / 2 + M) * S;
    const band = PW / 20;
    for (let i = -2; i < 22; i++) { x.fillStyle = i % 2 ? "#346c2e" : "#3e7a37"; x.fillRect(X(-PW / 2 + i * band), 0, band * S + 1, h); }
    const wear = (cx, cy, r, a) => { const g = x.createRadialGradient(X(cx), Y(cy), 0, X(cx), Y(cy), r * S); g.addColorStop(0, "rgba(120,110,60," + a + ")"); g.addColorStop(1, "rgba(120,110,60,0)"); x.fillStyle = g; x.fillRect(0, 0, w, h); };
    for (const sx of [-1, 1]) { wear(sx * (PW / 2 - 3), 0, 6, .32); wear(sx * (PW / 2 - 11), 0, 5, .16); }
    wear(0, 0, 7, .12);
    x.strokeStyle = "rgba(250,250,245,.95)"; x.lineWidth = 0.12 * S; x.lineCap = "round";
    const L = (a, b, c2, d) => { x.beginPath(); x.moveTo(X(a), Y(b)); x.lineTo(X(c2), Y(d)); x.stroke(); };
    const R = (a, b, c2, d) => { x.strokeRect(X(a), Y(b), (c2 - a) * S, (d - b) * S); };
    const ARC = (cx, cy, r, a0, a1) => { x.beginPath(); x.arc(X(cx), Y(cy), r * S, a0, a1); x.stroke(); };
    const DOT = (cx, cy) => { x.fillStyle = "rgba(250,250,245,.95)"; x.beginPath(); x.arc(X(cx), Y(cy), 0.16 * S, 0, 7); x.fill(); };
    R(-PW / 2, -PH / 2, PW / 2, PH / 2); L(0, -PH / 2, 0, PH / 2); ARC(0, 0, 9.15, 0, 7); DOT(0, 0);
    for (const sx of [-1, 1]) {
      const gl = sx * PW / 2;
      R(Math.min(gl, gl - sx * 16.5), -20.16, Math.max(gl, gl - sx * 16.5), 20.16);
      R(Math.min(gl, gl - sx * 5.5), -9.16, Math.max(gl, gl - sx * 5.5), 9.16);
      DOT(gl - sx * 11, 0);
      const a = Math.acos(5.5 / 9.15); if (sx < 0) ARC(gl + 11, 0, 9.15, -a, a); else ARC(gl - 11, 0, 9.15, Math.PI - a, Math.PI + a);
      for (const sz of [-1, 1]) { const cy = sz * PH / 2; ARC(gl, cy, 1, sx < 0 ? (sz < 0 ? 0 : -Math.PI / 2) : (sz < 0 ? Math.PI / 2 : Math.PI), sx < 0 ? (sz < 0 ? Math.PI / 2 : 0) : (sz < 0 ? Math.PI : Math.PI * 1.5)); }
    }
    const t = new THREE.CanvasTexture(c); t.anisotropy = 8; return { t, w: PW + 2 * M, h: PH + 2 * M };
  }
  function withDetail(mat, tex, rep, gain) {               // multiplies a tiling detail texture over the material's own map
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.detailMap = { value: tex }; sh.uniforms.detailRep = { value: new THREE.Vector2(rep[0], rep[1]) };
      sh.fragmentShader = "uniform sampler2D detailMap; uniform vec2 detailRep;\n" + sh.fragmentShader.replace("#include <map_fragment>",
        "#include <map_fragment>\n diffuseColor.rgb *= texture2D(detailMap, vUv * detailRep).rgb * " + gain.toFixed(3) + ";");
    };
    mat.needsUpdate = true;
  }
  function slimFans() {                                     // fans: real head size and a shaped torso instead of a can
    const F = A.FAN_MESHES; if (!F || F.length < 9) return;
    const [bodies, heads, , , , , , hair, afro] = F;
    for (const m of [heads, hair, afro]) { m.geometry.scale(0.8, 0.8, 0.8); m.geometry.translate(0, -0.03, 0); }
    const prof = [[0.001, -0.25], [0.165, -0.25], [0.158, -0.12], [0.165, 0.02], [0.19, 0.13], [0.2, 0.19], [0.17, 0.235], [0.09, 0.255], [0.06, 0.27], [0.001, 0.27]].map(p => new THREE.Vector2(p[0], p[1]));
    const g = new THREE.LatheGeometry(prof, 16); g.scale(1, 1, 0.72); bodies.geometry.dispose(); bodies.geometry = g;
  }
  function staffFigures() {                                 // club staff along the touchline had 52 cm heads
    for (const s of (A.squad || [])) { if (!s || !s.g || s.rig || s.__slim) continue; s.__slim = true;
      s.g.traverse(o => { if (o.isMesh && o.geometry && o.geometry.type === "SphereGeometry" && o.geometry.parameters.radius > 0.2) { o.scale.setScalar(0.48); o.position.y -= 0.12; } }); }
  }
  function setShadows(on) {
    const r = A.renderer; LOOK.shadows = on;
    r.shadowMap.enabled = on; r.shadowMap.type = THREE.PCFShadowMap; r.shadowMap.needsUpdate = true;
    if (LOOK.sun) LOOK.sun.castShadow = on;
    if (pShadow) pShadow.material.opacity = on ? 0.45 : 1;
    A.scene.traverse(o => { if (o.material) { const ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach(m => { m.needsUpdate = true; }); } });
  }
  function applyLook() {
    if (LOOK.done) { setShadows(Q.i < 3); return; }
    LOOK.done = true;
    A.scene.traverse(o => { if (o.isDirectionalLight && !LOOK.sun) LOOK.sun = o; if (o.isHemisphereLight && !LOOK.hemi) LOOK.hemi = o; });
    const r = A.renderer;
    const qs = new URLSearchParams(location.search), tm = qs.get("tm") || "none";
    r.toneMapping = tm === "none" ? THREE.NoToneMapping : tm === "reinhard" ? THREE.ReinhardToneMapping : THREE.ACESFilmicToneMapping;
    r.toneMappingExposure = +(qs.get("exp") || 1.0);
    const sun = LOOK.sun;
    if (sun) {
      sun.shadow.mapSize.set(Q.levels[0] >= 1.4 ? 2048 : 1024, Q.levels[0] >= 1.4 ? 2048 : 1024);
      const c = sun.shadow.camera; c.left = -24; c.right = 24; c.top = 24; c.bottom = -24; c.near = 5; c.far = 320; c.updateProjectionMatrix();
      sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03;
      if (!sun.target.parent) A.scene.add(sun.target);
    }
    const detail = loadTex("grass_detail.jpg"), conc = loadTex("concrete.jpg"), trk = loadTex("track.jpg");
    A.scene.traverse(o => {
      if (!o.isMesh || !o.geometry) return;
      const gp = o.geometry.parameters || {}, m = o.material;
      if (o.geometry.type === "PlaneGeometry" && Math.abs(gp.width - (A.PW + 4)) < 0.01 && Math.abs(gp.height - (A.PH + 4)) < 0.01) {   // pitch
        const pc = pitchCanvas(); o.geometry = new THREE.PlaneGeometry(pc.w, pc.h); m.map = pc.t; withDetail(m, detail, [pc.w / 1.6, pc.h / 1.6], 1.22);
      } else if (o.geometry.type === "PlaneGeometry" && Math.abs(gp.width - (A.PW + 18)) < 0.01) {                                       // running track
        m.color.set(0xad7570); m.map = trk; trk.repeat.set(gp.width / 2.2, gp.height / 2.2); m.needsUpdate = true;
      } else if (o.geometry.type === "PlaneGeometry" && A.OUT_A && Math.abs(gp.width - (A.OUT_A + 48) * 2) < 0.01 && m.map) {        // plaza tiles read as snow in full sun
        m.color.set(0xb4ad9f); m.needsUpdate = true;
      } else if (m && m.vertexColors && m.map && m.emissive && m.emissive.getHex() === 0x0b0c0f) {                                       // stadium concrete
        m.map = conc; m.needsUpdate = true;
      }
      o.receiveShadow = true;
    });
    const cast = (root) => root && root.traverse(o => { if (o.isMesh || o.isSkinnedMesh) o.castShadow = true; });
    cast(rig); cast(ball);
    for (const k of ["chairs", "chairBacks", "steps"]) if (A[k]) { A[k].castShadow = true; A[k].receiveShadow = true; }
    (A.FAN_MESHES || []).forEach(m => { m.castShadow = true; });
    try { slimFans(); } catch (e) { console.warn("fans", e); }
    LOOK.on = true; setShadows(Q.i < 3);
  }
  function tickLook() {
    if (!LOOK.on) return;
    tickLook.t = (tickLook.t || 0) - 1; if (tickLook.t <= 0) { tickLook.t = 60; if (rig && !rig.__cast) { rig.__cast = true; rig.traverse(o => { if (o.isMesh || o.isSkinnedMesh) o.castShadow = true; }); } staffFigures(); for (const s of (A.squad || [])) if (s && s.g && !s.__cast) { s.__cast = true; s.g.traverse(o => { if (o.isMesh || o.isSkinnedMesh) o.castShadow = true; }); } }
    const sun = LOOK.sun; if (!sun || !LOOK.shadows) return;
    if (!LOOK.lastSunPos || !sun.position.equals(LOOK.lastSunPos)) { LOOK.sunDir = sun.position.clone().sub(sun.target.position).normalize(); }   // the day/night cycle moved the sun
    const px = Math.round(me.x / 2) * 2, pz = Math.round(me.z / 2) * 2;             // snap to 2 m so the shadow edges do not crawl
    sun.target.position.set(px, me.y, pz); sun.position.set(px, me.y, pz).addScaledVector(LOOK.sunDir, 160);
    sun.target.updateMatrixWorld(); LOOK.lastSunPos = sun.position.clone();
  }

  // ---------------------------------------------------------------- per-frame
  function tryMove(dx, dz) {
    const nx = me.x + dx, nz = me.z + dz;
    const f = floorAt(nx, nz, me.y);
    if (f === null) return false;
    const hy = Math.max(me.y, f);                                    // body height after the move (falls later if the floor is lower)
    for (const [ox, oz] of [[RAD, 0], [-RAD, 0], [0, RAD], [0, -RAD], [RAD * .7, RAD * .7], [-RAD * .7, RAD * .7], [RAD * .7, -RAD * .7], [-RAD * .7, -RAD * .7]])
      if (!freeAt(nx + ox, nz + oz, hy, STEP)) return false;
    me.x = nx; me.z = nz; if (f > me.y) { me.y = f; me.vy = Math.max(0, me.vy); }
    return true;
  }
  function moveH(dx, dz) {
    const L = Math.hypot(dx, dz); if (L < 1e-6) return 0;
    if (tryMove(dx, dz)) return 1;
    for (const a of [0.5, -0.5, 0.95, -0.95, 1.35, -1.35]) {           // slide along whatever is in the way
      const c = Math.cos(a), s = Math.sin(a), k = Math.cos(a);
      if (tryMove((dx * c - dz * s) * k, (dx * s + dz * c) * k)) return k;
    }
    return 0;
  }
  const V3 = () => new THREE.Vector3();
  const mvel = { x: 0, z: 0 }; let camPos = null, camLook = null, mapT = 0, dynT = 0, speedNow = 0, stepT = 0, pShadow = null, pRing = null;
  W.tick = function (dt) {
    if (!me) return;
    dt = Math.min(dt, 0.05);
    hintT -= dt; if (hintT < 0 && ui.hint) ui.hint.style.opacity = 0;
    if ((dynT -= dt) < 0) { dynT = 3; refreshDynamic(); }
    gatherMovers(); pushOut();
    tickQuality(dt); tickLook();
    // movement relative to the camera
    const fx = -Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = -Math.sin(yaw);
    const mag = Math.min(1, Math.hypot(inp.jx, inp.jy));
    const running = (inp.run || inp.sprintLock) && mag > 0.3;
    const sp = mag < 0.05 ? 0 : (running ? RUN_V : WALK_V * (0.45 + 0.55 * mag));
    let mx = (fx * inp.jy + rx * inp.jx), mz = (fz * inp.jy + rz * inp.jx); const ml = Math.hypot(mx, mz) || 1; mx /= ml; mz /= ml;
    let moved = 0;
    { const tx = sp > 0 ? mx * sp : 0, tz = sp > 0 ? mz * sp : 0, ex = tx - mvel.x, ez = tz - mvel.z, el2 = Math.hypot(ex, ez);
      const acc = (sp > 0 ? (running ? 11 : 14) : 16) * dt * (me.onGround !== false ? 1 : 0.7);       // run-up, braking, little control in the air
      if (el2 <= acc) { mvel.x = tx; mvel.z = tz; } else { mvel.x += ex / el2 * acc; mvel.z += ez / el2 * acc; } }
    const vlen = Math.hypot(mvel.x, mvel.z);
    if (vlen > 0.02) {
      const dist = vlen * dt, n = Math.ceil(dist / 0.2), ux = mvel.x / vlen, uz = mvel.z / vlen;
      for (let i = 0; i < n; i++) { const m = moveH(ux * dist / n, uz * dist / n); moved += m * dist / n; if (m < 0.5 && me.onGround !== false) { mvel.x *= 0.85; mvel.z *= 0.85; } }
      if (sp > 0) { const want = Math.atan2(mx, mz);
        let d = want - me.face; d = Math.atan2(Math.sin(d), Math.cos(d)); me.face += d * Math.min(1, dt * (running ? 7 : 10)); }
    } else { mvel.x = mvel.z = 0; }
    speedNow += ((moved / dt) - speedNow) * Math.min(1, dt * 10);
    tickBall(dt, sp > 0 ? mx * speedNow : 0, sp > 0 ? mz * speedNow : 0);
    // gravity, jump, ceilings
    const fl = floorAt(me.x, me.z, me.y, 0.05);
    const ground = fl !== null && me.y <= fl + 0.02;
    me.onGround = ground;
    if (inp.jump && ground) { me.vy = JUMP_V; }
    inp.jump = false;
    if (!ground || me.vy > 0) {
      me.vy -= GRAV * dt; let ny = me.y + me.vy * dt;
      const below = floorAt(me.x, me.z, Math.max(ny, me.y), 0.05);
      if (below !== null && ny <= below) { ny = below; me.vy = 0; }
      if (me.vy > 0 && !freeAt(me.x, me.z, ny, 0.02)) { me.vy = 0; ny = me.y; }
      me.y = ny;
    } else if (fl !== null) me.y = fl;
    if (me.y < -5) Object.assign(me, spawn());
    // animation
    if (rig) {
      rig.position.set(me.x, me.y, me.z); rig.rotation.y = me.face;
      const run = running && speedNow > 4.2, wk = speedNow > 0.25 && !run;
      const w = { idle: !run && !wk ? 1 : 0, walk: wk ? 1 : 0, run: run ? 1 : 0 };
      for (const k in acts) { const a = acts[k], cur = a.getEffectiveWeight(); a.setEffectiveWeight(cur + (w[k] - cur) * Math.min(1, dt * 8)); }
      acts.walk.timeScale = Math.max(0.6, speedNow / 1.5); acts.run.timeScale = Math.max(0.7, speedNow / 6.5);
      mixer.update(dt);
    }
    updateDoors(dt);
    // shadow, footsteps, crowd, sprint field of view
    const gfl = floorAt(me.x, me.z, me.y, 0.05);
    if (pShadow) { pShadow.position.set(me.x, (gfl === null ? me.y : gfl) + 0.02, me.z); const hk = Math.max(0.35, 1 - (me.y - (gfl || 0)) * 0.4); pShadow.scale.setScalar(hk); pShadow.visible = camMode === "tps"; if (pRing) { pRing.position.set(me.x, pShadow.position.y + 0.004, me.z); pRing.visible = camMode === "tps"; } }
    if (ground && speedNow > 0.6) { stepT -= dt * speedNow; if (stepT < 0) { stepT = running ? 1.6 : 1.1; const d = rhoOf(me.x, me.z) - P.rhoW; sound.step(d > -30 && d < 4.6 && me.y > 0.3, running); } }
    { const d = rhoOf(me.x, me.z) - P.rhoW; sound.crowd(d < 0 ? 0.28 : d < 4 ? 0.16 : Math.max(0.02, 0.12 - (d - 4) * 0.0015)); }
    { const fov = 62 + (running && speedNow > 4 ? 7 : 0); if (Math.abs(A.camera.fov - fov) > 0.05) { A.camera.fov += (fov - A.camera.fov) * Math.min(1, dt * 5); A.camera.updateProjectionMatrix(); } }
    // camera
    const cam = A.camera, head = V3().set(me.x, me.y + 1.62, me.z);
    const dir = V3().set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
    if (camMode === "fps") {
      cam.position.copy(head).addScaledVector(V3().set(fx, 0, fz), 0.12);
      cam.lookAt(cam.position.clone().sub(dir));
    } else {
      let sh = 0.45;
      while (sh > 0 && !pointFree(head.x + rx * sh, head.y, head.z + rz * sh)) sh -= 0.15;   // tight tunnel: keep the pivot out of the wall
      const shoulder = V3().set(rx, 0, rz).multiplyScalar(Math.max(0, sh));
      const tgt = head.clone().add(shoulder);
      let allowed = camDist;                                   // pull the camera in when a wall is behind you
      const hl = Math.hypot(dir.x, dir.z) || 1, bx = dir.x / hl, bz = dir.z / hl, headInGoal = inGoal(head.x, head.y, head.z);
      for (let i = 1; i <= 14; i++) {                               // the camera keeps 0.3 m from walls, fans and goal nets on every side
        const t = camDist * i / 14, p = tgt.clone().addScaledVector(dir, t);
        if (!pointFree(p.x, p.y, p.z) || !pointFree(p.x + rx * 0.3, p.y, p.z + rz * 0.3) || !pointFree(p.x - rx * 0.3, p.y, p.z - rz * 0.3) || !pointFree(p.x + bx * 0.3, p.y, p.z + bz * 0.3)
          || (!headInGoal && inGoal(p.x, p.y, p.z))) { allowed = Math.max(0.12, t - 0.35); break; }
      }
      camCur += (allowed - camCur) * Math.min(1, dt * (allowed < camCur ? 18 : 3));
      const want = tgt.clone().addScaledVector(dir, camCur);
      if (!camPos) camPos = want.clone(); camPos.lerp(want, Math.min(1, dt * (allowed < camCur - 0.2 ? 20 : 9)));
      cam.position.copy(camPos); cam.lookAt(tgt);
      if (rig) rig.visible = camCur > 1.1;
    }
    A.controls.target.copy(head);
    if ((mapT -= dt) < 0) { mapT = 0.12; drawMap(); }
  };

  // ---------------------------------------------------------------- minimap (turns with you)
  let mapPolys = null;
  function drawMap() {
    const c = ui.map, x = c.getContext("2d"), S = c.width, R = S / 2, sc = R / 95;
    x.clearRect(0, 0, S, S); x.save(); x.beginPath(); x.arc(R, R, R - 2, 0, 7); x.clip();
    x.translate(R, R); x.rotate(yaw); x.scale(sc, sc); x.translate(-me.x, -me.z);
    // stadium
    const rr = (off, fill, stroke) => { x.beginPath(); for (let i = 0; i <= 64; i++) { const p = A.rrPoint(P.a + off, P.b + off, P.r + off, i / 64 * A.rrLen(P.a + off, P.b + off, P.r + off)); i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1]); } if (fill) { x.fillStyle = fill; x.fill(); } if (stroke) { x.strokeStyle = stroke; x.lineWidth = 1.5 / sc * 2; x.stroke(); } };
    rr(4.5, "rgba(200,205,215,.55)"); rr(0, "rgba(31,79,184,.75)"); rr(-P.R * 0.95 - 0.5, "rgba(58,140,60,.95)");
    x.strokeStyle = "rgba(255,255,255,.8)"; x.lineWidth = 1; x.strokeRect(-A.PW / 2, -A.PH / 2, A.PW, A.PH);
    x.fillStyle = "#FFD23F"; for (const g of P.gates) { const p = A.rrPoint(P.a, P.b, P.r, g.s); x.beginPath(); x.arc(p[0] + p[2] * 4.6, p[1] + p[3] * 4.6, g.vom ? 2.6 : 1.6, 0, 7); x.fill(); }
    if (!mapPolys) mapPolys = A.MAP && A.MAP.buildings ? A.MAP.buildings.filter(([k, lv]) => !(k === "house" && lv <= 2)).map(([, , f]) => f) : [];
    x.fillStyle = "rgba(230,220,200,.7)";
    for (const f of mapPolys) { if (Math.abs(f[0] - me.x) > 140 || Math.abs(f[1] - me.z) > 140) continue; x.beginPath(); for (let i = 0; i < f.length; i += 2) i ? x.lineTo(f[i], f[i + 1]) : x.moveTo(f[i], f[i + 1]); x.fill(); }
    if (ball) { x.fillStyle = "#fff"; x.strokeStyle = "#000"; x.lineWidth = 0.6; x.beginPath(); x.arc(ball.position.x, ball.position.z, 1.6, 0, 7); x.fill(); x.stroke(); }
    x.restore();
    x.fillStyle = "#FFD23F"; x.strokeStyle = "#0D2557"; x.lineWidth = 3;
    x.beginPath(); x.moveTo(R, R - 14); x.lineTo(R + 9, R + 10); x.lineTo(R, R + 5); x.lineTo(R - 9, R + 10); x.closePath(); x.fill(); x.stroke();
    // north marker
    x.save(); x.translate(R, R); x.rotate(yaw); x.fillStyle = "#fff"; x.font = "900 22px Montserrat,Arial"; x.textAlign = "center"; x.fillText("N", 0, -R + 26); x.restore();
  }

  // ---------------------------------------------------------------- init
  function spawn() {
    // outside the main (south) entrance, facing the stadium
    const g = P.gates.filter(q => { const S = q.s > P.len / 2 ? q.s - P.len : q.s; return Math.abs(S) < P.hx; }).sort((p, q) => Math.abs((p.s > P.len / 2 ? p.s - P.len : p.s)) - Math.abs((q.s > P.len / 2 ? q.s - P.len : q.s)))[0];
    const s = g ? g.s : 0, p = A.rrPoint(P.a, P.b, P.r, s);
    yaw = 0; return { x: p[0] + p[2] * 16, y: 0, z: p[1] + p[3] * 16, vy: 0, face: Math.PI };
  }
  W.init = function (api) {
    A = api; THREE = api.THREE;
    if (!P) { console.warn("walk: stadium plan missing"); return; }
    try { WORLD_LIM = (A.WORLD || 1400) + 40; } catch (e) {}
    for (const v of P.voms) { const p = A.rrPoint(P.a, P.b, P.r, v.s); v.cx = p[0] - v.n[0] * P.rhoW; v.cz = p[1] - v.n[1] * P.rhoW; }
    openTunnels();
    buildStadiumBits();
    buildDoors();
    buildCityColliders();
    buildUI();
    me = spawn();
    buildBall(); pShadow = blob(1.1);
    pRing = new THREE.Mesh(new THREE.RingGeometry(0.46, 0.56, 40), new THREE.MeshBasicMaterial({ color: 0xffd23f, transparent: true, opacity: 0.9, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -6 }));
    pRing.rotation.x = -Math.PI / 2; pRing.renderOrder = 3; A.scene.add(pRing);
    loadPlayer();
    W.debug = { column, floorAt, stadiumCol, P: () => P, me: () => me, sOf, rhoOf, setMe: (x, z, y = 0) => Object.assign(me, { x, z, y }), setView: (y, p) => { yaw = y; pitch = p; }, input: inp, ball: () => ball, bv, kick, dyn: () => DYN, quality: () => Q, api: () => A };
    if (/[?&]walk=go/.test(location.search)) W.start();
  };
})();
