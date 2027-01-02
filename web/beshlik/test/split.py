"""split.py <match.html> <out folder> : the game for our own server, in parts (user, 2026-12-27: the menu first, everything else behind it).
game.html.gz = a tiny page that is always asked for anew, so nobody gets an old version. p/<name>-<hash>.<type> = everything else: a file never changes under one name, so a phone loads each only once.
css, app: gzip. i: pictures. data, paint, snd: 3D data, hero paint, sounds in pieces of 2 MB. parts.json lists them. The order of loading is in loader.js."""
import sys,re,json,gzip,base64,hashlib,os,struct,shutil
h=open(sys.argv[1]).read(); O=sys.argv[2]; HERE=os.path.dirname(os.path.abspath(__file__)); shutil.rmtree(O+'/p',ignore_errors=True); os.makedirs(O+'/p'); SIZE={}
def put(name,ext,b,zip=False): # -> address of the file
    f=f'{name}-{hashlib.sha256(b).hexdigest()[:16]}.{ext}'; b=gzip.compress(b,9,mtime=0) if zip else b; open(f'{O}/p/{f}','wb').write(b); SIZE.setdefault(name,{})[f]=len(b); return '/p/'+f
def var(n): # takes window.<n>=<json>; out of the page
    global h; a=h.index(f'window.{n}='); v,e=json.JSONDecoder().raw_decode(h,a+len(n)+8); h=h[:a]+h[e+(h[e]==';'):]; return v
def pics(v): # pictures inside a list become files
    if isinstance(v,dict): return {k:pics(x) for k,x in v.items()}
    m=isinstance(v,str) and re.fullmatch(r'data:image/(webp|png|jpeg);base64,(.*)',v,re.S); return put('i',{'jpeg':'jpg'}.get(m[1],m[1]),base64.b64decode(m[2])) if m else v
def pack(I): # {name: [extra.., bytes]} -> [u32 length][json][bytes]
    o=0; J={}; B=[]
    for k,L in I.items():
        J[k]=[]
        for x in L:
            if isinstance(x,bytes): J[k].append([o,len(x)]); B.append(x); o+=len(x)
            else: J[k].append(x)
    return J,b''.join(B)
