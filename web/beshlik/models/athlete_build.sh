#!/bin/sh
# athlete_build.sh <dir with node_modules/three+esbuild> <character id> : <id>_hero.bin + athlete_viewer.js -> <id>_hero.html
set -e
NODE_PATH=$1/node_modules $1/node_modules/.bin/esbuild athlete_viewer.js --bundle --minify --format=iife --outfile=$1/av_$2.js --log-level=error
python3 - "$1" "$2" <<'P'
import base64,json,re,sys
d,n=sys.argv[1:]; c=json.load(open('characters.json'))[n]; g=base64.b64encode(open(n+'_hero.bin','rb').read()).decode(); j=open(f'{d}/av_{n}.js').read().replace('</script','<\\/script'); h=open('stone_hero.html').read(); css=h[h.index('<style>'):h.index('</style>')+8]
import os
H=''
if os.path.exists(n+'_head.bin'): c['head']=json.load(open(n+'_head.json')); H='window.HEAD="'+base64.b64encode(open(n+'_head.bin','rb').read()).decode()+'";window.HEADTEX="data:image/jpeg;base64,'+base64.b64encode(open(n+'_head.jpg','rb').read()).decode()+'"'
b=''.join(f'<button data-p="{p}">{e}<small>{r}</small></button>' for p,e,r in(('stand','Stand','Стойка'),('picture','Pose','Поза'),('run','Run','Бег'),('kick','Kick','Удар'),('power',*c['power'])))
open(n+'_hero.html','w').write(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{c['title']} 3D</title><meta name="claude:search" content="{c['about']}">{css}</head><body>
<div id="load">Loading…</div><div id="n"><b>{c['title']}</b><span>{c['ru']}</span></div><div class="r" id="c">{b}</div>
<script>window.CH={json.dumps(c)};window.BONES={open(n+'_bones.json').read()};window.GLB="{g}";{H}</script><script>{j}</script></body></html>''')
P
