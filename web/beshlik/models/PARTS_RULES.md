# Character rules (user, 2026-12-24) — apply to every character
1. **Every detail is its own object**: face, ears, eyes, irises, pupils, brows, upper teeth, lower teeth, mouth, hair, shirt, collar, cuffs, hem, number, shorts, stripes, waistband, arms, hands, legs, boots. Nothing joined.
2. **No projected colours on the kit.** Shirt, shorts and boots get their colour per object, with exact cut edges, so nothing can leak.
3. **Neutral, facing straight ahead**, right from the front, back, left, right and top. The locked art is the colour and character reference, not something to paste on.
4. Teeth: two clean curved rows of single teeth. Brows and eyes are never hidden by hair.
5. Hands: four separate fingers and a thumb with knuckles.
6. Upper body: broad shoulders, deep chest, strong arms; male V-shape; it must match the strong feet.
7. Skeleton first, moves on the skeleton, and a standard `.glb` export for other uses.
8. Full detail first; the light version for the match comes later.
9. No look-alikes of real brands (no three side bands on the boot: ours carries an eight-pointed girih star).

## Learned while finishing Ice (use for the other nine)
10. Limb parts hidden under cloth are cut away, so nothing can poke through when he moves.
11. Thin open things (shirt, shorts, collar) and spiky hair are built by code (`kit.py`, `hair()`), not by the image-to-3D step. Solid things (head, hand, boot) come from it, then get cleaned and cut into pieces.
12. The arm moves only the sleeve; the body side of the shirt stays with the chest. The shorts stop just above the shirt hem.
13. Build one section at a time (`hero2.py <scratch> <id> limbs|kit|head|hair|boot`), then put it together (`hero2.py <scratch> <id>`).
14. The GLB holds the skeleton and all moves (Neutral, Pose, Run, Kick, Power). `small.sh` squeezes it for the page without dropping triangles.

## Face (user: "Face should be exactly same, cz it is face")
15. The face is COPIED from the locked picture, never reinterpreted. `face_pose.py` finds the picture's camera from the two symmetric eyes; the traced outlines (eyes, brows, smile, teeth, tooth line, dark corners) are projected onto the head and used in `face.py`.
16. Judge it from the picture's own camera with a 50/50 overlay, then from the front, side and in every move.
17. No tube brows, no block teeth, no flat white eyes. Iris and pupil follow the viewer (`gaze` in `parts_viewer.js`), as in the picture.
18. Skin and hair are lit from inside (`glow` in `crystal_look.js`).

## Card and match (user, 2026-12-24: "on game you'll not see face of character. But on card you'll see")
19. The card carries the face: it uses the locked picture itself (`../cards/card.html`).
20. In the match the hero is small: silhouette, colour, moves and power matter. No face animation; do not spend more time on face detail there.

## Building the next slim heroes (`elements.py`)
21. ONE CHARACTER AT A TIME (user, 2026-12-24): finish, show and get approval before the next one.
22. Shared: head shape, traced face, hands, kit, boots. Own: skin painter, hair, extras, colours (`SKINS`, `HAIR`), living surface (`element_look.js`).
23. Hair is one full volume first (`shell`), then wide locks that lie on it and let go at the tip (`swept`). Loose thin strands look like noodles.
24. Skin and hair volume use the same painter in the same space, so there is no line on the forehead.
25. Glowing characters carry their colour in the emissive part; plain blue light turns orange into pink.
26. Hair outline is drawn on purpose: a few bold locks (`hero`) for crown, sides and back; the other locks lie flat on the volume. Random locks alone look like leaves.
27. Mouth is measured on each hero's own front view (Fire = `BEAM`), not borrowed from Ice. Rebuild `skin` and `face` together, the skin has the mouth hole.

