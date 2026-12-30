"""app.py <beshlik dir> <scratch> <out.js> : the app file for the server, with the LIVE picture/data names (Dec 28 build). Prints sha16."""
import sys,os,re,json,hashlib,subprocess
B=os.path.abspath(sys.argv[1]); S=sys.argv[2]; OUT=sys.argv[3]; D=B+'/match/'; N=S+'/b3/node_modules'
subprocess.run([N+'/.bin/esbuild',D+'game.js','--bundle','--minify','--format=iife','--outfile='+S+'/b3/match.js','--log-level=error'],check=True,env=dict(os.environ,NODE_PATH=N))
L=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/live.json'))
P=S+'/ico/node_modules/@phosphor-icons/core/assets/'; ic=lambda n:re.search(r'<svg[^>]*>(.*)</svg>',open(P+(f'bold/{n}-bold.svg' if n in('arrows-left-right','arrows-out-cardinal','check') else f'fill/{n}-fill.svg')).read(),re.S)[1]
names=re.search(r"IC=\{n:ic\(n\) for n in '([^']+)'",open(D+'build.py').read())[1].split(); IC={n:ic(n) for n in names}
T=B+'/test/'; app=open(S+'/b3/match.js').read()
js=';\n'.join(['window.LAZY=1',f'window.TEX={json.dumps(L["TEX"])}',f'window.IMGS={json.dumps(L["IMGS"])}',f'window.NIGHT={json.dumps(L["NIGHT"])}',f'window.ICONS={json.dumps(IC)}',open(T+'loader.js').read().replace('F=FILES','F='+json.dumps(L["F"])),open(T+'inject.js').read(),app.replace('<\\/script','</script')])
open(OUT,'w').write(js); print(hashlib.sha256(js.encode()).hexdigest()[:16], hashlib.sha256(json.dumps(IC).encode()).hexdigest()[:16], len(js))
