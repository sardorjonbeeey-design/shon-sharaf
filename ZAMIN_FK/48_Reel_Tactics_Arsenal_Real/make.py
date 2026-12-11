"""Mix voice + hits + music onto build/silent.mp4 -> exports/ZFK_EP43_tactics_arsenal_real.mp4 + srt + caption"""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); Z = os.path.dirname(HERE)
B, EXP, V = HERE + "/build", HERE + "/exports", HERE + "/voice"
W = json.load(open(B + "/words.json")); END = W[-1]["end"] + 1.2
CUT = [x["start"] for x in W]
ins, fc, mix, k = ["-i", B + "/silent.mp4"], [], [], 0
def add(src, at, vol=1.0, pre="", lav=False):
    global k
    k += 1; ins.extend(src if lav else ["-i", src]); ms = int(max(0, at) * 1000)
    fc.append(f"[{k}:a]aresample=48000,{pre}volume={vol},adelay={ms}|{ms}[a{k}]"); mix.append(f"[a{k}]")
for x in W: add(f"{V}/{x['beat']:02d}_fit.wav", x["start"], 1.0, "highpass=f=90,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,")
BOOM = "aevalsrc='0.9*sin(2*PI*(46+70*exp(-t*16))*t)*exp(-t*3.4)+0.25*sin(2*PI*110*t)*exp(-t*9)':d=1.5:s=48000"
for c in CUT: add(["-f", "lavfi", "-i", BOOM], c, .8, lav=True)
k += 1; ins += ["-stream_loop", "-1", "-i", Z + "/06_Episode_06/sfx/music.mp3"]
fc.append(f"[{k}:a]aresample=48000,aloop=loop=-1:size=2e9,atrim=0:{END:.2f},volume=0.17,afade=t=in:d=0.5,afade=t=out:st={END-1.6:.2f}:d=1.6[mu]"); mix.append("[mu]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0,apad,atrim=0:{END:.3f},loudnorm=I=-14:TP=-1.5:LRA=9[aout]")
os.makedirs(EXP, exist_ok=True); out = EXP + "/ZFK_EP43_tactics_arsenal_real.mp4"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-t", f"{END:.3f}", "-movflags", "+faststart", out], check=True)
open(EXP + "/caption.txt", "w", encoding="utf-8").write("""Arsenal 2–4 Real Madrid: 4 gol, atigi 5 zarba 😳

📊 Hujum zonasida paslar: Real — 49, Arsenal — 114.
⏱ Birinchi gol — 1 daqiqa 26 soniyada (Mbappe).
🧠 Tahlilchi fikri: Real Arsenalning yarim-yarim bosimini tezlik bilan buzdi.

Sizningcha, Arsenal nimani xato qildi? 👇 Izohda yozing.
🔖 Saqlab qo‘ying, do‘stingizga yuboring.

Manba: Sky Sports, UEFA (9-dekabr 2026).
#football #futbol #uzbekistan #championsleague #realmadrid #arsenal #taktika #reels
""")
print("OK", out, round(END, 1))
