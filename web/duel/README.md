# Ice v Stone: quality test scene

One attack, played by you: Ice runs at Stone's goal, can freeze the pitch (Glass Pitch), aims and shoots, Stone dives. It sets the look for the full match. The 4v4 rules and bots stay in `web/match/`.

- **Run it:** serve this folder over HTTP and open `index.html`. `?test` stops the clock and exposes `__d` for scripted checks.
- **Files:** `duel.js` attack, camera, controls · `stadium.js` light, grass, crowd, goal, net, ball · `heroes.js` hero look and moves · `ice.js` Glass Pitch · `sound.js` sounds made in code.
- **Heroes:** `assets/ice.glb` and `assets/stone.glb` are packed from `web/beshlik/models/game/` with `tools/pack.py`. They are stand-ins: swap them when the new hand-sculpted heroes are ready (same bone names). The originals are not touched.
- **Moves:** `assets/moves.json` is made by `tools/read_clips.py` then `tools/retarget.py`. Run (09_01), shot (11_01) and ready stance (140_06) are real human motion from the CMU Motion Capture Database, mocap.cs.cmu.edu, free to use in products but not to resell as motion data. Dive, slip, power and knee slide are posed by hand.
- **Not tested:** a real phone.
