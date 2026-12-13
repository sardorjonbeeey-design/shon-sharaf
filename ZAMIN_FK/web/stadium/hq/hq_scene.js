// ===================== ZAMIN FK — HQ pass (shadows, Blender props, boards, grade) =====================
// Runs inside the page's main script (needs THREE, scene, renderer, sun, seats, PW, PH, ROW_H, ROW_D).
window.ZHQ = (() => {
  const mobile = matchMedia("(pointer:coarse)").matches || innerWidth < 700;
  const low = /[?&]fx=low/.test(location.search);
  const Z = { pitch: window.__zhqPitch, mobile, low, pr: mobile ? 1.25 : 2, lamps: [], beams: [], boards: [] };

  // ---------- shadows from the sun / moon ----------
  if (!low) {
    renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    sun.castShadow = true; const sm = mobile ? 2048 : 4096; sun.shadow.mapSize.set(sm, sm);
    const sc = sun.shadow.camera; sc.left = -112; sc.right = 112; sc.top = 112; sc.bottom = -112; sc.near = 20; sc.far = 900;
    sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.35;
    sun.target.position.set(0, 0, 0); scene.add(sun.target);
  }
  Z.markShadows = root => {
    if (low) return;
    const v = new THREE.Vector3();
    root.traverse(o => {
      if (!o.isMesh) return;
      const m = Array.isArray(o.material) ? o.material[0] : o.material;
      if (!m || m.isMeshBasicMaterial || m.side === THREE.BackSide) return;
      o.geometry.computeBoundingSphere(); v.copy(o.geometry.boundingSphere.center).applyMatrix4(o.matrixWorld);
      if (v.length() > 175) return;
      o.receiveShadow = true;
      if (!o.isInstancedMesh && !m.transparent && o.geometry.boundingSphere.radius < 400) o.castShadow = true;
    });
  };

  // ---------- LED advertising boards around the pitch ----------
  {
    const cv = document.createElement("canvas"); cv.width = 2048; cv.height = 64; const x = cv.getContext("2d");
    const grd = x.createLinearGradient(0, 0, 0, 64); grd.addColorStop(0, "#143a96"); grd.addColorStop(1, "#0b2566"); x.fillStyle = grd; x.fillRect(0, 0, 2048, 64);
    const items = [["ZAMIN FK", "#ffffff"], ["1 OBUNACHI = 1 O‘RINDIQ", "#ffd24a"], ["QORATEPA", "#9dc1ff"], ["MUXLISLAR PORTALI", "#ffffff"]];
    x.font = "900 34px Montserrat, Arial Black, sans-serif"; x.textBaseline = "middle"; let px = 28;
    for (let k = 0; px < 2000 && k < 40; k++) {
      const [t, c] = items[k % items.length]; x.fillStyle = c; x.fillText(t, px, 34); px += x.measureText(t).width + 26;
      x.fillStyle = "rgba(255,255,255,.55)"; x.fillRect(px, 22, 4, 20); px += 34;
    }
    const tex = new THREE.CanvasTexture(cv); tex.wrapS = THREE.RepeatWrapping; tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
    const body = new THREE.MeshLambertMaterial({ color: 0x0b1d4d }), cap = new THREE.MeshLambertMaterial({ color: 0xdfe6f2 });
    const make = (len, pos, rotY) => {
      const t = tex.clone(); t.needsUpdate = true; t.repeat.set(len / 24, 1);
      const face = new THREE.MeshBasicMaterial({ map: t }); Z.boards.push(face);
      const m = new THREE.Mesh(new THREE.BoxGeometry(len, 0.9, 0.14), [body, body, cap, body, face, body]);
      m.position.set(pos[0], 0.45, pos[1]); m.rotation.y = rotY; scene.add(m);
      const leg = new THREE.InstancedMesh(new THREE.BoxGeometry(0.1, 0.5, 0.5), body, Math.floor(len / 6)); const M4 = new THREE.Matrix4();
      for (let i = 0; i < leg.count; i++) { M4.makeTranslation((i + .5) * len / leg.count - len / 2, -0.2, -0.28); leg.setMatrixAt(i, M4); }
      leg.position.copy(m.position); leg.rotation.y = rotY; scene.add(leg);
    };
    const gz = PH / 2 + 3.2, gx = PW / 2 + 3.2;
    make(PW + 6.4, [0, gz], Math.PI); make(PW + 6.4, [0, -gz], 0);
    make(PH + 6.4, [gx, 0], -Math.PI / 2); make(PH + 6.4, [-gx, 0], Math.PI / 2);
  }

  // ---------- Blender props (models/hq/*.glb) ----------
  if (THREE.GLTFLoader) {
    const gl = new THREE.GLTFLoader();
    const load = n => new Promise(r => gl.load("models/hq/" + n + ".glb", g => r(g.scene), undefined, () => r(null)));
    Promise.all(["goal", "floodlight", "corner_flag", "dugout"].map(load)).then(([goal, tower, flag, dug]) => {
      const grp = new THREE.Group(); grp.name = "ZHQ_PROPS"; scene.add(grp);
      if (goal) for (const sx of [-1, 1]) { const g = goal.clone(true); g.position.set(sx * PW / 2, 0, 0); g.rotation.y = -sx * Math.PI / 2; grp.add(g); }
      if (flag) for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const f = flag.clone(true); f.position.set(sx * PW / 2, 0, sz * PH / 2); grp.add(f); }
      if (dug) for (const sx of [-1, 1]) { const d = dug.clone(true); d.position.set(sx * 14, 0, PH / 2 + 5.7); d.rotation.y = Math.PI; grp.add(d); }
      if (tower) {
        const ring = seats[seats.length - 1].ring, ext = 9 + ring * ROW_D + 4, hgt = Math.max(30, ring * ROW_H + 18), k = hgt / 40;
        for (const [sx, sz] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) {
          const t = tower.clone(true), px = sx * (PW / 2 + ext - 4), pz = sz * (PH / 2 + ext - 4);
          t.position.set(px, 0, pz); t.scale.setScalar(k); t.rotation.y = Math.atan2(-px, -pz); grp.add(t);
          const fwd = new THREE.Vector3(-px, 0, -pz).normalize();
          const lamp = new THREE.Vector3(px, (40 + 3.2) * k, pz).addScaledVector(fwd, 0.7 * k);
          if (!low) {   // faint light shafts at night
            const aim = new THREE.Vector3(0, 0, 0), dir = aim.clone().sub(lamp), L = dir.length();
            const cg = new THREE.ConeGeometry(17, L, 28, 8, true).translate(0, -L / 2, 0), cp = cg.attributes.position, cc = [];
            for (let i = 0; i < cp.count; i++) { const t = -cp.getY(i) / L, w = 0.085 * Math.pow(1 - t, 2.2); cc.push(w, w * .94, w * .8); }
            cg.setAttribute("color", new THREE.Float32BufferAttribute(cc, 3));
            const cone = new THREE.Mesh(cg, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
            cone.position.copy(lamp); cone.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir.normalize());
            scene.add(cone); Z.beams.push(cone);
          }
        }
        tower.traverse(o => { if (o.isMesh && o.material && /^LAMP/i.test(o.material.name) && !Z.lamps.includes(o.material)) Z.lamps.push(o.material); });
      }
      Z.markShadows(grp);
      Z.sync();
    });
  }
  Z.sync = () => {
    const night = document.documentElement.dataset.night === "1";
    for (const m of Z.lamps) { m.emissiveIntensity = night ? 1.6 : 0.12; }
    for (const b of Z.beams) b.material.opacity = night ? 1 : 0;
    if (Z.pitch) Z.pitch.material.emissiveIntensity = night ? 0.5 : 0.06;
    for (const m of Z.boards) m.color.setScalar(night ? 1 : 0.82);
  };
  setInterval(Z.sync, 1500);
  setTimeout(() => Z.markShadows(scene), 1500);   // late-built parts of the shell

  // ---------- final grade pass (ACES, vignette, dither) ----------
  Z.gradeShader = {
    uniforms: { tDiffuse: { value: null }, exposure: { value: 1.0 }, vig: { value: 0.55 } },
    vertexShader: "varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }",
    fragmentShader: `uniform sampler2D tDiffuse; uniform float exposure, vig; varying vec2 vUv;
      vec3 aces(vec3 x){ return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14),0.,1.); }
      void main(){
        vec3 c = texture2D(tDiffuse, vUv).rgb * exposure;
        c = aces(c);
        float l = dot(c, vec3(.2126,.7152,.0722)); c = mix(vec3(l), c, 1.10);
        vec2 q = vUv - .5; c *= 1. - dot(q,q) * vig;
        c += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898,78.233))) * 43758.5453) - .5) / 255.;
        gl_FragColor = vec4(c, 1.);
      }`,
  };

  // ---------- frame-rate guard: drop shadows & shafts on weak devices ----------
  { let n = 0, t0 = 0;
    const tick = t => { if (!t0) t0 = t; n++; if (t - t0 < 4000) return requestAnimationFrame(tick);
      if (document.hidden) { n = 0; t0 = 0; return requestAnimationFrame(tick); }
      const fps = n / ((t - t0) / 1000);
      if (fps < 18 && !low && !/[?&]fx=force/.test(location.search)) { renderer.shadowMap.enabled = false; sun.castShadow = false; Z.beams.forEach(b => b.visible = false); scene.traverse(o => { if (o.material) { [].concat(o.material).forEach(m => m.needsUpdate = true); } }); console.warn("ZHQ: low fps (" + fps.toFixed(1) + "), shadows off"); } };
    setTimeout(() => requestAnimationFrame(tick), 6000); }
  return Z;
})();
