"""Word-level transcript for caption timing.
usage: python3 transcribe.py <in.mp4> <out.json> [model]   (default model: small)
Needs `pip install faster-whisper` and network access to huggingface.co for the model.
Output: [{"w": "word", "t": start_sec, "e": end_sec}, ...]
"""
import json, sys
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
name = sys.argv[3] if len(sys.argv) > 3 else "small"
m = WhisperModel(name, device="cpu", compute_type="int8")
segs, info = m.transcribe(src, beam_size=3, word_timestamps=True, vad_filter=True)
words = []
for s in segs:
    for w in s.words:
        words.append({"w": w.word.strip(), "t": round(w.start, 2), "e": round(w.end, 2)})
json.dump(words, open(out, "w"), ensure_ascii=False, indent=0)
print(f"{len(words)} words, language={info.language}")
