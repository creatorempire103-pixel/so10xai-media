---
name: explainer-glow
description: Edit a raw 9:16 talking-head or AI-avatar clip in the "Explainer Glow" style — word-by-word heavy caps hook, text behind the speaker's head, frosted glass keyword chips, white question card with blue glow, pixel-dissolve blue card, lower-third tips, typed end card — rendered with Remotion. Use for explainer reels, tutorial shorts, avatar videos, and before/after demos of this style.
---

# Explainer Glow

A fast, clean explainer look: the speaker talks, and every key idea is *built on screen*
while they say it. Measured from a 55-second reference; the numbers below are not guesses.

## The one rule that carries the style

**Every on-screen word lands on the frame it is spoken.** Words never appear as a block:
they arrive dim and blurred and resolve to solid in 6 frames (200 ms), timed to the word
timestamp. If captions are early or late by more than 2 frames, the style is dead.

## What the template can and cannot do — tell the user up front

| Layer | Share of reference | Source |
|---|---|---|
| Talking head (A-roll) | ~50% | user's raw clip |
| Screen/phone B-roll cutaways | ~35% | **user must supply** (screen recordings or AI-generated clips) |
| Full-screen cards | ~15% | template |
| Captions + chips over everything | 100% | template |

With only a talking-head clip the result is ~65% of the reference look. Ask for B-roll.

## Pipeline

All paths are relative to this skill folder. Work in a copy of `template/`.

```bash
cp -r template ~/eg && cd ~/eg && npm i
```

Remotion needs Chrome. If `npx remotion browser ensure` is blocked, pass any local
headless Chrome: `--browser-executable=/path/to/chrome-headless-shell`.
`--concurrency` must not exceed the core count.

### 1. Prep the raw clip

```bash
bash ../scripts/prep.sh raw_in.mp4 public/raw.mp4 [start] [duration]
```
Crops/scales to 1080x1920, 30 fps, light contrast/sharpen, loudness -14 LUFS.
B-roll goes through the same script (`public/broll1.mp4`, …).

### 2. Word timestamps

```bash
python3 ../scripts/transcribe.py public/raw.mp4 words.json small
```
faster-whisper, word-level. `[model]` can be a name (needs huggingface.co) or a local
CTranslate2 folder; 4th arg forces the language (`en`, `hi`). Indian-English TTS often
auto-detects as `hi` — force `en` if the words come back as English.

Whisper scrambles word order and collapses timestamps on long passes. Fix: split at pauses
(`ffmpeg -af silencedetect=noise=-35dB:d=0.18`), transcribe each chunk alone, compare the
passes, and time words inside each chunk proportionally to their length from the chunk's
silence-end. For TTS/avatar voices this is accurate to ~2 frames. Product names come out
wrong most often — list every uncertain one to the user before rendering the final.

### 3. Plan the edit — write `src/edit.json`

Times are seconds on the raw clip. Pick per line of transcript:

| The line is | Use |
|---|---|
| The first 2–4 seconds (hook) | `hook` — 2 lines, keyword line in accent colour; cut A-roll every ~1 s if you have angles |
| The one big claim / buzzword | `behindHead` — huge condensed word behind the head (needs a matte, step 4). Max once per video |
| A list of 2–4 things ("titles, categories, prices") | `chips` — caps heading + one glass chip per item on its spoken word |
| A question or "what you…" statement | `questionCard` (full screen): small lead-in words + bold blue key phrase |
| Two-part contrast ("who it's for / why it's worth it") | `blueCard` (full screen, pixel-dissolve entry) |
| A numbered how-to step, said over B-roll | `lowerThird` |
| A single noun worth pinning | `label` (blue square chip, beside the body, never on the face) |
| Connective speech | `subtitle` (small) — put the single stressed word in `big` |
| A short call to action | `glowWord` |
| Last 2–3 s | `endCard` — typed title + URL |

