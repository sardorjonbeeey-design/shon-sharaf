# Shadow, game version

Made from a copy of the Blender Shadow. The original and its scripts are unchanged.

| File | What |
|---|---|
| `shadow_game.glb` | the game file: skeleton, 6 moves, pictures (7.4 MB, not compressed) |
| `shadow_game.blend` | the same in Blender, pictures packed (7.2 MB) |
| `shadow_colour/normal/team_mask/number.png` | 2048 / 2048 / 1024 / number |
| `review_*` | original beside game version, and every move, from the exported .glb |

- **29,487 triangles** (Shadow_Body 29,391, Number 96). At most 4 bones per point.
- **Bones:** root, hips, spine, chest, neck, head; left/right upper, fore, hand, thigh, shin, foot; helper: shoulder.
- **Moves, 30 fps:** Stand (3.0 s), Run (0.73 s), Pass (0.77 s), Tackle (1.27 s), Shot (1.27 s), Power (2.2 s). Stand and Run loop; Run stays in place, ground speed 4.24 units/s.
- **Style:** quiet and low, arms still. **Power:** Swap: falls back over his shadow and reaches up out of the other one.
- **Team colour:** the mask is the extra picture named in `materials[Shadow].extras.teamMaskTexture`.

## Original
Built with the unchanged scripts of commit `5c5f9e0` (branch `claude/serene-bohr-idrp9z`): `hull_parts.py`, then `hero_full.py --rig --blend`. The file is not stored here (about 100 MB); `../tools/build.sh` builds it again. Checksum before and after this work:
`632200d570f2b1836614f2ecc1a5305a08d36c99a380307c9e54247b887a6f00`

## Different from the original
- No three stripes (one plain blue band) and no boot bars.
- Number without its thin dark outline. White collar and sleeve bands are drawn new, a little straighter.
- Shirt sides and shorts sides are plain cloth, because the drawings do not show them.
- The smoke is a fixed shape; small loose wisps are gone.
- Face controls (blink, mouth) and separate finger bones are not included.
- Moves were checked in still pictures and by numbers. Not tested on a phone.
