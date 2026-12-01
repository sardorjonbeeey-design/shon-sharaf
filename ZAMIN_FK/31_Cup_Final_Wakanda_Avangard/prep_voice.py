"""Poyo narration (voice/NN.mp3 + NN.json char timestamps) -> sequential timeline.
Writes voice/NN_fit.wav, build/words.json (per beat/sentence/word times) and build/timeline.json (segment bounds, flashes, CTA rows).
python3 prep_voice.py [tempo]"""
import json, subprocess, numpy as np, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); V = H + "/voice"; os.makedirs(H + "/build", exist_ok=True)
TEMPO = float(sys.argv[1]) if len(sys.argv) > 1 else 1.1
GAP = {1: 0.10, 15: 0.30}          # gap after beat n (default 0.16)
def pcm(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", "48000", "-"]), np.int16).astype(float) / 32768
out, t = [], 0.25
for i in range(16):
    n = f"{i+1:02d}"; x = pcm(f"{V}/{n}.mp3"); loud = np.where(np.abs(x) > .02)[0]
    a, b = max(0, loud[0] - 400), min(len(x), loud[-1] + 2000); dur = (b - a) / 48000; a_s = a / 48000
    af = f"atrim={a_s:.3f}:{a_s+dur:.3f},asetpts=PTS-STARTPTS,atempo={TEMPO:.3f},aresample=48000"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{V}/{n}.mp3", "-af", af, "-ac", "1", f"{V}/{n}_fit.wav"], check=True)
    fd = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{V}/{n}_fit.wav"]))
    seg = json.load(open(f"{V}/{n}.json")); ch, st, en = [], [], []
    for s in (seg if isinstance(seg, list) else [seg]):
        ch += s["characters"]; st += s["character_start_times_seconds"]; en += s["character_end_times_seconds"]
    words, cur = [], None
    for c, s_, e_ in zip(ch, st, en):
        if c == " ":
            if cur: words.append(cur); cur = None
        else:
            if cur is None: cur = [c, s_, e_]
            else: cur[0] += c; cur[2] = e_
    if cur: words.append(cur)
    ws = [dict(w=w, a=round(t + max(0, s_ - a_s) / TEMPO, 3), b=round(t + max(0, e_ - a_s) / TEMPO, 3)) for w, s_, e_ in words]
    sents, cur = [], []
    for w in ws:
        cur.append(w)
        if re.search(r"[.!?]$", w["w"]): sents.append(cur); cur = []
    if cur: sents.append(cur)
    out.append(dict(beat=i + 1, start=round(t, 3), end=round(t + fd, 3), words=ws, sents=[dict(a=s[0]["a"], b=s[-1]["b"], words=s) for s in sents]))
    print(n, f"{fd:.2f}s  {t:.2f}-{t+fd:.2f}  sentences {len(sents)}")
    t += fd + GAP.get(i + 1, 0.16)
json.dump(out, open(H + "/build/words.json", "w"), ensure_ascii=False, indent=1)
# ---- timeline: every visual segment follows its voice line
B = {x["beat"]: x for x in out}; s = lambda n: B[n]["start"] - 0.10
v11 = B[11]["sents"]
seg = {}
def put(name, a, b): seg[name] = [round(a, 3), round(b, 3)]
put("intro", 0, s(2)); put("hook", s(2), s(3)); put("lu1", s(3), s(4)); put("lu2", s(4), s(5)); put("kz", s(5), s(6))
put("g42", s(6), s(7)); put("g45", s(7), s(8)); put("g53", s(8), s(9)); put("g86", s(9), s(10)); put("full", s(10), s(11))
put("pa", s(11), v11[2]["a"] - 0.50); put("pb", v11[2]["a"] - 0.50, v11[3]["a"] - 0.05); put("pc", v11[3]["a"] - 0.05, s(12))
put("pile", s(12), s(13)); put("res", s(13), s(14)); put("mom", s(14), s(15)); put("cnt", s(15), s(16))
put("cta", s(16), B[16]["end"] + 0.7); end = seg["cta"][1]; put("end", end, end + 2.3)
TL = dict(END=round(end + 2.3, 3), seg=seg,
          flash=[round(seg[k][0] + 0.55, 3) for k in ("g42", "g45", "g53", "g86")] + [round(seg["pb"][0] + 0.35, 3)])
json.dump(TL, open(H + "/build/timeline.json", "w"), indent=1)
print("END", TL["END"]); print(json.dumps(seg))
