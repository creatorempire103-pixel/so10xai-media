#!/usr/bin/env python3
"""Render a faceless 'gray kinetic explainer' reel from a JSON spec.

Frames are drawn with Pillow and piped straight into ffmpeg (no other video
framework).  Usage:

    python3 render_reel.py spec.json out_silent.mp4 [--words words.json] [--from 0 --to 10] [--preview]

--preview renders 540x960 for fast checks.  See SKILL.md for the spec format.
"""
import json, math, sys, os, subprocess, argparse, random, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_DIR = "/usr/share/fonts/opentype/inter"
FONTS = {
    "regular": "InterDisplay-Medium.otf",
    "bold": "InterDisplay-Bold.otf",
    "heavy": "InterDisplay-ExtraBold.otf",
    "light": "InterDisplay-Regular.otf",
    "italicbold": "InterDisplay-BoldItalic.otf",
}
_font_cache = {}


def font(kind, size):
    key = (kind, int(size))
    if key not in _font_cache:
        if kind == "italicbold":
            _font_cache[key] = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "InstrumentSerif-Italic.ttf"), max(1, int(size * 1.32)))
            return _font_cache[key]
        path = os.path.join(FONT_DIR, FONTS.get(kind, FONTS["regular"]))
        if not os.path.exists(path):
            path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if kind != "regular" else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        _font_cache[key] = ImageFont.truetype(path, max(1, int(size)))
    return _font_cache[key]


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out_cubic(p):
    p = clamp(p); return 1 - (1 - p) ** 3

def ease_in_out(p):
    p = clamp(p); return 3 * p * p - 2 * p * p * p

def ease_out_back(p, s=1.9):
    p = clamp(p); p -= 1; return 1 + (s + 1) * p ** 3 + s * p ** 2

def hex2rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def lerp(a, b, t):
    return a + (b - a) * t

def lerp_col(c1, c2, t):
    return tuple(int(round(lerp(c1[i], c2[i], t))) for i in range(3))


# ---------------------------------------------------------------- style constants (from reference analysis)
INK = hex2rgb("#111111")        # settled text
GHOST = hex2rgb("#BDBDBD")      # word at the moment it appears
REVEAL = 0.28                   # seconds a word takes to settle
POP = 0.45                      # seconds for overshoot pop-in
EXIT = 0.22                     # seconds for fade-shrink exit


class Ctx:
    def __init__(self, spec, words, preview):
        self.spec = spec
        self.W = spec.get("width", 1080); self.H = spec.get("height", 1920)
        self.k = 0.5 if preview else 1.0
        self.W = int(self.W * self.k); self.H = int(self.H * self.k)
        self.fps = spec.get("fps", 30)
        self.bg = hex2rgb(spec.get("bg", "#F2F2F2"))
        self.words = words
        self.base = os.path.dirname(os.path.abspath(spec["_path"]))
        self.assets = {}
        self.videos = {}

    def px(self, v):          # spec sizes are in 1080-wide pixels
        return v * self.k * (self.W / (1080 * self.k))

    def path(self, p):
        return p if os.path.isabs(p) else os.path.join(self.base, p)

    def image(self, p):
        if p not in self.assets:
            self.assets[p] = Image.open(self.path(p)).convert("RGBA")
        return self.assets[p]

    def video_frame(self, p, t, size):
        key = (p, size)
        if key not in self.videos:
            w, h = size
            cmd = ["ffmpeg", "-v", "error", "-i", self.path(p), "-vf",
                   f"fps={self.fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
                   "-f", "rawvideo", "-pix_fmt", "rgba", "-"]
            raw = subprocess.run(cmd, capture_output=True, check=True).stdout
            n = len(raw) // (w * h * 4)
            self.videos[key] = np.frombuffer(raw, np.uint8)[: n * w * h * 4].reshape(n, h, w, 4)
        arr = self.videos[key]
        i = int(clamp(t * self.fps, 0, len(arr) - 1))
        return Image.fromarray(arr[i], "RGBA")


# ---------------------------------------------------------------- word timing
def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


