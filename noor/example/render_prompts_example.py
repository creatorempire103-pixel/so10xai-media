#!/usr/bin/env python3
# Noor "PROMPTS" reel - clone of the motionix "white kinetic + real UI" editing style.
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
DUR = 17.6
OUT = sys.argv[1] if len(sys.argv) > 1 else "video_noaudio.mp4"
ONLY = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
A = "/home/claude/noor_prompts/assets/"

F_MED = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
F_BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
F_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
F_LIGHT = "/usr/share/fonts/opentype/inter/InterDisplay-Regular.otf"
F_GOOG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

DARK = (24, 26, 44)
BLUE = (110, 150, 240)
CYAN = (56, 189, 248)
WHITE_BG = (255, 255, 255)
LAV_BG = (240, 241, 248)


def clip(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def eo(x):  # ease out cubic
    x = clip(x)
    return 1 - (1 - x) ** 3


def eio(x):
    x = clip(x)
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def mix(c1, c2, k):
    return tuple(int(round(a + (b - a) * k)) for a, b in zip(c1, c2))


# ---------- text cache ----------
_fc, _tc = {}, {}


def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


def text_rgba(txt, size, color, path=F_MED):
    k = (txt, size, color, path)
    if k not in _tc:
        f = font(path, size)
        x0, y0, x1, y1 = f.getbbox(txt)
        pad = 40
        im = Image.new("RGBA", (x1 - x0 + 2 * pad, int(size * 1.4) + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((pad - x0, pad), txt, font=f, fill=color + (255,))
        _tc[k] = np.array(im)
    return _tc[k]


def text_w(txt, size, path=F_MED):
    return font(path, size).getlength(txt)


def blit(fr, rgba, cx, cy, op=1.0, blur=0.0):
    """alpha-blend rgba (numpy HxWx4 RGB) centered at cx,cy onto fr (RGB uint8)."""
    if op <= 0.003:
        return
    img = rgba
    if blur > 0.4:
        k = int(blur * 3) * 2 + 1
        img = cv2.GaussianBlur(img, (k, k), blur)
    h, w = img.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xs, ys = max(0, x0), max(0, y0)
    xe, ye = min(W, x0 + w), min(H, y0 + h)
    if xe <= xs or ye <= ys:
        return
    sub = img[ys - y0:ye - y0, xs - x0:xe - x0]
    a = sub[:, :, 3:4].astype(np.float32) * (op / 255.0)
    roi = fr[ys:ye, xs:xe].astype(np.float32)
    fr[ys:ye, xs:xe] = (roi * (1 - a) + sub[:, :, :3].astype(np.float32) * a).astype(np.uint8)


def word(fr, txt, size, cx, cy, t, ta, path=F_MED, c_from=BLUE, c_to=DARK, rise=26, maxblur=9):
    p = (t - ta) / 0.30
    if p <= 0:
        return
    e = eo(p)
    k = eo((t - ta - 0.06) / 0.38)
    d = text_rgba(txt, size, c_to, path)
    if k < 0.999:
        b = text_rgba(txt, size, c_from, path)
        img = (b.astype(np.float32) * (1 - k) + d.astype(np.float32) * k).astype(np.uint8)
    else:
        img = d
    blit(fr, img, cx, cy + (1 - e) * rise, op=e, blur=(1 - e) * maxblur)


def line(fr, words, t, size, cy, path=F_MED, follow=True, gap=None):
    """words: list of (text, t_appear). Lays out a single line; camera follows revealed span."""
    sp = gap if gap is not None else size * 0.30
    ws = [text_w(w, size, path) for w, _ in words]
    xs, x = [], 0
    for w in ws:
        xs.append(x + w / 2)
        x += w + sp
    total = x - sp
    centers = []
    for i in range(len(words)):
        left = xs[0] - ws[0] / 2
        right = xs[i] + ws[i] / 2
        # keep the newest word fully on screen (right edge ~130 px from the frame edge)
        centers.append(max((left + right) / 2, right - (W / 2 - 160)))
    if follow:
        c = centers[0]
        for i in range(1, len(words)):
            c += (centers[i] - centers[i - 1]) * eio((t - words[i][1] + 0.04) / 0.28)
    else:
        c = total / 2
    off = W / 2 - c
    for (w, ta), xc in zip(words, xs):
        word(fr, w, size, xc + off, cy, t, ta, path)


def zoom_frame(fr, s, bg, blur=0.0, cx=W / 2, cy=H / 2, dx=0, dy=0):
    if abs(s - 1) > 1e-3 or dx or dy:
        M = np.float32([[s, 0, cx - s * cx + dx], [0, s, cy - s * cy + dy]])
        fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=bg)
    if blur > 0.4:
        small = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        k = int(blur / 4 * 3) * 2 + 1
        small = cv2.GaussianBlur(small, (k, k), blur / 4)
        fr = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    return fr


def new(bg):
    f = np.empty((H, W, 3), np.uint8)
    f[:] = bg
    return f


# ---------- static assets ----------
def rr(draw, box, r, **kw):
    draw.rounded_rectangle(box, r, **kw)


def ss_render(w, h, fn, s=2):
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im), s, im)
    return np.array(im.resize((w, h), Image.LANCZOS))


