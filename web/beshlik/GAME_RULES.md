# The elemental football game is its OWN project (user, 2026-12-25)
- "Nothing need to be combined with Zamin FK, it is just another project!" No club name, crest, followers' names on seats, Uzbek or historical style, no Instagram stadium parts.
- The world comes from the ten heroes: glossy, glowing, energetic. A historical tiled arena was shown and rejected ("does it fit for characters look?").
- Order of work: show a picture first, the user decides, then build the 3D model once and only repair it afterwards.
- Game languages: English + Russian.
- Arenas: several to choose from, built one by one, real buildable infrastructure (no floating islands, titans or lava), but never simple blocks: "these are so simple" (user, 2026-12-25).
- Match sizes (2026-12-25, `models/arena/balance.py`): pitch 30 x 18 m, goal **4.8 x 2.8 m**, ball 0.48 m, Stone 2.43 m tall and 2.07 m wide (not taller: a bit fatty with normal shoulders, user), the others 2.21-2.31 m with hair and 1.07-1.22 m wide. A 6.0 x 3.2 m goal was tried and looked too big beside the slim heroes (user). Goals are balanced by speed, not by a bigger goal: Stone dives 1.4 m/s, reacts in 0.35 s; a slim keeper 2.6 m/s, 0.25 s. Shot 19 m/s from about 8 m. To be tuned in the real match.

# Skeletons and moves (2026-12-25)
- All ten repaired heroes have one shared skeleton layout (30 bones: root, hips, spine, chest, neck, head, shoulder, upper arm, forearm, hand, 4 fingers, thumb, thigh, shin, foot). `models/fix/skeleton.py`, called by `fix.py`.
- Moves live in ONE place, `models/fix/moves.py`: Stand, Run, Shot, Ready, Dive_L, Dive_R, Celebrate. Every hero has his own tempo and bounce (`STYLE`). Blender (`pose_sheet.py`) and the web match (`arena/hero_web.py` -> `web_viewer.js`) both use it.
- Not done yet: face movement on the repaired models, open hands for keepers, Pass, Tackle, powers.

## Game screens (UI/UX, 2026-12-25)
- Source `web/beshlik/ui/`: `screens.js` (26 screens, EN + RU in one place), `ui.css` (look), `app.js` (clickable prototype), `build.py`, `pdf.js` (all pages as PDF), `layers.js` + `canva.py` (Canva pages), `shots.js` (pictures + text-fit check), `sheet.py`. Built `app.html` is not in git.
- Look: royal blue, yellow main button, white second button, red rivals, Rubik Black Italic. Portrait phone 393 × 852.
- Match: stick left; Shoot, Pass, Run and the power ring right. In defence Shoot becomes Tackle and Pass becomes Switch.
- "ELEMENT 3v3", player names, prices, levels and hero numbers are placeholders until the user decides.
- Canva (editable texts, 26 pages each): English https://www.canva.com/d/LGAfcykJqmgehSw (`DAHev97eqPw`), Russian https://www.canva.com/d/nzEPuK_iGYV-WWk (`DAHevybjrA8`). Each page = a text-free picture (`layers.js`) + texts from `canva.py`; font Rubik. Buttons and heroes are part of the picture. Clickable prototype: https://claude.ai/artifact/TZhHzTErjhLWrm97bLm7sa (private).

# First playable match (2026-12-25)
- "Each detail should be separately, not joined, even hair" (user, repeated many times). Blender heroes: 52-76 named parts each. The match copy keeps them too: `arena/hero_web.py` stores the part of every point, `web_export.py` sorts the triangles, `arena/stage.js` builds one mesh per layer (Hair, Extra, Face, Arms, Legs, Shirt, Shorts, Boots, Rock) and `HERO[k].part[name]` gives the range of each part. Never join a hero again.
- (replaced 2026-12-25, see APPROVED LOOK below) Hair seen from behind (the match camera) is reshaped by `arena/hair_round.py` on the hair part alone: cut ice, rows of flames, smoke. Fire, Shadow, Thunder and Tree hair moves.
- Source `web/beshlik/match/`: `sim.js` rules (no pictures), `game.js` drawing + touch + camera, `hud.js` + `match.css` screens (look of `ui/`), `fx.js`, `sfx.js` (all sounds made in code), `build.py`, `test.mjs` (the computer plays hundreds of matches: `node test.mjs <match.bin.gz> 80 1 user`).
- 3 v 3, 2 minutes, golden goal on a draw. You: Ice, Fire, Tree (keeper). Computer: Thunder, Shadow, Stone (keeper). You control the hero with the ball. The ball bounces off the boards; over them it is out and the keeper gets it.
- Powers so far: Ice Glass Pitch, Fire Comet Shot. The others have none in the match yet.
- New moves in `fix/moves.py`: Pass, Tackle, Fall, Side, Sad.

