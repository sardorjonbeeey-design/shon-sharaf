"""Story 1080x1920: most active followers XI (excl. 16 teams). python3 make.py"""
import json,os,subprocess
H=os.path.dirname(os.path.abspath(__file__));ZF=os.path.dirname(H)
D=json.load(open(H+'/data.json'))
POS={"ST":(50,12),"LW":(17,29),"CAM":(50,31),"RW":(83,29),"CM1":(33,50),"CM2":(67,50),"LB":(15,70),"CB1":(38,77),"CB2":(62,77),"RB":(85,70),"GK":(50,91)}
ORDER=["ST","LW","RW","CAM","CM1","CM2","LB","RB","CB1","CB2","GK"]
NUM={"GK":1,"RB":2,"LB":3,"CB1":4,"CB2":5,"CM1":6,"RW":7,"CM2":8,"ST":9,"CAM":10,"LW":11}
SHIRT='<svg viewBox="0 0 100 90"><path d="M30 4 L10 14 L2 38 L18 44 L22 36 L22 86 L78 86 L78 36 L82 44 L98 38 L90 14 L70 4 Q50 22 30 4 Z"/></svg>'
xi=""
for i,(p,k) in enumerate(zip(D[:11],ORDER)):
    x,y=POS[k];lab=k[:2] if k[:2] in("CM","CB") else k
    cap=' cap' if i==0 else ''
    xi+=f'<div class="p{cap}" style="left:{x}%;top:{y}%"><b>{SHIRT}<u>{NUM[k]}</u></b><span style="font-size:{max(18,min(27,int(225/((len(p["u"])+1)*0.68))))}px">@{p["u"]}</span></div>'
sb="".join(f'<div><i>{12+j}</i>@{p["u"]}</div>' for j,p in enumerate(D[11:17]))
CSS=f"""@font-face{{font-family:MZ;src:url(file://{ZF}/web/city/assets/fonts/Montserrat_900Black.ttf);font-weight:900}}
@font-face{{font-family:MZ;src:url(file://{ZF}/web/city/assets/fonts/Montserrat_700Bold.ttf);font-weight:700}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;font-family:MZ;color:#fff;overflow:hidden;background:radial-gradient(circle at 50% -5%,#2a5fe0 0%,#0b2260 38%,#050d22 78%)}}
.k{{position:absolute;left:56px;top:70px;font-weight:700;font-size:26px;letter-spacing:.34em;opacity:.8}}
.crest{{position:absolute;right:52px;top:50px;width:104px}}
.t{{position:absolute;left:56px;top:122px;right:56px;font-weight:900;font-size:84px;line-height:1.12;color:#FFD23F}}
.m{{position:absolute;left:56px;top:326px;font-weight:700;font-size:29px;color:#9fc0ff;letter-spacing:.04em}}
.pitch{{position:absolute;left:36px;right:36px;top:380px;height:1160px;border-radius:32px;border:5px solid rgba(255,255,255,.55);overflow:hidden;background:repeating-linear-gradient(180deg,#0d7a3d 0,#0d7a3d 116px,#0a6b35 116px,#0a6b35 232px)}}
.pitch:before{{content:"";position:absolute;left:0;right:0;top:50%;border-top:5px solid rgba(255,255,255,.45)}}
.pitch .c{{position:absolute;left:50%;top:50%;width:220px;height:220px;margin:-110px;border:5px solid rgba(255,255,255,.45);border-radius:50%}}
.pitch .bx{{position:absolute;left:25%;right:25%;height:170px;border:5px solid rgba(255,255,255,.45)}}
.pitch .bt{{top:-5px;border-top:none}}.pitch .bb{{bottom:-5px;border-bottom:none}}
.p{{position:absolute;width:340px;margin-left:-170px;margin-top:-78px;text-align:center}}
.p b{{position:relative;display:block;width:128px;height:115px;margin:0 auto;filter:drop-shadow(0 10px 14px rgba(0,0,0,.55))}}
.p b svg{{width:100%;height:100%;fill:#1a47c8;stroke:#fff;stroke-width:3.5;stroke-linejoin:round}}
.p b u{{position:absolute;left:0;right:0;top:34px;text-align:center;text-decoration:none;font-weight:900;font-size:46px;color:#FFD23F}}
.p.cap b svg{{fill:#FFD23F;stroke:#fff}}
.p.cap b u{{color:#07132b}}
.p.cap b{{filter:drop-shadow(0 0 22px rgba(255,210,63,.85))}}
.p span{{display:block;margin:8px auto 0;width:max-content;max-width:none;white-space:nowrap;font-weight:900;line-height:1.05;color:#07132b;background:#fff;border-radius:999px;padding:7px 16px;box-shadow:0 6px 14px rgba(0,0,0,.45)}}
.p em{{display:block;font-style:normal;font-weight:900;font-size:19px;letter-spacing:.2em;color:#FFD23F;margin-top:6px;text-shadow:0 2px 6px #000}}
.sl{{position:absolute;left:56px;top:1572px;font-weight:900;font-size:26px;letter-spacing:.3em;color:#FFD23F}}
.sb{{position:absolute;left:36px;right:36px;top:1616px;display:flex;flex-wrap:wrap;gap:8px 10px}}
.sb div{{display:flex;gap:10px;align-items:center;background:rgba(9,27,66,.85);border:3px solid rgba(255,255,255,.2);border-radius:14px;padding:6px 11px;font-weight:700;font-size:22px}}
.sb i{{font-style:normal;font-weight:900;color:#07132b;background:#FFD23F;border-radius:50%;min-width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;font-size:21px}}
.ft{{position:absolute;left:0;right:0;bottom:56px;text-align:center;font-weight:900;font-size:32px;letter-spacing:.08em}}.ft i{{font-style:normal;color:#FFD23F}}"""
html=f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="k">OXIRGI 5 KUN · ENG FAOLLAR</div><img class="crest" src="file://{ZF}/03_Approved_Assets/ZFK_CREST_MASTER_V01_P_2048.png"><div class="t">Muxlislar<br>jamoasi</div><div class="m">Oxirgi kunlarda eng faol bo‘lgan yangi nomlar</div><div class="pitch"><div class="c"></div><div class="bx bt"></div><div class="bx bb"></div>{xi}</div><div class="sl">ZAXIRA</div><div class="sb">{sb}</div><div class="ft">Keyingi jamoa — <i>sizdan</i> · @fk_zamin</div></body></html>'
os.makedirs(H+'/build',exist_ok=True);open(H+'/build/story.html','w').write(html)
js="const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});await p.goto('file://'+process.argv[2]);await p.waitForTimeout(600);await p.screenshot({path:process.argv[3]});await b.close()})()"
open(H+'/build/shot.js','w').write(js)
os.makedirs(H+'/exports',exist_ok=True)
subprocess.run(['node',H+'/build/shot.js',H+'/build/story.html',H+'/exports/ZFK_story_faol_muxlislar.png'],check=True,cwd=H)
print('OK')
