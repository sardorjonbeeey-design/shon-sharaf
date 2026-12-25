# Ice v Stone: quality test scene

One attack, played by you: Ice runs at Stone's goal, can freeze the pitch (Glass Pitch), aims and shoots, Stone dives. It sets the look for the full match. The 4v4 rules and bots stay in `web/match/`.

- **Run it:** serve this folder over HTTP and open `index.html`. `?test` stops the clock and exposes `__d` for scripted checks.
- **Files:** `duel.js` attack, camera, controls · `stadium.js` light, grass, crowd, goal, net, ball · `heroes.js` hero look and moves · `face.js` living faces (three only: neutral with a little smile, win = happy and a little angry, lose = sad and a little angry; the big expression is on the character card) · `ice.js` Glass Pitch · `sound.js` sounds made in code.
- **Heroes:** `assets/ice.glb` and `assets/stone.glb` are packed from `web/beshlik/models/game/` with `tools/pack.py`. They are stand-ins: swap them when the new hand-sculpted heroes are ready (same bone names). The originals are not touched.
- **Moves:** `assets/moves.json` is made by `tools/read_clips.py` then `tools/retarget.py`. Ice's shot (11_01) and standing pose (140_06) are real human motion from the CMU Motion Capture Database, mocap.cs.cmu.edu, free to use in products but not to resell as motion data. Ice's run and Stone's steps are built from where the boots touch the ground, at the speed the hero really moves. Dives (low and high, mixed by ball height), block, get-up, anger, roar, slip, power, sadness and knee slide are posed by hand.
- **Faces:** `tools/face_skin.py` wipes the painted face from a front picture of the head (`assets/*_skin.webp`) and cuts Stone's brows and lip into `assets/stone_parts.webp`; `face.js` draws the rest.
- **Not tested:** a real phone.
