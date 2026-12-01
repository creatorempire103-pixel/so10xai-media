"""Word-level transcript for caption timing.
usage: python3 transcribe.py <in.mp4> <out.json> [model] [language]   (default model: small)
[model] is a faster-whisper name (needs huggingface.co) or a local CTranslate2 model folder.
Needs `pip install faster-whisper`.
Output: [{"w": "word", "t": start_sec, "e": end_sec}, ...]
"""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
name = sys.argv[3] if len(sys.argv) > 3 else "small"
lang = sys.argv[4] if len(sys.argv) > 4 else None  # e.g. en, hi; auto-detect if omitted
m = WhisperModel(name, device="cpu", compute_type="int8")
# Decode with ffmpeg (avoids PyAV version breakage): 16 kHz mono float32
pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.float32)
segs, info = m.transcribe(audio, beam_size=5, word_timestamps=True, vad_filter=True, language=lang)
words = []
for s in segs:
    for w in s.words:
        words.append({"w": w.word.strip(), "t": round(w.start, 2), "e": round(w.end, 2)})
json.dump(words, open(out, "w"), ensure_ascii=False, indent=0)
print(f"{len(words)} words, language={info.language}")
