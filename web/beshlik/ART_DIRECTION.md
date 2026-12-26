# RIVAL BALL: art direction (user, 2026-12-26: "premium stylized realism")
One look for everything: real football light and materials, toy-like strong shapes. Not low-poly, not photo.
1. **Night match, blue world.** Shadows and stadium walls navy (#060d33, #1b2650), never grey or black. Warm light only from windows, sand, fire and the ball rings.
2. **Colour order:** ball and heroes first, then lines and goals, then boards, crowd last (dark at the feet, light at the head). Blue #1552f0 = us, red #e8283f = rivals, yellow #ffd21e = act or win.
3. **Grass:** mown in two directions, 2.5 x 2.9 m, light and dark green, worn in front of the goals. Boards throw their colour on it.
4. **Light:** four floodlights = four soft shadows and a dark spot under every foot. No real-time glow over the whole picture.
5. **Heroes:** the ten approved ones. Never redrawn, only light and movement. Heights 1.61-1.77 m.
6. **Powers:** strong shape on the grass, few particles, ball always visible.
7. **Nothing false:** screens and boards show this match (score, time, goal), never a picture of another one.
8. **A change counts only in the game picture** (match/venue.js, game camera, both screen directions), with calls, triangles and checks before and after.
Blender: `models/arena/kit.py` (parts) and `arena.py` (stadium), z up, metres, middle of the pitch = 0. Material name = its look in `stage.js`/`venue.js`. Change one part, never rebuild the stadium. Night light, grass and boards are made in the game, so Blender delivers shapes only.
