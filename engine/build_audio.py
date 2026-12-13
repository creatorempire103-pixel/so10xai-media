#!/usr/bin/env python3
"""Synthesize the SFX track (and optionally a music bed) for a gray-kinetic-explainer spec.

    python3 build_audio.py spec.json --words words.json --sfx sfx.wav [--music music.wav]

Every sound is generated procedurally with numpy (no downloaded assets), placed
from the spec's events, so it always lines up with the picture.
"""
import json, argparse, math, sys, os
import numpy as np

SR = 48000
rng = np.random.default_rng(3)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_reel import prepare  # noqa: E402  (fills caption/list word times exactly like the renderer)


def env(n, a, d, curve=4.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) * curve / max(d, 1e-4))
    return e


def lp(x, cutoff):
    # one-pole low-pass, cutoff may be array
    c = np.broadcast_to(np.asarray(cutoff, float), x.shape)
    a = np.exp(-2 * np.pi * c / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y


def hp(x, cutoff):
    return x - lp(x, cutoff)


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1; return x / m * peak


# ---------------------------------------------------------------- sound design (matched to reference spectra)
def boom(dur=1.1):
    """Sub impact: 55->38 Hz sine drop + short click; the frame-0 hit and beat-drop hit."""
    n = int(dur * SR); t = np.arange(n) / SR
    f = 38 + 30 * np.exp(-t * 9)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.004, dur, 3.2)
    click = hp(rng.standard_normal(n), 1500) * env(n, 0.001, 0.02, 6) * 0.35
    return norm(np.tanh(1.6 * s) + click, 0.95)


def whoosh(dur=0.55, peak_at=0.7):
    """Airy band-noise sweep (150 Hz-2 kHz) with a sub tail; peak lands on the cut."""
    n = int(dur * SR); t = np.arange(n) / SR; p = t / dur
    shape = np.where(p < peak_at, (p / peak_at) ** 2.2, np.exp(-(p - peak_at) * 9))
    noise = rng.standard_normal(n)
    cut = 250 + 1800 * shape
    w = lp(lp(noise, cut), cut) - lp(lp(noise, cut * 0.2), cut * 0.2)   # 12 dB/oct band, 150 Hz-2 kHz
    sub = np.sin(2 * np.pi * np.cumsum(70 - 25 * p) / SR) * np.clip((p - peak_at) * 8, 0, 1) * np.exp(-np.maximum(0, p - peak_at) * 6)
    return norm(w * shape + 0.6 * sub, 0.8)


def riser(dur=1.0):
    """Rising tonal sweep (harmonics climbing ~2->10 kHz) that resolves into the reveal."""
    n = int(dur * SR); t = np.arange(n) / SR; p = t / dur
    f = 300 * (2 ** (p * 3.2))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(ph * k) / k for k in (1, 2, 3, 5))
    noise = lp(hp(rng.standard_normal(n), 3000), 9000) * 0.18
    return norm((s + noise) * p ** 2.5 * (1 - np.clip((p - .96) / .04, 0, 1)), 0.6)


def tick(f0=6500):
    """Tiny UI tick (5-9 kHz click), the soft sound on words / elements in the hook."""
    n = int(0.03 * SR)
    s = np.sin(2 * np.pi * f0 * np.arange(n) / SR) * env(n, 0.0008, 0.012, 5)
    return norm(s + hp(rng.standard_normal(n), 4000) * env(n, 0.0005, 0.006, 6) * 0.6, 0.5)


def pop():
    """Soft bubble pop for icon / card pop-ins (pitch-drop sine + click)."""
    n = int(0.09 * SR); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 30) + 380
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.07, 5)
    tk = np.zeros(n); c = tick(5200); tk[: len(c)] = c[:n]
    return norm(s + tk * 0.4, 0.6)


def key_click(seed):
    r = np.random.default_rng(seed); n = int(0.035 * SR)
    s = hp(r.standard_normal(n), 2000 + r.uniform(0, 1500)) * env(n, 0.0004, 0.01, 6)
    thump = np.sin(2 * np.pi * r.uniform(180, 260) * np.arange(n) / SR) * env(n, 0.001, 0.015, 6) * 0.5
    return norm(s + thump, r.uniform(0.35, 0.5))


