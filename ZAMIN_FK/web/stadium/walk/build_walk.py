"""Build the walk-mode TEST copy of the live stadium page.

Reads the live page dist/index.html (left untouched), applies small, checked patches and writes
dist/walk.html + dist/walk-mode.js. Rebuild after the live page changes:
    python3 build.py ...            # live page, as before
    python3 walk/build_walk.py      # this test copy
Every patch must match exactly once, so a changed live page fails loudly instead of building something broken."""
import hashlib, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STADIUM = os.path.dirname(HERE)
DIST = os.path.join(STADIUM, "dist")
src = open(os.path.join(DIST, "index.html"), encoding="utf-8").read()

PATCHES = [
    # 1. walk module loads before the page module
    ('<script type="module">', '<script charset="utf-8" src="walk-mode.js?v=' + hashlib.sha1(open(os.path.join(HERE, "walk-mode.js"), "rb").read()).hexdigest()[:8] + '"></script>\n<script type="module">'),
    # 2. stadium plan: entrances and tunnel positions, before the facade and the terrace slab are swept
    ("const GAP = 17, sA = len / 2 + GAP, sB = len * 1.5 - GAP;",
     "const GAP = 17, sA = len / 2 + GAP, sB = len * 1.5 - GAP;\n"
     "  const __W = window.ZFKWalk.plan({ a, b, r, len, sA, sB, GAP, H1, HM, HW, DEP, R });"),
    # 3. terrace slab and pitch-side parapet: open where a tunnel comes out
    ("sweep(O, [[-0.4, 0.12 + R * ROW_H], [d0, 0.12]], 0xc9cdd4, 0, len, false);",
     "for (const [s0, s1] of __W.vomPieces(0, len)) sweep(O, [[-0.4, 0.12 + R * ROW_H], [d0, 0.12]], 0xc9cdd4, s0, s1, false);"),
    ("sweep(O, box(d0 - 0.4, d0, 0, 1.3), [CONC2, 0xdfe3e8, 0xf4f6f9, BLUE]);",
     "for (const [s0, s1] of __W.vomPieces(0, len)) sweep(O, box(d0 - 0.4, d0, 0, 1.3), [CONC2, 0xdfe3e8, 0xf4f6f9, BLUE], s0, s1);"),
    # 4. ground-floor facade wall: real doorways at every entrance
    ("sweep(O, [[4.0, 0.6], [4.0, HM - 0.3]], CONC, 0, len, false);",
     "for (const [s0, s1] of __W.gatePieces(0, len)) sweep(O, [[4.0, 0.6], [4.0, HM - 0.3]], CONC, s0, s1, false);\n"
     "  for (const [s0, s1] of __W.gateRanges) sweep(O, [[4.0, 3.5], [4.0, HM - 0.3]], CONC, s0, s1, false);"),
    # 5. remember each entrance door so it can slide open
    ("member(boxes, bi++, sm, 4.06, 0.6, 4.06, 3.5, 0.2, w - 1.2, 0x18222f);",
     "window.ZFKWalk.door(boxes, bi, sm, w); member(boxes, bi++, sm, 4.06, 0.6, 4.06, 3.5, 0.2, w - 1.2, 0x18222f);"),
    # 6. outer wall instances (tunnel holes are cut at start-up)
    ("scene.add(wall);", "scene.add(wall); window.__zfkWall = { wall, n, len };"),
    # 7. daylight by default in the test copy (?time=night still works)
    ("const hourNow = () => {", "const hourNow = () => { if (q === null || q === \"\") return 13;"),
    # 8. while walking, the walk camera replaces the orbit controls
    ("controls.update();", "if (window.ZFKWalk && ZFKWalk.active) ZFKWalk.tick(dt, now); else controls.update();"),
    # 9. hand the scene to the walk module
    ('try { DN.init(); } catch (e) { console.error("DN.init failed:", e); }',
     'try { DN.init(); } catch (e) { console.error("DN.init failed:", e); }\n'
     "try { window.ZFKWalk.init({ THREE, scene, camera, renderer, controls, canvas, seats, PW, PH, ROW_D, ROW_H, OUT_A, OUT_B, rrPoint, rrLen,\n"
     "  steps, chairs, chairBacks: typeof chairBacks !== 'undefined' ? chairBacks : null, chairArms: typeof chairArms !== 'undefined' ? chairArms : null, FAN_MESHES, fiSeat, MAP, TG, get WORLD() { return WORLD; }, get homes() { return homeObjs; }, get hq() { return HQ_OBJS; },\n"
     "  makeRig, loadRig, RIG, TG_USER, get trees() { return TREE_SPOTS; }, get cars() { return CAR_CLONES; }, get walkers() { return WALKERS; }, get residents() { return RES; }, get squad() { return SQUAD; } }); }\n"
     'catch (e) { console.error("walk init failed:", e); }'),
    ("<title>", "<title>3D TEST · "),
    # 10. remember town items (trees, poles, benches, fences...) so the walk can collide with them
    ("function instanced(geo, mat, items, colors) {",
     "function instanced(geo, mat, items, colors) { (window.__zfkInst = window.__zfkInst || []).push({ geo, items });"),
    ("o.rotation.y = ry || 0; scene.add(o); };",
     "o.rotation.y = ry || 0; scene.add(o); (window.__zfkProps = window.__zfkProps || []).push({ n, o }); };"),
    # 11. the walk can switch the bloom pass off on slow phones (it is almost invisible by day)
    ("render() { if (composer) composer.render(); else renderer.render(scene, camera); },",
     "render() { if (composer && !window.__zfkNoBloom) composer.render(); else renderer.render(scene, camera); },"),
    # 12. the beige plaza and the stadium plot were both at y = -0.04, so the ground at the gates flickered
    #     (z-fighting, seen in the phone recording). The plaza now sits 3 mm higher, still under the dark pad.
    ("plaza.position.y = -.04;", "plaza.position.y = -.037;"),
    # 13. walking among the fans: fewer, smaller name tags, only for fans close by
    ("const NAME_R2 = 55 * 55;", "const NAME_R2 = window.__zfkWalkOn ? 13 * 13 : 55 * 55;"),
    ("const LIM = fans <= 60 ? 60 : camR < 110 ? 8 : 6;", "const LIM = window.__zfkWalkOn ? 4 : fans <= 60 ? 60 : camR < 110 ? 8 : 6;"),
    ("s.scale.set(0.55 * t.aspect, 0.55, 1); s.visible = true;",
     "const ns = window.__zfkWalkOn ? 0.3 : 0.55; s.scale.set(ns * t.aspect, ns, 1); s.visible = true;"),
    # 14. landscape on iPhone: draw under the notch areas too (the controls already keep to the safe area)
    ('<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1">',
     '<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, viewport-fit=cover">'),
]