def make_clock():
    def fn(d, s, im):
        # app-icon style rounded square with blue gradient + white clock
        g = Image.new("RGBA", im.size)
        gd = ImageDraw.Draw(g)
        for y in range(im.size[1]):
            k = y / im.size[1]
            gd.line([(0, y), (im.size[0], y)], fill=mix((120, 200, 255), (70, 110, 245), k) + (255,))
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], 34 * s, fill=255)
        im.paste(g, (0, 0), m)
        c = 70 * s
        d.ellipse([c - 46 * s, c - 46 * s, c + 46 * s, c + 46 * s], fill=(255, 255, 255, 255))
        d.line([c, c, c, c - 30 * s], fill=(60, 90, 220, 255), width=7 * s)
        d.line([c, c, c + 22 * s, c + 12 * s], fill=(60, 90, 220, 255), width=7 * s)
        d.ellipse([c - 7 * s, c - 7 * s, c + 7 * s, c + 7 * s], fill=(255, 90, 90, 255))
    return ss_render(140, 140, fn)


def shadowed(card, blur=28, alpha=60, off=14):
    h, w = card.shape[:2]
    pad = blur * 3
    out = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.uint8)
    sh = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8)
    sh[pad + off:pad + off + h, pad:pad + w] = (card[:, :, 3].astype(np.float32) * alpha / 255).astype(np.uint8)
    sh = cv2.GaussianBlur(sh, (0, 0), blur)
    out[:, :, :3] = (90, 100, 150)
    out[:, :, 3] = sh
    a = card[:, :, 3:4].astype(np.float32) / 255
    reg = out[pad:pad + h, pad:pad + w].astype(np.float32)
    reg[:, :, :3] = reg[:, :, :3] * (1 - a) + card[:, :, :3] * a
    reg[:, :, 3] = np.maximum(reg[:, :, 3], card[:, :, 3])
    out[pad:pad + h, pad:pad + w] = reg.astype(np.uint8)
    return out


ROWS = [("Cinematic Video", "240 prompts"), ("Portraits", "180 prompts"), ("Product Ads", "150 prompts"),
        ("Anime Style", "120 prompts"), ("Thumbnails", "90 prompts"), ("Logos", "60 prompts")]
CW, CH = 660, 760
ROW_Y0, ROW_H = 190, 88


def folder_icon(d, x, y, s, col=(90, 150, 245)):
    d.rounded_rectangle([x, y + 6 * s, x + 44 * s, y + 36 * s], 6 * s, fill=col + (255,))
    d.rounded_rectangle([x, y, x + 20 * s, y + 12 * s], 4 * s, fill=col + (255,))


