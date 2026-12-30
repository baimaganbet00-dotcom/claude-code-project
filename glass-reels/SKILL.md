---
name: glass-reels
description: Edit talking-head vertical videos for Instagram Reels / TikTok / Shorts in the "glass-reels" style — premium Apple-like glassmorphism UI cards (frosted glass, blur, white borders, pop-up animations) showing only the spoken keywords in the free space above the speaker's head, AI-generated 3D stickers that sit on the speaker's palms when they gesture, quiet sound effects, Reels safe zones, original footage untouched. Use this whenever the user writes "glass-reels" (or "/glass-reels"), asks for a montage "осы стильде / сол форматта / баяғы стильде", or uploads selfie/talking-head clips and wants glassmorphism overlays, keyword cards, floating notifications or stickers added — even if they don't name the style.
---

# glass-reels

A repeatable editing recipe the user built with Claude. They film themselves talking (vertical phone clips, usually Kazakh), deliberately leave empty space above their head, and send the clips with the single word **glass-reels**. Your job is to return a finished 1080×1920 MP4 that looks like premium motion design, with no further questions unless something is truly missing.

Reply to the user in **Kazakh** (their language), short and friendly. Tell them what is on screen at which second.

## What the result must look like (the user's decisions — keep them)

1. **Footage unchanged.** No color grading, zoom, crop-ins or speed changes. Clips are joined in the order of their file names (IMG_0384 → IMG_0389). Their own voice is the audio.
2. **Only keywords from the speech** appear in cards, in the speech's language — not full sentences. Each card pops up at the moment its word is said.
3. **Glassmorphism, Apple-inspired:** translucent frosted-glass cards, real background blur (`backdrop-filter`), rounded corners (30–40px), 1.5px semi-white borders, inner highlight, soft shadow; pills, toggles, timers, notifications, progress bars, check marks, counters, typing fields. Smooth spring pop-in (scale 0.72→1 with overshoot + fade + slight blur), soft fade-out. Font: Inter / Inter Display (installed, full Kazakh Cyrillic support).
4. **Instagram Reels safe zones** (the user explicitly asked — text near edges gets covered by the app UI). In the 1072×1920 work frame: keep every card/text ≥220px from the top, ≥150px from the left and right edges, and nothing important below y≈1500. The cards live in the gap between y≈220 and the top of the speaker's head (~570), so they are laid out at full size and then the whole `#stage` is scaled 0.8 and shifted down (already done in the template).
5. **"Editing takes hours" moment:** when the speaker says something like "монтаж жасаған кезде сағаттап уақытымыз кетеді", show an editor window: tracks (Видео / Анимация / Фильтр / Стикер) filling as each word is said, a moving playhead, a clock racing from 00:00:00 to ~4 hours and turning red, then a "⏳ Сағаттап уақыт кетеді" notification. The opposite moment ("10 минутта") gets a timer counting to 10:00 plus a "Done ✓" pill.
6. **Stickers on the hands:** when the speaker gestures with open palms, put two high-quality AI-generated 3D stickers (transparent PNG, white die-cut outline) on the palms, each with a small glass label above it (e.g. "📱 Айфон" and "✦ Нейросеть"). They pop out of the palm, bob/tilt gently, follow the hands, and shrink away before the hands close.
7. **Sound effects, quiet.** Soft pop for each card, whooshes on scene changes, clock ticks under the editor, chimes for notifications/check marks, clicks for toggles, key taps for typing, shimmer for stickers. SFX peaks around −16 dBFS (≈11 dB under the voice) — the voice must always dominate.
8. Deliver to `/home/user/output/<name>.mp4` (1080×1920, 30fps, H.264, AAC) and send it with SendUserFile (`display: render`).

## Workflow

Scripts live in `scripts/` next to this file (call it `$SK`). Work in a scratch dir `$W`. ffmpeg, Node + Playwright/Chromium, Python + numpy + Pillow are already in the container.

### 1. Prepare
```bash
bash $SK/scripts/prep.sh $W clip1.mp4 clip2.mp4 ...   # sorted by file name
```
Prints each clip's start offset (needed to convert per-clip word times to global time), writes `base.mp4`, `frames/%05d.jpg` (30fps) and `audio/aN.wav`. Look at a contact sheet of each clip (`ffmpeg ... -vf fps=1,scale=270:-1,tile=10x1`) to see where the head and hands are.