def cut(n,b,q=2_000_000): return [[put(n,'bin',b[i:i+q])[3:],len(b[i:i+q])] for i in range(0,len(b),q)]
D=base64.b64decode(var('DATA')); SN=var('SND'); PT=var('PAINT'); t=h.index('window.TEX='); e=h.index('};',t)+1; TEX=pics({k:v for k,v in re.findall(r'(\w+):"([^"]*)"',h[t:e])}); h=h[:t]+h[e+1:]
IM=pics(var('IMGS')); NI=pics(var('NIGHT')); IC=var('ICONS')
def sounds(I): J,B=pack({k:[v[0],base64.b64decode(v[1])] for k,v in I.items()}); j=json.dumps({k:[v[0],*v[1]] for k,v in J.items()}).encode(); return struct.pack('<I',len(j))+j+B
LG=('en','ru','uz','ar'); snd=sounds({k:v for k,v in SN.items() if k[:3] not in[l+'_' for l in LG]}); VO={'voice'+l:sounds({k:v for k,v in SN.items() if k.startswith(l+'_')}) for l in LG} # a phone loads one commentator
J,B=pack({k:[base64.b64decode(x.split(',')[1]) for x in v] for k,v in PT.items()}); j=json.dumps(J).encode(); paint=struct.pack('<I',len(j))+j+B
P={n:cut(n,b) for n,b in(('data',D),('paint',paint),('snd',snd),*VO.items())}
NEW=[f'window.{n}={json.dumps(pics(var(n)))}' for n in('HPIC','KPIC','AVA') if f'window.{n}=' in h] # pictures of the home page and the modes
if 'window.STREET=' in h: NEW.append('window.STREETURL='+json.dumps(put('app','js',('window.STREET='+json.dumps(var('STREET'))).encode(),True))) # the street court comes only when somebody plays there
css=re.search(r'<style>(.*?)</style>',h,re.S)[1]; first=''.join(re.findall(r'#load[^{}]*\{[^{}]*\}|@keyframes ld\{[^{}]*\{[^{}]*\}\}',css)) # the look of the loading picture stays in the page
m=re.search(r'\.logo\{background:url\((data:[^)]*)\)',css); logo=pics(m[1]); css=css.replace(m[1],logo)
app=[x for x in re.findall(r'<script>(.*?)</script>',h,re.S)][-1]; assert len(app)>3e5
read=lambda f:open(f'{HERE}/{f}').read()
js=';\n'.join(['window.LAZY=1',*NEW,f'window.TEX={json.dumps(TEX)}',f'window.IMGS={json.dumps(IM)}',f'window.NIGHT={json.dumps(NI)}',f'window.ICONS={json.dumps(IC)}',read('loader.js').replace('F=FILES','F='+json.dumps(P)),read('inject.js'),app.replace('<\\/script','</script')])
C=put('css','css',css.encode(),True); A=put('app','js',js.encode(),True)
T=[('Hold SHOOT longer for a harder shot','Держите УДАР дольше: удар сильнее','ZARBA ni uzoqroq bosing: zarba kuchliroq'),('Double tap PASS: a high ball over everyone','Дважды нажмите ПАС: навес над всеми','PAS ni 2 marta bosing: to‘p hammadan oshib o‘tadi'),('Improve your heroes with the points from every match','Улучшайте героев за очки каждого матча','Har o‘yinda ochko oling va heroni kuchaytiring')]
HR='ice fire sand tree lightning shadow iron stone water wind'.split(); st={k:IM[k+'_stand'] for k in HR}; ni={k:NI[k] for k in HR}; head=re.search(r'<head>(.*?)<style>',h,re.S)[1]
page=f'''<!DOCTYPE html><html lang="en"><head>{head}<link rel="preload" as="style" href="{C}"><link rel="preload" as="script" href="{A}"><style>body{{margin:0;background:#0B2FA8}}{first}html #load{{grid-auto-rows:auto;gap:12px;background:radial-gradient(circle at 50% 40%,#2B6BFF,#0B2FA8)}}html #load i{{width:min(320px,60vw)}}html #load i:after{{width:var(--w,6%);animation:none;transform:none;margin:0;transition:width .2s}}html #load em{{font:italic 900 15px R,sans-serif;color:#FFD21E;min-height:18px}}html #load .logo{{aspect-ratio:1.616;background:url({logo}) center/contain no-repeat}}.lh{{display:flex;justify-content:center;height:34vh;max-height:230px}}.lh img{{height:100%;margin:0 -2%}}</style></head><body><div id="load"><div class="logo"></div><div class="lh"></div><span></span><i></i><em></em></div><div id="fade"></div>
<script>{{let R=/^uz/i.test(navigator.language)?2:/^ru/i.test(navigator.language)?1:0,H=["ice","fire","sand","tree"];try{{const s=JSON.parse(localStorage.e3v3);R=s.L??R;H=s.team||H}}catch(e){{}}const S={json.dumps(st)},N={json.dumps(ni)},T={json.dumps(T,ensure_ascii=False)},D=document,$=q=>D.querySelector(q);$('#load span').textContent=T[Math.floor(Math.random()*T.length)][R];
H.slice(0,3).forEach(k=>{{if(N[k]){{const l=D.createElement('link');l.rel='preload';l.as='image';l.href=N[k];D.head.append(l)}}}});$('.lh').innerHTML=H.filter(k=>S[k]).map(k=>`<img alt="" fetchpriority="low" src="${{S[k]}}">`).join('');
const add=(n,o,k=0)=>new Promise(y=>{{const e=Object.assign(D.createElement(n),o);e.onload=y;e.onerror=()=>{{e.remove();setTimeout(()=>add(n,o,k+1).then(y),Math.min(8000,700*(k+1)))}};D.head.append(e)}});add('link',{{rel:'stylesheet',href:'{C}'}}).then(()=>add('script',{{src:'{A}'}}))}}</script></body></html>'''
z=gzip.compress(page.encode(),9,mtime=0); open(O+'/game.html.gz','wb').write(z); json.dump(P,open(O+'/parts.json','w'))
print('page',round(len(z)/1e3,1),'kB, files',{n:(len(v),round(sum(v.values())/1e6,2)) for n,v in SIZE.items()},'MB')
