"""usage: python3 words_from_align.py align.json words.json  (merges 'so ten x A I' -> 'so10xai')"""
import json, sys
W = json.load(open(sys.argv[1]))['words']; out = []; i = 0
while i < len(W):
    w = W[i]
    if w['text'].lower() == 'so' and i + 4 < len(W) and W[i+1]['text'].lower() == 'ten':
        out.append(dict(word='so10xai', start=w['t0'], end=W[i+4]['t1'])); i += 5; continue
    out.append(dict(word=w['text'], start=w['t0'], end=w['t1'])); i += 1
json.dump(out, open(sys.argv[2], 'w'), indent=0)
print(len(out), 'words; low-confidence:', [(w['text'], round(w['conf'], 1)) for w in W if w['conf'] < -2])
