# Recorded human movement
Data: CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu (copy taken from Hugging Face `codepawl/cmu-mocap-glb`, folder `skeleton/`). "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217." Put this line in the app's credits; read CMU's own FAQ again before the store release.
| Move | Recording |
|---|---|
| Run | 16_45 |
| Jog, backward steps (played in reverse) | 16_35 |
| Shot | 11_01 (football kick) |
| Pass | 10_01 (football kick) |
| Stop | 16_57 |
Still handmade: Stand, Ready, Side, Tackle, Fall, Stumble, Dive, Celebrate, Sad, powers.
Run: `python mocap.py <work dir> ice,fire,...`, then rebuild the match file. The handmade moves are kept in `hb/<hero>_hand.npz`.

## Our own moves (acting.py, 2026-12-26)
Tackle, Fall, Dive landing and getting up, Celebrate and Sad are made by hand in `acting.py`; no outside data, no licence needed. Run it after `mocap.py`. Order: mocap.py, acting.py, mb.sh, then `node match/check/clips.mjs <match.bin.gz>`.

## Two moves of his own for every hero (shows.py, 2026-12-26)
Same source and licence. Ice 05_13, 05_11 (ballet); Fire 90_05 (jump kick), 14_01 (boxing); Thunder 88_01 (backflip), 88_06 (spin kick); Water 55_01 (whirl), 60_08 (salsa); Wind 90_08 (side flip), 83_61 (spin jump); Sand 90_30 (squat dance), 15_04; Shadow 142_22 (sneaking), 87_01 (spin kick); Iron 120_21 (robot); Tree 12_04 (tai chi); Stone 79_94 (flexing), 120_02 (gorilla).
Recordings are not in git: `sh mocap/fetch_shows.sh`. Order: mocap.py, acting.py, shows.py, mb.sh, clips.mjs.
