"""usage: align_script.py script.txt logits.npy media out.json  -> words(text,t0,t1,line,punct,conf) + segs(silencedetect)"""
import numpy as np, json, re, sys, subprocess
scr, lgp, media, out = sys.argv[1:5]
V = json.load(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'vocab.json')))
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",media],capture_output=True,text=True).stdout)
lg = np.load(lgp).astype(np.float64); m = lg.max(1, keepdims=True); lp = lg - m - np.log(np.exp(lg - m).sum(1, keepdims=True))
FR = dur / len(lp)
words = []
for li, line in enumerate(open(scr).read().strip().split("\n")):
    for raw in line.split():
        p = 2 if raw.rstrip('"').endswith(('.', '!', '?')) else (1 if raw.rstrip('"').endswith((',', ':', ';')) else 0)
        words.append(dict(text=raw.strip(',.!?:;"'), line=li, punct=p))
toks = []; wid = []
for i, w in enumerate(words):
    sp = re.sub(r"[^A-Z' ]", " ", w["text"].upper().replace("’", "'").replace("-", " "))
    for part in sp.split():
        if toks: toks.append(V['|']); wid.append(-1)
        for ch in part: toks.append(V[ch]); wid.append(i)
ext = [0]
for t in toks: ext += [t, 0]
ext = np.array(ext); E = len(ext); T = len(lp); NEG = -1e18
dp = np.full((T, E), NEG); bp = np.zeros((T, E), np.int8)
dp[0, 0] = lp[0, 0]; dp[0, 1] = lp[0, ext[1]]
allow2 = np.zeros(E, bool); allow2[2:] = (ext[2:] != 0) & (ext[2:] != ext[:-2])
for t in range(1, T):
    prev = dp[t - 1]; c1 = np.concatenate([[NEG], prev[:-1]]); c2 = np.where(allow2, np.concatenate([[NEG, NEG], prev[:-2]]), NEG)
    st = np.stack([prev, c1, c2]); k = st.argmax(0); dp[t] = st.max(0) + lp[t, ext]; bp[t] = k
s = E - 1 if dp[-1, E - 1] > dp[-1, E - 2] else E - 2; path = [0] * T
for t in range(T - 1, -1, -1): path[t] = s; s -= int(bp[t, s])
res = {}
for t, s in enumerate(path):
    if s % 2 == 1:
        w = wid[(s - 1) // 2]
        if w >= 0: r = res.setdefault(w, [t, t, []]); r[1] = t; r[2].append(lp[t, ext[s]])
for i, w in enumerate(words):
    r = res[i]; w["t0"] = round(r[0] * FR, 3); w["t1"] = round((r[1] + 1) * FR, 3); w["conf"] = round(float(np.mean(r[2])), 2)
# speech segments from silencedetect
log = subprocess.run(["ffmpeg", "-i", media, "-af", "silencedetect=noise=-38dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]; se = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
segs = []; cur = 0.0
for a, b in zip(ss, se + [dur]):
    if a > cur + 0.02: segs.append([round(cur, 3), round(a, 3)])
    cur = b
if cur < dur - 0.05: segs.append([round(cur, 3), round(dur, 3)])
json.dump(dict(words=words, segs=segs, dur=dur), open(out, "w"), indent=0)
low = [w for w in words if w["conf"] < -0.8]
print("words", len(words), "segs", len(segs), "low-conf:", [(w["text"], w["t0"], w["conf"]) for w in low])