### 2. Transcribe with word timings
```bash
for i in 1 2 ...; do python3 -I $SK/scripts/transcribe.py $W/audio/a$i.wav $W/t$i.json; done
```
(Gemini via the proxy; the script falls back across models on 429/503.) Gemini word times can drift 0.2–0.5s late — check against `ffmpeg -af silencedetect=n=-35dB:d=0.25` pauses and shift a clip's times earlier if pauses land before the words Gemini placed there. Global time = clip offset + word time.

### 3. Plan the cards
Pick 3–5 keyword moments per clip. Map each to a card type that *shows* the idea (a toggle for "үнемдеу", a crossed-out price for "қымбат", a comment field typing "МОНТАЖ" for "комментарийге жазыңыз", a timer for minutes, etc.). Avoid uncertain words — if a brand/app name is unclear in the transcript, leave it out and ask the user afterwards rather than printing a wrong name. At most ~3 cards visible at once; when a new row would collide with the head, retire older cards first.

### 4. Build `overlay.html`
Copy `assets/overlay_template.html` to `$W/overlay.html` — it is the complete, proven example from the original video and contains the engine you reuse:
- `.g` glass class, `.pill`, `.ico`, `.track/.bar`, `.toggle/.knob`, `.check`, `.badge` styles;
- `#stage` wrapper (scale 0.8, safe zone);
- `C = {id:[in,out]}` timing table + `show(id,t)` spring animation;
- `setTime(t)` for dynamic content (clock, bars, timer, toggle, typing, counters);
- `stickers(t)` with `KF` palm keyframes `[t, leftX, leftY, rightX, rightY]` (smoothstep interpolation, clamped to the safe zone);
- `loadFrame(src)` used by the renderer.
Replace the cards' text/timings with the new video's keywords; keep the visual language. Everything must be a deterministic function of `t` (no CSS transitions/animations), because frames are rendered one by one.

### 5. Stickers (only when the speaker shows open palms)
- Find gesture frames: tile every 6th frame with frame numbers; then hstack 4–5 full frames with `drawgrid=w=107.2:h=192` and read palm centers in work-frame pixels. Put those into `KF`.
- Generate the stickers with `vidiq_image_generate`, `background: "transparent"`, `aspectRatio: "1:1"`, both in one call (≈12 credits each — check `vidiq_balance` first and tell the user the cost). Prompt pattern: "Premium 3D rendered sticker of <object>, glossy studio lighting, Apple keynote quality render, thick clean white die-cut sticker outline around the whole object, no text, centered, fills 85% of the frame". Put text labels in HTML, not in the image (models misspell Cyrillic). Fallbacks if vidIQ is out of credits: Gemini image models via the API (often quota-limited), ElevenLabs `creative_generate_image` (bytedance-seedream-5.5 supports transparency). The bundled `assets/example_stickers/` (phone, neural brain) can be reused if the topic fits.
- Download with curl, crop to bbox and downsize to 640px with Pillow, save into `$W/stickers/`.

### 6. Check before the full render
```bash
bash $SK/scripts/preview.sh $W $W/sheet.png 46 121 229 331 ...   # key frames
```
The sheet shades the Reels unsafe zones red: nothing may sit in red, no card may cover the face, stickers must sit on the palms. Fix and re-preview — this is far cheaper than a full render.

### 7. Sound effects
Write `$W/events.json` matching the card times (types: pop, whoosh, whoosh_out, chime, chime_low, click, thud, shimmer, ticks{n,every}, keys{n,every}; optional `g` gain), then:
```bash
python3 -I $SK/scripts/sfx.py $W/events.json <total_seconds> $W/sfx.wav   # should print peak ≈ -16 dBFS
```

### 8. Render and deliver
```bash
bash $SK/scripts/finish.sh $W /home/user/output/<name>.mp4
```
(~1 minute for 36s of video with 4 parallel Chromium workers.) Send the file, then give a short Kazakh table: second → spoken words → what appears. Mention anything you left out or guessed, and that you can't hear the mix yourself, so they should say if SFX feel too loud/quiet.

## Revisions the user commonly asks for
- "шетке жақындатпа" → enlarge margins / reduce the stage scale; re-check with preview.sh.
- "дыбысы қатты" → lower `G` in sfx.py or per-event `g`.
- "стикер қой" → section 5. Re-render only after a preview check.
