# Match models (light, baked)
Detailed master for films and cards; light baked version for the game. Rebuild Stone: `./stone_match.sh <dir with npm three+esbuild> <python>` (about 40 s).

| | Stone detailed | `stone_match.glb` |
|---|---|---|
| Triangles | 481,988 | 11,992 |
| File | – | 0.98 MB |
| Materials | 5 | 2 (body, number) |
| Joints | 15 + 4 helpers | 19: the shared 15 + `shoR/L` (shoulder stones follow 42% of the arm) + `openR/L` (goalkeeper's open hands) |
| Moves | – | Stand, Run, Kick, Block, Dive_L, Dive_R |

Eight on screen: about 96,000 triangles (twice that with shadows), 33 draw calls with shadows and ground.

## Pictures inside
- **Colour** 1024: rock, moss, cracks, cloth, eyes and soft crevice shade. No sunlight.
- **Bumps** 1024: stone facets, cloth folds, boot shape. No tangents in the file: the bake uses the same formula as three.js.
- **Glow + team** 512 (`emissiveTexture`): red/green = glowing eyes; blue = team colour area (its emissive factor is 0, so it never glows). Recolour in the shader: `mix(colour, team * min(colour.b/0.5, 1.3), mask)`.
- **Number**: a separate small layer on chest and back; swap its picture for each player.

## Rules for the next heroes
- `match_bake.py` is shared; each hero needs a file like `stone_match.py` (parts, triangles per part, weights, moves).
- Bake part by part. Use `outer` where thin layers lie on cloth (stripes, cuffs, collar).
- Close the pockets between stones before simplifying, and drop triangles that stay hidden inside a neighbour.
- Looks drawn by viewer code (Stone's cracks and moss, Ice's inner glow) must be worked out in the bake, or they disappear.
- Dive_L / Dive_R are his own left and right, head first. Every clip sets the body turn, so clips can follow each other safely.

## Known
- Old three side bars on the boots are left out (PARTS_RULES 9); the detailed Stone still has them.
- The blue edge light is not in the file: the game adds it if wanted.
- Still to make: pass, chip, tackle, catch, throw, celebrate, sad, power.
- Speed on a real phone is not measured.
