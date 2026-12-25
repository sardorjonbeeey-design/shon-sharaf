# Sand, game version

Made from a copy of the Blender Sand. The original and its scripts are unchanged.

| File | What |
|---|---|
| `sand_game.glb` | the game file: skeleton, 6 moves, pictures (7.9 MB, not compressed) |
| `sand_game.blend` | the same in Blender, pictures packed (7.7 MB) |
| `sand_colour/normal/team_mask/number.png` | 2048 / 2048 / 1024 / number |
| `review_*` | original beside game version, and every move, from the exported .glb |

- **29,074 triangles** (Sand_Body 29,026, Number 48). At most 4 bones per point.
- **Bones:** root, hips, spine, chest, neck, head; left/right upper, fore, hand, thigh, shin, foot; helper: shoulder.
- **Moves, 30 fps:** Stand (2.13 s), Run (0.73 s), Pass (0.9 s), Tackle (1.43 s), Shot (1.33 s), Power (2.27 s). Stand and Run loop; Run stays in place, ground speed 3.53 units/s.
- **Style:** low, sliding. **Power:** Quicksand: whips one arm round, then sinks with both palms over the ground.
- **Team colour:** the mask is the extra picture named in `materials[Sand].extras.teamMaskTexture`.

## Original
Built with the unchanged scripts of commit `5c5f9e0` (branch `claude/serene-bohr-idrp9z`): `hull_parts.py`, then `hero_full.py --rig --blend`. The file is not stored here (about 100 MB); `../tools/build.sh` builds it again. Checksum before and after this work:
`aca7c9d277cae2b6b8f46120c2dc76a550d783216324c36975f5955855087feb`

## Different from the original
- No three stripes (one plain blue band) and no boot bars.
- Number without its thin dark outline. White collar and sleeve bands are drawn new, a little straighter.
- Shirt sides and shorts sides are plain cloth, because the drawings do not show them.
- The turban tail moves with the head; it does not wave by itself.
- Face controls (blink, mouth) and separate finger bones are not included.
- Moves were checked in still pictures and by numbers. Not tested on a phone.