def make_pack_card(sel=-1, hide=-1):
    def fn(d, s, im):
        rr(d, [0, 0, CW * s - 1, CH * s - 1], 44 * s, fill=(255, 255, 255, 255))
        d.text((48 * s, 58 * s), "Noor Prompts", font=font(F_BOLD, 50 * s), fill=(185, 190, 205, 255))
        cx, cy = (CW - 80) * s, 86 * s
        d.ellipse([cx - 20 * s, cy - 20 * s, cx + 16 * s, cy + 16 * s], outline=(70, 75, 95, 255), width=5 * s)
        d.line([cx + 12 * s, cy + 12 * s, cx + 30 * s, cy + 30 * s], fill=(70, 75, 95, 255), width=6 * s)
        for i, (nm, ct) in enumerate(ROWS):
            y = (ROW_Y0 + i * ROW_H) * s
            if i == hide:
                continue
            if i == sel:
                rr(d, [28 * s, y - 8 * s, (CW - 28) * s, y + 64 * s], 14 * s, fill=(95, 145, 245, 255))
                fc, cc, ic = (255, 255, 255), (225, 235, 255), (255, 255, 255)
            else:
                fc, cc, ic = (40, 44, 62), (160, 166, 185), (90, 150, 245)
            folder_icon(d, 50 * s, y + 6 * s, s, ic)
            d.text((116 * s, y + 4 * s), nm, font=font(F_MED, 36 * s), fill=fc + (255,))
            tw = font(F_MED, 28 * s).getlength(ct)
            d.text(((CW - 52) * s - tw, y + 10 * s), ct, font=font(F_MED, 28 * s), fill=cc + (255,))
    return shadowed(ss_render(CW, CH, fn))


def make_chip():
    nm, ct = ROWS[0]
    w, h = 560, 76

    def fn(d, s, im):
        rr(d, [0, 0, w * s - 1, h * s - 1], 14 * s, fill=(255, 255, 255, 255))
        folder_icon(d, 22 * s, 18 * s, s)
        d.text((86 * s, 16 * s), nm, font=font(F_MED, 34 * s), fill=(40, 44, 62, 255))
        tw = font(F_MED, 26 * s).getlength(ct)
        d.text(((w - 24) * s - tw, 22 * s), ct, font=font(F_MED, 26 * s), fill=(160, 166, 185, 255))
    return shadowed(ss_render(w, h, fn), blur=18, alpha=70, off=10)


MW, MH = 600, 760


def make_meme():
    def fn(d, s, im):
        rr(d, [0, 0, MW * s - 1, MH * s - 1], 48 * s, fill=(214, 238, 251, 255))
        f1 = font(F_LIGHT, 230 * s)
        tw = f1.getlength("basic")
        d.text(((MW * s - tw) / 2, 150 * s), "basic", font=f1, fill=(120, 196, 242, 255))
        # strike
        d.line([60 * s, 300 * s, (MW - 60) * s, 270 * s], fill=(255, 110, 120, 255), width=12 * s)
        f2 = font(F_XB, 170 * s)
        tw = f2.getlength("viral")
        d.text(((MW * s - tw) / 2, 330 * s), "viral", font=f2, fill=(12, 14, 26, 255))
    return shadowed(ss_render(MW, MH, fn))


def make_blue_card():
    w, h = CW, CH

    def fn(d, s, im):
        g = Image.new("RGBA", im.size)
        gd = ImageDraw.Draw(g)
        for y in range(im.size[1]):
            k = y / im.size[1]
            gd.line([(0, y), (im.size[0], y)], fill=mix((140, 175, 250), (235, 240, 252), k) + (255,))
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], 44 * s, fill=255)
        im.paste(g, (0, 0), m)
    return shadowed(ss_render(w, h, fn))


def make_cursor(pressed=False):
    def fn(d, s, im):
        pts = [(0, 0), (0, 44), (11, 34), (19, 52), (27, 48), (19, 31), (34, 31)]
        pts = [((x + 6) * s, (y + 4) * s) for x, y in pts]
        d.polygon(pts, fill=(255, 255, 255, 255))
        inner = [(0, 0), (0, 44), (11, 34), (19, 52), (27, 48), (19, 31), (34, 31)]
        cx, cy = 14, 22
        inner = [((cx + (x - cx) * 0.78 + 6) * s, (cy + (y - cy) * 0.78 + 4) * s) for x, y in inner]
        d.polygon(inner, fill=(15, 15, 20, 255))
    c = ss_render(48, 62, fn, s=4)
    return shadowed(c, blur=4, alpha=90, off=3)


CLOCK = make_clock()
BLUECARD = make_blue_card()
CARD0 = make_pack_card()
CARD1 = make_pack_card(sel=0)
CARD2 = make_pack_card(sel=0, hide=0)
CHIP = make_chip()
MEME = make_meme()
CURSOR = make_cursor()

G = np.array(Image.open(A + "google_empty.png").convert("RGB"))
G[360:432, 138:160] = 255  # remove the caret from the screenshot
G_TEXT_X, G_TEXT_Y = 150, 395
GF = font(F_GOOG, 44)


