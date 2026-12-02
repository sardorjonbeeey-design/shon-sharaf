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
.k{position:absolute;left:56px;top:46px;font-weight:700;font-size:24px;letter-spacing:.36em;opacity:.8}
.crest{position:absolute;right:50px;top:34px;width:92px}
.n{position:absolute;left:56px;top:84px;font-weight:900;font-size:72px;line-height:1;color:#FFD23F}
.m{position:absolute;left:56px;top:168px;font-weight:700;font-size:27px;color:#9fc0ff;letter-spacing:.04em}
.pitch{position:absolute;left:40px;right:40px;top:224px;height:880px;border-radius:30px;border:5px solid rgba(255,255,255,.55);overflow:hidden;background:repeating-linear-gradient(180deg,#0d7a3d 0,#0d7a3d 88px,#0a6b35 88px,#0a6b35 176px)}
.pitch:before{content:"";position:absolute;left:0;right:0;top:50%;border-top:5px solid rgba(255,255,255,.45)}
.pitch .c{position:absolute;left:50%;top:50%;width:200px;height:200px;margin:-100px;border:5px solid rgba(255,255,255,.45);border-radius:50%}
.pitch .bx{position:absolute;left:25%;right:25%;height:140px;border:5px solid rgba(255,255,255,.45)}
.pitch .bt{top:-5px;border-top:none}.pitch .bb{bottom:-5px;border-bottom:none}
.p{position:absolute;width:250px;margin-left:-125px;margin-top:-62px;text-align:center}
.p b{display:inline-block;min-width:92px;font-weight:900;font-size:34px;color:#07132b;background:#FFD23F;border:4px solid #fff;border-radius:50%;padding:12px 0;box-shadow:0 6px 14px rgba(0,0,0,.45)}
.p span{display:block;margin:8px auto 0;display:block;width:max-content;max-width:258px;white-space:nowrap;font-weight:900;line-height:1.05;background:rgba(6,18,44,.9);border-radius:12px;padding:6px 8px}
.sl{position:absolute;left:56px;top:1128px;font-weight:900;font-size:24px;letter-spacing:.3em;color:#FFD23F}
.sb{position:absolute;left:40px;right:40px;top:1168px;display:flex;flex-wrap:wrap;gap:8px 10px}
.sb div{display:flex;gap:8px;align-items:center;background:rgba(9,27,66,.85);border:3px solid rgba(255,255,255,.2);border-radius:14px;padding:5px 11px;font-weight:700;font-size:22px}
.sb i{font-style:normal;font-weight:900;color:#FFD23F}
.ft{position:absolute;left:0;right:0;bottom:22px;text-align:center;font-weight:900;font-size:28px;letter-spacing:.1em}.ft i{font-style:normal;color:#FFD23F}"""
CSS = CSS.replace('"+ZF+"', ZF)
os.makedirs(H + "/build", exist_ok=True)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});for(const n of process.argv.slice(2)){await p.goto('file://'+n+'.html');await p.waitForTimeout(500);await p.screenshot({path:n+'.png'});}await b.close()})()"
open(H + "/build/shot.js", "w").write(js)
files = []
for t in D:
    nm = t["name"]; opp = OPP.get(nm, "")
    POS = {"ST":(50,14),"LW":(17,31),"CAM":(50,34),"RW":(83,31),"CM1":(35,54),"CM2":(65,54),"LB":(12,74),"CB1":(37,74),"CB2":(63,74),"RB":(88,74),"GK":(50,89)}
    seen = {}; xi = ""
    for p in t["xi"]:
        k = p["pos"]
        if k in ("CM","CB"): seen[k] = seen.get(k,0)+1; k += str(seen[k])
        x,y = POS[k]; xi += f'<div class="p" style="left:{x}%;top:{y}%"><b>{p["pos"]}</b><span style="font-size:{max(15,min(23,int(248/(len(p["username"])*0.62))))}px">{p["username"]}</span></div>'
    sb = "".join(f'<div><i>{p["pos"]}</i>{p["username"]}</div>' for p in t["subs"])
    html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="k">MUXLISLAR KUBOGI · 1/8</div><img class="crest" src="file://{ZF}/03_Approved_Assets/ZFK_CREST_MASTER_V01_P_2048.png"><div class="n">{nm}</div><div class="m">{NO.get(nm,"")}-juftlik · vs {opp}</div><div class="pitch"><div class="c"></div><div class="bx bt"></div><div class="bx bb"></div>{xi}</div><div class="sl">ZAXIRA</div><div class="sb">{sb}</div><div class="ft"><i>@fk_zamin</i></div></body></html>'
    f = f"{H}/build/team_{t['team_no']:02d}"; open(f + ".html", "w").write(html); files.append(f)
subprocess.run(["node", H + "/build/shot.js", *files], check=True, cwd=H)
for f in files: os.replace(f + ".png", f"{H}/team_{os.path.basename(f)[5:]}.png")
print("OK", len(files))