def glass(dur=1.2):
    """Glass crack/shatter: sharp crack + scattered bright shards."""
    n = int(dur * SR); out = np.zeros(n)
    crack = hp(rng.standard_normal(int(0.06 * SR)), 2500) * env(int(0.06 * SR), 0.0005, 0.04, 5)
    out[: len(crack)] += crack * 1.2
    for _ in range(70):
        st = int(rng.uniform(0.01, 0.8) ** 1.6 * SR); m = int(0.04 * SR)
        f = rng.uniform(3500, 11000)
        g = np.sin(2 * np.pi * f * np.arange(m) / SR) * env(m, 0.0003, 0.03, 6) * rng.uniform(0.1, 0.45)
        out[st: st + m] += g[: len(out[st: st + m])]
    return norm(out, 0.7)


def ding(dur=1.6, f=1320):
    """Clean bell/ding on the comment keyword."""
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for a, m, d in ((1, 1, 2.2), (.4, 2.76, 4), (.2, 5.4, 7)))
    return norm(s * env(n, 0.002, dur, 1.0), 0.5)


def static(dur=1.6):
    """Bright noise texture (5-14 kHz) for 'blurry / old / glitchy' beats."""
    n = int(dur * SR); s = hp(rng.standard_normal(n), 5000)
    gate = (rng.random(n // 400 + 1) > 0.35).repeat(400)[:n]
    return norm(s * gate * env(n, 0.05, dur, 1.5), 0.25)


# ---------------------------------------------------------------- placement
def place(track, snd, t, gain_db=0.0):
    i = int(round(t * SR))
    if i < 0: snd = snd[-i:]; i = 0
    j = min(len(track), i + len(snd))
    if j > i: track[i:j] += snd[: j - i] * 10 ** (gain_db / 20)


def build_sfx(spec, dur):
    tr = np.zeros(int((dur + 2) * SR))
    W = whoosh(); WS = whoosh(0.35, 0.65)
    place(tr, boom(), 0.0, -3)                                        # hook impact on frame 0
    hook_end = spec.get("music", {}).get("drop", 10.0)
    for k, sc in enumerate(spec["scenes"]):
        st = sc["start"]
        if k > 0 and sc.get("in", "cut") != "none":
            place(tr, W if sc.get("in") in ("slide_up", "blur_flash") else WS, st - 0.55 * 0.7 if sc.get("in") in ("slide_up", "blur_flash") else st - 0.35 * 0.65, -7)
        for el in sc["elements"]:
            ty = el["type"]
            if ty == "caption" and el["_at"][0] < hook_end:            # ticks only while the hook plays
                for a in el["_at"]:
                    place(tr, tick(rng.uniform(5500, 8000)), a, -16)
            elif ty in ("node", "badge"):
                delay = 0.24 if el.get("parent") else 0
                place(tr, pop(), el["start"] + delay, -12)
            elif ty == "card":
                place(tr, pop(), el["start"], -15)
                if el.get("shatter_at") is not None:
                    place(tr, glass(), el["shatter_at"], -8)
            elif ty == "title":
                big = el.get("big_at", el["start"] + 0.45)
                place(tr, riser(1.0), big - 1.0, -14)
                place(tr, tick(5200), big, -12)
            elif ty == "list":
                for it in el["items"]:
                    place(tr, tick(6000), it["at"], -15)
            elif ty == "search":
                ts = el.get("type_at", el["start"] + 0.55); pc = el.get("per_char", 0.07)
                for c in range(len(el["text"])):
                    place(tr, key_click(c), ts + c * pc + rng.uniform(-0.01, 0.01), -10)
            if el.get("sfx"):
                for s in el["sfx"]:
                    fn = {"boom": boom, "whoosh": whoosh, "riser": riser, "tick": tick, "pop": pop, "glass": glass, "ding": ding, "static": static}[s["name"]]
                    place(tr, fn(), s["t"], s.get("gain", -10))
    m = spec.get("music", {})
    if "drop" in m: place(tr, boom(1.3), m["drop"], -4)                # beat-drop hit
    if "cta" in m: place(tr, ding(), m["cta"], -12)
    for s in spec.get("sfx", []):
        fn = {"boom": boom, "whoosh": whoosh, "riser": riser, "tick": tick, "pop": pop, "glass": glass, "ding": ding, "static": static}[s["name"]]
        place(tr, fn(), s["t"], s.get("gain", -10))
    return tr[: int(dur * SR)]


# ---------------------------------------------------------------- optional music bed
def pluck(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + 0.12 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 9)
    return s * env(n, 0.003, dur, 3.5)


def build_music(spec, dur):
    """Soft bell/pluck loop; no drums for the hook, 808+kick+hats from the drop,
    1-beat 808 dropouts at section changes, breakdown, beat back for the CTA."""
    m = spec.get("music", {}); bpm = m.get("bpm", 136); beat = 60 / bpm
    drop = m.get("drop", 10.0); outs = m.get("dropouts", []); bd = m.get("breakdown", [dur * 0.72, dur * 0.86])
    out = np.zeros(int((dur + 2) * SR))
    # A minor-ish pentatonic arpeggio, 4 bars repeating (quarter notes)
    prog = [[440, 523.3, 659.3, 523.3], [392, 523.3, 587.3, 523.3], [349.2, 440, 523.3, 440], [392, 493.9, 587.3, 493.9]]
    bass_notes = [55, 49, 43.65, 49]
    nbeats = int(dur / beat) + 2
    for b in range(nbeats):
        t = b * beat; bar = (b // 4) % 4
        in_bd = bd[0] <= t < bd[1]
        place(out, pluck(prog[bar][b % 4], beat * 1.6) * 0.22, t)
        if b % 2 == 0: place(out, pluck(prog[bar][(b + 2) % 4] * 2, beat * 0.8) * 0.07, t + beat / 2)
        if t < drop or in_bd:
            if in_bd and b % 4 == 0:   # breakdown: soft pad
                n = int(beat * 4 * SR); tt = np.arange(n) / SR
                pad = sum(np.sin(2 * np.pi * f / 2 * tt) for f in prog[bar][:3]) * np.sin(np.pi * tt / (beat * 4)) * 0.05
                place(out, pad, t)
            continue
        if any(o <= t < o + beat for o in outs):
            continue
        if b % 4 in (0,) or (b % 8 == 6):       # kick + 808
            n = int(beat * 1.8 * SR); tt = np.arange(n) / SR
            f = bass_notes[bar] + 60 * np.exp(-tt * 40)
            s808 = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.003, beat * 1.8, 2.2)
            place(out, s808 * 0.42, t)
        for h in range(2):                       # 8th-note hats
            n = int(0.04 * SR)
            hh = hp(rng.standard_normal(n), 7000) * env(n, 0.0005, 0.03, 6) * (0.05 if h else 0.035)
            place(out, hh, t + h * beat / 2)
        if b % 4 == 2:                           # soft clap/snare
            n = int(0.15 * SR)
            place(out, hp(rng.standard_normal(n), 1200) * env(n, 0.001, 0.12, 5) * 0.12, t)
    return norm(out[: int(dur * SR)], 0.8)


def write_wav(path, x):
    import wave
    x = np.clip(x, -1, 1); d = (x * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--words")
    ap.add_argument("--sfx", required=True); ap.add_argument("--music")
    a = ap.parse_args()
    spec = json.load(open(a.spec)); spec["_path"] = a.spec
    words = json.load(open(a.words)) if a.words else None
    prepare(spec, words)
    dur = spec["scenes"][-1]["end"]
    write_wav(a.sfx, build_sfx(spec, dur)); print("sfx ->", a.sfx)
    if a.music:
        write_wav(a.music, build_music(spec, dur)); print("music ->", a.music)


if __name__ == "__main__":
    main()
