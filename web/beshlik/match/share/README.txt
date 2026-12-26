ELEMENT 3v3 - PLAYABLE MATCH SOURCE CODE
26 December 2026

PLAY
Open match.html in a browser. Keyboard: arrows run, Shift sprint, J shoot or tackle,
K pass (hold: into space), L high ball, 1 and 2 powers.

CHANGE THE CODE
1. Install Node.js
2. npm install
3. npm run build     makes build/match.html with your changes
4. npm test          the computer plays 40 matches on Normal (run build first)

TECHNOLOGY
JavaScript and three.js (WebGL). No game engine, no server, no online play.

WHERE THINGS ARE
match/sim.js             all football rules, AI, goalkeepers, hero numbers, powers (no pictures)
match/game.js            drawing, camera, touch and keyboard, menus flow
match/hud.js             screens and buttons, English and Russian texts
match/match.css, ui/ui.css   how screens and buttons look
match/fx.js              power effects
match/sfx.js             sound player
match/test.mjs           test player that plays many matches
models/arena/stage.js    stadium, heroes, materials, lights
reference/moves.py       all hero movements (made for Blender)
reference/make.py        how the sounds are made
reference/SOURCES.md     where the sound recordings come from

NOT INSIDE
The Blender files of the heroes and the stadium. Their finished phone versions are inside match.html.
