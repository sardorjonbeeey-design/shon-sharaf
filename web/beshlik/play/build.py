#!/usr/bin/env python3
"""Packs the rigged player model and crest into data.js (git-ignored). Run before serving/publishing."""
import base64, io, pathlib
from PIL import Image
here = pathlib.Path(__file__).resolve().parent
root = here.parents[2] / "ZAMIN_FK"
b64 = lambda b: base64.b64encode(b).decode()
crest = Image.open(root / "03_Approved_Assets/ZFK_CREST_MASTER_V01_P_2048.png").convert("RGBA").resize((384, 384))
buf = io.BytesIO(); crest.save(buf, "PNG")
models = root / "web/stadium/models/player"
(here / "data.js").write_text(
    f'window.PLAYER="{b64((models / "player.glb").read_bytes())}";\n'
    f'window.WALK="{b64((models / "player_walk.glb").read_bytes())}";\n'
    f'window.CREST="data:image/png;base64,{b64(buf.getvalue())}";\n')
print("data.js", (here / "data.js").stat().st_size)
