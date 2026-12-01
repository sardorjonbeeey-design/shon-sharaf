"""Poyo narration voice/NN.mp3 (+NN.json) -> voice/NN_fit.wav, build/words.json, build/timeline.json.
Beats: 1-4 numbers, 5 goat, 6 kazyol, 7-14 team screens (3.0 s each), 15 zaxira, 16 CTA.   python3 prep_voice.py [tempo]"""
import json, subprocess, numpy as np, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); V = H + "/voice"; os.makedirs(H + "/build", exist_ok=True)
TEMPO = float(sys.argv[1]) if len(sys.argv) > 1 else 1.2
TEMPO_B = {16: 1.4}
MIN = {1: 2.5, 2: 2.5, 3: 2.5, 4: 2.5, 5: 4.0, 6: 2.4, 15: 2.0, **{n: 3.0 for n in range(7, 15)}}
def pcm(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", "48000", "-"]), np.int16).astype(float) / 32768
out, seg, cur = [], {}, 0.0
NAMES = {1: "n1", 2: "n2", 3: "n3", 4: "n4", 5: "goat", 6: "kz", **{7 + i: f"t{i+1}" for i in range(8)}, 15: "zax", 16: "cta"}
for i in range(16):
    b = i + 1; n = f"{b:02d}"; tp = TEMPO_B.get(b, TEMPO)
    x = pcm(f"{V}/{n}.mp3"); loud = np.where(np.abs(x) > .02)[0]
    a, e = max(0, loud[0] - 400), min(len(x), loud[-1] + 2000); dur = (e - a) / 48000; a_s = a / 48000
    af = f"atrim={a_s:.3f}:{a_s+dur:.3f},asetpts=PTS-STARTPTS,atempo={tp:.3f},aresample=48000"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{V}/{n}.mp3", "-af", af, "-ac", "1", f"{V}/{n}_fit.wav"], check=True)
    fd = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{V}/{n}_fit.wav"]))
    start = cur + 0.12
    sg = json.load(open(f"{V}/{n}.json")); ch, st, en = [], [], []
    for s in (sg if isinstance(sg, list) else [sg]):
        ch += s["characters"]; st += s["character_start_times_seconds"]; en += s["character_end_times_seconds"]
    words, w = [], None
    for c, s_, e_ in zip(ch, st, en):
        if c == " ":
            if w: words.append(w); w = None
        else:
            if w is None: w = [c, s_, e_]
            else: w[0] += c; w[2] = e_
    if w: words.append(w)
    ws = [dict(w=q[0], a=round(start + max(0, q[1] - a_s) / tp, 3), b=round(start + max(0, q[2] - a_s) / tp, 3)) for q in words]
    sents, c2 = [], []
    for q in ws:
        c2.append(q)
        if re.search(r"[.!?…]$", q["w"]): sents.append(c2); c2 = []
    if c2: sents.append(c2)
    out.append(dict(beat=b, start=round(start, 3), end=round(start + fd, 3), words=ws, sents=[dict(a=s[0]["a"], b=s[-1]["b"], words=s) for s in sents]))
    end = cur + max(fd + 0.12 + 0.12, MIN.get(b, 0))
    seg[NAMES[b]] = [round(cur, 3), round(end, 3)]; print(n, f"{fd:.2f}s", seg[NAMES[b]]); cur = end
seg["cta"][1] += 0.4; end = seg["cta"][1]; seg["end"] = [end, round(end + 3.0, 3)]
TL = dict(END=round(end + 3.0, 3), seg=seg, flash=[seg["n4"][0] + 0.1])
json.dump(out, open(H + "/build/words.json", "w"), ensure_ascii=False, indent=1); json.dump(TL, open(H + "/build/timeline.json", "w"), indent=1)
print("END", TL["END"])
