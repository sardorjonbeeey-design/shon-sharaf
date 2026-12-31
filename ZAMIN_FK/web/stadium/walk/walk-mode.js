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
  function column(x, z) {
    if (Math.abs(x) > WORLD_LIM || Math.abs(z) > WORLD_LIM) return [];
    let col = stadiumCol(x, z) || OPEN0;
    const sh = shapesAt(x, z);
    if (!sh.length) return col;
    for (const s of sh) {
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

  function buildCityColliders() {
    const map = A.MAP;
    const CLR = (x, z) => Math.abs(x) < A.OUT_A + 48 && Math.abs(z) < A.OUT_B + 42;
    if (map && map.buildings) {
      map.buildings.forEach(([kind, lv, f]) => {
        const ring = []; for (let i = 0; i < f.length; i += 2) ring.push([f[i], f[i + 1]]);
        if (ring.some(([x, z]) => CLR(x, z))) return;
        if (kind === "house" && lv <= 2) {                       // empty lot: low fence on every side (jump over it)
          for (let i = 0; i < ring.length; i++) { const [x1, z1] = ring[i], [x2, z2] = ring[(i + 1) % ring.length]; segShape(x1, z1, x2, z2, 0.2, 0.95); }
          return;
        }
        const H = lv ? lv * 3.1 : kind === "flat" ? 12.4 : kind === "school" ? 9.3 : kind === "mosque" ? 8 : kind === "house" ? 4 : 6.5;
        polyShape(ring, H);
      });
      // plaza hedges and planters around the stadium district
      const HX = A.OUT_A + 46, HZ = A.OUT_B + 40;
      for (const sx of [-1, 1]) for (let x = -HX + 6; x <= HX - 6; x += 9) if (Math.abs(x) > 12) boxShape(x, sx * HZ, 3, 0.7, 1.2);
      for (const sz of [-1, 1]) for (let z = -HZ + 6; z <= HZ - 6; z += 9) if (Math.abs(z) > 12) boxShape(sz * HX, z, 0.7, 3, 1.2);
      for (const [x, z] of [[HX, HZ], [-HX, HZ], [HX, -HZ], [-HX, -HZ], [12, HZ], [-12, HZ], [12, -HZ], [-12, -HZ]]) boxShape(x, z, 1.2, 1.2, 0.8);
    }
    // goal posts
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) addShape({ kind: "circ", cx: sx * A.PW / 2, cz: sz * 3.66, rr: 0.12 + RAD * 0.4, top: 2.52, bottom: 0, x0: sx * A.PW / 2 - 1, x1: sx * A.PW / 2 + 1, z0: sz * 3.66 - 1, z1: sz * 3.66 + 1 });
    for (const sx of [-1, 1]) addShape({ kind: "seg", ax: sx * A.PW / 2, az: -3.66, bx: sx * A.PW / 2, bz: 3.66, th: 0.1, top: 2.52, bottom: 2.36, x0: sx * A.PW / 2 - 1, x1: sx * A.PW / 2 + 1, z0: -5, z1: 5 });
  }
  const dynShapes = new Set();
  let dynSig = "";
  function refreshDynamic() {                        // fan homes and club buildings arrive from the server later
    let list = [];
    try { list = [...(A.homes || []), ...(A.hq || [])]; } catch (e) { return; }
    const sig = list.length + ":" + list.map(o => o.uuid).join(",");
    if (sig === dynSig) return; dynSig = sig;
    for (const [k, a] of grid) grid.set(k, a.filter(s => !dynShapes.has(s)));
    dynShapes.clear();
    const b = new THREE.Box3();
    for (const o of list) {
      if (!o || !o.visible) continue;
      b.setFromObject(o); if (b.isEmpty()) continue;
      const sh = { kind: "poly", ring: [[b.min.x, b.min.z], [b.max.x, b.min.z], [b.max.x, b.max.z], [b.min.x, b.max.z]], top: b.max.y, bottom: Math.max(0, b.min.y), x0: b.min.x, x1: b.max.x, z0: b.min.z, z1: b.max.z };
      dynShapes.add(sh); addShape(sh);
    }
  }

  // ---------------------------------------------------------------- player
  let me = null;                                     // { x, y, z, vy, ground, face }
  let rig = null, mixer = null, acts = {};
  function loadPlayer() {
    if (!THREE.GLTFLoader) return;
    const ld = new THREE.GLTFLoader();
    ld.load("models/player/player.glb", gl => {
      const root = gl.scene; let mesh = null;
      root.traverse(o => { if (o.isSkinnedMesh) mesh = o; o.frustumCulled = false; o.castShadow = true; });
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
body.walking > :not(#c):not(#walk):not(script){display:none !important}`;
    el("style", null, document.head, css);
    const root = el("div", "walk");
    ui.root = root;
    ui.jz = el("div", "wjz", root); ui.jz.className = "zone hud";
    ui.lz = el("div", "wlz", root); ui.lz.className = "zone hud";
    ui.ring = el("div", "wjr", root); ui.ring.className = "hud";
    ui.jb = el("div", "wjb", root); ui.jk = el("div", "wjk", ui.jb);
    ui.map = el("canvas", "wmap", root); ui.map.className = "hud"; ui.map.width = ui.map.height = 236;
    ui.jump = el("div", "wjump", root, "⤒"); ui.jump.className = "wb hud";
    ui.run = el("div", "wrun", root, "🏃"); ui.run.className = "wb hud";
    ui.cam = el("div", "wcam", root, "👁"); ui.cam.className = "wb hud";
    ui.top = el("div", "wtop", root); ui.top.className = "hud";
    ui.exit = el("button", null, ui.top, "🗺 " + T.orbit);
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
    tapBtn(ui.run, () => { inp.run = !inp.run; ui.run.classList.toggle("on", inp.run); });
    tapBtn(ui.cam, () => { camMode = camMode === "tps" ? "fps" : "tps"; ui.cam.classList.toggle("on", camMode === "fps"); if (rig) rig.visible = camMode === "tps"; });
    ui.exit.addEventListener("click", () => W.stop());
    ui.root.querySelector("#wgo").addEventListener("click", () => W.start());
    ui.again.addEventListener("click", () => W.start());
    // keyboard for testing on a computer
    const K = {};
    addEventListener("keydown", e => { if (!W.active) return; K[e.code] = true; if (e.code === "Space") inp.jump = true; if (e.code === "ShiftLeft") inp.run = true; if (e.code === "KeyV") ui.cam.dispatchEvent(new PointerEvent("pointerdown")); kb(); });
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
  };
  W.stop = function () {
    W.active = false; document.body.classList.remove("walking"); ui.root.classList.remove("playing"); ui.root.classList.add("left");
    A.controls.enabled = true;
    if (saved) { A.camera.near = saved.near; A.camera.fov = saved.fov; A.camera.updateProjectionMatrix(); }
    A.controls.target.set(me.x, 0, me.z); A.camera.position.set(me.x + 90, 70, me.z + 110);
    try { if (document.fullscreenElement) document.exitFullscreen(); } catch (e) {}
  };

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
  let camPos = null, camLook = null, mapT = 0, dynT = 0, speedNow = 0;
  W.tick = function (dt) {
    if (!me) return;
    dt = Math.min(dt, 0.05);
    hintT -= dt; if (hintT < 0 && ui.hint) ui.hint.style.opacity = 0;
    if ((dynT -= dt) < 0) { dynT = 3; refreshDynamic(); }
    // movement relative to the camera
    const fx = -Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = -Math.sin(yaw);
    const mag = Math.min(1, Math.hypot(inp.jx, inp.jy));
    const running = (inp.run || inp.sprintLock) && mag > 0.3;
    const sp = mag < 0.05 ? 0 : (running ? RUN_V : WALK_V * (0.45 + 0.55 * mag));
    let mx = (fx * inp.jy + rx * inp.jx), mz = (fz * inp.jy + rz * inp.jx); const ml = Math.hypot(mx, mz) || 1; mx /= ml; mz /= ml;
    let moved = 0;
    if (sp > 0) {
      const dist = sp * dt, n = Math.ceil(dist / 0.2);
      for (let i = 0; i < n; i++) moved += moveH(mx * dist / n, mz * dist / n) * dist / n;
      const want = Math.atan2(mx, mz);
      let d = want - me.face; d = Math.atan2(Math.sin(d), Math.cos(d)); me.face += d * Math.min(1, dt * 12);
    }
    speedNow += ((moved / dt) - speedNow) * Math.min(1, dt * 10);
    // gravity, jump, ceilings
    const fl = floorAt(me.x, me.z, me.y, 0.05);
    const ground = fl !== null && me.y <= fl + 0.02;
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
    // camera
    const cam = A.camera, head = V3().set(me.x, me.y + 1.62, me.z);
    const dir = V3().set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
    if (camMode === "fps") {
      cam.position.copy(head).addScaledVector(V3().set(fx, 0, fz), 0.12);
      cam.lookAt(cam.position.clone().sub(dir));
    } else {
      const shoulder = V3().set(rx, 0, rz).multiplyScalar(0.45);
      const tgt = head.clone().add(shoulder);
      let allowed = camDist;                                   // pull the camera in when a wall is behind you
      for (let i = 1; i <= 14; i++) { const t = camDist * i / 14, p = tgt.clone().addScaledVector(dir, t); if (!pointFree(p.x, p.y, p.z)) { allowed = Math.max(0.6, t - 0.35); break; } }
      camCur += (allowed - camCur) * Math.min(1, dt * (allowed < camCur ? 18 : 3));
      const want = tgt.clone().addScaledVector(dir, camCur);
      if (!camPos) camPos = want.clone(); camPos.lerp(want, Math.min(1, dt * 16));
      cam.position.copy(camPos); cam.lookAt(tgt);
      if (rig) rig.visible = camCur > 0.9;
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
    loadPlayer();
    W.debug = { column, floorAt, stadiumCol, P: () => P, me: () => me, sOf, rhoOf, setMe: (x, z, y = 0) => Object.assign(me, { x, z, y }), setView: (y, p) => { yaw = y; pitch = p; }, input: inp };
    if (/[?&]walk=go/.test(location.search)) W.start();
  };
})();
