Textures for the walk test (dist/walk-assets/) are made here, with no downloaded art:

1. `python bake_textures.py -- OUTDIR` with Blender's Python module (pip package `bpy`, Blender 4.2) bakes
   procedural grass, concrete and track shaders to 1024 px PNGs.
2. They are made seamless (half-offset crossfade), scaled to 512 px and saved as JPG; grass becomes a
   grey detail map (grass_detail.jpg) that walk-mode.js multiplies over the pitch stripes and lines.
