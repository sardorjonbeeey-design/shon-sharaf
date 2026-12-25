# Iron, game version

Made from a copy of the Blender Iron. The original and its scripts are unchanged.

| File | What |
|---|---|
| `iron_game.glb` | the game file: skeleton, 6 moves, pictures (7.0 MB, not compressed) |
| `iron_game.blend` | the same in Blender, pictures packed (6.8 MB) |
| `iron_colour/normal/team_mask/number.png` | 2048 / 2048 / 1024 / number |
| `review_*` | original beside game version, and every move, from the exported .glb |

- **28,306 triangles** (Iron_Body 28,258, Number 48). At most 4 bones per point.
- **Bones:** root, hips, spine, chest, neck, head; left/right upper, fore, hand, thigh, shin, foot; helper: shoulder.
- **Moves, 30 fps:** Stand (2.0 s), Run (0.87 s), Pass (0.93 s), Tackle (1.5 s), Shot (1.53 s), Power (2.2 s). Stand and Run loop; Run stays in place, ground speed 2.33 units/s.
- **Style:** stiff and strong. **Power:** Polarity: claps his fists twice and blasts his arms open.
- **Team colour:** the mask is the extra picture named in `materials[Iron].extras.teamMaskTexture`.

## Original
Built with the unchanged scripts of commit `5c5f9e0` (branch `claude/serene-bohr-idrp9z`): `hull_parts.py`, then `hero_full.py --rig --blend`. The file is not stored here (about 100 MB); `../tools/build.sh` builds it again. Checksum before and after this work:
`6ba119c7a1125091fe2758a9448d553b1ad0097cf5d653a67ba14650057ae1b4`

## Different from the original
- No three stripes (one plain blue band) and no boot bars.
- Number without its thin dark outline. White collar and sleeve bands are drawn new, a little straighter.
- Shirt sides and shorts sides are plain cloth, because the drawings do not show them.
- The metal shine is painted; the game must add moving reflections.
- Face controls (blink, mouth) and separate finger bones are not included.
- Moves were checked in still pictures and by numbers. Not tested on a phone.
