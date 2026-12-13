"""Mix narration + hits + crowd + music onto build/silent.mp4 -> exports/ZFK_EP45_qf2.mp4, write .srt + caption.txt.
Order: node render_seq.js ; python3 prep_voice.py 1.0 ; node render.js video build/silent.mp4 ; python3 make.py"""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); Z = os.path.dirname(HERE)
B, EXP, V = HERE + "/build", HERE + "/exports", HERE + "/voice"
W = json.load(open(B + "/words.json")); END = 39.3
CUT = [0.0, 3.4, 9.9, 12.2, 14.0, 19.3, 25.3, 31.4, 36.8]   # shot boundaries
KICK = [4.7, 5.5, 6.3, 7.4, 8.4, 9.4, 11.2]     # the four goals land here (white flash in the cut)
SAVE = 9.4                             # the winning goal
ROAR = 12.3                            # the winners run in
CT   = [31.6, 32.9, 34.4]            # CTA rows
ins, fc, mix, k = ["-i", B + "/silent.mp4"], [], [], 0
def add(src, at, vol=1.0, pre="", lav=False):
    global k
    k += 1; ins.extend(src if lav else ["-i", src]); ms = int(max(0, at) * 1000)
    fc.append(f"[{k}:a]aresample=48000,{pre}volume={vol},adelay={ms}|{ms}[a{k}]"); mix.append(f"[a{k}]")
for x in W: add(f"{V}/{x['beat']:02d}_fit.wav", x["start"], 1.0,
                "highpass=f=90,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,")
BOOM  = "aevalsrc='0.9*sin(2*PI*(46+70*exp(-t*16))*t)*exp(-t*3.4)+0.25*sin(2*PI*110*t)*exp(-t*9)':d=1.5:s=48000"
THUD  = "aevalsrc='0.8*sin(2*PI*(120+180*exp(-t*30))*t)*exp(-t*12)':d=0.5:s=48000"      # boot on ball
SHINE = "aevalsrc='0.4*sin(2*PI*(1800+900*exp(-t*9))*t)*exp(-t*5)':d=0.9:s=48000"
for c in CUT:  add(["-f", "lavfi", "-i", BOOM], c, .9, lav=True)
for c in KICK: add(["-f", "lavfi", "-i", THUD], c, .85, lav=True)
add(["-f", "lavfi", "-i", SHINE], SAVE, .6, lav=True)
for c in CT + [ROAR]: add(["-f", "lavfi", "-i", SHINE], c, .45, lav=True)
for c in CUT[1:]:                                   # riser into every cut
    add(["-f", "lavfi", "-t", "0.5", "-i", "anoisesrc=color=pink:amplitude=0.9:seed=7"], c - .42, .6,
        "bandpass=f=1800:w=2600,volume='pow(min(t/0.42,1),2.2)':eval=frame,afade=t=out:st=0.4:d=0.1,", lav=True)
k += 1; ins += ["-stream_loop", "-1", "-i", Z + "/03_Episode_03/sfx/crowd_bed.wav"]   # crowd, louder on the goals
fc.append(f"[{k}:a]aresample=48000,atrim=0:{END:.2f},volume='0.16+0.26*between(t,{ROAR-0.3:.2f},{ROAR+4.0:.2f})"
          f"+0.14*between(t,3.4,14.0)':eval=frame,afade=t=in:d=0.4,afade=t=out:st={END-1.2:.2f}:d=1.2[cr]")
mix.append("[cr]")
k += 1; ins += ["-i", Z + "/06_Episode_06/sfx/music.mp3"]
fc.append(f"[{k}:a]aresample=48000,aloop=loop=-1:size=2e9,atrim=0:{END:.2f},volume=0.19,afade=t=in:d=0.5,"
          f"afade=t=out:st={END-1.6:.2f}:d=1.6[mu]"); mix.append("[mu]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0,apad,atrim=0:{END:.3f},loudnorm=I=-14:TP=-1.5:LRA=9[aout]")
os.makedirs(EXP, exist_ok=True); out = EXP + "/ZFK_EP45_qf2.mp4"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-t", f"{END:.3f}",
                "-movflags", "+faststart", out], check=True)
def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s-int(s))*1000))%1000:03d}"
cues = [(s["a"], s["b"] + .2, " ".join(w["w"] for w in s["words"])) for x in W for s in x["sents"]]
with open(EXP + "/ZFK_EP45_qf2.srt", "w", encoding="utf-8") as f:
    for n, (a, c, t) in enumerate(cues, 1):
        f.write(f"{n}\n{ts(a)} --> {ts(min(c, cues[n][0]-.02) if n < len(cues) else c)}\n{t}\n\n")
open(EXP + "/caption.txt", "w", encoding="utf-8").write("""CHORAK FINAL · 2-O‘YIN: UNITED KIDS 3–3 INSTA FC (pen. 3–5) 🏆

⚽ 19’ @_abdubasirov_lvl — UNITED KIDS (ST)
⚽ 38’ @laziz_.100k — INSTA FC (LW)
⚽ 50’ @_abdubasirov_lvl — UNITED KIDS (ST)
⚽ 65’ @haidarovv.05 — INSTA FC (CM)
⚽ 76’ @____behruz____007 — INSTA FC (CAM)
⚽ 77’ @_abdubasirov_lvl — UNITED KIDS (ST)
🥅 Penaltilar: 3–5 — INSTA FC yarim finalda!

📋 CHORAK FINAL:
Burgut Team 0–3 Daler Fc ✅
United Kids 3–3 Insta Fc (pen. 3–5) ✅
Legends Fc — Black Star (keyingi o‘yin)
Uzbek Lions — Xujum Fc

🏅 OXIRGI 48 SOATNING ENG FAOL 5 MUXLISI:
1. @abulvub
2. @rasuljonov.prime
3. @bmw_01567
4. @ruustaamovvman
5. @otabek.0144
Tabriklaymiz! 👏

🏟️ 3-LIGAGA TAYYORGARLIK: MASHQ STADIONI
3 000 muxlis kerak. Hozir: 2 764. Yana 236 qoldi.
➕ Obuna bo‘ling — stadionni birga quramiz.

Natija seedli va tekshiriladi: seed 20261214.
(Klublar, kubok, liga va muxlislar — virtual o‘yin mexanikasi.)

#zaminfk #muxlislarkubogi #futbol #virtualfutbol #uzbekistan
""")
print("OK", out)
