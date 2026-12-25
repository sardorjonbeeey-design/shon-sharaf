# Wind, game version

Made from a copy of the Blender Wind. The original and its scripts are unchanged.

| File | What |
|---|---|
| `wind_game.glb` | the game file: skeleton, 6 moves, pictures (7.2 MB, not compressed) |
| `wind_game.blend` | the same in Blender, pictures packed (7.0 MB) |
| `wind_colour/normal/team_mask/number.png` | 2048 / 2048 / 1024 / number |
| `review_*` | original beside game version, and every move, from the exported .glb |

- **28,767 triangles** (Wind_Body 28,719, Number 48). At most 4 bones per point.
- **Bones:** root, hips, spine, chest, neck, head; left/right upper, fore, hand, thigh, shin, foot; helper: shoulder.
- **Moves, 30 fps:** Stand (2.53 s), Run (0.8 s), Pass (0.8 s), Tackle (1.3 s), Shot (1.4 s), Power (2.13 s). Stand and Run loop; Run stays in place, ground speed 8.6 units/s.
- **Style:** light, long steps. **Power:** Paper Ball: blows over his palm, turns and points the ball away.
- **Team colour:** the mask is the extra picture named in `materials[Wind].extras.teamMaskTexture`.

## Original
Built with the unchanged scripts of commit `5c5f9e0` (branch `claude/serene-bohr-idrp9z`): `hull_parts.py`, then `hero_full.py --rig --blend`. The file is not stored here (about 100 MB); `../tools/build.sh` builds it again. Checksum before and after this work:
`2da05bee14dfe09ff770e0399d1289ed61f096c3ff4a7e3b70f49cbf3c678d99`

## Different from the original
- No three stripes (one plain blue band) and no boot bars.
- Number without its thin dark outline. White collar and sleeve bands are drawn new, a little straighter.
- Shirt sides and shorts sides are plain cloth, because the drawings do not show them.
- A few thin hair tips are a little shorter, and thin grey lines show in the hair from the side.
- The lower end of the neck is pulled in under the scarf.
- The scarf moves with the body; it does not wave by itself.
- Face controls (blink, mouth) and separate finger bones are not included.
- Moves were checked in still pictures and by numbers. Not tested on a phone.
