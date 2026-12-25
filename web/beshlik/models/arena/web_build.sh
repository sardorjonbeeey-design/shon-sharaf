#!/bin/sh
# web_build.sh <scratch> : stadium.bin.gz + textures + web_viewer.js -> <scratch>/ar/stadium.html (one file)
set -e
D=$1/b3; NODE_PATH=$D/node_modules $D/node_modules/.bin/esbuild web_viewer.js --bundle --minify --format=iife --outfile=$D/st.js --log-level=error
python3 - "$1" <<'P'
import sys,base64,io; from PIL import Image
S=sys.argv[1]; b=lambda x:base64.b64encode(x).decode()
def jpg(f,w,q): a=Image.open(f'{S}/tex/{f}.png').convert('RGB'); a=a.resize((w,round(a.height*w/a.width)),3); o=io.BytesIO(); a.save(o,'JPEG',quality=q); return 'data:image/jpeg;base64,'+b(o.getvalue())
js=open(S+'/b3/st.js').read().replace('</script','<\\/script'); V=(('inside','Inside','Внутри'),('goal','Goal','Ворота'),('stands','Fans','Фанаты'),('outside','Outside','Снаружи'),('top','Top','Сверху'))
h=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>3D stadium</title><meta name="claude:search" content="A 3D football stadium at night for a 3 v 3 mobile game. Turn it with a finger, zoom in, and jump between the pitch, the goal, the fans, the outside and the view from above, or start a slow camera tour. Fans cheer, LED boards run, and three element heroes stand on the grass."><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><style>*{{box-sizing:border-box;-webkit-tap-highlight-color:transparent}}html,body{{margin:0;height:100%;overflow:hidden;background:#060c2a;color:#fff;font:600 15px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}canvas{{position:fixed;inset:0;display:block;touch-action:none}}#load{{position:fixed;inset:0;display:grid;place-items:center;padding:24px;text-align:center;background:#060c2a;z-index:3}}#fade{{position:fixed;inset:0;background:#040822;opacity:0;pointer-events:none;transition:opacity .2s}}#fade.on{{opacity:1}}
nav{{position:fixed;left:0;right:0;bottom:calc(env(safe-area-inset-bottom) + 14px);display:flex;gap:6px;justify-content:center;padding:0 10px}}button{{flex:0 1 96px;min-width:0;min-height:50px;border:1px solid #ffffff40;border-radius:13px;background:#0a1b5cd9;color:#fff;font:inherit;font-size:14px;padding:6px 2px;cursor:pointer}}button small{{display:block;font-weight:500;font-size:11.5px;opacity:.8}}button.on{{background:#fff;color:#12308f}}button:focus-visible{{outline:3px solid #ffd23f}}@media(max-width:380px){{nav{{gap:4px;padding:0 6px}}button{{font-size:12px}}button small{{font-size:10px}}}}</style></head><body>
<div id="load">Loading the stadium… · Загрузка…</div><div id="fade"></div><nav>{''.join(f'<button data-v="{k}">{e}<small>{r}</small></button>' for k,e,r in V)}<button id="tour">Tour<small>Облёт</small></button></nav>
<script>window.TEX={{pitch:"{jpg('pitch',2400,82)}",led:"{jpg('led',5120,86)}",score:"{jpg('score',1400,86)}"}};window.DATA="{b(open(S+'/ar/stadium.bin.gz','rb').read())}"</script><script>{js}</script></body></html>'''
open(S+'/ar/stadium.html','w').write(h); print(round(len(h)/1e6,2),'MB')
P