class WordCursor:
    """Assign caption words to voice-over word timestamps, in order."""
    def __init__(self, words):
        self.words = words or []; self.i = 0

    def find(self, token, not_before):
        tok = norm(token)
        if not tok or not self.words:
            return None
        for j in range(self.i, min(self.i + 25, len(self.words))):
            if self.words[j]["start"] + 0.05 < not_before:
                continue
            wn = norm(self.words[j]["word"])
            if wn == tok or (len(tok) > 3 and (wn.startswith(tok) or tok.startswith(wn))):
                self.i = j + 1
                return self.words[j]["start"]
        return None


def prepare(spec, words):
    """Fill missing word times from words.json (or even spacing)."""
    cur = WordCursor(words)
    for sc in spec["scenes"]:
        for el in sc["elements"]:
            el.setdefault("start", sc["start"])
            if el["type"] in ("caption",):
                toks = parse_caption(el["text"])
                at = el.get("at")
                if not at:
                    at = []; t = el["start"]
                    for tk in toks:
                        found = cur.find(tk["w"], t - 0.3)
                        t = found if found is not None else (at[-1] + 0.22 if at else el["start"])
                        at.append(round(t, 3))
                el["_toks"] = toks; el["_at"] = at
            if el["type"] == "list":
                t = el["start"]
                for it in el["items"]:
                    if "at" not in it:
                        first = parse_caption(it["text"])[0]["w"]
                        found = cur.find(first, t - 0.3)
                        it["at"] = found if found is not None else t
                    t = it["at"] + 0.2
    return spec


def parse_caption(text):
    """'*bold* words [box] _italic_' -> tokens.  *x* = bold keyword, [x] = black box, ^x^ = heavy caps."""
    toks = []
    for m in re.finditer(r"\*([^*]+)\*|\[([^\]]+)\]|\^([^^]+)\^|_([^_]+)_|(\S+)", text):
        if m.group(1):
            for w in m.group(1).split(): toks.append({"w": w, "style": "bold"})
        elif m.group(2):
            toks.append({"w": m.group(2), "style": "box"})
        elif m.group(3):
            for w in m.group(3).split(): toks.append({"w": w, "style": "heavy"})
        elif m.group(4):
            for w in m.group(4).split(): toks.append({"w": w, "style": "italicbold"})
        else:
            toks.append({"w": m.group(5), "style": "regular"})
    return toks


# ---------------------------------------------------------------- drawing helpers
def shadow_layer(size, shape_fn, blur, offset, opacity):
    W, H = size
    sh = Image.new("L", (W, H), 0)
    shape_fn(ImageDraw.Draw(sh))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.putalpha(sh.point(lambda v: int(v * opacity)))
    return layer, offset


def paste_center(canvas, img, cx, cy, alpha=1.0):
    if alpha <= 0.003:
        return
    if alpha < 1:
        a = img.getchannel("A").point(lambda v: int(v * alpha)); img = img.copy(); img.putalpha(a)
    canvas.alpha_composite(img, (int(round(cx - img.width / 2)), int(round(cy - img.height / 2))))


def rounded_card(img, radius, shadow=True):
    """Return card with rounded corners + soft drop shadow (padding included)."""
    w, h = img.size; pad = int(max(w, h) * 0.12)
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("L", out.size, 0)
        ImageDraw.Draw(sh).rounded_rectangle([pad, pad + h * 0.05, pad + w, pad + h + h * 0.05], radius, fill=95)
        sh = sh.filter(ImageFilter.GaussianBlur(max(4, w * 0.045)))
        s = Image.new("RGBA", out.size, (0, 0, 0, 0)); s.putalpha(sh); out.alpha_composite(s)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=255)
    c = img.copy(); c.putalpha(Image.fromarray(np.minimum(np.array(c.getchannel("A")), np.array(mask))))
    out.alpha_composite(c, (pad, pad))
    return out


