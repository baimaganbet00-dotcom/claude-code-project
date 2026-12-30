import numpy as np, wave
SR=48000; DUR=36.4
out=np.zeros(int(SR*DUR))
def env(n,a=0.003,d=0.15):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def add(t,sig,g=1.0):
    i=int(t*SR); sig=sig[:len(out)-i]; out[i:i+len(sig)]+=sig*g
def pop(f0=700,f1=1400,dur=0.09):
    n=int(SR*dur); t=np.arange(n)/SR; f=f0+(f1-f0)*(t/dur)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,0.035)
def bubble():  # soft glassy pop
    a=pop(500,1100,0.08)*0.9; b=pop(1600,2400,0.05)*0.25; a[:len(b)]+=b; return a
def whoosh(dur=0.45,up=True):
    n=int(SR*dur); rng=np.random.default_rng(1); x=rng.standard_normal(n)
    # sweeping one-pole lowpass
    t=np.arange(n)/n; cut=(0.02+0.25*t) if up else (0.27-0.25*t); y=np.zeros(n); a=0
    for i in range(n): a+=cut[i]*(x[i]-a); y[i]=a
    w=np.sin(np.pi*t)**2; return y*w/np.max(np.abs(y))*0.8
def chime(freqs=(1318.5,1975.5),dur=0.7,gap=0.09):
    s=np.zeros(int(SR*(dur+gap*len(freqs))))
    for k,f in enumerate(freqs):
        n=int(SR*dur); t=np.arange(n)/SR
        tone=(np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2*f*t))*env(n,0.004,0.22)
        i=int(k*gap*SR); s[i:i+n]+=tone
    return s/np.max(np.abs(s))
def tick(f=3200,dur=0.02):
    n=int(SR*dur); t=np.arange(n)/SR; return np.sin(2*np.pi*f*t)*env(n,0.0005,0.004)
def click():
    n=int(SR*0.03); rng=np.random.default_rng(5); return rng.standard_normal(n)*env(n,0.0005,0.006)*0.6+tick(1800,0.03)*0.5
def key(seed):
    n=int(SR*0.04); rng=np.random.default_rng(seed); return rng.standard_normal(n)*env(n,0.0003,0.008)*0.5+tick(2500+seed*90,0.04)*0.3
def shimmer(dur=0.9):
    s=np.zeros(int(SR*dur)); rng=np.random.default_rng(3)
    for k in range(9):
        f=rng.uniform(2200,4200); st=k*dur/12; n=int(SR*0.35); t=np.arange(n)/SR
        tone=np.sin(2*np.pi*f*t)*env(n,0.003,0.09); i=int(st*SR); s[i:i+n]+=tone[:len(s)-i]
    return s/np.max(np.abs(s))
def thud():
    n=int(SR*0.18); t=np.arange(n)/SR; f=220-120*t/0.18; return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,0.06)
G=0.11  # master: quiet under voice
P=lambda t,g=1: add(t,bubble(),G*g)
W=lambda t,g=1,up=True: add(t,whoosh(up=up),G*0.7*g)
# scene 1
W(0.1); P(0.3)
for k in range(34): add(0.4+k*0.25, tick(3000 if k%2 else 2400), G*0.35)   # clock ticking
P(2.2); P(3.15); P(5.15)
W(3.75,1.0); P(3.9,1.1); P(4.05,1.1); add(3.95,shimmer(1.0),G*0.45); W(6.2,0.7,False)       # 3D phone
add(6.95,chime((880,659.3),0.6,0.12),G*0.55)      # hours notification
W(8.55,0.8,False)
# scene 2
W(10.4); P(10.55); P(11.6)
for k in range(16): add(11.7+k*0.1, tick(3400), G*0.3)
add(13.4,chime((1046.5,1568),0.7),G*0.6)
# scene 3
P(13.85); add(14.45,click(),G*0.9); P(15.6)
for k in range(5): add(15.9+k*0.16, pop(1800+k*250,2600+k*250,0.06), G*0.35)
P(18.2); W(18.7,0.8,False)
# scene 4
W(20.45); P(20.6); add(21.8,thud(),G*0.8); W(21.85,0.5); P(23.05); add(23.9,chime((1174.7,1760),0.7),G*0.6)
W(26.2,0.8,False)
# scene 5
add(29.15,shimmer(0.8),G*0.4); P(29.2); P(30.0); P(32.3)
for k in range(6): add(33.0+k*0.15, key(k), G*0.8)
W(33.9,0.7); P(32.8); add(33.9,pop(900,1800,0.08),G*0.6)
add(34.6,chime((1318.5,1975.5),0.7),G*0.55)
out=np.clip(out,-1,1); pk=np.max(np.abs(out)); print('peak dBFS',20*np.log10(pk))
d=(out*32767).astype(np.int16); s=np.stack([d,d],1)
w=wave.open('sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(s.tobytes()); w.close()
