#!/usr/bin/env python3
# Voice + timed SFX mix for the Noor PROMPTS reel.
import subprocess, numpy as np, random
SR = 48000
DUR = 17.6
D = "/home/claude/noor_prompts/"
random.seed(7)


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def norm(x):
    return x / (np.max(np.abs(x)) + 1e-9)


out = np.zeros(int(DUR * SR) + SR, np.float32)


def put(x, t, g, rate=1.0):
    if rate != 1.0:
        idx = np.arange(0, len(x) - 1, rate)
        x = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
    i = int(t * SR)
    n = min(len(x), len(out) - i)
    out[i:i + n] += x[:n] * g


vo = load(D + "vo.mp3")
put(vo, 0.0, 1.0)

S = {k: norm(load(D + f"sfx/{k}.wav")) for k in [
    "pop-drop-01", "pop-drop-02", "pop-drop-03", "click-soft-01", "click-mouse-release-01", "click-switch-01",
    "whoosh-air-swish-compact-01", "whoosh-short-low-01", "whoosh-short-mid-01", "whoosh-med-low-01",
    "whoosh-long-low-01", "ding-confirmation-01", "ding-confirmation-02", "ding-text-message-chime-01",
    "glitch-power-up-01"]}

ev = [
    # hook
    ("pop-drop-01", 0.18, .22), ("pop-drop-02", 0.46, .22),
    ("whoosh-air-swish-compact-01", 1.55, .25),
    ("click-soft-01", 1.78, .30), ("pop-drop-03", 1.90, .20),
    ("whoosh-air-swish-compact-01", 2.00, .30),           # arc draws
    ("ding-confirmation-01", 2.30, .28),                   # clock icon
    ("whoosh-short-mid-01", 2.55, .40),                    # circle wipe
    ("whoosh-short-low-01", 2.85, .35),                    # google slides in
    ("click-mouse-release-01", 4.60, .55),                 # search click
    ("whoosh-air-swish-compact-01", 4.82, .35),            # zoom out
    ("pop-drop-01", 5.03, .22), ("pop-drop-02", 5.27, .24),
    ("whoosh-air-swish-compact-01", 5.80, .28),
    ("whoosh-med-low-01", 8.12, .45),                      # blue card drops
    ("pop-drop-03", 8.55, .22),                            # card reveals list
    ("click-switch-01", 9.00, .40),                        # select row
    ("whoosh-air-swish-compact-01", 9.45, .35),            # drag
    ("pop-drop-02", 9.95, .32), ("ding-confirmation-02", 10.0, .22),
    ("glitch-power-up-01", 10.85, .30),                    # pixel dissolve
    ("whoosh-short-mid-01", 11.30, .30),
    ("pop-drop-01", 11.50, .20),
    ("whoosh-air-swish-compact-01", 12.20, .30), ("pop-drop-02", 12.46, .20),
    ("whoosh-air-swish-compact-01", 13.24, .30), ("pop-drop-03", 13.50, .22),
    ("whoosh-short-low-01", 14.05, .28),
    ("whoosh-air-swish-compact-01", 15.45, .28),
    ("whoosh-long-low-01", 15.62, .38),
    ("ding-text-message-chime-01", 16.10, .30),            # keyword
]
for k, t, g in ev:
    put(S[k], t, g)

# word ticks for the long line and the CTA line
for t in [6.08, 6.32, 6.56, 6.96, 7.28, 7.76, 8.08, 14.36, 14.56, 14.72, 14.96]:
    put(S["click-soft-01"], t - 0.01, 0.16, rate=random.uniform(0.9, 1.15))

# keyboard typing on the real Google bar: 26 chars between 3.05 and 4.45
for i in range(26):
    t = 3.05 + (4.45 - 3.05) * i / 26 + random.uniform(-0.012, 0.012)
    put(S["click-soft-01"], t, random.uniform(0.18, 0.30), rate=random.uniform(0.8, 1.25))

# background music: "Raya (Slowed)" from Instagram's highlight point, kept low and gently ducked
MUSIC_LU_BELOW_VOICE = 21.0   # music bed sits this many LU under the voice (integrated)
mus = load("/home/claude/raya/raya.m4a")
st = int(5.766 * SR)
mus = mus[st:st + int(DUR * SR)].copy()
hop = int(0.02 * SR)
v = np.pad(vo, (0, max(0, len(mus) - len(vo))))[:len(mus)]
env = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v), hop)])
act = (env > 0.02).astype(np.float32)
sm = np.zeros_like(act)
for i in range(len(act)):
    prev = sm[i - 1] if i else 0
    sm[i] = prev + (act[i] - prev) * (0.35 if act[i] > prev else 0.04)   # smooth, no pumping
duck = 10 ** (-3.0 * sm / 20)                                            # only -3 dB while she speaks
mus = mus * np.repeat(duck, hop)[:len(mus)]
fi = int(0.12 * SR); mus[:fi] *= np.linspace(0, 1, fi)
fo = int(0.8 * SR); mus[-fo:] *= np.linspace(1, 0, fo)


def lufs(x):
    x.astype(np.float32).tofile(D + "tmp.f32")
    r = subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", D + "tmp.f32", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])


lv = lufs(vo)
lm = lufs(mus)
mus *= 10 ** ((lv - MUSIC_LU_BELOW_VOICE - lm) / 20)
print("voice LUFS", lv, "music LUFS after gain", round(lufs(mus), 1))
mus.astype(np.float32).tofile(D + "stem_music.f32")
vo.astype(np.float32).tofile(D + "stem_voice.f32")
out[:len(mus)] += mus

out = out[:int(DUR * SR)]
fade = int(0.25 * SR)
out[-fade:] *= np.linspace(1, 0, fade)
out.astype(np.float32).tofile(D + "mix.f32")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", D + "mix.f32",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "pcm_s16le", D + "mix.wav"], check=True)
print("ok")
