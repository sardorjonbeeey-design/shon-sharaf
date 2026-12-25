// Living faces. The old painted face is wiped from the skin; eyes, brows and mouth are drawn again for every frame and laid on the front of the head.
import * as T from './vendor/three.js';
//            brow: 1 angry .. -1 worried · raise · eye open · lower lid up · happy closed eyes · smile · mouth open · mouth width · teeth together · pupil size
const M = (b, r, e, q, h, s, o, w, t, p) => ({ b, r, e, q, h, s, o, w, t, p });
const MOOD = {
  smirk: M(.9, 0, .92, .1, 0, 1, .55, 1, 1, 1), focus: M(.95, 0, .85, .25, 0, .15, .10, .55, 0, .9), run: M(.7, .1, .95, .1, 0, .35, .42, .62, 0, .95), effort: M(1.1, -.1, .62, .55, 0, -.2, .55, .85, 1, .8), shout: M(1.1, .1, 1.05, 0, 0, .5, 1, .95, 0, .75),
  joy: M(-.1, .8, 1, .2, 1, 1, 1, 1, 0, 1), sad: M(-1, .1, .72, .1, 0, -1, .06, .6, 0, 1.05), shock: M(-.5, 1.1, 1.25, 0, 0, -.35, .85, .42, 0, .6), angry: M(1.15, -.1, .8, .4, 0, -.8, .5, .9, 1, .8), proud: M(.45, .55, .9, .35, 0, 1, .6, 1, 1, 1), calm: M(.5, 0, .7, .05, 0, -.45, 0, .8, 0, 1), watch: M(.4, .55, 1.05, 0, 0, -.25, .05, .7, 0, .85),
};
const mix = (a, b, u) => a + (b - a) * u, clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export class Face {
  constructor(kind, skin, parts, size) { this.kind = kind; this.skin = skin; this.parts = parts; this.N = size; const c = this.c = document.createElement('canvas'); c.width = c.height = size; this.g = c.getContext('2d'); this.v = { ...MOOD[kind === 'ice' ? 'smirk' : 'calm'] }; this.to = MOOD[kind === 'ice' ? 'smirk' : 'calm']; this.lx = this.ly = this.tx = this.ty = 0; this.t = 0; this.blink = 2; this.B = 0; this.tex = new T.CanvasTexture(c); this.tex.colorSpace = T.SRGBColorSpace; this.tex.anisotropy = 4; this.last = ''; this.draw(); }
  mood(n, hold = 0) { if (this.hold > 0 && !hold) return; this.name = n; this.to = MOOD[n]; this.hold = hold; }
  update(dt) {
    this.t += dt; if (this.hold > 0) this.hold -= dt; const k = 1 - Math.exp(-13 * dt); for (const i in this.v) this.v[i] = mix(this.v[i], this.to[i], k); this.lx = mix(this.lx, this.tx, 1 - Math.exp(-18 * dt)); this.ly = mix(this.ly, this.ty, 1 - Math.exp(-18 * dt));
    this.blink -= dt; if (this.blink < 0) this.blink = 1.6 + 3 * Math.random(); this.B = this.blink < .15 ? Math.sin(this.blink / .15 * Math.PI) : 0;
    const key = [...Object.values(this.v), this.lx, this.ly, this.B].map(x => x.toFixed(2)).join(); if (key !== this.last) { this.last = key; this.draw(); }
  }
  draw() { const g = this.g; g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'copy'; g.drawImage(this.skin, 0, 0, this.N, this.N); g.globalCompositeOperation = 'source-atop'; g.scale(this.N / 1024, this.N / 1024); g.lineCap = g.lineJoin = 'round'; this.kind === 'ice' ? this.ice(g) : this.stone(g); this.tex.needsUpdate = true; }
  ice(g) {
    const v = this.v, INK = '#06206e';
    for (const m of [1, -1]) { // 1: eye on the left of the picture
      g.save(); g.translate(m > 0 ? 278 : 778, 632); g.scale(m, 1); const rx = 150, ry = 122, oy = v.b > 0 ? mix(455, 440, v.b) : mix(455, 505, -v.b), iy = v.b > 0 ? mix(490, 606, v.b) : mix(490, 405, -v.b), up = -58 * v.r, bo = oy - 632 + up, bi = iy - 632 + up, line = x => mix(bo, bi, (x + 150) / 310) + 34;
      const e = v.e * (1 - this.B), P = [], Q = []; for (let i = 0; i <= 26; i++) { const x = -rx + 2 * rx * i / 26, a = Math.sqrt(Math.max(0, 1 - (x / rx) ** 2)), yb = ry * a * (1 - .5 * v.q), yt = Math.max(-ry * a * Math.max(1, v.e), line(x), mix(yb, -ry * 1.02, clamp(e, 0, 1)) + (1 - clamp(e, 0, 1)) * 10); P.push([x, Math.min(yt, yb)]); Q.push([x, yb]); }
      const path = () => { g.beginPath(); P.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); for (let i = Q.length - 1; i >= 0; i--) g.lineTo(...Q[i]); g.closePath(); };
      if (v.h > .5) { g.strokeStyle = INK; g.lineWidth = 30; g.beginPath(); g.moveTo(-125, 42); g.quadraticCurveTo(0, -120 * v.h, 125, 42); g.stroke(); }
      else { path(); g.strokeStyle = INK; g.lineWidth = 17; g.stroke(); g.fillStyle = '#f7faff'; g.fill(); g.save(); path(); g.clip(); const X = 14 + this.lx * 62 * m, Y = 8 + this.ly * 42, r = 80 * mix(1, v.p, .35); g.fillStyle = '#0b63c4'; g.beginPath(); g.arc(X, Y, r + 5, 0, 7); g.fill(); const q = g.createLinearGradient(0, Y - r, 0, Y + r); q.addColorStop(0, '#0f8fe0'); q.addColorStop(1, '#2ff2ff'); g.fillStyle = q; g.beginPath(); g.arc(X, Y, r - 4, 0, 7); g.fill(); g.fillStyle = '#04124a'; g.beginPath(); g.ellipse(X, Y - 2, 34 * v.p, 50 * v.p, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(X - 26 * m, Y - 34, 17, 20, 0, 0, 7); g.fill(); g.fillStyle = '#ffffffa0'; g.beginPath(); g.arc(X + 26 * m, Y + 34, 9, 0, 7); g.fill(); g.fillStyle = '#0a2f7a2e'; g.beginPath(); P.forEach(([x, y], i) => i ? g.lineTo(x, y + 26) : g.moveTo(x, y + 26)); g.lineTo(rx, -200); g.lineTo(-rx, -200); g.fill(); g.restore(); }
      const c = -14 * v.b; g.beginPath(); g.moveTo(-190, bo + 4); g.lineTo(-140, bo - 42); g.quadraticCurveTo(0, (bo + bi) / 2 - 42 - Math.abs(c), 158, bi - 14); g.lineTo(166, bi + 16); g.lineTo(140, bi + 34); g.quadraticCurveTo(0, (bo + bi) / 2 + 24, -172, bo + 34); g.closePath(); g.fillStyle = INK; g.fill(); g.strokeStyle = '#2f6fe0'; g.lineWidth = 7; g.beginPath(); g.moveTo(-138, bo - 30); g.quadraticCurveTo(0, (bo + bi) / 2 - 30 - Math.abs(c), 146, bi - 4); g.stroke(); g.restore(); }
    this.mouth(g, 518, 822, 284, INK, '#0a1650', '#f8fbff', '#4f8dff', 58, 950);
  }
  mouth(g, cx, y, W, ink, dark, teeth, tongue, bend, max = 972) {
    const v = this.v, w = W * v.w, s = v.s, cy = y - s * bend * .75, um = y + s * bend * .55, lm = Math.min(max, um + 6 + 150 * v.o) , qu = 2 * um - cy, ql = 2 * lm - cy, P = () => { g.beginPath(); g.moveTo(cx - w, cy); g.quadraticCurveTo(cx, qu, cx + w, cy); g.quadraticCurveTo(cx + w * .55, ql - (ql - cy) * .12, cx, lm); g.quadraticCurveTo(cx - w * .55, ql - (ql - cy) * .12, cx - w, cy); g.closePath(); };
    if (v.o < .16) { g.strokeStyle = ink; g.lineWidth = 19; g.beginPath(); g.moveTo(cx - w, cy); g.quadraticCurveTo(cx, qu, cx + w, cy); g.stroke(); return; }
    P(); g.strokeStyle = ink; g.lineWidth = 24; g.stroke(); g.fillStyle = dark; g.fill(); g.save(); P(); g.clip(); if (v.t < .5) { g.fillStyle = tongue; g.beginPath(); g.ellipse(cx, lm + 8, w * .5, (lm - um) * .42, 0, 0, 7); g.fill(); } g.fillStyle = teeth; g.beginPath(); const d = mix(34 + 14 * v.o, 300, clamp(v.t, 0, 1)); g.moveTo(cx - w, cy - 30); g.lineTo(cx + w, cy - 30); g.lineTo(cx + w, cy + d * .5); g.quadraticCurveTo(cx, qu + d * 1.1, cx - w, cy + d * .5); g.fill();
    if (v.t > .5) { g.strokeStyle = '#8fa3c8'; g.lineWidth = 6; const my = (um + lm) / 2; g.beginPath(); g.moveTo(cx - w, cy + 8); g.quadraticCurveTo(cx, 2 * my - cy, cx + w, cy + 8); g.stroke(); g.lineWidth = 4; for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(cx + i * w * .25, um - 60); g.lineTo(cx + i * w * .235, lm + 20); g.stroke(); } } g.restore();
  }
  stone(g) {
    const v = this.v;
    for (const m of [1, -1]) { const cx = m > 0 ? 296 : 724, rise = -92 * Math.max(-.2, v.r), rot = (v.b - .5) * .20 * m, e = clamp(v.e * (1 - this.B), 0, 1.25); g.save(); g.translate(cx, 530); g.beginPath(); g.ellipse(0, 0, 150, 132, 0, 0, 7); g.fillStyle = '#2a1c14'; g.fill(); g.beginPath(); g.ellipse(0, 0, 136, 119, 0, 0, 7); g.clip(); const q = g.createRadialGradient(0, 20, 20, 0, 0, 140); q.addColorStop(0, '#ffe45e'); q.addColorStop(.7, '#ffbe22'); q.addColorStop(1, '#d9780a'); g.fillStyle = q; g.fillRect(-150, -140, 300, 280);
      const X = this.lx * 56, Y = 22 + this.ly * 36 - 20 * Math.max(0, v.r); g.fillStyle = '#1c0d06'; g.beginPath(); g.ellipse(X, Y, 42 * v.p, 46 * v.p, 0, 0, 7); g.fill(); g.fillStyle = '#fff6cf'; g.beginPath(); g.arc(X - 15, Y - 17, 10, 0, 7); g.fill(); g.fillStyle = '#5f6370'; g.fillRect(-150, -150, 300, 270 * (1 - Math.min(1, e / .7)) * 1.05 + 4); g.beginPath(); g.moveTo(-150, 140); g.lineTo(-150, 120 - 95 * v.q); g.quadraticCurveTo(0, 96 - 90 * v.q - 40 * Math.max(0, v.s) * v.q, 150, 120 - 95 * v.q); g.lineTo(150, 140); g.fill(); g.restore();
      g.save(); g.translate(m > 0 ? 291 : 738, 395 + rise * .85 + (v.b > .8 ? 10 : 0)); g.rotate(rot); g.shadowColor = '#000a'; g.shadowBlur = 16; g.shadowOffsetY = 10 * this.N / 1024; g.drawImage(this.parts, m > 0 ? 0 : 512, 0, 450, 215, m > 0 ? -221 : -218, -105, 450, 215); g.restore(); }
    const y = 752 - 34 * v.o, drop = 78 * v.o, lip = 118 - drop * .75; g.drawImage(this.parts, 0, 256, 750, 170, 155, y + drop + 4, 714, lip); this.mouth(g, 512, y, 280, '#1b1a20', '#160f12', '#e4dfcb', '#7a3a34', 50, 846);
  }
}
