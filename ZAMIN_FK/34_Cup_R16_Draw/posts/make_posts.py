"""16 team post images (1080x1350) from ../33_Cup_Teams/data/16_teams_linked.json.  python3 make_posts.py"""
import json, os, subprocess
H = os.path.dirname(os.path.abspath(__file__)); ZF = os.path.dirname(os.path.dirname(H))
D = json.load(open(ZF + "/33_Cup_Teams/data/16_teams_linked.json"))
PAIRS = [("TASHKENT FC","LEGENDS FC"),("MAROQAND FC","INSTA FC"),("FC NURAFSHON","UZBEK LIONS"),("DALER FC","LOST BOYS"),("XUJUM FC","VOIDRAX"),("CLUB JUNIORS","UNITED KIDS"),("BLACK STAR","IJTIMOYAT FC"),("BURGUT TEAM","GLADIATOR FC")]
OPP = {}; NO = {}
for i, (a, b) in enumerate(PAIRS, 1): OPP[a] = b; OPP[b] = a; NO[a] = NO[b] = i
CSS = """@font-face{font-family:MZ;src:url(file://"+ZF+"/web/city/assets/fonts/Montserrat_900Black.ttf);font-weight:900}
@font-face{font-family:MZ;src:url(file://"+ZF+"/web/city/assets/fonts/Montserrat_700Bold.ttf);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1350px;font-family:MZ;color:#fff;overflow:hidden;background:radial-gradient(circle at 50% 0%,#1d46a8 0%,#06122c 68%)}
.k{position:absolute;left:56px;top:50px;font-weight:700;font-size:24px;letter-spacing:.36em;opacity:.8}
.crest{position:absolute;right:50px;top:36px;width:92px}
.n{position:absolute;left:56px;top:92px;font-weight:900;font-size:76px;line-height:1;color:#FFD23F}
.m{position:absolute;left:56px;top:182px;font-weight:700;font-size:28px;color:#9fc0ff;letter-spacing:.04em}
.xi{position:absolute;left:44px;right:44px;top:240px;display:grid;grid-template-columns:1fr 1fr;grid-auto-flow:column;grid-template-rows:repeat(6,1fr);gap:12px 16px}
.r{display:flex;align-items:center;gap:14px;background:rgba(9,27,66,.92);border:4px solid #1F4FB8;border-radius:20px;height:96px;padding:0 14px}
.r b{flex:0 0 96px;font-weight:900;font-size:34px;color:#07132b;background:#FFD23F;border-radius:12px;text-align:center;padding:10px 0}
.r span{font-weight:900;font-size:27px;line-height:1.05;word-break:break-all}
.sl{position:absolute;left:56px;top:1008px;font-weight:900;font-size:26px;letter-spacing:.3em;color:#FFD23F}
.sb{position:absolute;left:44px;right:44px;top:1052px;display:flex;flex-wrap:wrap;gap:10px 12px}
.sb div{display:flex;gap:8px;align-items:center;background:rgba(9,27,66,.85);border:3px solid rgba(255,255,255,.2);border-radius:14px;padding:6px 12px;font-weight:700;font-size:23px}
.sb i{font-style:normal;font-weight:900;color:#FFD23F}
.ft{position:absolute;left:0;right:0;bottom:40px;text-align:center;font-weight:900;font-size:30px;letter-spacing:.1em}.ft i{font-style:normal;color:#FFD23F}"""
CSS = CSS.replace('"+ZF+"', ZF)
os.makedirs(H + "/build", exist_ok=True)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});for(const n of process.argv.slice(2)){await p.goto('file://'+n+'.html');await p.waitForTimeout(500);await p.screenshot({path:n+'.png'});}await b.close()})()"
open(H + "/build/shot.js", "w").write(js)
files = []
for t in D:
    nm = t["name"]; opp = OPP.get(nm, "")
    xi = "".join(f'<div class="r"><b>{p["pos"]}</b><span>{p["username"]}</span></div>' for p in t["xi"])
    sb = "".join(f'<div><i>{p["pos"]}</i>{p["username"]}</div>' for p in t["subs"])
    html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="k">MUXLISLAR KUBOGI · 1/8</div><img class="crest" src="file://{ZF}/03_Approved_Assets/ZFK_CREST_MASTER_V01_P_2048.png"><div class="n">{nm}</div><div class="m">{NO.get(nm,"")}-juftlik · vs {opp}</div><div class="xi">{xi}</div><div class="sl">ZAXIRA</div><div class="sb">{sb}</div><div class="ft"><i>@fk_zamin</i></div></body></html>'
    f = f"{H}/build/team_{t['team_no']:02d}"; open(f + ".html", "w").write(html); files.append(f)
subprocess.run(["node", H + "/build/shot.js", *files], check=True, cwd=H)
for f in files: os.replace(f + ".png", f"{H}/team_{os.path.basename(f)[5:]}.png")
print("OK", len(files))
