#!/usr/bin/env python3
"""Word-level transcription of a WAV via the Gemini API (proxy injects the key).
Usage: python3 -I transcribe.py in.wav out.json [lang-name]
Writes {"text":..., "words":[{"w","start","end"}]}. Tries several models on 429/503/404."""
import json, base64, sys, urllib.request, urllib.error, time
src, out = sys.argv[1], sys.argv[2]
lang = sys.argv[3] if len(sys.argv) > 3 else "Kazakh"
MODELS = ["gemini-3.5-flash", "gemini-flash-latest", "gemini-2.5-flash", "gemini-3.5-flash-lite"]
b = base64.b64encode(open(src, "rb").read()).decode()
prompt = (f"Transcribe this {lang} speech exactly (correct {lang} spelling, Cyrillic if applicable). "
          'Return JSON: {"text": "...", "words":[{"w":"word","start":sec,"end":sec}]} '
          "with accurate word-level timestamps in seconds from the start of the audio. Only JSON.")
body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": b}}, {"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
for attempt in range(2):
    for m in MODELS:
        try:
            r = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json", "x-goog-api-key": "dummy"})
            d = json.load(urllib.request.urlopen(r, timeout=300))
            txt = d["candidates"][0]["content"]["parts"][-1]["text"]
            data = json.loads(txt)
            if isinstance(data, str): data = json.loads(data)
            json.dump(data, open(out, "w"), ensure_ascii=False, indent=1)
            print(m, "|", data["text"]); sys.exit(0)
        except (urllib.error.HTTPError, KeyError, json.JSONDecodeError) as e:
            print("fail", m, e, file=sys.stderr)
    time.sleep(20)
sys.exit("transcription failed on all models")