def circle_chip(icon, d, ctx):
    """White circle chip with soft shadow, icon centred inside (logo nodes)."""
    pad = int(d * 0.45); S = d + 2 * pad
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh = Image.new("L", (S, S), 0)
    ImageDraw.Draw(sh).ellipse([pad, pad + d * 0.08, pad + d, pad + d + d * 0.08], fill=110)
    sh = sh.filter(ImageFilter.GaussianBlur(d * 0.12))
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0)); s.putalpha(sh); out.alpha_composite(s)
    ImageDraw.Draw(out).ellipse([pad, pad, pad + d, pad + d], fill=(255, 255, 255, 255))
    if icon is not None:
        isz = int(d * 0.58)
        ic = icon.copy(); ic.thumbnail((isz, isz), Image.LANCZOS)
        out.alpha_composite(ic, (S // 2 - ic.width // 2, S // 2 - ic.height // 2))
    return out


# ---------------------------------------------------------------- element renderers
def exit_state(el, t):
    end = el.get("end")
    if end is None or t < end:
        return 1.0, 1.0
    p = clamp((t - end) / EXIT)
    return 1 - p, 1 - 0.08 * ease_out_cubic(p)


def draw_caption(cv, el, t, ctx):
    toks, at = el["_toks"], el["_at"]
    if t < at[0]:
        return
    alpha_exit, sc_exit = exit_state(el, t)
    if alpha_exit <= 0:
        return
    size = ctx.px(el.get("size", 58)); maxw = ctx.W * el.get("maxw", 0.80)
    cx = ctx.W * el.get("x", 0.5); top = ctx.H * el.get("y", 0.66)
    # measure every token
    meas = []
    for tk in toks:
        st = tk["style"]; s = size * (1.12 if st in ("bold", "heavy") else 1.0) * el.get("scale_" + st, 1.0)
        if st == "heavy": s = size * el.get("heavy_scale", 1.55)
        f = font("bold" if st == "box" else st, s)
        w = f.getlength(tk["w"]) + (s * 0.45 if st == "box" else 0)
        meas.append((f, s, w))
    space = size * 0.27
    # fixed line breaks computed on the full sentence so words never jump lines
    lines, cur, cw = [], [], 0
    for i, (f, s, w) in enumerate(meas):
        if cur and cw + space + w > maxw:
            lines.append(cur); cur, cw = [], 0
        cur.append(i); cw += (space if len(cur) > 1 else 0) + w
    if cur: lines.append(cur)
    y = top
    for line in lines:
        lh = max(meas[i][1] for i in line) * 1.2
        vis = [i for i in line if t >= at[i]]
        if not vis:
            y += lh; continue
        prog = {i: ease_out_cubic((t - at[i]) / REVEAL) for i in vis}
        total = sum(meas[i][2] * prog[i] for i in vis) + space * sum(prog[i] for i in vis[1:])
        x = cx - total / 2
        for n, i in enumerate(vis):
            f, s, w = meas[i]; p = prog[i]; st = toks[i]["style"]
            if n > 0: x += space * p
            col = lerp_col(GHOST, INK, p)
            dy = (1 - p) * s * 0.28
            img = Image.new("RGBA", (int(w + s), int(s * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
            if st == "box":
                d.rectangle([s * 0.2, s * 0.08, s * 0.2 + w, s * 1.38], fill=(17, 17, 17, 255))
                d.text((s * 0.2 + s * 0.22, s * 0.18), toks[i]["w"], font=f, fill=(255, 255, 255, 255))
            else:
                d.text((s * 0.2, s * 0.2), toks[i]["w"], font=f, fill=col + (255,))
            if p < 0.98:
                img = img.filter(ImageFilter.GaussianBlur(ctx.px(7) * (1 - p)))
            a = (0.35 + 0.65 * p) * alpha_exit
            ox = x - s * 0.2; oy = y - s * 0.2 + dy
            if sc_exit != 1:
                ox = cx + (ox - cx) * sc_exit; oy = top + (oy - top) * sc_exit
            if a < 1:
                img.putalpha(img.getchannel("A").point(lambda v, a=a: int(v * a)))
            cv.alpha_composite(img, (int(ox), int(oy)))
            x += w * p
        y += lh


def pop_scale(t, start):
    return ease_out_back((t - start) / POP) if t >= start else 0.0


def draw_card(cv, el, t, ctx):
    start = el["start"]
    if t < start: return
    a_exit, s_exit = exit_state(el, t)
    if a_exit <= 0: return
    p = ease_out_cubic((t - start) / 0.38)
    wpx = int(ctx.W * el.get("w", 0.80))
    if "src" in el and el["src"].lower().endswith((".mp4", ".mov", ".webm", ".mkv")):
        hpx = int(wpx * el.get("aspect", 0.5625))
        hpx -= hpx % 2; wpx -= wpx % 2
        img = ctx.video_frame(el["src"], t - start + el.get("trim", 0), (wpx, hpx))
    else:
        src = ctx.image(el["src"]); hpx = int(wpx * src.height / src.width)
        img = src.resize((wpx, hpx), Image.LANCZOS)
    # slow continuous push-in while on screen (reference: ~4% over a beat)
    drift = 1 + 0.035 * clamp((t - start) / max(1.0, (el.get("end") or start + 4) - start))
    tilt = el.get("tilt", 0)
    card = rounded_card(img, int(ctx.px(el.get("radius", 26))))
    if tilt: card = card.rotate(tilt, resample=Image.BICUBIC, expand=True)
    shatter = el.get("shatter_at")
    if shatter is not None and t >= shatter:
        card = crack(card, (t - shatter), el.get("seed", 7))
    s = lerp(0.86, 1.0, p) * drift * s_exit
    card = card.resize((max(1, int(card.width * s)), max(1, int(card.height * s))), Image.LANCZOS)
    cy = ctx.H * el.get("y", 0.30) + (1 - p) * ctx.px(40)
    paste_center(cv, card, ctx.W * el.get("x", 0.5), cy, p * a_exit)


def crack(card, dt, seed):
    rnd = random.Random(seed); out = card.copy(); d = ImageDraw.Draw(out)
    w, h = out.size; cx, cy = w * 0.5, h * 0.52
    grow = ease_out_cubic(dt / 0.25); n = 16
    for k in range(n):
        ang = k / n * 2 * math.pi + rnd.uniform(-0.15, 0.15)
        L = max(w, h) * 0.6 * grow; pts = [(cx, cy)]; r = 0
        while r < L:
            r += L / 5; a = ang + rnd.uniform(-0.12, 0.12)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        d.line(pts, fill=(255, 255, 255, 235), width=max(2, int(w * 0.006)))
        d.line([(x + 2, y + 2) for x, y in pts], fill=(120, 120, 120, 160), width=max(1, int(w * 0.003)))
    for ring in (0.18, 0.34):
        if grow > ring * 1.5:
            R = max(w, h) * ring
            d.polygon([(cx + math.cos(i / 9 * 6.283) * R * rnd.uniform(.85, 1.1), cy + math.sin(i / 9 * 6.283) * R * rnd.uniform(.85, 1.1)) for i in range(9)],
                      outline=(255, 255, 255, 210), width=max(1, int(w * 0.004)))
    return out


def node_pos(el, ctx):
    return ctx.W * el["x"], ctx.H * el["y"]


def draw_node(cv, el, t, ctx, by_id, lines_only=False, chips_only=False):
    start = el["start"]
    a_exit, s_exit = exit_state(el, t)
    if a_exit <= 0: return
    x, y = node_pos(el, ctx)
    d = int(ctx.px(el.get("d", 120)))
    par = el.get("parent")
    line_dur = 0.30
    if par:   # connector draws on first, then the chip pops at its end
        px_, py_ = node_pos(by_id[par], ctx)
        lp = ease_out_cubic((t - start) / line_dur) if t >= start else 0
        if lp > 0 and not chips_only:
            ex, ey = lerp(px_, x, lp), lerp(py_, y, lp)
            dr = ImageDraw.Draw(cv)
            if el.get("elbow"):
                mid = (px_, ey) if lp < 1 else (px_, y)
                dr.line([(px_, py_), mid, (ex, ey)], fill=(40, 40, 40, int(255 * a_exit)), width=max(2, int(ctx.px(4))))
            else:
                dr.line([(px_, py_), (ex, ey)], fill=(40, 40, 40, int(255 * a_exit)), width=max(2, int(ctx.px(4))))
        start = start + line_dur * 0.8
    if lines_only or t < start: return
    s = pop_scale(t, start) * s_exit
    if s <= 0.01: return
    icon = ctx.image(el["src"]) if el.get("src") else None
    key = ("chip", el.get("src"), d)
    if key not in ctx.assets:
        if el.get("chip", True):
            ctx.assets[key] = circle_chip(icon, d, ctx)
        else:   # raw logo with the same soft floor shadow
            ic = icon.resize((d, int(d * icon.height / icon.width)), Image.LANCZOS); pad = int(d * 0.3)
            out = Image.new("RGBA", (ic.width + 2 * pad, ic.height + 2 * pad), (0, 0, 0, 0))
            sh = Image.new("L", out.size, 0); sh.paste(ic.getchannel("A").point(lambda v: int(v * 0.35)), (pad, pad + int(d * 0.06)))
            s_ = Image.new("RGBA", out.size, (0, 0, 0, 0)); s_.putalpha(sh.filter(ImageFilter.GaussianBlur(d * 0.06)))
            out.alpha_composite(s_); out.alpha_composite(ic, (pad, pad)); ctx.assets[key] = out
    chip = ctx.assets[key]
    chip = chip.resize((max(1, int(chip.width * s)), max(1, int(chip.height * s))), Image.LANCZOS)
    paste_center(cv, chip, x, y, clamp((t - start) / 0.12) * a_exit)


def draw_title(cv, el, t, ctx):
    """'Number 01' small line + big tool name with tracking-collapse reveal."""
    start = el["start"]
    if t < start: return
    a_exit, _ = exit_state(el, t)
    if a_exit <= 0: return
    cx = ctx.W / 2; y = ctx.H * el.get("y", 0.10)
    small = el.get("small"); big = el.get("big")
    if small:
        f = font("light", ctx.px(el.get("small_size", 58))); p = ease_out_cubic((t - start) / REVEAL)
        w = f.getlength(small)
        img = Image.new("RGBA", (int(w + 40), int(ctx.px(90))), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((20, 5), small, font=f, fill=lerp_col(GHOST, (34, 34, 34), p) + (255,))
        paste_center(cv, img, cx, y + (1 - p) * ctx.px(14), (0.3 + 0.7 * p) * a_exit)
    if big:
        bs = el.get("big_at", start + 0.45)
        if t < bs: return
        p = ease_out_cubic((t - bs) / 0.55)
        f = font("bold", ctx.px(el.get("big_size", 112)))
        track = lerp(ctx.px(el.get("big_size", 112)) * 0.55, 0, p)   # letter spacing collapses
        widths = [f.getlength(ch) for ch in big]
        total = sum(widths) + track * (len(big) - 1)
        img = Image.new("RGBA", (int(total + 60), int(ctx.px(180))), (0, 0, 0, 0)); dr = ImageDraw.Draw(img)
        xx = 30
        for ch, w in zip(big, widths):
            dr.text((xx, 10), ch, font=f, fill=lerp_col(GHOST, INK, p) + (255,)); xx += w + track
        if p < 0.95: img = img.filter(ImageFilter.GaussianBlur(ctx.px(5) * (1 - p)))
        paste_center(cv, img, cx, y + ctx.px(el.get("gap", 100)), (0.25 + 0.75 * p) * a_exit)


def draw_list(cv, el, t, ctx):
    a_exit, s_exit = exit_state(el, t)
    if a_exit <= 0: return
    size = ctx.px(el.get("size", 52)); y = ctx.H * el.get("y", 0.62)
    gap = size * el.get("spacing", 1.55)
    items = el["items"]
    # block is left-aligned, centred as a whole on its widest row
    rows = []
    for it in items:
        toks = parse_caption(it["text"]); rows.append(toks)
    maxw = 0
    for toks in rows:
        w = sum(font(tk["style"] if tk["style"] != "box" else "bold", size).getlength(tk["w"]) for tk in toks) + size * 0.27 * (len(toks) - 1)
        maxw = max(maxw, w + size * 1.25)
    x0 = ctx.W * el.get("x", 0.5) - maxw / 2
    for k, (it, toks) in enumerate(zip(items, rows)):
        at = it["at"]
        if t < at: continue
        p = ease_out_cubic((t - at) / REVEAL)
        yy = y + k * gap + (1 - p) * size * 0.3
        col = lerp_col(GHOST, INK, p)
        dr = ImageDraw.Draw(cv)
        icon = it.get("icon", el.get("icon", "spark"))
        icx, icy, r = x0 + size * 0.35, yy + size * 0.62, size * 0.32
        a = int(255 * (0.35 + 0.65 * p) * a_exit)
        if icon == "spark":
            pts = [(icx, icy - r), (icx + r * .25, icy - r * .25), (icx + r, icy), (icx + r * .25, icy + r * .25), (icx, icy + r), (icx - r * .25, icy + r * .25), (icx - r, icy), (icx - r * .25, icy - r * .25)]
            dr.polygon(pts, fill=col + (a,))
        elif icon == "x":
            dr.ellipse([icx - r, icy - r, icx + r, icy + r], fill=col + (a,))
            q = r * 0.42; lw = max(2, int(size * 0.07))
            dr.line([(icx - q, icy - q), (icx + q, icy + q)], fill=(255, 255, 255, a), width=lw)
            dr.line([(icx - q, icy + q), (icx + q, icy - q)], fill=(255, 255, 255, a), width=lw)
        elif icon == "check":
            dr.ellipse([icx - r, icy - r, icx + r, icy + r], fill=col + (a,))
            lw = max(2, int(size * 0.07))
            dr.line([(icx - r * .45, icy), (icx - r * .1, icy + r * .38), (icx + r * .5, icy - r * .35)], fill=(255, 255, 255, a), width=lw)
        elif icon and os.path.exists(ctx.path(icon)):
            ic = ctx.image(icon).copy(); ic.thumbnail((int(r * 2.2), int(r * 2.2)), Image.LANCZOS)
            paste_center(cv, ic, icx, icy, (0.35 + 0.65 * p) * a_exit)
        xx = x0 + size * 1.25
        for tk in toks:
            st = tk["style"] if tk["style"] != "box" else "bold"
            f = font(st, size)
            dr.text((xx, yy), tk["w"], font=f, fill=col + (a,)); xx += f.getlength(tk["w"]) + size * 0.27


def draw_badge(cv, el, t, ctx):
    """Black pill with optional white logo (e.g. 'GitHub' tag under the hook)."""
    start = el["start"]
    if t < start: return
    a_exit, s_exit = exit_state(el, t)
    s = pop_scale(t, start) * s_exit
    if s <= 0.01 or a_exit <= 0: return
    size = ctx.px(el.get("size", 64)); f = font("bold", size)
    icon = ctx.image(el["icon"]) if el.get("icon") else None
    tw = f.getlength(el["text"]); iw = size * 1.15 if icon else 0
    W, H = int(tw + iw + size * 0.9), int(size * 1.6)
    key = ("badge", el["text"], int(size))
    if key not in ctx.assets:
        img = Image.new("RGBA", (W + 80, H + 80), (0, 0, 0, 0))
        sh = Image.new("L", img.size, 0); ImageDraw.Draw(sh).rounded_rectangle([40, 52, 40 + W, 52 + H], int(size * 0.22), fill=120)
        s_ = Image.new("RGBA", img.size, (0, 0, 0, 0)); s_.putalpha(sh.filter(ImageFilter.GaussianBlur(14))); img.alpha_composite(s_)
        d = ImageDraw.Draw(img); d.rounded_rectangle([40, 40, 40 + W, 40 + H], int(size * 0.22), fill=(28, 28, 28, 255))
        x = 40 + size * 0.45
        if icon:
            ic = icon.copy(); ic.thumbnail((int(size), int(size)), Image.LANCZOS)
            img.alpha_composite(ic, (int(x), int(40 + H / 2 - ic.height / 2))); x += iw
        d.text((x, 40 + H / 2 - size * 0.62), el["text"], font=f, fill=(255, 255, 255, 255))
        ctx.assets[key] = img
    img = ctx.assets[key]
    img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS)
    paste_center(cv, img, ctx.W * el.get("x", 0.5), ctx.H * el.get("y", 0.75), a_exit)


def draw_search(cv, el, t, ctx):
    """White search bar slides in from the right, then types the URL."""
    start = el["start"]
    if t < start: return
    a_exit, _ = exit_state(el, t)
    if a_exit <= 0: return
    p = ease_out_cubic((t - start) / 0.4)
    W, H = int(ctx.W * 1.3), int(ctx.px(150))
    img = Image.new("RGBA", (W + 120, H + 140), (0, 0, 0, 0))
    sh = Image.new("L", img.size, 0); ImageDraw.Draw(sh).rounded_rectangle([60, 90, 60 + W, 90 + H], H // 2, fill=90)
    s_ = Image.new("RGBA", img.size, (0, 0, 0, 0)); s_.putalpha(sh.filter(ImageFilter.GaussianBlur(ctx.px(30)))); img.alpha_composite(s_)
    d = ImageDraw.Draw(img); d.rounded_rectangle([60, 60, 60 + W, 60 + H], H // 2, fill=(255, 255, 255, 255))
    x = 60 + H * 0.45
    if el.get("icon"):
        ic = ctx.image(el["icon"]).copy(); ic.thumbnail((int(H * 0.5), int(H * 0.5)), Image.LANCZOS)
        img.alpha_composite(ic, (int(x), int(60 + H / 2 - ic.height / 2))); x += H * 0.75
    d.line([(x, 60 + H * 0.28), (x, 60 + H * 0.72)], fill=(200, 200, 200, 255), width=2); x += H * 0.3
    ts = el.get("type_at", start + 0.55); n = int(clamp((t - ts) / el.get("per_char", 0.07), 0, len(el["text"])))
    f = font("regular", H * 0.38)
    d.text((x, 60 + H / 2 - H * 0.24), el["text"][:n], font=f, fill=(20, 20, 20, 255))
    if (t * 2) % 1 < 0.5 or n < len(el["text"]):
        cx_ = x + f.getlength(el["text"][:n]) + 4
        d.line([(cx_, 60 + H * 0.3), (cx_, 60 + H * 0.7)], fill=(20, 20, 20, 255), width=2)
    left = lerp(ctx.W * 1.05, ctx.W * el.get("x_left", 0.0) - 60, p)
    cv.alpha_composite(img, (int(left), int(ctx.H * el.get("y", 0.45) - img.height / 2)))


def draw_grid(cv, t, ctx, alpha, cy=0.32):
    """Very faint square grid that fades out radially (reference: visible only around the hero logo)."""
    key = ("grid", cy)
    if key not in ctx.assets:
        g = Image.new("L", (ctx.W, ctx.H), 0); d = ImageDraw.Draw(g); step = int(ctx.px(46))
        for x in range(0, ctx.W, step): d.line([(x, 0), (x, ctx.H)], fill=255, width=1)
        for y in range(0, ctx.H, step): d.line([(0, y), (ctx.W, y)], fill=255, width=1)
        yy, xx = np.ogrid[:ctx.H, :ctx.W]
        r = np.sqrt(((xx - ctx.W / 2) / (ctx.W * 0.55)) ** 2 + ((yy - ctx.H * cy) / (ctx.H * 0.30)) ** 2)
        fade = np.clip(1 - r, 0, 1) ** 1.5
        a = (np.array(g) / 255.0 * fade * 22).astype(np.uint8)
        layer = Image.new("RGBA", (ctx.W, ctx.H), (0, 0, 0, 0)); layer.putalpha(Image.fromarray(a))
        ctx.assets[key] = layer
    cv.alpha_composite(ctx.assets[key])


RENDER = {"caption": draw_caption, "card": draw_card, "title": draw_title, "list": draw_list,
          "badge": draw_badge, "search": draw_search}


# ---------------------------------------------------------------- frame + transitions
def render_scene(sc, t, ctx):
    if sc.get("bgimg"):
        k = ("bgimg", sc["bgimg"])
        if k not in ctx.assets:
            ctx.assets[k] = Image.open(ctx.path(sc["bgimg"])).convert("RGBA").resize((ctx.W, ctx.H), Image.LANCZOS)
        cv = ctx.assets[k].copy()
    else:
        cv = Image.new("RGBA", (ctx.W, ctx.H), ctx.bg + (255,))
    if sc.get("grid"): draw_grid(cv, t, ctx, 1.0, sc.get("grid_y", 0.32))
    by_id = {el["id"]: el for el in sc["elements"] if "id" in el}
    for el in sc["elements"]:          # connectors first so every chip sits on top of the lines
        if el["type"] == "node" and el.get("parent"): draw_node(cv, el, t, ctx, by_id, lines_only=True)
    for el in sc["elements"]:
        if el["type"] == "node": draw_node(cv, el, t, ctx, by_id, chips_only=True)
        elif el["type"] in RENDER: RENDER[el["type"]](cv, el, t, ctx)
    return cv


def vignette(ctx):
    key = "vig"
    if key not in ctx.assets:
        y, x = np.ogrid[:ctx.H, :ctx.W]
        r = np.sqrt(((x - ctx.W / 2) / (ctx.W * 0.7)) ** 2 + ((y - ctx.H / 2) / (ctx.H * 0.6)) ** 2)
        ctx.assets[key] = np.clip(r, 0, 1)[..., None]
    return ctx.assets[key]


def frame(t, ctx):
    scenes = ctx.spec["scenes"]
    sc = next((s for s in scenes if s["start"] <= t < s["end"]), scenes[-1])
    img = render_scene(sc, t, ctx)
    # camera: slow global push-in per scene
    z = 1 + sc.get("push", 0.03) * clamp((t - sc["start"]) / max(0.5, sc["end"] - sc["start"]))
    # transition into this scene
    tr = sc.get("in", "cut"); dt = t - sc["start"]
    if tr == "slide_up" and dt < 0.35:
        prev = scenes[max(0, scenes.index(sc) - 1)]
        p = ease_in_out(dt / 0.35)
        a = render_scene(prev, sc["start"] - 0.001, ctx)
        both = Image.new("RGBA", (ctx.W, ctx.H), ctx.bg + (255,))
        both.alpha_composite(a, (0, int(-p * ctx.H))); both.alpha_composite(img, (0, int((1 - p) * ctx.H)))
        img = both
    if z != 1:
        big = img.resize((int(ctx.W * z), int(ctx.H * z)), Image.BILINEAR)
        l = (big.width - ctx.W) // 2; tp = (big.height - ctx.H) // 2
        img = big.crop((l, tp, l + ctx.W, tp + ctx.H))
    if tr == "blur_flash" and dt < 0.24:
        p = 1 - dt / 0.24
        img = img.filter(ImageFilter.GaussianBlur(ctx.px(28) * p))
        arr = np.array(img).astype(np.float32)
        arr[..., :3] *= (1 - 0.28 * p * vignette(ctx))
        img = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")
    # watermark (always on, light gray, bottom centre)
    wm = ctx.spec.get("watermark")
    if wm:
        d = ImageDraw.Draw(img); f = font("bold", ctx.px(40))
        d.text((ctx.W / 2 - f.getlength(wm) / 2, ctx.H * 0.845), wm, font=f, fill=hex2rgb(ctx.spec.get("watermark_color", "#C4C4C4")) + (255,))
    return img.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("out")
    ap.add_argument("--words"); ap.add_argument("--preview", action="store_true")
    ap.add_argument("--from", dest="t0", type=float, default=0); ap.add_argument("--to", dest="t1", type=float)
    ap.add_argument("--still", type=float, help="render one frame at this time to a PNG")
    a = ap.parse_args()
    spec = json.load(open(a.spec)); spec["_path"] = a.spec
    words = json.load(open(a.words)) if a.words else None
    prepare(spec, words)
    ctx = Ctx(spec, words, a.preview)
    if a.still is not None:
        frame(a.still, ctx).save(a.out); return
    dur = a.t1 if a.t1 is not None else spec["scenes"][-1]["end"]
    n = int(round((dur - a.t0) * ctx.fps))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ctx.W}x{ctx.H}", "-r", str(ctx.fps),
           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", a.out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        t = a.t0 + i / ctx.fps
        pr.stdin.write(frame(t, ctx).tobytes())
        if i % 60 == 0: print(f"\r{t:6.1f}s / {dur:.1f}s", end="", flush=True)
    pr.stdin.close(); pr.wait(); print("\ndone", a.out)


if __name__ == "__main__":
    main()
