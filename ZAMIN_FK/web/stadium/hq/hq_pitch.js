  // ---- HQ pitch: mowing stripes, regulation markings, crest ----
  const CW = 2048, CH = 1352, PWm = PW + 4, PHm = PH + 4, SX = CW / PWm, SZ = CH / PHm;
  const cv = document.createElement("canvas"); cv.width = CW; cv.height = CH;
  const x = cv.getContext("2d");
  const X = m => (m + PWm / 2) * SX, Zc = m => (m + PHm / 2) * SZ;
  const nz = document.createElement("canvas"); nz.width = nz.height = 256; { const nx = nz.getContext("2d"), id = nx.createImageData(256, 256);
    for (let i = 0; i < id.data.length; i += 4) { const g = 90 + Math.random() * 90 | 0; id.data[i] = id.data[i + 1] = id.data[i + 2] = g; id.data[i + 3] = 255; } nx.putImageData(id, 0, 0); }
  const sw = 7;                                                           // stripe width, metres
  for (let i = -8; i < 8; i++) { x.fillStyle = (i & 1) ? "#3c8b3a" : "#48993f"; x.fillRect(X(i * sw - sw / 2), 0, sw * SX + 1, CH); }
  x.fillStyle = "#34762f"; x.fillRect(0, 0, CW, Zc(-PH / 2)); x.fillRect(0, Zc(PH / 2), CW, CH); x.fillRect(0, 0, X(-PW / 2), CH); x.fillRect(X(PW / 2), 0, CW, CH);   // out-of-play border
  x.globalCompositeOperation = "overlay"; x.globalAlpha = .33; x.fillStyle = x.createPattern(nz, "repeat"); x.fillRect(0, 0, CW, CH);
  x.globalAlpha = .06; x.fillStyle = "#000"; for (let px = 0; px < CW; px += 5) x.fillRect(px, 0, 1, CH);          // mower lines
  x.globalCompositeOperation = "source-over"; x.globalAlpha = 1;
  const vg = x.createRadialGradient(CW / 2, CH / 2, CH * .25, CW / 2, CH / 2, CW * .62); vg.addColorStop(0, "rgba(255,255,220,.06)"); vg.addColorStop(1, "rgba(0,20,0,.22)"); x.fillStyle = vg; x.fillRect(0, 0, CW, CH);
  x.strokeStyle = "rgba(255,255,255,.93)"; x.lineWidth = .14 * SX; x.lineCap = "butt";
  const L = (x1, z1, x2, z2) => { x.beginPath(); x.moveTo(X(x1), Zc(z1)); x.lineTo(X(x2), Zc(z2)); x.stroke(); };
  const A = (cx, cz, r, a0, a1) => { x.beginPath(); x.arc(X(cx), Zc(cz), r * SX, a0, a1); x.stroke(); };
  x.strokeRect(X(-PW / 2), Zc(-PH / 2), PW * SX, PH * SX); L(0, -PH / 2, 0, PH / 2); A(0, 0, 9.15, 0, 7);
  x.fillStyle = "#fff"; x.beginPath(); x.arc(X(0), Zc(0), .22 * SX, 0, 7); x.fill();
  for (const s of [-1, 1]) {
    const gx = s * PW / 2; x.strokeRect(X(Math.min(gx, gx - s * 16.5)), Zc(-20.16), 16.5 * SX, 40.32 * SX); x.strokeRect(X(Math.min(gx, gx - s * 5.5)), Zc(-9.16), 5.5 * SX, 18.32 * SX);
    const spx = gx - s * 11; x.beginPath(); x.arc(X(spx), Zc(0), .22 * SX, 0, 7); x.fill();
    const f = Math.acos(5.5 / 9.15); s > 0 ? A(spx, 0, 9.15, Math.PI - f, Math.PI + f) : A(spx, 0, 9.15, -f, f);
  }
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const a0 = Math.atan2(-sz, -sx); A(sx * PW / 2, sz * PH / 2, 1, a0 - Math.PI / 4, a0 + Math.PI / 4); }
  x.save(); x.globalAlpha = .12; x.fillStyle = "#fff"; x.font = "900 " + 7.5 * SX + "px Montserrat, Arial Black, sans-serif"; x.textAlign = "center"; x.textBaseline = "middle";
  for (const s of [-1, 1]) { x.save(); x.translate(X(s * (PW / 2 - 8.2)), Zc(0)); x.rotate(-s * Math.PI / 2); x.fillText("ZAMIN FK", 0, 0); x.restore(); }
  x.restore();
  const tex = new THREE.CanvasTexture(cv); tex.anisotropy = renderer.capabilities.getMaxAnisotropy(); tex.minFilter = THREE.LinearMipmapLinearFilter;
  const cr = document.querySelector("#brand img");
  if (cr) { const im = new Image(); im.onload = () => { x.save(); x.globalAlpha = .9; const s = 12.5 * SX; x.drawImage(im, X(0) - s / 2, Zc(0) - s / 2, s, s); x.restore(); tex.needsUpdate = true; }; im.src = cr.src; }
  const pitch = new THREE.Mesh(new THREE.PlaneGeometry(PW + 4, PH + 4), new THREE.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: 0xffffff, emissiveIntensity: .4, roughness: .94, metalness: 0 }));
  pitch.rotation.x = -Math.PI / 2; pitch.receiveShadow = true; scene.add(pitch); window.__zhqPitch = pitch;
