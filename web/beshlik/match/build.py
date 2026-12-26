"""build.py <scratch> [out.html] : the playable match as one page. Needs <scratch>/ar/match.bin.gz (HEROES=ice,fire,tree,lightning,shadow,stone python arena.py <scratch> web ...) and <scratch>/tex. Sounds come from sound/pack.json."""
import sys,os,io,re,json,base64,subprocess; from PIL import Image
S=sys.argv[1]+'/'; D=os.path.dirname(os.path.abspath(__file__))+'/'; OUT=(sys.argv[2:] or [S+'ar/match.html'])[0]; b=lambda x:base64.b64encode(x).decode()
N=S+'b3/node_modules'; subprocess.run([N+'/.bin/esbuild',D+'game.js','--bundle','--minify','--format=iife','--outfile='+S+'b3/match.js','--log-level=error'],check=True,env=dict(os.environ,NODE_PATH=N))
def jpg(f,w,q): a=Image.open(f'{S}tex/{f}.png').convert('RGB'); a=a.resize((w,round(a.height*w/a.width)),3); o=io.BytesIO(); a.save(o,'JPEG',quality=q); return 'data:image/jpeg;base64,'+b(o.getvalue())
def pic(n,h,crop=None):
    a=Image.open(f'{D}../ui/img/{n}.webp'); a=a.convert('RGBA' if crop is None else 'RGB')
    if crop: a=a.crop([round(c*a.width) for c in crop])
    a.thumbnail((9999,h),3); o=io.BytesIO(); a.save(o,'WEBP',quality=84,method=5); return 'data:image/webp;base64,'+b(o.getvalue())
IM={k+c:pic(k+c,560) for k in 'ice fire sand tree lightning shadow iron stone water wind'.split() for c in('_stand','_red_stand')}; IM.update({'card_'+k:pic('card_'+k,280) for k in 'ice fire sand tree lightning shadow iron stone water wind'.split()})
P=S+'ico/node_modules/@phosphor-icons/core/assets/'; ic=lambda n:re.search(r'<svg[^>]*>(.*)</svg>',open(P+(f'bold/{n}-bold.svg' if n in('arrows-left-right','arrows-out-cardinal') else f'fill/{n}-fill.svg')).read(),re.S)[1]
IC={n:ic(n) for n in 'pause soccer-ball shield arrows-left-right user-switch sneaker-move lightning arrows-out-cardinal speaker-high speaker-slash hand-palm caret-left gear-six question trophy house user-circle users-three play download-simple lock check'.split()}
F=S+'ico/node_modules/@fontsource/rubik/files/rubik-'; UR=dict(cyrillic='U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116',latin='U+0000-00FF,U+0131,U+0152-0153,U+2000-206F,U+20AC,U+2122')
fc=''.join(f"@font-face{{font-family:R;font-weight:{w};font-style:{s};src:url(data:font/woff2;base64,{b(open(f'{F}{c}-{w}-{s}.woff2','rb').read())}) format('woff2');unicode-range:{u}}}" for w,s in((600,'normal'),(700,'normal'),(800,'normal'),(900,'italic')) for c,u in UR.items())
def tex(p,q,w): a=Image.open(p).convert('RGB').resize((w,w),3); o=io.BytesIO(); a.save(o,'WEBP',quality=q,method=6); return 'data:image/webp;base64,'+b(o.getvalue())
PT={k:[tex(f'{S}hb/{k}_t{i}.png',q,w) for i,q,w in((0,86,1024),(1,78,1024))] for k in 'ice fire sand tree lightning shadow iron stone water wind'.split() if os.path.exists(f'{S}hb/{k}_t1.png')} # the heroes' own paint (models/arena/hero_paint.py)
SN=json.load(open(D+'sound/pack.json')); js=open(S+'b3/match.js').read().replace('</script','<\\/script'); css=open(D+'../ui/ui.css').read()+open(D+'match.css').read()
h=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Element 3v3 match</title><meta name="claude:search" content="A playable 3 v 3 football match for the phone. You play as Ice and Fire against Thunder, Shadow and Stone in a full night stadium: joystick, shoot, pass, tackle, sprint and ten hero powers. English and Russian, three difficulty levels."><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover"><style>{fc}{css}</style></head><body><div id="load"><span>Loading the match… · Загрузка…</span><i></i></div><div id="fade"></div>
<script>window.LAZY=1;window.TEX={{pitch:"{jpg('pitch',2400,82)}",led:"{jpg('led',5120,86)}",score:"{jpg('score',1400,86)}"}};window.IMGS={json.dumps(IM)};window.ICONS={json.dumps(IC)};window.PAINT={json.dumps(PT)};window.SND={json.dumps(SN)};window.DATA="{b(open(S+'ar/match.bin.gz','rb').read())}"</script><script>{js}</script></body></html>'''
open(OUT,'w').write(h); print(round(len(h)/1e6,2),'MB')
