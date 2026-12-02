"""voice/NN.mp3(+json) -> voice/NN_fit.wav, build/words.json, build/timeline.json.  python3 prep_voice.py [tempo]
Beats: 1 hook, 2 draw intro, 3 pairs 1-4, 4 pairs 5-8, 5 teaser, 6 CTA."""
import json, subprocess, numpy as np, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); V = H + "/voice"; os.makedirs(H + "/build", exist_ok=True)
TEMPO = float(sys.argv[1]) if len(sys.argv) > 1 else 1.12
MIN = {1: 3.0, 2: 3.0, 5: 4.0}
NAMES = {1: "h", 2: "d0", 3: "p1", 4: "p2", 5: "tz", 6: "cta"}
def pcm(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", "48000", "-"]), np.int16).astype(float) / 32768
out, seg, cur = [], {}, 0.0
for b in range(1, 7):
    n = f"{b:02d}"; x = pcm(f"{V}/{n}.mp3"); loud = np.where(np.abs(x) > .02)[0]
    a, e = max(0, loud[0] - 400), min(len(x), loud[-1] + 2000); dur = (e - a) / 48000; a_s = a / 48000
    af = f"atrim={a_s:.3f}:{a_s+dur:.3f},asetpts=PTS-STARTPTS,atempo={TEMPO:.3f},aresample=48000"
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
    ws = [dict(w=q[0], a=round(start + max(0, q[1] - a_s) / TEMPO, 3), b=round(start + max(0, q[2] - a_s) / TEMPO, 3)) for q in words]
    sents, c2 = [], []
    for q in ws:
        c2.append(q)
        if re.search(r"[.!?…]$", q["w"]): sents.append(c2); c2 = []
    if c2: sents.append(c2)
    out.append(dict(beat=b, start=round(start, 3), end=round(start + fd, 3), words=ws, sents=[dict(a=s[0]["a"], b=s[-1]["b"], words=s) for s in sents]))
    end = cur + max(fd + 0.24, MIN.get(b, 0)); seg[NAMES[b]] = [round(cur, 3), round(end, 3)]; print(n, f"{fd:.2f}s", seg[NAMES[b]]); cur = end
seg["cta"][1] += 0.4; end = seg["cta"][1]; seg["end"] = [end, round(end + 3.0, 3)]
TL = dict(END=round(end + 3.0, 3), seg=seg)
json.dump(out, open(H + "/build/words.json", "w"), ensure_ascii=False, indent=1); json.dump(TL, open(H + "/build/timeline.json", "w"), indent=1); print("END", TL["END"])