## Powers
28. Shared tools are in `fx.js` (key-pose timeline, flame cards, burning ball, synthesizer). Each power is its own file `power_<id>.js` exporting DUR, HIT, FREEZE, PROBE, pose, make, sound and, if needed, ballAt and flare.
29. Aim shots towards the viewer: a phone screen is narrow, so sideways shots leave the picture at once.
30. Fire and other warm effects use normal blending. Added light turns orange into pink on the blue pitch.
31. **Boot and ball are always connected (`touch.js`).** The ball never moves on its own timer: where it lies, is lifted, let go and struck is measured from the real path of the boot tip. Check with the gap between boot and ball at the touch (0 to .05).
32. Show the touch: Kick and shooting powers use a directed camera (`cam`, `kickCam`) from the kicking side, then return to the user's view.
33. **Thunder / Гром** is the name shown to people; files and ids stay `lightning`.
34. Electricity (`bolts.js`): break a line again and again in the middle (`jag`), never an even zigzag. Afterimages (`ghost`) share the hero's parts with about 12% of the triangles; only the real one has a shadow and the ball.
35. A cloud needs lobes of very different sizes; equal balls look like grapes.
36. Before polishing a face, compare **head size to shoulder width** with the sheet (`headk` scales the finished head, `fist` the hands). A head that is too small hides the chin in the collar and squashes the smile.
37. An open mouth needs its own dark cavity further back, held level at the bottom, or the collar shows through from the side.
38. When several copies are on screen, the hero himself also switches to the light version (`light` in `bolts.js`).
39. Hair that is a painted mass (fire, smoke) comes **from the turnaround sheet** (`sheet.py`): body turned from the front and side outlines, painted by all four views, tongues cut out of the outline and planted on the body. Leave out of the paint whatever shows face, eyes or collar.
40. Tongues need a closed skin and a thickness that tapers to the tip; flat cards show a seam from behind.
41. Hair must grow out of the forehead: keep its front just behind the skull at the brow and let it rise slowly.
42. A power that needs an opponent uses `ghost()` recoloured as a grey rival in red (`power_shadow.js`). `pitch` and `abs` in a pose tip the hero over and sink him through the floor.

## Two versions of every hero (user, 2026-12-24)
1. **Marketing hero** (now): best possible look, file size does not matter. No cutting of detail, high textures, matched to the locked picture by measured colours.
2. **Game hero** (later): light version baked from the finished marketing hero. Do not trade quality for size before that step.
Kit must follow the pictures: plain blue (8,52,178), shallow V collar, block number, two stripes, hem seams, white boots with pale side bars and pale studs, real pentagon/hexagon ball.

## Pro workflow (user, 2026-12-24: "Work on each detail separately! I want pro version! Don't try to finish model... perfect for videos, photos, animations")
- One detail at a time, made in Blender (`models/pro/<part>.py`), every piece its own named object with its own controls. No fused shapes.
- A detail is done only when it holds up in a close-up photo AND in motion. Then the next detail. Do not hurry to assemble a hero.
- Sculpted heads from the shape tool are references or cut into parts, never used as one piece.

## Review rule (user, 2026-12-24)
Work part by part, but ALWAYS show the FULL character for review, beside the turnaround sheet (`art/turn/<id>.jpg`), colours included. Build from measured sheet pixels (`pro/ice_full.py`: 1 px = 0.01 unit), not by patching the old model. Target 99/100.

## Method that worked best (Fire, 2026-12-24) — use for the next heroes
1. `sheet_hull.py`: hair, arms, fists and legs are solids that fit the sheet's front AND side outline, then split into named parts.
2. The face surface uses the hero's own side profile, never another hero's head.
3. `view_material()` in `fire_hair.py`: the surface carries all four drawings and shows the one facing the camera. Always check in-between angles too.
4. Open point: when rigged, the view choice must follow the bone (head, arm), not only the object.

## Skeleton and face for every hero (user, 2026-12-24: "all should have skeletons, even for face control")
- Rebuild a hero: `hull_parts.py <scratch> <id>` then `hero_full.py <scratch> <id> --rig --blend rig_<id>.blend` (needs `pip install bpy`, about 1 minute). The .blend is about 120 MB, too big for git, so it is always rebuilt from code.
- Pose: `key(A,frame,pose)`; face: `face(A,frame,Blink=1,Jaw_Open=.6,...)`; call `follow(A)` after every frame change. Names are in `hero_rig.FACE`.
- Eyes are real: white and iris lie behind the skin, lids roll down over them. Lids and lips use the hero's own skin with the features painted out (`SKN`).
- Trace eyes, brows and mouth by hand on a grid; colour detection fails on half of the heroes.
- Control bones: 0.3 units of travel = full movement. Wind winks by default, `Open_L=1` opens the eye.
- Fingers are separate since 2026-12-24: `Palm`, `Finger_1..4`, `Thumb` per side, one bone each.
- The fifth drawing on the sheet (from above) paints the head from above (`paint.top`).
- Still joined: Thunder's teeth and tongue are one piece with his mouth.

