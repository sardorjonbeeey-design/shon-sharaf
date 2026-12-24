# Stone, game version

Made from a copy of the Blender Stone. The original is read-only and unchanged.

| File | What |
|---|---|
| `stone_game.glb` | the game file: body, open hands, number, 22 bones, 12 moves, pictures (7.9 MB, not compressed) |
| `stone_game.blend` | the same in Blender, pictures packed |
| `stone_colour/normal/team_mask/number.png` | 2048 / 2048 / 1024 / 512 |
| `stone_original.blend.part0-2` | the original, split because it is 98 MB. Join: `cat stone_original.blend.part? > stone_original.blend`, check: `sha256sum -c stone_original.sha256` |
| `review_*` | original beside game version, every move, and a video of all moves (10 pictures a second), all from the exported .glb |
| `tools/build.sh` | repeats the whole build |

- **29,920 triangles**: body 27,524, open hands 2,300, number 96. At most 4 bones per point.
- **Bones:** root, hips, spine, chest, neck, head; left/right upper, fore, hand, thigh, shin, foot; helpers: shoulder (shoulder stones) and open (open hand).
- **Moves, 30 fps:** Stand (loop), Run (loop, in place, ground speed 2.23 units/s), Pass, Shot, Tackle, Power, Dive_L, Dive_R, Catch, Throw, GetUp_L, GetUp_R.
- **After a dive:** play GetUp of the same side; it starts exactly where the dive ends and finishes in Stand, 2.7 units to that side. The game then moves the hero by `extras.moveHeroAtEnd` of that animation and plays Stand.
- **Hands:** fists and open hands are swapped by bone scale inside the moves.
- **Team colour:** the mask is the extra picture named in `materials[Stone].extras.teamMaskTexture`.

## Different from the original
- No three stripes (one plain blue band) and no boot bars.
- Collar sides, inner sleeves, shirt sides and shorts sides are filled with plain cloth (inner arms and fist undersides with plain stone) because the drawings do not show them.
- Open hands are new; the original only has fists.
- Face controls (blink, mouth) are not included.
- Standing still, the white sleeve edge has a small step beside the shirt.
- Not tested on a phone.
