# Thunder, game version

Made from a copy of the Blender Thunder. The original and its scripts are unchanged.

| File | What |
|---|---|
| `lightning_game.glb` | the game file: skeleton, 6 moves, pictures (7.0 MB, not compressed) |
| `lightning_game.blend` | the same in Blender, pictures packed (6.8 MB) |
| `lightning_colour/normal/team_mask/number.png` | 2048 / 2048 / 1024 / number |
| `review_*` | original beside game version, and every move, from the exported .glb |

- **29,279 triangles** (Lightning_Body 29,231, Number 48). At most 4 bones per point.
- **Bones:** root, hips, spine, chest, neck, head; left/right upper, fore, hand, thigh, shin, foot; helper: shoulder.
- **Moves, 30 fps:** Stand (1.0 s), Run (0.53 s), Pass (0.67 s), Tackle (1.1 s), Shot (0.87 s), Power (1.67 s). Stand and Run loop; Run stays in place, ground speed 7.38 units/s.
- **Style:** very quick, sharp stops. **Power:** Three Places: crouches, two zigzag bursts, a sideways skid.
- **Team colour:** the mask is the extra picture named in `materials[Lightning].extras.teamMaskTexture`.

## Original
Built with the unchanged scripts of commit `5c5f9e0` (branch `claude/serene-bohr-idrp9z`): `hull_parts.py`, then `hero_full.py --rig --blend`. The file is not stored here (about 100 MB); `../tools/build.sh` builds it again. Checksum before and after this work:
`8db02cf5860815914ff534d666d9b8d9a6d36550eb41953d1bfa6da0dac3527a`

## Different from the original
- No three stripes (one plain blue band) and no boot bars.
- Number without its thin dark outline. White collar and sleeve bands are drawn new, a little straighter.
- Shirt sides and shorts sides are plain cloth, because the drawings do not show them.
- The file name stays `lightning`, as in the Blender scripts.
- Face controls (blink, mouth) and separate finger bones are not included.
- Moves were checked in still pictures and by numbers. Not tested on a phone.
