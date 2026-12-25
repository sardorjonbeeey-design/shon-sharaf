# Water, game version

Made from a copy of the Blender Water. The original and its scripts are unchanged.

| File | What |
|---|---|
| `water_game.glb` | the game file: skeleton, 6 moves, pictures (7.4 MB, not compressed) |
| `water_game.blend` | the same in Blender, pictures packed (7.2 MB) |
| `water_colour/normal/team_mask/number.png` | 2048 / 2048 / 1024 / number |
| `review_*` | original beside game version, and every move, from the exported .glb |

- **29,060 triangles** (Water_Body 29,012, Number 48). At most 4 bones per point.
- **Bones:** root, hips, spine, chest, neck, head; left/right upper, fore, hand, thigh, shin, foot; helper: shoulder.
- **Moves, 30 fps:** Stand (2.67 s), Run (0.8 s), Pass (0.87 s), Tackle (1.4 s), Shot (1.43 s), Power (2.13 s). Stand and Run loop; Run stays in place, ground speed 3.75 units/s.
- **Style:** soft and flowing. **Power:** Tidal Ride: dives, rises and surfs sideways.
- **Team colour:** the mask is the extra picture named in `materials[Water].extras.teamMaskTexture`.

## Original
Built with the unchanged scripts of commit `5c5f9e0` (branch `claude/serene-bohr-idrp9z`): `hull_parts.py`, then `hero_full.py --rig --blend`. The file is not stored here (about 100 MB); `../tools/build.sh` builds it again. Checksum before and after this work:
`024e6195936c7803c7c845ab9142d3e494dfbd33efc2c78213d6c1ab815e7041`

## Different from the original
- No three stripes (one plain blue band) and no boot bars.
- Number without its thin dark outline. White collar and sleeve bands are drawn new, a little straighter.
- Shirt sides and shorts sides are plain cloth, because the drawings do not show them.
- The hair wave is a fixed shape.
- Face controls (blink, mouth) and separate finger bones are not included.
- Moves were checked in still pictures and by numbers. Not tested on a phone.
