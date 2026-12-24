# Character rules (user, 2026-12-24) — apply to every character
1. **Every detail is its own object**: face, ears, eyes, irises, pupils, brows, upper teeth, lower teeth, mouth, hair, shirt, collar, cuffs, hem, number, shorts, stripes, waistband, arms, hands, legs, boots. Nothing joined.
2. **No projected colours on the kit.** Shirt, shorts and boots get their colour per object, with exact cut edges, so nothing can leak.
3. **Neutral, facing straight ahead**, right from the front, back, left, right and top. The locked art is the colour and character reference, not something to paste on.
4. Teeth: two clean curved rows of single teeth. Brows and eyes are never hidden by hair.
5. Hands: four separate fingers and a thumb with knuckles.
6. Upper body: broad shoulders, deep chest, strong arms; male V-shape; it must match the strong feet.
7. Skeleton first, moves on the skeleton, and a standard `.glb` export for other uses.
8. Full detail first; the light version for the match comes later.
9. No look-alikes of real brands (no three side bands on the boot: ours carries an eight-pointed girih star).

## Learned while finishing Ice (use for the other nine)
10. Limb parts hidden under cloth are cut away, so nothing can poke through when he moves.
11. Thin open things (shirt, shorts, collar) and spiky hair are built by code (`kit.py`, `hair()`), not by the image-to-3D step. Solid things (head, hand, boot) come from it, then get cleaned and cut into pieces.
12. The arm moves only the sleeve; the body side of the shirt stays with the chest. The shorts stop just above the shirt hem.
13. Build one section at a time (`hero2.py <scratch> <id> limbs|kit|head|hair|boot`), then put it together (`hero2.py <scratch> <id>`).
14. The GLB holds the skeleton and all moves (Neutral, Pose, Run, Kick, Power). `small.sh` squeezes it for the page without dropping triangles.

## Face (user, on Ice: "feels like lego and angry")
15. Faces come from `face.py`: smooth sculpted head, eyes and mouth cut in as clean outlines. Never tube eyebrows, never separate block teeth, never flat white eyes.
16. Look = confident and cheeky, not angry: open eyes with lids and a thin dark outline, thin tapered brows with a gentle slope (one slightly higher), one corner of the smile higher, small soft nose.
17. Skin glows from inside (`glow` in `crystal_look.js`): soft core, bright edge.