## Turned views (user, 2026-12-25: "glassy effects, joint parts")
- The surface decides which drawing it gets (viewer exponent 6 head / 5 body, normal exponent 12). A high viewer exponent stretches the front drawing over the sides.
- In the side drawings only eye, brow and mouth are painted over (`FACE` in `pro/paint.py`), never the whole face.
- Outside an outline the drawing is continued mirrored, not stretched.
- Boots get a round toe and heel (`lastshape`); Shadow's hood edge is traced by hand; Wind's open eye is hidden while he winks.
- Check every hero at angles .6, 1, -1, 2.5 and from above, not only front/side/back.

## One boot for all (user, 2026-12-25: "create one shoes and apply to everyone as duplicate")
- `pro/boot_master.py` is the only boot: Upper, Sole, Studs, Collar, Tongue, Laces, Panel. `fit` only scales it and squeezes the ankle into the opening. Never paint a boot from the sheets again.
- One plain pale panel on each side: no stripes, no brand look.
- The hero glow (`halo.js`) is drawn before the hero, so it can never lie over his legs.

## ONE normal model (user, 2026-12-25) — replaces the four-drawing method
- "3D" never meant: make four sides and combine them. The sheets are only a guide for how he looks. NEVER project drawings onto a hero again, no colour that depends on the camera.
- New models live in `one/`. Every detail is sculpted as its own closed piece with its own colour fixed on it: face, hair, ears, arms, hands, kit, legs, boots.
- One detail at a time. A detail is done only after a FULL TURN in 5 degree steps was looked at, not four sides.
- Order: Wind first (face, hair, scarf, kit, arms and hands, legs), then the other nine.

## All ten as normal models (2026-12-25)
- Folder `one/`: `styles.py` (what a hero is made of: relief and colour on the mesh), `face_kit.py` (shared face, SPEC per hero), `body_kit.py` (shirt, collar, cuffs, number, shorts, arms, legs, fists), `hair_kit.py` (crystals, flames, wave and foam, cloud and bolts, turban, hood, leaves and apples), `heavy_kit.py` (Stone from boulders, Iron from plates), `wind_*.py` (Wind), `show.py` + `stage.py` (pictures).
- Build: `face_kit.py <dir> <hero>`, `body_kit.py <dir> <hero>`, `hair_kit.py <dir> <hero>` (also writes Shadow's face), `heavy_kit.py <dir> stone iron`; then `show.py <pieces.pkl,...> <out> <angles> --beauty 1`.
- No hero uses a projected drawing. Colours are fixed on the surface, so nothing doubles when he turns.

## Pose, effects and stage (2026-12-25, user: "improve your current, don't create from zero")
- Never rebuild a hero to fix him: `pose.py` bends the finished pieces (`fit` = proportions and colours, `pose` = skeleton with leg reach, `HERO` = pose of his picture), `fx.py` adds what flies round him, `stage.py` = dark stage, mist, ring.
- Build: `pose.py $S <hero>` -> `<hero>_posed.pkl`; picture with `show.py ... --beauty 1 --lens 58 --el -6.5`. Low camera, like the pictures.
- Always compare in the same pose and camera as the original picture, side by side.

## CURRENT MODELS: `models/fix/` (user, 2026-12-25: "these models were near, just fix these issues, don't make them from zero all the time")
- The Dec 24 heroes (`models/pro`) are the base for everything. NEVER start a hero from zero again; repair only the part that is wrong.
- Colour is fixed on the surface: weights come from the surface direction only, never from the camera. This replaces the earlier ban on the drawings: they may colour the skin, face and hair, as long as nothing depends on the camera.
- Shirt, shorts, number and boots are the clean 3D pieces of `models/one`; Iron's head and magnet, Thunder's bolts, Stone's boulders and Tree's apples are real shapes.
- `hull2.py` gives the hair a round core plus tips in ten directions (no flat shelves). Sand and Shadow keep the first hair.
- Check every hero through a full turn (`fix.py <scratch> <id> <out> 0,40,80..`) before showing it.
- Sizes (user, 2026-12-25): Stone is the biggest and strongest, 1.28; the other nine are a bit shorter, .90 (`SIZE` in `fix.py`). Keep this in every picture, video and in the match.
- Stone (user, 2026-12-25): not taller but **a bit fatty**: round belly, thick legs, normal shoulders, head clearly visible. `chubby()` in `fix.py` (`--fat 0` shows the old shape); picture `art/fixed/stone_chubby.jpg`.
