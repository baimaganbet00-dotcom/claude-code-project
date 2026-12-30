import json,base64,sys,urllib.request
f=sys.argv[1]; model=sys.argv[2] if len(sys.argv)>2 else "gemini-2.5-pro"
b=base64.b64encode(open(f,'rb').read()).decode()
prompt="""Transcribe this Kazakh speech exactly (Kazakh Cyrillic, correct Kazakh spelling). Return JSON: {"text": "...", "words":[{"w":"word","start":sec,"end":sec}]} with accurate word-level timestamps in seconds from the start of the audio. Only JSON."""
body={"contents":[{"parts":[{"inline_data":{"mime_type":"audio/wav","data":b}},{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json","temperature":0}}
r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"dummy"})
d=json.load(urllib.request.urlopen(r,timeout=300))
print(d["candidates"][0]["content"]["parts"][-1]["text"])
