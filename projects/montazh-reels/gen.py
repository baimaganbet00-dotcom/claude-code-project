import json,base64,sys,urllib.request
model,prompt,out=sys.argv[1],sys.argv[2],sys.argv[3]
body={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseModalities":["IMAGE","TEXT"],"imageConfig":{"aspectRatio":"1:1"}}}
r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"dummy"})
d=json.load(urllib.request.urlopen(r,timeout=300))
for p in d["candidates"][0]["content"]["parts"]:
    if "inlineData" in p: open(out,"wb").write(base64.b64decode(p["inlineData"]["data"])); print("saved",out); break
else: print(json.dumps(d)[:500])
