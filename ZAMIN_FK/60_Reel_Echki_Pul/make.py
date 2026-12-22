"""Mix narration + hits + crowd + music onto build/silent.mp4 -> exports/ZFK_EP51_echki.mp4, write .srt + caption.txt.
Order: node render_seq.js ; python3 prep_voice.py 1.0 ; node render.js video build/silent.mp4 ; python3 make.py"""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); Z = os.path.dirname(HERE)
B, EXP, V = HERE + "/build", HERE + "/exports", HERE + "/voice"
W = json.load(open(B + "/words.json")); END = 37.0
CUT = [0.0, 5.3, 9.9, 11.7, 18.3, 25.6, 30.0, 35.4]
HITS = [2.5, 12.9, 16.4, 22.5]
CT = [30.0, 31.0, 31.9]
SIREN = [i * 0.45 for i in range(0, 12)]
TICK = [28.0 + i * 0.45 for i in range(4)]
ins, fc, mix, k = ["-i", B + "/silent.mp4"], [], [], 0
def add(src, at, vol=1.0, pre="", lav=False):
    global k
    k += 1; ins.extend(src if lav else ["-i", src]); ms = int(max(0, at) * 1000)
    fc.append(f"[{k}:a]aresample=48000,{pre}volume={vol},adelay={ms}|{ms}[a{k}]"); mix.append(f"[a{k}]")
for x in W: add(f"{V}/{x['beat']:02d}_fit.wav", x["start"], 1.0,
                "highpass=f=90,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,")
BOOM  = "aevalsrc='0.9*sin(2*PI*(46+70*exp(-t*16))*t)*exp(-t*3.4)+0.25*sin(2*PI*110*t)*exp(-t*9)':d=1.5:s=48000"
SHINE = "aevalsrc='0.4*sin(2*PI*(1800+900*exp(-t*9))*t)*exp(-t*5)':d=0.9:s=48000"
WAIL  = "aevalsrc='0.35*sin(2*PI*(650+420*sin(2*PI*1.1*t))*t)':d=5.0:s=48000"
COIN  = "aevalsrc='0.5*sin(2*PI*1568*t)*exp(-t*9)+0.4*sin(2*PI*2093*t)*exp(-(t-0.07)*9)*gt(t,0.07)':d=0.6:s=48000"
for c in CUT:  add(["-f", "lavfi", "-i", BOOM], c, .9, lav=True)
add(["-f", "lavfi", "-i", WAIL], 0.0, .55, "afade=t=out:st=4.2:d=0.8,", lav=True)
add(["-f", "lavfi", "-i", WAIL], 11.7, .4, "afade=t=out:st=4.2:d=0.8,atrim=0:3.0,", lav=True)
for c in HITS + CT: add(["-f", "lavfi", "-i", SHINE], c, .45, lav=True)
for i in range(10): add(["-f", "lavfi", "-i", COIN], 25.7 + i * 0.45, .5, lav=True)
for c in CUT[1:]:
    add(["-f", "lavfi", "-t", "0.5", "-i", "anoisesrc=color=pink:amplitude=0.9:seed=7"], c - .42, .6,
        "bandpass=f=1800:w=2600,volume='pow(min(t/0.42,1),2.2)':eval=frame,afade=t=out:st=0.4:d=0.1,", lav=True)
k += 1; ins += ["-stream_loop", "-1", "-i", Z + "/03_Episode_03/sfx/crowd_bed.wav"]
fc.append(f"[{k}:a]aresample=48000,atrim=0:{END:.2f},volume='0.06+0.18*between(t,18.3,25.6)',afade=t=in:d=0.4,afade=t=out:st={END-1.2:.2f}:d=1.2[cr]")
mix.append("[cr]")
k += 1; ins += ["-i", Z + "/06_Episode_06/sfx/music.mp3"]
fc.append(f"[{k}:a]aresample=48000,aloop=loop=-1:size=2e9,atrim=0:{END:.2f},volume=0.17,afade=t=in:d=0.5,"
          f"afade=t=out:st={END-1.6:.2f}:d=1.6[mu]"); mix.append("[mu]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0,apad,atrim=0:{END:.3f},loudnorm=I=-14:TP=-1.5:LRA=9[aout]")
os.makedirs(EXP, exist_ok=True); out = EXP + "/ZFK_EP51_echki.mp4"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-t", f"{END:.3f}",
                "-movflags", "+faststart", out], check=True)
def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s-int(s))*1000))%1000:03d}"
cues = [(s["a"], s["b"] + .2, " ".join(w["w"] for w in s["words"])) for x in W for s in x["sents"]]
with open(EXP + "/ZFK_EP51_echki.srt", "w", encoding="utf-8") as f:
    for n, (a, c, t) in enumerate(cues, 1):
        f.write(f"{n}\n{ts(a)} --> {ts(min(c, cues[n][0]-.02) if n < len(cues) else c)}\n{t}\n\n")
open(EXP + "/caption.txt", "w", encoding="utf-8").write("""🚨 KLUB PULI O‘G‘IRLANDI! 2 655 000 so‘m… Echki olib qochdi 🐐💰

Pul qayerdan? Sizning laykingizdan: oxirgi 5 ta reel — 177 layk × 15 000 so‘m = 2 655 000 so‘m.
Bu pul — 3-liga uchun: mashq stadioni va yangi o‘yinchilar. Echki hammasini olib qochdi!

🏟️ 3-LIGAGA TAYYORGARLIK: MASHQ STADIONI
3 000 muxlis kerak. Hozir: 2 681 (Windsor keshi, 2026-12-22). Yana 319 qoldi.
Echki bitta narsadan qo‘rqadi — to‘lib-toshgan stadiondan!

❤️ 1 · LAYK bosing — pul qaytadi (1 layk = 15 000 so‘m)
➕ 2 · Obuna bo‘ling — stadionni birga quramiz
💬 3 · Izohga «ECHKI» deb yozing — echkini birga tutamiz!
🔖 Saqlab qo‘ying, do‘stingizga yuboring.

(Klublar, kubok, liga va muxlislar — virtual o‘yin mexanikasi. Echki — hazil qahramon, pul — virtual.)

#zaminfk #futbol #uzbekistan #reels #football
""")
print("OK", out)
