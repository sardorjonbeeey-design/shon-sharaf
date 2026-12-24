#!/bin/sh
# build3.sh <dir with node_modules + .hero files> <id>... : <id>.hero + viewer3.js -> <id>_hero.html (one file)
set -e
D=$1; shift
NODE_PATH=$D/node_modules $D/node_modules/.bin/esbuild viewer3.js --bundle --minify --format=iife --outfile=$D/v3_$1.js --log-level=error
python3 - "$D" "$@" <<'P'
import sys,json,base64,os,gzip
d,*ids=sys.argv[1:]; CJ=json.load(open('../characters.json')); js=open(d+"/v3_"+ids[0]+".js").read().replace('</script','<\\/script'); b6=lambda p:base64.b64encode(open(p,'rb').read()).decode()
POW=json.load(open('powers.json'))
STONE=dict(title='Stone',ru='Камень',power=['Block','Блок'],about='The Stone goalkeeper as one full rigged 3D character: turn him, see every side, and try his moves.',ring=[1.2,.62,.1],bits=[.3,.32,.38])
css='''<style>*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}body{margin:0;overflow:hidden;background:#0a1a52;color:#fff;font:600 15px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;touch-action:none}canvas{display:block}
#load{position:fixed;inset:0;display:grid;place-items:center}#n{position:fixed;left:0;right:0;top:calc(env(safe-area-inset-top) + 12px);text-align:center;pointer-events:none}#n b{font-size:26px;letter-spacing:.02em;margin-right:10px}#n span{opacity:.7;font-size:17px}
.r{position:fixed;left:0;right:0;display:flex;gap:7px;justify-content:center;padding:0 10px}#c{bottom:calc(env(safe-area-inset-bottom) + 14px)}#w{bottom:calc(env(safe-area-inset-bottom) + 94px);gap:4px}#w button{padding-left:0;padding-right:0;font-size:12px}
button{flex:0 1 92px;min-width:0;border:1px solid #ffffff38;border-radius:13px;background:#0b1d5ccc;color:#fff;font:inherit;padding:8px 2px;cursor:pointer}button small{display:block;font-weight:500;font-size:12px;opacity:.75}button.on{background:#fff;color:#12308f}button:focus-visible{outline:3px solid #ffd23f}#w button{padding:7px 2px;font-size:13px}#c{align-items:stretch}#c button{font-size:12px;line-height:1.15;padding-left:2px;padding-right:2px;min-width:0}#c small{font-size:9.5px;line-height:1.1;letter-spacing:-.1px}#w{bottom:calc(92px + env(safe-area-inset-bottom))!important}</style>'''
for n in ids:
    c=dict(CJ.get(n) or STONE); c.update(POW.get(n,{})); B=json.load(open(d+'/'+n+'.bones.json')); ch={k:c[k] for k in('ring','bits')+(('back',) if n=='lightning' else ()) if k in c}; ch['id']=n
    row=''.join(f'<button data-p="{p}">{e}<small>{r}</small></button>' for p,e,r in(('neutral','Neutral','Нейтр.'),('picture','Pose','Поза'),('run','Run','Бег'),('kick','Kick','Удар'),('power',*c['power'])))
    vw=''.join(f'<button data-v="{a}">{e}</button>' for a,e in((0,'Front'),(1.5708,'Left'),(3.1416,'Back'),(-1.5708,'Right'),(9,'Top')))+'<button id="bones">Bones</button><button id="parts">Parts</button>'
    h=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{c['title']} 3D</title><meta name="claude:search" content="{c['about']}">{css}</head><body>
<div id="load">Loading…</div><div id="n"><b>{c['title']}</b><span>{c['ru']}</span></div><div class="r" id="w">{vw}</div><div class="r" id="c">{row}</div>
<script>window.CH={json.dumps(ch)};window.BONES={json.dumps(B)};window.HERO="{base64.b64encode(open(d+'/'+n+'.hero','rb').read()).decode()}"</script><script>{js}</script></body></html>'''
    open(d+'/'+n+'_hero.html','w').write(h); print(n,round(len(h)/1e6,2),'MB')
P
