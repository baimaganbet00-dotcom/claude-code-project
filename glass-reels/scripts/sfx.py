#!/usr/bin/env python3
"""Synthesize a quiet SFX track from an events file. Usage: python3 -I sfx.py events.json duration_sec out.wav
events.json: [{"t":0.3,"type":"pop"}, {"t":0.4,"type":"ticks","n":34,"every":0.25}, ...]
types: pop, whoosh, whoosh_out, chime, chime_low, click, thud, shimmer, ticks(n,every), keys(n,every)
Optional "g" multiplies loudness. Master gain keeps peaks around -16 dBFS (~11 dB under a normal voice)."""
import numpy as np, wave, json, sys
SR=48000
ev=json.load(open(sys.argv[1])); DUR=float(sys.argv[2]); OUT=sys.argv[3]
out=np.zeros(int(SR*DUR)+SR)
def env(n,a=0.003,d=0.15):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def mix(a,b):
    n=max(len(a),len(b)); r=np.zeros(n); r[:len(a)]+=a; r[:len(b)]+=b; return r
def add(t,sig,g):
    i=int(t*SR); sig=sig[:len(out)-i]; out[i:i+len(sig)]+=sig*g
def sweep(f0,f1,dur,d=0.035):
    n=int(SR*dur); t=np.arange(n)/SR; f=f0+(f1-f0)*(t/dur)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,d)
def pop(): return mix(sweep(500,1100,0.08)*0.9, sweep(1600,2400,0.05)*0.25)
def whoosh(up=True,dur=0.45):
    n=int(SR*dur); x=np.random.default_rng(1).standard_normal(n); t=np.arange(n)/n
    cut=(0.02+0.25*t) if up else (0.27-0.25*t); y=np.zeros(n); a=0.0
    for i in range(n): a+=cut[i]*(x[i]-a); y[i]=a
    return y*np.sin(np.pi*t)**2/np.max(np.abs(y))*0.8
def chime(freqs=(1318.5,1975.5),dur=0.7,gap=0.09):
    s=np.zeros(int(SR*(dur+gap*len(freqs))))
    for k,f in enumerate(freqs):
        n=int(SR*dur); t=np.arange(n)/SR
        tone=(np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t))*env(n,0.004,0.22); i=int(k*gap*SR); s[i:i+n]+=tone
    return s/np.max(np.abs(s))
def tick(f=3000,dur=0.02):
    n=int(SR*dur); t=np.arange(n)/SR; return np.sin(2*np.pi*f*t)*env(n,0.0005,0.004)
def click():
    n=int(SR*0.03); return mix(np.random.default_rng(5).standard_normal(n)*env(n,0.0005,0.006)*0.6, tick(1800,0.03)*0.5)
def key(s):
    n=int(SR*0.04); return mix(np.random.default_rng(s).standard_normal(n)*env(n,0.0003,0.008)*0.5, tick(2500+s*90,0.04)*0.3)
def shimmer(dur=0.9):
    s=np.zeros(int(SR*dur)); rng=np.random.default_rng(3)
    for k in range(9):
        f=rng.uniform(2200,4200); n=int(SR*0.35); t=np.arange(n)/SR; tone=np.sin(2*np.pi*f*t)*env(n,0.003,0.09)
        i=int(k*dur/12*SR); s[i:i+n]+=tone[:len(s)-i]
    return s/np.max(np.abs(s))
def thud():
    n=int(SR*0.18); t=np.arange(n)/SR; f=220-120*t/0.18; return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,0.06)
G=0.11
for e in ev:
    t=e["t"]; g=G*e.get("g",1.0); ty=e["type"]
    if ty=="pop": add(t,pop(),g)
    elif ty=="whoosh": add(t,whoosh(True),g*0.7)
    elif ty=="whoosh_out": add(t,whoosh(False),g*0.56)
    elif ty=="chime": add(t,chime(),g*0.6)
    elif ty=="chime_low": add(t,chime((880,659.3),0.6,0.12),g*0.55)
    elif ty=="click": add(t,click(),g*0.9)
    elif ty=="thud": add(t,thud(),g*0.8)
    elif ty=="shimmer": add(t,shimmer(),g*0.45)
    elif ty=="ticks":
        for k in range(e.get("n",10)): add(t+k*e.get("every",0.25),tick(3000 if k%2 else 2400),g*0.33)
    elif ty=="keys":
        for k in range(e.get("n",6)): add(t+k*e.get("every",0.15),key(k),g*0.8)
out=np.clip(out[:int(SR*DUR)],-1,1); print("peak dBFS %.1f"%(20*np.log10(max(1e-9,np.max(np.abs(out))))))
d=(out*32767).astype(np.int16); w=wave.open(OUT,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(np.stack([d,d],1).tobytes()); w.close()
