# SO10XAI daily faceless reel — runbook

The engine renders a 4K (2160x3840, 30 fps) faceless explainer reel in the "gray-kinetic" style. Every spoken word appears as it is said. Logos sit in white circle chips joined by lines. Real screenshots and demo clips sit in rounded cards. Each tool gets a "Number 0X" intro. There is a recap scene, a CTA scene ('Comment "KEYWORD"') and a follow card (@so10xai). The soft Google-colour glow background (assets/bg_glow.jpg) is used only on the hook, CTA and follow scenes.

Two finished examples are in `templates/`: `mkspec_tools_example.py` and `mkspec_studio_example.py`, each with its matching script. Copy their structure exactly.

## Hard rules (from Sonu)
- Everything on screen must be REAL: real website or GitHub screenshots, real README images or demo clips, real official logos. Never mock up a UI.
- Never use photos or video of real public figures or celebrities. If a README demo shows a famous person, skip it.
- Script and caption are in English. Any message to Sonu is in Hindi.
- ElevenLabs credits:
  - Always use **generations_count = 1**.
  - Never retry a generation.
  - Never use the voice switcher.
- Never repeat a topic or keyword listed in LOG.md.
- Be accurate. Search the web to check that every tool exists, is live and free (or has a free plan), and that every feature you mention is real. If a tool has shut down, drop it.

## Fixed settings
- Voice: ElevenLabs premade "Liam - Energetic, Social Media Creator".
  - voice_id `TX3LPaxmHKxFdv7VOQHJ`, model `eleven_v4`.
  - Start with the tag `[excited]`, put `[fast]` after the first sentence, and `[confident]` before the recap.
  - Write the brand as "so ten x A I" in the voice script.
- Pace: about 200 wpm. Script length 150–185 words (about 50–58 s).
- Script shape, one block with no blank lines:
  1. Hook claim with the number of tools.
  2. For each tool: "Number one is X." Then what it does and 2–3 concrete features.
  3. Recap line.
  4. "Comment KEYWORD, and I'll send you all five links."
  5. "Make sure you follow so ten x A I, the system only sends it to followers."
- Keyword: one English word in CAPS, not in LOG.md.
- Instagram:
  - Post with the Windsor connector "instagram", account `17841418774945862`, action `create_video_post`.
  - Pass `video_url` and `cover_url` as raw.githubusercontent URLs of this repo, plus `share_to_feed: true`.

## Steps (work in /home/claude/daily/<date>/)
1. **Research.** Use web search to find 4–5 tools that are trending this week and useful for creators or builders: free AI tools, Claude or Claude Code plugins and skills, GitHub repos, Google or OpenAI free tools. Pick one theme. Check every claim.
2. **Script.** Write `script.txt`: the same text as the voice script but with no tags, one sentence per line. Keep "so ten x A I" in it.
3. **Voice.** First call `account_get_usage`. Remaining credits = character_limit − character_count. Then call `creative_generate_speech` with `estimate_only: true`.
   - If remaining credits are less than the estimate, STOP. Send Sonu one Hindi line saying the ElevenLabs credits are used up and the reel was skipped.
   - Otherwise generate once (generations_count 1).
   - Get the mp3 URL with `creative_get_generations`, using the flow_id from the result.
   - Download it with `node engine/tools/dl.js '[["vo.mp3","<url>"]]'`.
   - Then run `ffmpeg -i vo.mp3 -ar 48000 -ac 2 vo.wav` and `ffmpeg -i vo.mp3 -ac 1 -ar 16000 vo16.wav`.
4. **Word times.**
   - Run `python3 engine/w2v/asr.py vo16.wav lg.npy` and then `python3 engine/w2v/align_script.py script.txt lg.npy vo.mp3 align.json`.
   - Convert the result with `python3 engine/tools/words_from_align.py align.json words.json`. This writes a list of `{word,start,end}` and merges the five words "so ten x A I" into one word "so10xai".
5. **Assets.** Put them in `assets/`. Copy `engine/assets/*` in first.
   - Screenshots: `node engine/tools/shot2.js '[["name","url",6000]]'` gives a 2560x1600 viewport `name.png` and a `name_full.png` full page.
   - README media, including demo mp4s: `node engine/tools/imgs.js '[["key","https://github.com/owner/repo"]]'`.
   - Logos: use the official SVG or favicon (render SVGs with `engine/tools/svg.js`) or the GitHub owner avatar `https://github.com/<owner>.png?size=460`. Make them square with a transparent background.
   - Videos for cards: trim to about 8 s and scale to 1600 wide at 30 fps.
   - Always look at a contact sheet of the assets before using them.
6. **Spec.** Copy a template mkspec, change the scenes to your words.json timings, and run it to produce `spec.json`.
   - Caption `end` = the next caption's first word time − 0.25 s. Captions must never overlap.
   - Card swaps follow the same 0.1 s rule.
   - `music.drop` goes on the first demo scene, `dropouts` on each intro, `breakdown` over the recap, and `cta` on the CTA.