def google_layer(nchars, caret_on):
    q = "prompts that actually work"[:nchars]
    im = Image.fromarray(G.copy())
    d = ImageDraw.Draw(im)
    d.text((G_TEXT_X, G_TEXT_Y), q, font=GF, fill=(32, 33, 36), anchor="lm")
    x = G_TEXT_X + GF.getlength(q) + 3
    if caret_on:
        d.line([x, G_TEXT_Y - 26, x, G_TEXT_Y + 26], fill=(32, 33, 36), width=3)
    a = np.array(im)
    rgba = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
    # soft rounded mask so the screenshot sits as a floating card
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.rectangle(m, (0, 0), (a.shape[1], a.shape[0]), 255, -1)
    rgba[:, :, 3] = m
    return rgba, x


def rot_rgba(img, ang, s=1.0):
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, s)
    cos, sin = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(h * sin + w * cos), int(h * cos + w * sin)
    M[0, 2] += nw / 2 - w / 2
    M[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(img, M, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))


def scale_rgba(img, s):
    if abs(s - 1) < 1e-3:
        return img
    h, w = img.shape[:2]
    return cv2.resize(img, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)


def cursor(fr, x, y, t_click=None, t=0):
    s = 1.0
    if t_click is not None and 0 <= t - t_click < 0.25:
        p = (t - t_click) / 0.25
        s = 1 - 0.18 * math.sin(p * math.pi)
        r = int(20 + 50 * p)
        ov = fr.copy()
        cv2.circle(ov, (int(x), int(y)), r, (110, 150, 240), 4, cv2.LINE_AA)
        cv2.addWeighted(ov, 1 - p, fr, p, 0, fr)
    c = scale_rgba(CURSOR, s)
    h, w = c.shape[:2]
    blit(fr, c, x + w / 2 - 22 * s, y + h / 2 - 22 * s)


# ---------- scenes ----------
def s1(t):  # AI Creators
    fr = new(WHITE_BG)
    line(fr, [("AI", 0.20), ("Creators", 0.48)], t, 92, 880)
    return fr


def s2(t):  # Still Wasting Hours + arc + clock + circle wipe
    fr = new(WHITE_BG)
    ws = [("Still", 1.79), ("Wasting", 1.92), ("Hours", 2.32)]
    size = 92
    line(fr, ws, t, size, 880)
    # arc swoosh under "Wasting"
    if t > 2.0:
        p = eo((t - 2.0) / 0.32)
        fade = 1 - clip((t - 2.55) / 0.2)
        ov = fr.copy()
        cv2.ellipse(ov, (540, 905), (300, 70), 0, 20, 20 + 160 * p, CYAN[::-1][::-1], 7, cv2.LINE_AA)
        cv2.addWeighted(ov, fade, fr, 1 - fade, 0, fr)
    # clock icon pops near "Hours"
    icx, icy = 820, 720
    if t > 2.30:
        p = (t - 2.30) / 0.30
        s = 0.2 + 0.8 * eo(p) + 0.12 * math.sin(clip(p) * math.pi)
        blit(fr, scale_rgba(CLOCK, s), icx, icy, op=eo(p * 2))
    # circle wipe from the icon
    if t > 2.55:
        p = eio((t - 2.55) / 0.32)
        r = int(2300 * p)
        col = mix(CYAN, (205, 236, 252), clip((t - 2.7) / 0.2))
        cv2.circle(fr, (icx, icy), r, col, -1, cv2.LINE_AA)
    return fr


def s3(t):  # real Google search typing
    bgk = clip((t - 2.85) / 0.45)
    bg = mix((205, 236, 252), LAV_BG, bgk)
    fr = new(bg)
    nch = int(clip((t - 3.05) / (4.45 - 3.05)) * 26)
    caret = (int(t * 2.4) % 2 == 0) or nch < 26
    g, caret_x = google_layer(nch, caret)
    pin = eo((t - 2.85) / 0.45)
    ang = (1 - pin) * -7
    S = 1.35
    s = S * (0.6 + 0.4 * pin)
    gw = 1565 * S
    # camera: centred on the logo, then keeps the caret on screen (pans like the reference)
    L_center = W / 2 - 782 * S
    L_follow = clip(760 - caret_x * S, W - gw, 0)
    k = eio((t - 2.95) / 0.35)
    L = L_center * (1 - k) + L_follow * k
    k2 = eio((t - 4.40) / 0.25)
    L = L * (1 - k2) + 0 * k2
    img = rot_rgba(g, ang, s) if pin < 0.999 else scale_rgba(g, S)
    cx = L + gw / 2
    cy = 900 + (1 - pin) * 260
    blit(fr, img, cx, cy, op=pin, blur=(1 - pin) * 10)
    # cursor -> clicks Google's search icon
    if t > 4.15:
        p = eio((t - 4.15) / 0.40)
        ix = L + 85 * S
        iy = cy + (395 - 248) * S
        x = (W + 80) * (1 - p) + ix * p
        y = (1500) * (1 - p) + (iy + 6) * p
        cursor(fr, x, y, 4.60, t)
    return fr


