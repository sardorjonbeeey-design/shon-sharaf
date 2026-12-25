# Tree, game version

Made from a copy of the Blender Tree. The original and its scripts are unchanged.

| File | What |
|---|---|
| `tree_game.glb` | the game file: skeleton, 12 moves, pictures (8.2 MB, not compressed) |
| `tree_game.blend` | the same in Blender, pictures packed (7.9 MB) |
| `tree_colour/normal/team_mask/number.png` | 2048 / 2048 / 1024 / number |
| `review_*` | original beside game version, and every move, from the exported .glb |

- **28,516 triangles** (Tree_Body 26,168, Tree_Hands_Open 2,300, Number 48). At most 4 bones per point.
- **Bones:** root, hips, spine, chest, neck, head; left/right upper, fore, hand, thigh, shin, foot; helper: shoulder and open (open hand).
- **Moves, 30 fps:** Stand (2.8 s), Run (1.0 s), Pass (0.97 s), Tackle (1.57 s), Shot (1.67 s), Power (2.6 s), GetUp_L (1.8 s), GetUp_R (1.8 s), Dive_L (1.5 s), Dive_R (1.5 s), Catch (1.47 s), Throw (1.53 s). Stand and Run loop; Run stays in place, ground speed 2.42 units/s.
- **Style:** slow, long reach. **Power:** Living Net: stamps, lifts both arms and holds the net.
- **Team colour:** the mask is the extra picture named in `materials[Tree].extras.teamMaskTexture`.
- **After a dive:** play GetUp of the same side, move the hero by `extras.moveHeroAtEnd` of that animation, then play Stand.

## Original
Built with the unchanged scripts of commit `5c5f9e0` (branch `claude/serene-bohr-idrp9z`): `hull_parts.py`, then `hero_full.py --rig --blend`. The file is not stored here (about 100 MB); `../tools/build.sh` builds it again. Checksum before and after this work:
`0cb5e8f44d3760d411fc231f0ac7877ed868d2a2b2c47bc7f23ae3598fa44978`

## Different from the original
- No three stripes (one plain blue band) and no boot bars.
- Number without its thin dark outline. White collar and sleeve bands are drawn new, a little straighter.
- Shirt sides and shorts sides are plain cloth, because the drawings do not show them.
- Open wooden hands are new; the original only has fists.
- Some apples look cut at the edge of the hair, where two drawings meet.
- Face controls (blink, mouth) and separate finger bones are not included.
- Moves were checked in still pictures and by numbers. Not tested on a phone.
