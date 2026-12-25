# Raw match 4 v 4
Playable test of the rules in `ZAMIN_FK/56_Game_Design/GAME_LOGIC.md`: one user, seven bots, simple shapes instead of the hero models.
- `core.js`: all rules and bots, no graphics, 30 steps a second, same inputs give the same match. The server can run it later.
- `view.js`, `index.html`: picture, camera, touch and keyboard, sound.
- `test.js`: `node test.js` plays 360 bot matches and checks the rules.
- `vendor/`: Three.js (MIT).
Not in it yet: online play, friends, accounts, unlocks (all ten heroes are open), Russian menus.
Before online play: replace `Math.sin/cos/exp` in `core.js` with own tables, so every phone gets exactly the same result.
