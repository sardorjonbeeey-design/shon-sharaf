"""Mix narration + hits + crowd + music onto build/silent.mp4 -> exports/ZFK_EP61_taklifnoma.mp4, write .srt + caption.txt.
Order: node render_seq.js ; python3 prep_voice.py 1.0 ; node render.js video build/silent.mp4 ; python3 make.py"""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); Z = os.path.dirname(HERE)
B, EXP, V = HERE + "/build", HERE + "/exports", HERE + "/voice"
W = json.load(open(B + "/words.json")); END = 33.0
def wt(b, i): return W[b]["words"][i]["a"]
T1 = wt(0, 7); T2 = [wt(1, 2), wt(1, 6), wt(1, 8)]; T3 = [wt(2, 2), wt(2, 4), wt(2, 6)]; T4 = wt(3, 8); T5 = [wt(4, 6), wt(4, 11), wt(4, 13), wt(4, 17)]
ins, fc, mix, k = ["-i", B + "/silent.mp4"], [], [], 0
def add(src, at, vol=1.0, pre="", lav=False):
    global k
    k += 1; ins.extend(src if lav else ["-i", src]); ms = int(max(0, at) * 1000)
    fc.append(f"[{k}:a]aresample=48000,{pre}volume={vol},adelay={ms}|{ms}[a{k}]"); mix.append(f"[a{k}]")
for x in W: add(f"{V}/{x['beat']:02d}_fit.wav", x["start"], 1.0,
                "highpass=f=90,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,")
SUB   = "aevalsrc='0.8*sin(2*PI*(55+40*exp(-t*14))*t)*exp(-t*4.5)':d=1.2:s=48000"
TICK  = "aevalsrc='0.35*sin(2*PI*1400*t)*exp(-t*70)':d=0.12:s=48000"
CHIME = "aevalsrc='0.4*sin(2*PI*880*t)*exp(-t*5)+0.25*sin(2*PI*1320*t)*exp(-t*6)':d=0.9:s=48000"
for c in [0.0, 4.9, 10.0, 16.0, 23.0]: add(["-f", "lavfi", "-i", SUB], c, .7, lav=True)
for c in [T1 + 0.05]: add(["-f", "lavfi", "-t", "0.7", "-i", "anoisesrc=color=pink:amplitude=0.9:seed=5"], c, .4,
        "bandpass=f=1800:w=2400,afade=t=in:d=0.1,afade=t=out:st=0.2:d=0.5,", lav=True)
for c in T2 + T3 + [T4, T5[0], T5[2], T5[3]]: add(["-f", "lavfi", "-i", CHIME], c, .4, lav=True)
for c in [4.9, 10.0, 16.0, 23.0]:
    add(["-f", "lavfi", "-t", "0.7", "-i", "anoisesrc=color=pink:amplitude=0.9:seed=7"], c - .3, .5,
        "bandpass=f=1100:w=1800,afade=t=in:d=0.3,afade=t=out:st=0.35:d=0.35,", lav=True)
for c in [T5[0] + 0.3 + i * 0.13 for i in range(12)]: add(["-f", "lavfi", "-i", TICK], c, .3, lav=True)
k += 1; ins += ["-stream_loop", "-1", "-i", Z + "/03_Episode_03/sfx/crowd_bed.wav"]
fc.append(f"[{k}:a]aresample=48000,atrim=0:{END:.2f},volume=0.05,afade=t=in:d=0.4,afade=t=out:st={END-1.2:.2f}:d=1.2[cr]")
mix.append("[cr]")
k += 1; ins += ["-i", Z + "/06_Episode_06/sfx/music.mp3"]
fc.append(f"[{k}:a]aresample=48000,aloop=loop=-1:size=2e9,atrim=0:{END:.2f},volume=0.17,afade=t=in:d=0.5,"
          f"afade=t=out:st={END-1.6:.2f}:d=1.6[mu]"); mix.append("[mu]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0,apad,atrim=0:{END:.3f},loudnorm=I=-14:TP=-1.5:LRA=9[aout]")
os.makedirs(EXP, exist_ok=True); out = EXP + "/ZFK_EP61_taklifnoma.mp4"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-t", f"{END:.3f}",
                "-movflags", "+faststart", out], check=True)
def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s-int(s))*1000))%1000:03d}"
cues = [(s["a"], s["b"] + .2, " ".join(w["w"] for w in s["words"])) for x in W for s in x["sents"]]
with open(EXP + "/ZFK_EP61_taklifnoma.srt", "w", encoding="utf-8") as f:
    for n, (a, c, t) in enumerate(cues, 1):
        f.write(f"{n}\n{ts(a)} --> {ts(min(c, cues[n][0]-.02) if n < len(cues) else c)}\n{t}\n\n")
open(EXP + "/caption.txt", "w", encoding="utf-8").write("""Konvert keldi. Ichida bitta gap: biz uchinchi ligaga taklif qilindik! ✉️

🏆 3-liga · 1-mavsum · 12 klub. Eng yangisi — ZAMIN FK, muxlislar tuzgan jamoa.
⚔️ Raqiblar: Zarafshon United, Bekobod Metallurg, Shahrisabz FK, Qo‘qon Yoshlari, Sirdaryo Athletic, G‘ijduvon FC, Angren Spartak, Denov Eagles, Chust Navbahor, Jizzax Warriors, Karmana Football Club.

1-tur: ZAMIN FK — Karmana Football Club. Hisob qanday bo‘ladi? 👇

💬 Hisobni izohga yozing (masalan 2:1) — eng aniqlarini e‘lon qilamiz.
➕ Obuna bo‘ling — liga siz bilan boshlanadi.

🏟 Liga mashq stadioni ochilganda boshlanadi: hozir 2 737 muxlis (Windsor keshi, 2027-01-02), yana 263 kerak.

(Bu virtual liga: klublar xayoliy, natijalar o‘yin mexanikasi. Klublar, liga va muxlislar — virtual dunyo.)

#zaminfk #futbol #uzbekistan #reels #football
""")
print("OK", out)
