"""SO10XAI reel cover (1080x1920): green top, cream wave, hero logo chip, serif kicker, 2 big lines, sub line, logo row.
usage: python3 cover.py out.jpg --hero assets/google.png --kicker "Google just dropped" --big "5 FREE" "AI TOOLS" --sub "that replace paid apps" --logos a.png b.png c.png
"""
import argparse, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("--hero", required=True); ap.add_argument("--kicker", required=True)
ap.add_argument("--big", nargs=2, required=True); ap.add_argument("--sub", required=True); ap.add_argument("--logos", nargs="+", required=True)
a = ap.parse_args()
W, H, SS = 1080, 1920, 2
green, cream = (30, 77, 43), (253, 220, 183)
big = Image.new("RGB", (W * SS, H * SS), green); dd = ImageDraw.Draw(big)
pts = [(x, (1300 + 70 * math.sin(x / SS / W * math.pi * 1.2 + 0.6)) * SS) for x in range(0, W * SS + 1, 8)]
dd.polygon(pts + [(W * SS, H * SS), (0, H * SS)], fill=cream)
im = big.resize((W, H), Image.LANCZOS).convert("RGBA"); d = ImageDraw.Draw(im)
fi = ImageFont.truetype(os.path.join(HERE, "..", "fonts", "InstrumentSerif-Italic.ttf"), 120)
INTER = "/usr/share/fonts/opentype/inter/"
fb_path = INTER + "InterDisplay-ExtraBold.otf"
fm = ImageFont.truetype(INTER + "InterDisplay-Bold.otf", 70)
def fit(t, size):
    f = ImageFont.truetype(fb_path, size)
    while f.getlength(t) > W - 100 and size > 80: size -= 6; f = ImageFont.truetype(fb_path, size)
    return f
def ct(y, t, f, c):
    d.text(((W - f.getlength(t)) / 2, y), t, font=f, fill=c)
g = Image.open(a.hero).convert("RGBA"); g.thumbnail((200, 200), Image.LANCZOS)
chip = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); ImageDraw.Draw(chip).ellipse((0, 0, 299, 299), fill=(255, 255, 255, 255))
chip.alpha_composite(g, ((300 - g.width) // 2, (300 - g.height) // 2)); im.alpha_composite(chip, ((W - 300) // 2, 180))
fk = fi
while fk.getlength(a.kicker) > W - 80: fk = ImageFont.truetype(fi.path, fk.size - 8)
ct(530, a.kicker, fk, cream)
ct(690, a.big[0], fit(a.big[0], 180), (255, 255, 255))
ct(890, a.big[1], fit(a.big[1], 180), (255, 255, 255))
ct(1140, a.sub, fm, cream)
n = len(a.logos)
for i, l in enumerate(a.logos):
    s = 150; P = 30; c = Image.new("RGBA", (s + 40 + 2 * P, s + 40 + 2 * P), (0, 0, 0, 0)); ImageDraw.Draw(c).ellipse((P, P, P + s + 39, P + s + 39), fill=(255, 255, 255, 255))
    lg = Image.open(l).convert("RGBA"); lg.thumbnail((int(s * 0.72), int(s * 0.72)), Image.LANCZOS)
    c.alpha_composite(lg, ((c.width - lg.width) // 2, (c.height - lg.height) // 2))
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); sh.putalpha(c.getchannel("A").point(lambda v: int(v * 0.22))); sh = sh.filter(ImageFilter.GaussianBlur(12))
    x = int(W / 2 + (i - (n - 1) / 2) * 200 - c.width / 2); im.alpha_composite(sh, (x, 1510)); im.alpha_composite(c, (x, 1500))
ct(1780, "@so10xai", fm, green)
im.convert("RGB").save(a.out, quality=93)