# New direction (2026-12-25, look not approved yet)
- After playing the joystick match on a phone: "not playable as good", "not even looks like game", "I want something wauw", real app planned for Play Market.
- Proposal: vertical, one thumb, no joystick. Time slows when you get the ball, you draw a line to pass or shoot, pick 1 of 3 power cards. Powers change the pitch and mix (Ice + Fire = Meltdown). First to 2 goals, 60-90 s.
- Pictures `art/wow/`: 1 choose a power, 2 powers mix, 3 goal cinematic. Order: look -> rough test with 10 followers -> paid 3D artist for Ice only -> Unity app -> 12 testers for 14 days (Google rule) -> launch.
- "What football chess" (user): no turns, no planning pauses. "Think out of box, we have heroes, what is the main thing" -> idea in `art/wow/4_throw_heroes.jpg` (not approved yet): both sides throw heroes with a slingshot at one GIANT ball, non-stop, 90 s; each hero leaves his power where he lands; two heroes on one spot fuse into a giant for 5 s.
- **DECIDED (user, 2026-12-25): the heroes play REAL FOOTBALL**, non-stop, running, passing, shooting, professional look, powerful element moves. Slingshot / giant ball and turn-based "football chess" are rejected.

# Match, second version (2026-12-25): real football, one thumb
- Vertical, no joystick, no buttons on the pitch. Drag = run, quick swipe = shot (at the goal), pass (at a team-mate) or tackle, curved swipe bends the ball, tap = other hero when defending. Swipes made just before the ball arrives are kept (0.55 s). A swipe can end a run, or a second finger can do it.
- Two hero cards in the bottom corners: Ice Glass Pitch at any time, Fire Comet Shot = our next shot burns. 90 s, energy 1.8 x faster in the last 20 s.
- Rivals have powers: Thunder jumps forward past a tackle; Shadow sinks and steals from below after 0.95 s ("PASS IT!"). Stone and Tree have none yet.
- One rival presses, the others keep 3.6 m away. You change hero only on a pass, when the ball is lost, or by a tap.
- Slow motion (`slo`) on our shots, saves and powers. Night light and the coloured glow of each hero are set in `match/game.js`; the edge light is in `arena/stage.js`.
- (replaced 2026-12-25, see APPROVED LOOK below) Hair = single named pieces, `arena/hair_parts.py`: Ice 54 crystals, Fire 66 flames, Tree 99 leaves, Thunder 48 puffs, Shadow 53 wisps + hood (each also has a hidden cap). Replaces `hair_round.py`.
- **Controls (user after playing the swipe version: "No no no, first ideas was better but need some improvement"):** the stick and buttons are back. Left thumb = stick that appears under the finger; right thumb = SHOOT (hold = power, stick = corner; turns into TACKLE), PASS (turns into SWITCH) and two round hero powers. No RUN button: heroes always sprint. Swipe code stays only in `sim.js` (`flick`), not used on the page. Camera higher and further, so the action is above the thumbs.
- **Horizontal screen (user, 2026-12-25: "Lets try the horizontal one"):** default. Side camera like a football broadcast, our goal left, theirs right. If the phone is upright or rotation-locked the page is turned a quarter with CSS (`view()` and `at()` in `hud.js`; always use `VP.w/VP.h` and `at(e)`, never `innerWidth/clientX`). Vertical stays as a choice on the first page (Screen: Horizontal / Vertical).
- **DECIDED (user, 2026-12-25): HORIZONTAL.** "Horizontal is perfect so far, easier to control and move and see." All new screens, cameras and art are made for horizontal first.
- **SOUNDS (user, 2026-12-25: "First you need to work on each sounds! As professional"):** every sound is its own file, built separately in `match/sound/make.py` from real CC0 recordings (`SOURCES.md`) plus synthesis: 43 sounds, 85 takes. A take never plays twice in a row, pitch changes a little, left and right follow the pitch, slow motion lowers the pitch and pushes the crowd far away, big moments duck the crowd. Small speakers: bass is lowered and the middle lifted (`phonefix`). Only CC0 (free for a paid app). `judge.py` = blind check by a listening model. Listening page: `sound/board.py`. New sound = one function in `make.py`, then `make.py`, `pack.py`, `build.py`.
- **APPROVED LOOK (user, 2026-12-25, sent the sizes picture `art/arena/sizes_goal_and_heroes.jpg`): the heroes in the match must look exactly like the heroes in that picture.** No new hair, no redesign. `arena/hero_paint.py <scratch> <id>` copies the approved hero from `hb/<id>.blend`: own hair, own paint as two pictures (`_t0` hair and face 2048, `_t1` arms and legs 1024), colours matched by measuring. Hair is one named part again. Check: `art/fixed/match_heroes_now.jpg`.
- File size (user, 2026-12-26: "compress as much as you can that will not effect quality"): match page 23.9 -> 13.3 MB. `arena/squeeze.py` stores shapes as small steps (exact, unpacked by `stage.js` unpack), `hero_paint.py` thins flat parts only (about 20% fewer triangles) and fills picture gaps softly, paint pictures 1024 (sharper than any game view needs). Always compare old and new close-ups before keeping a smaller file.
