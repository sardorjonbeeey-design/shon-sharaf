"""build.py <scratch> : pictures -> img/, then app.html (clickable prototype) and board.html#pdf (all screens as pages)"""
import sys,os,re,glob,json,base64,io; import numpy as np; from PIL import Image,ImageFilter
S=sys.argv[1]+'/'; D=os.path.dirname(os.path.abspath(__file__))+'/'; U=S+'ui/'; os.makedirs(D+'img',exist_ok=True)
def cut(f,out,red=False,h=900):
    a=Image.open(f).convert('RGBA')
    if red:
        m=np.asarray(Image.open(f.replace('.png','_m.png')).convert('RGB'),'f4').mean(2)/255; q=np.asarray(a,'f4')/255; bl=np.clip((q[...,2]-q[...,0]-.04)/.12,0,1)*np.clip(m*1.6-.3,0,1); R=np.stack([q[...,2]*1.08,q[...,1]*.32,q[...,1]*.42],-1).clip(0,1); q=q.copy(); q[...,:3]=q[...,:3]*(1-bl[...,None])+R*bl[...,None]; a=Image.fromarray((q*255).astype('u1'),'RGBA')
    q=np.asarray(a,'f4')/255; c=q[...,:3]; c=c**1.28; g=c.mean(-1,keepdims=True); c=(g+(c-g)*1.42-.5)*1.10+.50; a=Image.fromarray((np.concatenate([c.clip(0,1),q[...,3:]],-1)*255).astype('u1'),'RGBA')
    b=a.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox(); a=a.crop(b); k=h/a.height; a=a.resize((round(a.width*k),h),3) if k<1 else a; a.save(D+f'img/{out}.webp',quality=90,method=5)
P={'stand':'Stand00'}
if '--img' in sys.argv:
    for k in 'ice stone fire lightning water wind sand shadow tree iron'.split(): cut(U+f'{k}_Stand00.png',k+'_stand',h=1000)
    for k in('lightning','shadow','tree','stone','iron','ice','fire','sand','water','wind'): cut(U+f'{k}_Stand00.png',k+'_red_stand',True,h=800)
    cut(U+'ice_Celebrate13.png','ice_joy'); cut(U+'sand_Celebrate13.png','sand_joy'); cut(U+'fire_Run04.png','fire_run')
    for f in glob.glob(U+'bg_*.jpg'): a=Image.open(f).convert('RGB'); a=a.filter(ImageFilter.GaussianBlur(9)) if 'bg_home' in f else a; a.thumbnail((900,1704),3); a.save(D+'img/'+os.path.basename(f)[:-4]+'.webp',quality=84,method=5)
    A=dict(ice='01_muz',fire='02_olov',stone='03_tosh',lightning='04_chaqmoq',water='05_suv',wind='06_shamol',sand='07_qum',shadow='08_soya',tree='09_daraxt',iron='10_temir')
    for k,n in A.items(): a=Image.open(D+f'../art/element_{n}.jpg').convert('RGB'); a=a.crop((int(a.width*.10),0,int(a.width*.90),int(a.height*.78))); a.thumbnail((560,800),3); a.save(D+f'img/card_{k}.webp',quality=86,method=5)
I=S+'ico/node_modules/@phosphor-icons/core/assets/fill/'; js=open(D+'screens.js').read(); names=set(re.findall(r"'([a-z]+(?:-[a-z]+)*)'",js)); IC={}
for n in sorted(names):
    f=f'{I}{n}-fill.svg'
    if n in('plus','check','caret-left','caret-right','question','arrows-left-right','arrow-clockwise','magnifying-glass'): f=f'{I}../bold/{n}-bold.svg'
    if os.path.exists(f): IC[n]=re.search(r'<svg[^>]*>(.*)</svg>',open(f).read(),re.S)[1]
F=S+'ico/node_modules/@fontsource/rubik/files/rubik-'; fc=''.join(f"@font-face{{font-family:R;font-weight:{w};font-style:{s};src:url(data:font/woff2;base64,{base64.b64encode(open(f'{F}{c}-{w}-{s}.woff2','rb').read()).decode()}) format('woff2');unicode-range:{u}}}" for w,s in((600,'normal'),(700,'normal'),(800,'normal'),(900,'italic')) for c,u in(('cyrillic','U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116'),('latin','U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215')))
im={os.path.basename(f)[:-5]:f for f in glob.glob(D+'img/*.webp')}
def page(imgs,body,css=''): return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Game UI prototype</title><meta name="claude:search" content="A clickable phone prototype of a 3 v 3 football game with element heroes: home, heroes, team, stadiums, match controls, goal, results, shop, league and settings, in English and Russian. Bright blue screens with yellow buttons and 3D heroes. Tap buttons to move between screens."><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><style>{fc}{open(D+"ui.css").read()}{css}</style></head><body>{body}<script>const IMAGES={json.dumps(imgs)},ICONS={json.dumps(IC)};const IMG=n=>IMAGES[n]||"";window.CARDS={open(D+"../cards/cards.js").read().split("=",1)[1].strip().rstrip(";")};\n{js}\n'
open(S+'ui/board.html','w').write(page({k:'file://'+f for k,f in im.items()},'<div id="b"></div>','@page{size:393px 852px;margin:0}body{margin:0}')+"""const q=new URLSearchParams(location.search);L=+q.get('l')||0;if(q.get('pdf'))document.body.className='pdf';const only=q.get('s');document.getElementById('b').innerHTML=Object.keys(S).filter(k=>!only||only.split(',').includes(k)).map(k=>`<div class="s" id="s_${k}">${S[k]()}</div>`).join('');</script></body></html>""")
app=page({k:'data:image/webp;base64,'+base64.b64encode(open(f,'rb').read()).decode() for k,f in im.items()},'<main id="m"><div id="f"><div id="v"></div></div><aside id="a"></aside></main>',open(D+'app.css').read() if os.path.exists(D+'app.css') else '')+(open(D+'app.js').read() if os.path.exists(D+'app.js') else '')+'</script></body></html>'; open(D+'app.html','w').write(app); print('icons',len(IC),'missing',[n for n in names if n not in IC and ('-' in n) and n not in('flex-start',)][:12],'app MB',round(len(app)/1e6,2))