7. **Stills check.** Run `python3 engine/render_reel.py spec.json st.png --words words.json --still T` at about 15 moments and look at a contact sheet. Fix any overlaps.
8. **Render.**
   - Run two parallel halves: `--from 0 --to X` and `--from X --to END`.
   - Join them with ffmpeg concat.
   - Run `python3 engine/build_audio.py spec.json --words words.json --sfx sfx.wav --music music.wav`.
   - Run `bash engine/mix.sh silent.mp4 vo.wav music.wav sfx.wav final.mp4`.
   - Then QC a contact sheet of the final video (fps=1.5) and fix any problems.
9. **Cover.** `python3 engine/tools/cover.py cover.jpg --hero <logo> --kicker "..." --big "LINE1" "LINE2" --sub "..." --logos <5 logos>`.
10. **Caption.** Sonu's rule: the caption must NOT reveal the tools, names, links or steps. Those go only in the comment reply, so people have to comment.
    - First line: `Comment "KEYWORD" and I'll send you all 5 links <emoji>`.
    - Then 1–2 short teaser lines that build curiosity about what they get. Do not name any tool, and do not add a numbered list.
    - Then "Save this ... 🔖" and 10 hashtags. Hashtags must stay generic; never use a tool's name as a hashtag.
11. **Post.**
    - For posting, ALWAYS make a 1080x1920 encode: `ffmpeg -i final.mp4 -vf scale=1080:1920 -c:v libx264 -preset medium -crf 20 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart <KEYWORD>_Reel.mp4` (Instagram can reject the 4K file). Copy cover.jpg as `<KEYWORD>_Cover.jpg`. Put both in the repo root.
    - Also copy the 4K final.mp4 and cover to /mnt/user-data/outputs/ for Sonu.
    - Commit and push, check that the raw URLs return 200, then post with Windsor. Write the returned media id down; you need it for LOG.md.
    - The cover (banner) is REQUIRED: always pass `cover_url` (the raw URL of `<KEYWORD>_Cover.jpg`, which must return 200). Never post a reel without its cover. Sonu wants the cover on every reel.
    - Only post ONCE. If create_video_post returns an error, check get_data (media_caption) for your keyword before trying again, so you never post twice.
    - After posting, `git rm` both files, commit and push.
12. **Auto-reply.**
    - Call `list_triggers` and read the prompt of the trigger `trig_01LzrNnqKn7hWzXe3CJoYWkZ` (in derived_state.prompt).
    - Add a reply line for the new keyword with two options, each listing the 5 links. Insert it before the "- PLUGINS:" line.
    - If the keyword is a common English word, also add it to the "special" caption-only list.
    - Save the full prompt with `update_trigger`. Do NOT change the trigger's enabled state.
13. **Website guide** (so10xai.com). Sonu wants every reel's guide on the site, sold at ₹199 like the others. The secret download folder name is given in the scheduled task's prompt (SECRET below). Never write it into this repo.
    - Write `guide.json` in the format at the top of `engine/tools/guide_pdf.py`. Use the TOOLS and STUDIO guides on the site as the model: an intro "steps" block, then for each tool a "link" followed by a "steps" or "prompts" block, then setup prompts and a closing "note". Include only verified facts and real links.
    - Build the PDF: `python3 engine/tools/guide_pdf.py guide.json site/u/SECRET/`.
    - Download the live pages into the local `site/` folder:
      - `curl -s "https://so10xai.com/index.html?v=$RANDOM" -o site/index.html` (NOT the bare `/`: since 22 Dec the root URL serves a different portfolio page, while the guide store lives in index.html)
      - `curl -s https://so10xai.com/u/SECRET/ -o site/u/SECRET/index.html`
    - Make `site/assets/reel-KEY.jpg`: 1200x900, cropped from a reel frame that shows the card and caption on the #F2F2F2 background, at jpg quality 88.
    - Edit `site/index.html`:
      - Add `{k:"KEY",t:"short title",d:"one-line description",n:1}` as the first entry of `const G=[`. Keep `n:1` only on the newest two entries.
      - Add `KEY:"short title",` right after `"EDITOR-SKILL":"Claude Reel Editor Skill",` in `const NAMES={`.
      - Add 1 to both "N skills & guides" counts.
    - Edit `site/u/SECRET/index.html`: add `KEY:["title","SO10XAI-KEY.pdf"],` right after the `"EDITOR-SKILL":[...],` entry in `const P={`.
    - Get the upload URL and keys with Hostinger `hosting_files_generate-upload-url` (username u119604142, domain so10xai.com).
    - Run `bash engine/tools/site_upload.sh "$URL" "$AUTH" "$REST" site assets/reel-KEY.jpg u/SECRET/SO10XAI-KEY.pdf u/SECRET/index.html index.html`. Each line should end with 201 204.
    - Check the live site with `curl "https://so10xai.com/index.html?v=$RANDOM"`. It should contain `k:"KEY"`.
14. **Log.** Append a line to LOG.md (date | keyword | topic | tools | media id), then commit and push.
15. **Report** to Sonu in Hindi, at most 6 lines: what was posted, the keyword, the media id, and the credits left. Send the final mp4 and cover with SendUserFile.