Pacing from the reference: a visual change every **~3.9 s on average**, never more than
6 s on plain A-roll. Order that works: A-roll+hook → card → B-roll → A-roll+chips → B-roll+lower third → … → end card.
Full-screen cards and B-roll hide the face but the raw audio keeps playing underneath.

Never put words on screen that the speaker did not say. Shorten, don't paraphrase.

**Framing:** overlays sit for a face in the upper ~40% (reference). If the face is lower,
set `yShift` (px) so every caption/chip stays below the chin — a HeyGen desk avatar with
the chin at y≈1060 needs `yShift: 300`. `behindHead.y` must overlap the top of the hair
(hair-top y − ~130) or the "behind the head" effect is lost. Hook `size` (default 92)
drops to 72–80 for lines over ~14 characters. Yellow on a warm/orange wall needs the
dark text shadow (built in).

Schema: see `src/types.ts`. Example: `src/edit.json` (exercises every element).

### 4. Text behind the head (only if `behindHead` is used)

```bash
pip install ai-edge-litert numpy pillow
python3 ../scripts/matte.py public/raw.mp4 <from> <to> public/matte1.webm
```
Produces a transparent VP9 cut-out of the person for that range (~10 s CPU per second
of video). The person is drawn over the headline, so the word sits behind the head.
Keep the word to 1–2 words, ≤ 9 characters, or it will not fit at 250 px.

### 5. Render and check

```bash
npx remotion render src/index.ts ExplainerGlow out/after.mp4
```
Before calling it done, pull a still at every event's start + 8 frames and look at each:
caption on the right word, nothing over the face, chips not clipped, matte edge clean.

### 6. Before/after

```bash
cp out/after.mp4 public/after.mp4
npx remotion render src/index.ts BeforeAfter out/before-after.mp4
```
Small "before" card (raw), tall "after" card with accent border, same audio, ≤ 22 s.
Change `styleName`/`start` in `Root.tsx` defaultProps.

## Measured values (1080x1920 canvas)

| Element | Value |
|---|---|
| Word reveal | 6 frames, blur 6→0 px, opacity .35→1, rise 8 px, ease-out cubic |
| Chip / label pop | spring damping 14, stiffness 220, mass .6 (≈3% overshoot) |
| Any exit | 5 frames fade, no overshoot |
| Hook text | Russo One 92 px, line-height .98, centred ~y 1040 |
| Hook colours | white / accent `#F5C832` |
| Behind-head word | Anton 250 px, accent colour + glow, white neon grid |
| Glass chip | 176 px tall, radius 24, white 22%→6% gradient, blur 16, 2 px white 38% border |
| Label chip | `#1C1CF8`, 196 px, radius 22, Urbanist 700 40 px |
| Lower third | white band at y 860, Urbanist 700 46 px, ink `#1F35E0`, 8-frame wipe |
| Question card | bg `#FBFBFC`, "?" 560 px `#DADADF`, key phrase Urbanist 800 82 px + radial glow on active word |
| Blue card | `#1E7BE6`, 60 px pixel cells sweep left→right in 14 frames, white 4 px outlined boxes |
| Brand chip | white pill top-right (top 54, right 36, 68 px tall), bold + regular wordmark |
| Vignette | bottom 38%, to 92% black — only on A-roll |
| B-roll | push-in 1.00→1.07 over the shot; `look: "screen"` = desaturate + scanlines |

Fonts are free OFL stand-ins (Russo One, Anton, Urbanist, Inter) shipped in
`template/public/fonts`. The reference's own fonts are unidentified and are not used.
Each composition must render `<Fonts/>` or text falls back to serif.

## Brand

Set `brand` in `edit.json` (`bold`, `regular`, `show`) and `colors` to override
`accent`, `label`, `card`, `ink`. Keep one accent colour; don't add new ones.

## Don'ts

- Don't use the reference video's footage, logo or wording. Style only.
- Don't stack two overlays on the face at once (chips + label is the maximum).
- Don't use `behindHead` more than once, or `blueCard`/`questionCard` back-to-back.
- Don't render a demo for publishing from someone else's footage — use the user's own clip.
