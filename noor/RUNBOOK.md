# @thenoor.ai daily reel — RUNBOOK

Goal: every day one faceless English reel on Instagram @thenoor.ai ("Noor | AI Tools & Prompts"), live at about 10:00 AM IST.
Topic source: the reference creator @learn.withmeai (Mohammad Hashim, Hindi AI tutorials). We take the IDEA of his most viral unused reel,
verify it, and rebuild it in English, in Noor's own words and Sonu's "Soft UI Freebie" editing style. Never his footage, face, thumbnails, music or sentences.
@thenoor.ai is a separate brand: never mention @so10xai, so10xai.com or Sonu on screen, in captions or in replies.

Work in /home/claude/noor_daily/<YYYY-MM-DD>/ . Talk to Sonu only in Hindi. Script, caption, on-screen text, replies: English.

## 0. Guards
- If LOG.md already has a line with today's IST date, or @thenoor.ai already has a post published today (IST) — STOP, post nothing.
- Instagram connector (Composio "Instagram", account "thenoor.ai"). If it needs sign-in, still build the reel, put files in /mnt/user-data/outputs,
  send Sonu the mp4 + cover with one Hindi line: Instagram connector ko dobara sign-in chahiye, reel tayyar hai. Then stop.

## 1. Pick today's reference
- Monid: provider `sft`, endpoint `/free/instagram/reels`, body {"handle":"learn.withmeai","limit":12} (free). Fetch 2 pages (use nextCursor).
- Drop reels whose URL is already in LOG.md, and reels that are ads for his own editing service.
- Pick the one with the highest views (tie-break: comments). Prefer reels about AI tools / Claude skills / free tools / prompts / creator workflows.
- Transcript: Monid provider `anyapi`, endpoint `/instagram.reel_transcript`, body {"url": <reel url>, "wordTimestamps": false} (≈$0.002).
  Read his caption too. This is only to understand the idea and the list of tools.

## 2. Verify (mandatory)
- Web-search every tool/skill/feature he names. Keep only things that exist today and are free or have a free plan. Get the real official link
  (website or GitHub repo). If a claim is wrong or exaggerated, fix or drop it. If fewer than 2 items survive, pick the next reel.
- These verified links are the freebie that the comment reply delivers.

## 3. Script (English, Noor's voice)
- Load Skill `anthropic-skills:soft-ui-freebie-reel` and follow its script shape and look. Allowed length 15–35 s (lists of tools can be up to ~35 s).
- Shape: 2-word call-out → pain line → "Not anymore." → what I found (N tools / one skill) → each item as one short line (what it does) →
  three-adjective benefit line (optional) → "Want the links? Comment KEYWORD."
- KEYWORD: one English word in CAPS, not used before in LOG.md, not PROMPTS.
- Never copy his sentences; write fresh lines. Never use his name.

## 4. Voice (ElevenLabs)
- Elodie — voice_id WwCnx4CdUkpmrh5ic6qJ, model eleven_v4, generations_count 1. NEVER retry, never a second take, never the voice switcher.
- First account_get_usage + estimate_only. If credits are short: make nothing, send Sonu one Hindi line, stop.
- Tags: `[excited]` at start, `[fast]` after the first sentence. Write the keyword in lowercase in the voice text ("Comment voice.").
- Read word timestamps with creative_get_flow_run_status (one call after ~10 s; status, not polling loops) and download the mp3.

## 5. Visuals (Soft UI Freebie style)
- Start from example/render_prompts_example.py and example/mix_prompts_example.py (the PROMPTS reel). Copy, then change words, timings
  (from the voice word timestamps), cards and keyword. Asset google_empty.png = real Google homepage screenshot (caret already handled in code).
- Everything that shows a real tool must be REAL: capture the tool's real website / GitHub page with the cloud browser
  (mcp__remote-browser__ tools, browser_take_screenshot with region/scale) and show it inside rounded cards; real official logos only.
  Never draw a fake UI of a real product. Our own brand cards (pack list, typographic card) are fine.
- No real people's photos or video.
- Check stills first, then render once, then check a 4 fps contact sheet: every spoken word must be on screen and readable, newest word never off-screen.

## 6. Music + SFX
- Background music: "Raya (Slowed)" — Monid provider `scrapecreators`, endpoint `/instagram/audio-reels`, queryParams {"audio_id":"4371909079725721"};
  download output.data.download_link, take reels[0].clips_metadata.music_info.music_asset_info.progressive_download_url, start at 5.766 s.
  Never commit the song to git.
- Mix exactly like mix_prompts_example.py: music 21 LU under the voice, gentle −3 dB duck, fades; SFX from vidIQ vidiq_sound_effect_search
  (includeAudioUrls true) with the ids listed in the skill. Final loudnorm −14 target, check per-0.5 s voice vs music (music 15–20 dB under speech).

## 7. Cover + caption
- Cover 1080x1920 like example/cover_example.jpg (hook question + real screenshot card + `Comment "KEYWORD"` pill + @thenoor.ai).
- Caption (Sonu's rule): write like a real person typing on a phone — lowercase, casual, 2–4 short lines, one or two small natural mistakes
  (like "ill", "alot", a missing apostrophe), NO hashtags, does NOT reveal tool names or links, ends with a clear ask to comment the keyword.

## 8. Post at 10:00 IST
- Video URL: vidiq_video_upload with localFile (exact byte size from `wc -c`), run the printed command, finalize until status "ready".
- Cover URL: commit the cover as noor/tmp/<date>_cover.jpg, push, use https://raw.githubusercontent.com/creatorempire103-pixel/so10xai-media/<commit>/noor/tmp/<date>_cover.jpg (check it returns 200).
- Wait until 10:00 IST (sleep in ≤9-minute foreground chunks), then instagram_post_ig_user_media: account "thenoor.ai", media_type REELS,
  video_url, cover_url, caption, share_to_feed true → instagram_post_ig_user_media_publish with creation_id. Post ONCE.
  If publish errors, check instagram_get_ig_user_media for a post today before any second try. Max 2 attempts total.
- After posting: git rm the cover, commit, push.

## 9. Log + report
- Append to LOG.md: date | reference URL | topic | KEYWORD | media id | the exact reply text (2 variants) with the verified links. Push.
  The hourly comment-reply task reads this file, so the reply text must be complete.
- Send Sonu (SendUserFile) the mp4 and cover + a Hindi summary of max 6 lines: reference reel used, topic, keyword, media id, cover (haan/nahi), ElevenLabs credits left.
