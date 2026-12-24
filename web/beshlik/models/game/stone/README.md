# Stone, game version

Made from a copy of the Blender Stone. The original is read-only and unchanged.

| File | What |
|---|---|
| `stone_game.glb` | the game file: body, open hands, number, 22 bones, 10 moves, pictures (7.5 MB, not compressed) |
| `stone_game.blend` | the same in Blender, pictures packed |
| `stone_colour/normal/team_mask/number.png` | 2048 / 2048 / 1024 / 512 |
| `stone_original.blend.part0-2` | the original, split because it is 98 MB. Join: `cat stone_original.blend.part? > stone_original.blend`, check: `sha256sum -c stone_original.sha256` |
| `review_*.jpg` | original beside game version, and every move, photographed from the exported .glb |
| `tools/build.sh` | repeats the whole build |

- **29,968 triangles**: body 27,372, open hands 2,500, number 96. At most 4 bones per point.
- **Bones:** root, hips, spine, chest, neck, head; left/right upper, fore, hand, thigh, shin, foot; helpers: shoulder (shoulder stones) and open (open hand).
- **Moves, 30 fps:** Stand (loop), Run (loop, in place, ground speed 2.23 units/s), Pass, Shot, Tackle, Power, Dive_L, Dive_R, Catch, Throw. Dives end lying down; there is no get-up move yet.
- **Hands:** fists and open hands are swapped by bone scale inside the moves.
- **Team colour:** the mask is the extra picture named in `materials[Stone].extras.teamMaskTexture`.

## Different from the original
- No three stripes (one plain blue band) and no boot bars.
- Shirt is a little flatter and darker; collar sides, shirt sides and shorts sides are filled with plain cloth because the drawings do not show them.
- Open hands are new; the original only has fists.
- Face controls (blink, mouth) are not included.
- With arms raised (Power, dives, Throw) the moss under the arm stretches.
- Not tested on a phone.
