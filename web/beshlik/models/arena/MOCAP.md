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