def s3_out(t, fr):
    p = eio((t - 4.82) / 0.22)
    return zoom_frame(fr, 1 - 0.35 * p, LAV_BG, blur=p * 14) if p > 0 else fr


def s4(t):  # Not Anymore
    fr = new(LAV_BG)
    line(fr, [("Not", 5.04), ("Anymore", 5.28)], t, 92, 880)
    p = eio((t - 5.80) / 0.25)
    if p > 0:
        fr = zoom_frame(fr, 1 - 0.45 * p, LAV_BG, blur=p * 10)
    return fr


S5W = [("I've", 6.08), ("Built", 6.32), ("My", 6.56), ("Complete", 6.96), ("Premium", 7.28), ("Prompt", 7.76), ("Pack", 8.08)]


def s5(t):
    fr = new(LAV_BG)
    line(fr, S5W, t, 78, 880)
    # blue card drops in over the line
    if t > 8.28:
        p = eo((t - 8.28) / 0.25)
        fr[:] = (fr.astype(np.float32) * (1 - p) + np.array(LAV_BG, np.float32) * p).astype(np.uint8)
        blit(fr, BLUECARD, 540, 900 - (1 - p) * 700, op=p, blur=(1 - p) * 8)
    return fr


def s6(t):  # pack card -> select -> drag onto meme card -> pixel dissolve
    fr = new(LAV_BG)
    ccx, ccy = 540, 900
    # card slide-out to the left after the drag starts
    out = eio((t - 9.45) / 0.45)
    cx = ccx - out * 900
    if t < 8.95:
        p = eo((t - 8.53) / 0.40)
        card = CARD0
        blit(fr, card, cx, ccy)
        if p < 1:
            blit(fr, BLUECARD, cx, ccy, op=1 - p)
    else:
        card = CARD1 if t < 9.45 else CARD2
        blit(fr, card, cx, ccy)
    # meme card enters from the right
    mcx = 540 + (1 - eo((t - 9.45) / 0.50)) * 950
    if t > 9.45:
        bounce = 0
        if t > 9.95:
            q = (t - 9.95) / 0.35
            bounce = 0.04 * math.sin(clip(q) * math.pi)
        drift = 1 + 0.03 * clip((t - 10.0) / 1.0)
        blit(fr, scale_rgba(MEME, drift - bounce), mcx, ccy + 20)
    # cursor + dragged chip
    row_y = ccy - CH / 2 + ROW_Y0 + 28
    if 8.70 < t < 9.45:
        p = eio((t - 8.70) / 0.28)
        x = 900 * (1 - p) + 360 * p
        y = 1500 * (1 - p) + row_y * p
        cursor(fr, x, y, 9.00, t)
    if 9.45 <= t < 10.05:
        p = eio((t - 9.45) / 0.50)
        x = 360 * (1 - p) + 540 * p
        y = row_y * (1 - p) + 1180 * p
        sc = 1.06 - 0.06 * eo((t - 9.95) / 0.1)
        blit(fr, scale_rgba(CHIP, sc), x - 50, y)
        cursor(fr, x - 220, y - 10)
    if t >= 10.05:
        y = 1180 + math.sin((t - 10.05) * 3) * 4
        blit(fr, CHIP, 490, y)
    # pixel dissolve of the whole card stack
    if t > 10.85:
        p = clip((t - 10.85) / 0.45)
        x0, y0, x1, y1 = 120, 420, 960, 1360
        roi = fr[y0:y1, x0:x1]
        b = int(4 + p * 60)
        small = cv2.resize(roi, ((x1 - x0) // b, (y1 - y0) // b), interpolation=cv2.INTER_AREA)
        pix = cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)
        tint = np.array((150, 185, 250), np.float32)
        pix = pix.astype(np.float32) * (1 - 0.5 * p) + tint * 0.5 * p
        bgf = np.array(LAV_BG, np.float32)
        pix = pix * (1 - eo((p - 0.4) / 0.6)) + bgf * eo((p - 0.4) / 0.6)
        fr[y0:y1, x0:x1] = pix.astype(np.uint8)
    return fr


def single(fr, txt, t, ta, tout, size=104, path=F_MED):
    if t < ta - 0.01:
        return fr
    word(fr, txt, size, 540, 900, t, ta, c_from=(170, 175, 190), rise=0, maxblur=12)
    if tout and t > tout:
        p = eio((t - tout) / 0.30)
        fr = zoom_frame(fr, 1 - 0.7 * p, WHITE_BG)
    return fr


def dashed(fr, t, t0):
    p = (t - t0) / 0.32
    if 0 < p < 1:
        x = int(-40 + eio(p) * (W + 80))
        for y in range(560, 1260, 34):
            cv2.line(fr, (x, y), (x, y + 18), (110, 150, 240), 5, cv2.LINE_AA)


def s7(t):  # Cinematic / Realistic / Viral
    fr = new(WHITE_BG)
    if t < 12.36:
        fr = single(fr, "Cinematic", t, 11.52, 12.10)
    elif t < 13.40:
        fr = single(fr, "Realistic", t, 12.48, 13.10)
    else:
        fr = single(fr, "Viral", t, 13.52, 14.05, size=120, path=F_BOLD)
    dashed(fr, t, 12.22)
    dashed(fr, t, 13.26)
    return fr


def s8(t):
    fr = new(WHITE_BG)
    line(fr, [("Want", 14.36), ("This", 14.56), ("Prompt", 14.72), ("Pack", 14.96)], t, 80, 900, follow=False)
    p = eio((t - 15.45) / 0.28)
    if p > 0:
        fr = zoom_frame(fr, 1 - 0.75 * p, WHITE_BG)
    return fr


def s9(t):
    fr = new(WHITE_BG)
    size = 96
    w1 = text_w("Comment", size)
    w2 = text_w('"PROMPTS"', size, F_BOLD)
    sp = size * 0.3
    tot = w1 + sp + w2
    pop = 1.0
    x1 = 540 - tot / 2 + w1 / 2
    x2 = 540 + tot / 2 - w2 / 2
    word(fr, "Comment", size, x1, 900, t, 15.72)
    word(fr, '"PROMPTS"', size, x2, 900, t, 16.10, path=F_BOLD, c_from=(170, 200, 255), c_to=(70, 110, 235))
    if t > 16.10:
        q = (t - 16.10) / 0.35
        if q < 1:
            pop = 1 + 0.06 * math.sin(q * math.pi)
            fr = zoom_frame(fr, pop, WHITE_BG)
    if t > 16.55:
        word(fr, "@thenoor.ai", 40, 540, 1010, t, 16.55, c_from=(200, 200, 210), c_to=(150, 155, 170), rise=10)
    return fr


def scene(t):
    if t < 1.75:
        fr = s1(t)
        p = eio((t - 1.55) / 0.2)
        if p > 0:
            fr = zoom_frame(fr, 1, WHITE_BG, blur=p * 10, dy=-140 * p)
            fr = (fr.astype(np.float32) * (1 - p) + np.array(WHITE_BG, np.float32) * p).astype(np.uint8)
        return fr
    if t < 2.85:
        return s2(t)
    if t < 5.05:
        return s3_out(t, s3(t))
    if t < 6.05:
        return s4(t)
    if t < 8.53:
        return s5(t)
    if t < 11.35:
        return s6(t)
    if t < 14.33:
        return s7(t)
    if t < 15.72:
        return s8(t)
    return s9(t)


if ONLY:
    for t in ONLY:
        cv2.imwrite(f"still_{t:05.2f}.jpg", cv2.cvtColor(scene(t), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    sys.exit()

n = int(DUR * FPS)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                      "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", OUT],
                     stdin=subprocess.PIPE)
for i in range(n):
    p.stdin.write(scene(i / FPS).tobytes())
p.stdin.close()
p.wait()
print("done", n)
