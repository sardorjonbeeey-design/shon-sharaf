"""Builds the HQ stadium page: web/stadium/dist (production) -> web/stadium-hq.
Usage: python3 blender/make_models.py ../stadium-hq/models/hq && python3 hq_patch.py"""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "dist"); DST = os.path.join(os.path.dirname(HERE), "stadium-hq")
shutil.copytree(SRC, DST, dirs_exist_ok=True)
os.makedirs(os.path.join(DST, "models", "hq"), exist_ok=True)
for f in os.listdir(os.path.join(HERE, "hq", "models")): shutil.copy(os.path.join(HERE, "hq", "models", f), os.path.join(DST, "models", "hq", f))
h = open(os.path.join(SRC, "index.html"), encoding="utf8").read()
def sub(old, new):
    global h
    if h.count(old) != 1: sys.exit("patch anchor not found/unique: " + old[:70])
    h = h.replace(old, new)
rd = lambda n: open(os.path.join(HERE, "hq", n), encoding="utf8").read()
# 1) pitch
a = h.index('  const cv = document.createElement("canvas"); cv.width = 1050; cv.height = 680;')
e = '  pitch.rotation.x = -Math.PI / 2; scene.add(pitch);'; b = h.index(e) + len(e)
h = h[:a] + rd("hq_pitch.js") + h[b:]
# 2) old box goals and masts out (Blender props replace them)
a = h.index('  const gm = new THREE.MeshLambertMaterial({ color: 0xdddddd });')
e = 'g.add(p1, p2, cb); g.position.x = sx * PW / 2; scene.add(g);\n  }'; b = h.index(e) + len(e)
h = h[:a] + h[b:]
a = h.index('// floodlights\n{'); b = h.index('// ================= CITY: Qoratepa')
h = h[:a] + h[b:]
# 3) lighting / post
sub('new THREE.PointLight(0xfff4dc, 0, 190, 1.4)', 'new THREE.PointLight(0xfff4dc, 0, 200, 1.6)')
sub('pitchLight.intensity = (1 - day) * 1.6;', 'pitchLight.intensity = (1 - day) * 1.25;')
sub('hemi.intensity = .3 + .45 * day;', 'hemi.intensity = .36 + .42 * day;')
sub('composer = new THREE.EffectComposer(renderer);',
    'let rt = null; try { if (renderer.capabilities.isWebGL2 && THREE.WebGLMultisampleRenderTarget && !ZHQ.low) { rt = new THREE.WebGLMultisampleRenderTarget(innerWidth * ZHQ.pr, innerHeight * ZHQ.pr, { format: THREE.RGBAFormat }); rt.samples = 4; } } catch (e) { rt = null; }\n'
    '      composer = rt ? new THREE.EffectComposer(renderer, rt) : new THREE.EffectComposer(renderer);')
sub('      composer.addPass(bloom);\n', '      composer.addPass(bloom); window.__bloom = bloom;\n      composer.addPass(new THREE.ShaderPass(ZHQ.gradeShader));\n')
sub('composer.setPixelRatio(Math.min(devicePixelRatio, 1.5))', 'composer.setPixelRatio(Math.min(devicePixelRatio, ZHQ.pr))')
sub('bloom.strength = .12 + (1 - day) * 1.05; bloom.threshold = .55 + day * .35;', 'bloom.strength = .12 + (1 - day) * .45; bloom.threshold = 1.2 + day * .2;')
# 3b) procedural shell stays as fallback; remember its meshes so the Blender shell can hide them
sub('sheet.renderOrder = 2; scene.add(conc, glass, sheet);', 'sheet.renderOrder = 2; scene.add(conc, glass, sheet); (window.__procShell = window.__procShell || []).push(conc, glass, sheet);')
sub('m.instanceColor.needsUpdate = true; scene.add(m); });\n}', 'm.instanceColor.needsUpdate = true; scene.add(m); (window.__procShell = window.__procShell || []).push(m); });\n}')
# 4) HQ block before DN.init
sub('try { DN.init(); } catch (e) { console.error("DN.init failed:", e); }', rd("hq_scene.js") + '\ntry { DN.init(); } catch (e) { console.error("DN.init failed:", e); }')
open(os.path.join(DST, "index.html"), "w", encoding="utf8").write(h)
print("ok", len(h) // 1024, "KB")
