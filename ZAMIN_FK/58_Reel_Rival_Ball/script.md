# Reel: RIVAL BALL, comment «+» (2026-12-27)
20.8 s, 1080x1920, 30 fps. Music 180 bpm: a beat every 10 frames, every cut is on a beat.
Hook (Fire) -> comet goal -> Thunder -> Water -> Shadow -> Ice -> ten heroes -> real match in a phone -> end card «IZOHGA + YOZING».
All pictures are the real game (`web/beshlik/match/match.html`) or its approved art. Voice: Poyo `elevenlabs-v4-tts`, Zamin FK narrator, uz.

Rebuild (work folder = one flat folder next to each other, paths are set at the top of the scripts):
1. `film.js` B C D E G 2 -> `hq/`; `film2.js` A P 2 -> `hq2/`; `play4.js 60 0` and `play4.js 112 60` -> `pl4/`
2. copy into the folder: rubik-*.woff2 (`web/beshlik/test/story`), logo.png + final_icon.png (`web/beshlik/brand`), card_*.webp (`web/beshlik/ui/img`), paper-plane-tilt-fill.svg (Phosphor)
3. `comp.js 0..3 4` -> `out/`; `mix.py` (voice in `vo/1..7.mp3`, game sounds from `match/sound/pack.json` in `snd/`) -> `mix.wav`; join with ffmpeg

DM after the comment «+» (AutoDM, to be set up): `exports/dm_text.txt` + `exports/dm_instruction_uz.png`.

Posted 2026-12-27 as a TRIAL reel (non-followers only) on fk_zamin: https://www.instagram.com/reel/DhdHalDMp6g/ . AutoDM automation "Game" answers «+» on this reel only. `dm/` = the DM as swipe cards.