out = src
for old, new in PATCHES:
    n = out.count(old)
    if n != 1:
        sys.exit(f"patch target found {n} times (need 1): {old[:80]}")
    out = out.replace(old, new)
open(os.path.join(DIST, "walk.html"), "w", encoding="utf-8").write(out)
_av = hashlib.sha1(b"".join(open(os.path.join(DIST, "walk-assets", f), "rb").read() for f in sorted(os.listdir(os.path.join(DIST, "walk-assets"))))).hexdigest()[:8]
open(os.path.join(DIST, "walk-mode.js"), "w", encoding="utf-8").write(open(os.path.join(HERE, "walk-mode.js"), encoding="utf-8").read().replace("__ASSETV__", _av))
# HUD-only preview page (controls + minimap without 3D), for checking the layout on screens without WebGL
def grab(name):
    i = src.index("function " + name + "("); j = src.index("{", i); d = 0
    for k in range(j, len(src)):
        if src[k] == "{": d += 1
        elif src[k] == "}":
            d -= 1
            if not d: return src[i:k + 1]
hud = open(os.path.join(HERE, "hud_preview.html"), encoding="utf-8").read().replace("__V__", hashlib.sha1(open(os.path.join(HERE, "walk-mode.js"), "rb").read()).hexdigest()[:8]).replace("__RR__", grab("rrLen") + "\n" + grab("rrPoint"))
open(os.path.join(DIST, "walk-hud.html"), "w", encoding="utf-8").write(hud)
print("dist/walk.html", round(len(out) / 1024), "KB")
