# Style 01 — "Explainer Glow" (working name)

Reference: 54.6s vertical explainer (720x1280, 29.97fps), branded third-party ad.
Source was a Pinterest download (Klickpin), not PicsArt. Reference only — no
assets, logo, footage or fonts from it are redistributed.

## What the "style" actually is (honest split)

| Layer | Share of runtime | Templatable? |
|---|---|---|
| Talking-head A-roll (AI avatar) | ~50% | No — user brings it |
| AI-generated B-roll (laptop/phone screen push-ins; garbled UI text = generated) | ~35% | No — user must supply or generate (Veo/Kling) |
| Full-screen motion-graphic cards | ~15% | **Yes** |
| Caption + overlay system on top of everything | 100% | **Yes** |

The template = the overlay system + cards + pacing. A user with only a raw
talking-head clip gets ~65% of the look; the premium feel depends on B-roll.

## Pacing
- Scene cuts at: 2.0, 2.9, 4.1, 8.5, 9.9, 13.8, 19.7, 22.5, 23.9, 29.1, 33.9, 38.6, 44.5, 51.0s
- Average shot ≈ 3.9s; hook section (0–4s) cuts every ~1s.
- Pattern: A-roll → card → B-roll → A-roll (+chips) → B-roll (+lower third) → A-roll … → end card.
- B-roll: slow push-in (~5–8% over shot), some shots desaturated with faint scanlines.

## Persistent elements
- **Brand chip** top-right (≈ x 620, y 40 @720w): white rounded pill (r≈6), logo icon + wordmark
  (first word bold, second regular, dark gray). Present on every frame except end card.
- **Bottom vignette** on A-roll: black linear gradient, bottom ~30%, 0 → ~90% opacity.

## Caption system (5 variants)

1. **Hook caption** (0–4s): 2 lines centred at ~48% height, heavy *wide* geometric caps.
   - Word-by-word reveal: each word enters dim/blurred gray → solid in ~6 frames.
   - Line colours alternate white / yellow `#F5C832`; keyword line goes yellow.
   - Size ≈ 7.5% of frame width per cap height.
2. **Text-behind-subject headline**: huge condensed yellow caps (e.g. "AI-FRIENDLY") at top,
   *behind the person's head* + white neon light-grid lines with warm glow. Needs person matting.
3. **Glow-sweep word**: white caps word, next word appears as a white glow blob that resolves into text.
4. **Speech subtitle (small)**: white, mixed case, ~3.5% width, centred ~50% height, one phrase at a time;
   occasional mixed sizes ("are accurate" small over "AND MATCH" caps).
5. **Lower-third banner** over B-roll: full-width white band (~70px), blue text
   (≈ `#2B3FD6`), numbered tip "1. Describe …", word-by-word reveal, wraps to 2 lines.

## Overlay cards
- **Glass chips**: heading caps ("MAKE SURE") + frosted rounded squares (backdrop blur, 1px white
  stroke @30%, r≈14) popping in one per spoken keyword (Titles → Categories → Prices), scale 0.85→1 with overshoot.
- **Solid label chip**: electric blue `#1C1CF8` rounded square (r≈12), white bold text ("Products"), pop-in on A-roll.

## Full-screen cards
- **White question card**: off-white bg, giant light-gray "?" watermark, small black words typed one-by-one,
  key phrase in bold blue with a soft blue radial glow behind the *active* word.
- **Blue outline card**: bright blue bg (≈ `#1E7BE6`), enters with a **pixel-dissolve** (white squares sweeping
  from left), text inside white-stroke rounded rectangles, glowing white text.
- **End card**: white bg, black semibold sentence typed out ("Explore … Solutions"), URL fades gray → black.

## Typography (free substitutes — originals not identified with certainty, and not redistributable anyway)
| Use | Look | Proposed free font (to verify in side-by-side render) |
|---|---|---|
| Hook / chip headings | heavy, wide, squared caps | Russo One / Rubik Mono One |
| Behind-subject headline | ultra-condensed bold caps | Anton / Bebas Neue |
| Cards, subtitles, lower third | geometric sans, curved-tail "t" | Urbanist / Plus Jakarta Sans (SemiBold–Bold) |
| End card | neutral grotesk | Inter SemiBold |

## Audio
- Voice only for most of the runtime; no clear music bed detected (flat waveform between speech).
- Riser/whoosh into the end card (~51s). Card/chip entrances likely have soft UI pops (not confirmed — low confidence).

## Open items before this becomes a skill
- Raw talking-head clip for the "before" (the reference is already edited; it has no "before").
- Decide target: Claude skill pack vs. one-click web tool.
- Website destination (host, repo).
