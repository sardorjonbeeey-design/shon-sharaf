# Fire, game version

Made from a copy of the Blender Fire. The original and its scripts are unchanged.

| File | What |
|---|---|
| `fire_game.glb` | the game file: skeleton, 6 moves, pictures (7.6 MB, not compressed) |
| `fire_game.blend` | the same in Blender, pictures packed (7.3 MB) |
| `fire_colour/normal/team_mask/number.png` | 2048 / 2048 / 1024 / number |
| `review_*` | original beside game version, and every move, from the exported .glb |

- **29,556 triangles** (Fire_Body 29,508, Number 48). At most 4 bones per point.
- **Bones:** root, hips, spine, chest, neck, head; left/right upper, fore, hand, thigh, shin, foot; helper: shoulder.
- **Moves, 30 fps:** Stand (1.33 s), Run (0.67 s), Pass (0.77 s), Tackle (1.23 s), Shot (1.2 s), Power (1.8 s). Stand and Run loop; Run stays in place, ground speed 5.68 units/s.
- **Style:** leans forward, attacking. **Power:** Comet Shot: drags his foot back, flares up and volleys.
- **Team colour:** the mask is the extra picture named in `materials[Fire].extras.teamMaskTexture`.

## Original
Built with the unchanged scripts of commit `5c5f9e0` (branch `claude/serene-bohr-idrp9z`): `hull_parts.py`, then `hero_full.py --rig --blend`. The file is not stored here (about 100 MB); `../tools/build.sh` builds it again. Checksum before and after this work:
`16fc9ee9981812e71ce94c0d3aedc5cf46e5d82a25169e31dfec3329b70b8822`

## Different from the original
- No three stripes (one plain blue band) and no boot bars.
- Number without its thin dark outline. White collar and sleeve bands are drawn new, a little straighter.
- Shirt sides and shorts sides are plain cloth, because the drawings do not show them.
- The flame hair is a fixed shape; its waving must be a live effect.
- Face controls (blink, mouth) and separate finger bones are not included.
- Moves were checked in still pictures and by numbers. Not tested on a phone.
- The small dark and white fold marks on the shirt beside the arms are in the original too.
