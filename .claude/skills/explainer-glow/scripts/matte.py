"""Cut the person out of a time range -> transparent VP9 webm, for the text-behind-head effect.

usage: python3 matte.py <prepped.mp4> <from_sec> <to_sec> <out.webm>

Needs: pip install ai-edge-litert numpy pillow
Model: MediaPipe selfie segmenter (Apache-2.0), shipped next to this script; downloaded if missing.
(The mediapipe Python package itself segfaults in headless containers without GL, so the
.tflite is run directly through LiteRT.)
"""
import os, subprocess, sys, urllib.request
import numpy as np
from PIL import Image, ImageFilter
from ai_edge_litert.interpreter import Interpreter

src, t0, t1, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
W, H = 1080, 1920
model = os.path.join(os.path.dirname(os.path.abspath(__file__)), "selfie_segmenter.tflite")
if not os.path.exists(model):
    urllib.request.urlretrieve(
        "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite", model)

it = Interpreter(model_path=model, num_threads=os.cpu_count())
it.allocate_tensors()
inp, outp = it.get_input_details()[0]["index"], it.get_output_details()[0]["index"]
S = 256
PAD = (H - W) // 2  # letterbox the 9:16 frame into a square so the body is not squashed

def mask_of(rgb: np.ndarray) -> np.ndarray:
    sq = Image.new("RGB", (H, H))
    sq.paste(Image.fromarray(rgb), (PAD, 0))
    x = np.asarray(sq.resize((S, S), Image.BILINEAR), np.float32)[None] / 255.0
    it.set_tensor(inp, x)
    it.invoke()
    m = it.get_tensor(outp)[0, :, :, 0]
    big = Image.fromarray((m * 255).astype(np.uint8)).resize((H, H), Image.BICUBIC).crop((PAD, 0, PAD + W, H))
    big = big.filter(ImageFilter.GaussianBlur(2))
    return np.asarray(big, np.float32) / 255.0

rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", src,
                       "-vf", f"scale={W}:{H},fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30",
                       "-i", "-", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "6M", "-auto-alt-ref", "0", out],
                      stdin=subprocess.PIPE)
prev, n = None, 0
while True:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    rgb = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    a = np.clip((mask_of(rgb) - 0.3) / 0.4, 0, 1)  # harden the edge a little
    if prev is not None:
        a = 0.65 * a + 0.35 * prev  # temporal smoothing kills edge flicker
    prev = a
    wr.stdin.write(np.dstack([rgb, (a * 255).astype(np.uint8)]).tobytes())
    n += 1
wr.stdin.close()
wr.wait()
print(f"wrote {out} ({n} frames)")
