# Ice, game version

Made from a copy of the Blender Ice. The original and its scripts are unchanged.

| File | What |
|---|---|
| `ice_game.glb` | the game file: skeleton, 6 moves, pictures (6.9 MB, not compressed) |
| `ice_game.blend` | the same in Blender, pictures packed (6.7 MB) |
| `ice_colour/normal/team_mask/number.png` | 2048 / 2048 / 1024 / number |
| `review_*` | original beside game version, and every move, from the exported .glb |

- **29,545 triangles** (Ice_Body 29,497, Number 48). At most 4 bones per point.
- **Bones:** root, hips, spine, chest, neck, head; left/right upper, fore, hand, thigh, shin, foot; helper: shoulder.
- **Moves, 30 fps:** Stand (2.4 s), Run (0.8 s), Pass (0.83 s), Tackle (1.33 s), Shot (1.4 s), Power (2.07 s). Stand and Run loop; Run stays in place, ground speed 4.43 units/s.
- **Style:** smooth, a little like skating. **Power:** Glass Pitch: winds up, then strikes the ground with his fist.
- **Team colour:** the mask is the extra picture named in `materials[Ice].extras.teamMaskTexture`.

## Original
Built with the unchanged scripts of commit `5c5f9e0` (branch `claude/serene-bohr-idrp9z`): `hull_parts.py`, then `hero_full.py --rig --blend`. The file is not stored here (about 100 MB); `../tools/build.sh` builds it again. Checksum before and after this work:
`9dbbca63f49d9651961a6740f75a09f8668b08c1ec202c8623968353d2e2a18e`

## Different from the original
- No three stripes (one plain blue band) and no boot bars.
- Number without its thin dark outline. White collar and sleeve bands are drawn new, a little straighter.
- Shirt sides and shorts sides are plain cloth, because the drawings do not show them.
- The light through the ice is painted; it does not move.
- Face controls (blink, mouth) and separate finger bones are not included.
- Moves were checked in still pictures and by numbers. Not tested on a phone.
