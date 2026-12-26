"""split.py <match.html> <out folder> : the game for our own server, in parts (user, 2026-12-26: "menu first, the rest in the background").
game.html.gz = the small first page. p/<name>-<hash>.bin = 3D data, hero paint, sounds: they never change under one name, so a phone loads each only once. parts.json lists them."""
import sys,re,json,gzip,base64,hashlib,os,struct
h=open(sys.argv[1]).read(); O=sys.argv[2]; os.makedirs(O+'/p',exist_ok=True); [os.remove(O+'/p/'+f) for f in os.listdir(O+'/p')]
def var(n): # takes window.<n>=<json>; out of the page
    global h; a=h.index(f'window.{n}='); v,e=json.JSONDecoder().raw_decode(h,a+len(n)+8); h=h[:a]+h[e+(h[e]==';'):]; return v
D=base64.b64decode(var('DATA')); SN=var('SND'); PT=var('PAINT')
def pack(I): # {name: [extra.., bytes]} -> [u32 length][json][bytes]
    o=0; J={}; B=[]
    for k,L in I.items():
        J[k]=[]
        for x in L:
            if isinstance(x,bytes): J[k].append([o,len(x)]); B.append(x); o+=len(x)
            else: J[k].append(x)
    return J,b''.join(B)
J,B=pack({k:[v[0],base64.b64decode(v[1])] for k,v in SN.items()}); J={k:[v[0],*v[1]] for k,v in J.items()}; j=json.dumps(J).encode(); snd=struct.pack('<I',len(j))+j+B
J,B=pack({k:[base64.b64decode(x.split(',')[1]) for x in v] for k,v in PT.items()}); j=json.dumps(J).encode(); paint=struct.pack('<I',len(j))+j+B
P={}
for n,b in(('data',D),('paint',paint),('snd',snd)): f=f'{n}-{hashlib.sha256(b).hexdigest()[:16]}.bin'; open(f'{O}/p/{f}','wb').write(b); P[n]=[f,len(b)]
ld='''window.CLOUD=1;{const P=%s,need=P.data[1]+P.paint[1],got={},pr={};const bar=()=>{const e=document.querySelector('#load i');if(e){const u=Math.min(1,((got.data||0)+(got.paint||0))/need);e.style.setProperty('--w',Math.round(6+94*u)+'%%');const s=document.querySelector('#load em');if(s)s.textContent=Math.round(100*u)+'%%'}};
const one=async(n,k=0)=>{try{const r=await fetch('/p/'+P[n][0]);if(!r.ok)throw Error(r.status);const R=r.body.getReader(),b=new Uint8Array(P[n][1]);let o=0;for(;;){const{done,value}=await R.read();if(done)break;b.set(value,o);o+=value.length;got[n]=o;bar()}if(o!==P[n][1])throw Error('short');return b.buffer}catch(e){if(k>4)throw e;await new Promise(y=>setTimeout(y,700*(k+1)));return one(n,k+1)}};window.PART=n=>pr[n]=pr[n]||one(n);PART('data');PART('paint')}'''%json.dumps(P)
i=h.index('window.LAZY=1;'); h=h[:i]+ld+h[i:]
T=[('Hold SHOOT longer for a harder shot','Держите УДАР дольше: удар сильнее'),('Double tap PASS: a high ball over everyone','Дважды нажмите ПАС: навес над всеми'),('Improve your heroes with the points from every match','Улучшайте героев за очки каждого матча')]
h=h.replace('<span>Loading the match… · Загрузка…</span><i></i>','<div class="lh"></div><span></span><i></i><em>0%</em><script>{const R=/^ru/i.test(navigator.language)?1:0;let L=R;try{L=JSON.parse(localStorage.e3v3).L??R}catch(e){}const T='+json.dumps(T,ensure_ascii=False)+';document.querySelector("#load span").textContent=T[Math.floor(Math.random()*T.length)][L]}</script>')
a=h.index('window.ICONS='); k=h.index(';',h.index('}',a))
h=h.replace('</head>','<style>#load{grid-auto-rows:auto;gap:12px;background:radial-gradient(circle at 50% 40%,#2B6BFF,#0B2FA8)}#load i{width:min(320px,60vw)}#load i:after{width:var(--w,6%);animation:none;transform:none;margin:0;transition:width .2s}#load em{font:italic 900 15px R,sans-serif;color:#FFD21E}.lh{display:flex;justify-content:center;height:34vh;max-height:230px}.lh img{height:100%;margin:0 -2%}</style></head>',1)
j=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'inject.js')).read()
lh='<script>{let T=["ice","fire","sand","tree"];try{T=JSON.parse(localStorage.e3v3).team||T}catch(e){}const e=document.querySelector(".lh");if(e)e.innerHTML=T.filter(k=>IMGS[k+"_stand"]).map(k=>`<img alt="" src="${IMGS[k+"_stand"]}">`).join("")}</script>'
b=h.index('</script>',h.index('window.IMGS='))+9; h=h[:b]+lh+h[b:]
i=h.rindex('</body>'); h=h[:i]+'<script>'+j+'</script>'+h[i:]; z=gzip.compress(h.encode(),9,mtime=0); open(O+'/game.html.gz','wb').write(z); json.dump({n:v[0] for n,v in P.items()},open(O+'/parts.json','w'))
print('first page',round(len(z)/1e6,2),'MB, then',{n:round(v[1]/1e6,2) for n,v in P.items()})
