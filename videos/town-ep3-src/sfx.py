import json, numpy as np, soundfile as sf

SR = 48000
voice, vsr = sf.read("voice.wav", dtype="float32")
voice = np.interp(np.arange(int(len(voice) * SR / vsr)) / SR, np.arange(len(voice)) / vsr, voice).astype(np.float32)
meta = json.load(open("timeline.json"))
S = {m["scene"]: m["start"] for m in meta}
W = {(m["scene"], w["w"]): w["s"] for m in meta for w in m["words"]}
N = len(voice); T = np.arange(N) / SR
rng = np.random.default_rng(7)

def onepole(x, a):  # simple low-pass, a in (0,1): smaller = darker
    y = np.empty_like(x); acc = 0.0
    for i in range(0, len(x), 4096):
        seg = x[i:i + 4096]
        # vectorised IIR via scipy-free recursion on chunks
        out = np.empty_like(seg)
        for j, v in enumerate(seg):
            acc += a * (v - acc); out[j] = acc
        y[i:i + 4096] = out
    return y

def lp(x, cutoff):  # FFT brick-ish low-pass, fast
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)
def hp(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (cutoff / np.maximum(f, 1)) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)
def norm(x): return x / (np.max(np.abs(x)) + 1e-9)

def thunder(t0, dur=3.5, gain=0.7):
    i = int(t0 * SR); L = int(dur * SR); L = min(L, N - i)
    n = lp(rng.standard_normal(L).astype(np.float32), 180)
    env = (1 - np.exp(-np.arange(L) / (0.02 * SR))) * np.exp(-np.arange(L) / (0.9 * SR))
    crack = hp(rng.standard_normal(L).astype(np.float32), 1500) * np.exp(-np.arange(L) / (0.08 * SR)) * 0.25
    out = np.zeros(N, np.float32); out[i:i + L] = norm(n * env) * gain + crack; return out

def bell(t0, gain=0.5, f0=196.0, dur=4.0):
    i = int(t0 * SR); L = min(int(dur * SR), N - i); tt = np.arange(L) / SR
    b = sum(a * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt / d) for r, a, d in
            [(0.5, 0.5, 2.5), (1, 1, 1.8), (1.19, 0.6, 1.2), (1.5, 0.35, 1.0), (2.0, 0.45, 0.8), (2.66, 0.25, 0.5), (3.0, 0.15, 0.4)])
    b *= 1 - np.exp(-tt / 0.002)
    out = np.zeros(N, np.float32); out[i:i + L] = norm(b) * gain; return out

def riser(t_end, dur=1.4, gain=0.25):
    i = int((t_end - dur) * SR); L = int(dur * SR); tt = np.arange(L) / SR
    n = rng.standard_normal(L).astype(np.float32)
    # sweep: blend from dark to bright
    dark, bright = lp(n, 600), hp(n, 2500)
    k = (tt / dur) ** 2
    out = np.zeros(N, np.float32); out[i:i + L] = norm(dark * (1 - k) + bright * k) * k * gain; return out

def boom(t0, gain=0.6):
    i = int(t0 * SR); L = min(int(1.5 * SR), N - i); tt = np.arange(L) / SR
    f = 40 + 80 * np.exp(-tt / 0.05)
    b = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.45)
    out = np.zeros(N, np.float32); out[i:i + L] = b * gain; return out

def whoosh(t0, dur=0.5, gain=0.18):
    i = int(t0 * SR); L = int(dur * SR); tt = np.arange(L) / SR
    n = hp(lp(rng.standard_normal(L).astype(np.float32), 3000), 300) * np.sin(np.pi * tt / dur) ** 2
    out = np.zeros(N, np.float32); out[i:i + L] = norm(n) * gain; return out


DUR = [m["dur"] for m in meta]; TOTAL = S[8] + DUR[8]
BEAT = 0.4615; MSTART = S[7] + 1.6
series = lambda a, st, b: list(np.arange(a, b, st))
def load(v):
    a, r = sf.read(f"huss_{v}.wav", dtype="float32")
    return np.interp(np.arange(int(len(a) * SR / r)) / SR, np.arange(len(a)) / r, a).astype(np.float32)
BANK = {v: load(v) for v in ["bf_emma", "am_fenrir", "am_adam", "af_bella", "am_puck", "af_nicole", "am_eric", "bf_isabella"]}
def place(out, a, t0, gain):
    i = int(t0 * SR); L = min(len(a), N - i)
    if L > 0 and i >= 0: out[i:i + L] += a[:L] * gain
def thud(t0, gain=0.35):
    i = int(t0 * SR); L = min(int(0.25 * SR), N - i); tt = np.arange(L) / SR
    out = np.zeros(N, np.float32); out[i:i + L] = np.sin(2 * np.pi * (60 + 60 * np.exp(-tt / 0.03)) * tt) * np.exp(-tt / 0.07) * gain
    out[i:i + L] += hp(rng.standard_normal(L).astype(np.float32), 1500) * np.exp(-tt / 0.015) * gain * 0.5; return out

huss = np.zeros(N, np.float32); muff = np.zeros(N, np.float32)
G = BANK["bf_emma"] * 1.6
for t0 in [0.10, 0.52, 0.94]: place(huss, G, t0, 0.8); sfx_th = None
for t0 in series(S[1] + 0.3, 0.75, S[2]) + series(S[2] + 0.2, 0.75, S[3]): place(muff, G, t0, 0.3)
for t0 in series(S[3] + 0.5, 1.1, S[4]): place(muff, G, t0, 0.35)
place(muff, G, S[4] + 2.55, 0.8)
reveal = series(S[5] + 0.9, 0.5, S[6] - 0.2)
for t0 in reveal: place(huss, G, t0, 0.42)
chant = [b for i, b in enumerate(series(MSTART, BEAT, TOTAL)) if i % 4 < 3]
names = list(BANK)
for j, t0 in enumerate(chant):
    g = 0.42 if t0 < S[8] else 0.09
    for v in rng.choice(names, 4, replace=False): place(huss, BANK[v], t0 + rng.uniform(-0.015, 0.02), g)
muff = lp(muff, 700) * 1.3
sfx = huss + muff
for t0 in reveal: sfx += thud(t0 + 0.02, 0.2)
for t0 in chant: sfx += thud(t0 + 0.01, 0.18 if t0 < S[8] else 0.05)
for t0 in [0.10, 0.52, 0.94]: sfx += thud(t0, 0.3)

# --- phonk beat (130 bpm) from the montage to the end
beat = np.zeros(N, np.float32)
def tone(t0, f, dur, gain, kind="sine"):
    i = int(t0 * SR); L = min(int(dur * SR), N - i)
    if L <= 0: return
    tt = np.arange(L) / SR
    w = np.sin(2 * np.pi * f * tt) if kind == "sine" else np.sign(np.sin(2 * np.pi * f * tt)) * 0.5
    beat[i:i + L] += (w * np.exp(-tt / (dur / 3))).astype(np.float32) * gain
mel = [0, 0, 3, 0, 5, 3, 0, -2, 0, 0, 3, 0, 7, 5, 3, 0]
for n, t0 in enumerate(series(MSTART, BEAT / 4, TOTAL)):
    step = n % 16
    if step in (0, 3, 6, 8, 10, 11, 14):  # cowbell
        f = 560 * 2 ** (mel[step] / 12); tone(t0, f, 0.18, 0.10, "sq"); tone(t0, f * 1.48, 0.18, 0.06, "sq")
    if step % 2 == 0:  # hats
        i = int(t0 * SR); L = min(int(0.04 * SR), N - i)
        if L > 0: beat[i:i + L] += hp(rng.standard_normal(L).astype(np.float32), 6000) * np.exp(-np.arange(L) / (0.01 * SR)) * 0.08
    if step in (4, 12):  # clap
        i = int(t0 * SR); L = min(int(0.12 * SR), N - i)
        if L > 0: beat[i:i + L] += lp(hp(rng.standard_normal(L).astype(np.float32), 900), 5000) * np.exp(-np.arange(L) / (0.035 * SR)) * 0.25
    if step in (0, 10):  # 808
        i = int(t0 * SR); L = min(int(0.9 * SR), N - i)
        if L > 0:
            tt = np.arange(L) / SR; f = 49 * 2 ** (mel[step] / 24) + 30 * np.exp(-tt / 0.03)
            beat[i:i + L] += np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-tt / 0.45) * 0.35
beat *= np.where(T >= S[8], 0.3, 1.0)

# --- night ambience: crickets outdoors, heartbeat while creeping, riser into the reveal
crick = np.zeros(N, np.float32)
for t0 in np.arange(0, S[7], 0.33):
    i = int((t0 + rng.uniform(0, 0.1)) * SR); L = int(0.05 * SR)
    if i + L < N: crick[i:i + L] += np.sin(2 * np.pi * 4300 * np.arange(L) / SR) * np.sin(np.pi * np.arange(L) / L) * (np.sin(2 * np.pi * 60 * np.arange(L) / SR) > 0)
crick *= ((T < S[1]) | ((T >= S[3]) & (T < S[7]))) * 0.03
hb = np.zeros(N, np.float32)
for t0 in np.arange(S[4] + 0.2, S[5], 0.62):
    for dt, a in [(0, 1), (0.18, 0.7)]:
        i = int((t0 + dt) * SR); L = int(0.25 * SR)
        if i + L < N: hb[i:i + L] += a * np.sin(2 * np.pi * 52 * np.arange(L) / SR) * np.exp(-np.arange(L) / (0.05 * SR))
drone = np.zeros(N, np.float32)
for f, a in [(55, 0.5), (55.4, 0.4), (82.4, 0.3)]: drone += a * np.sin(2 * np.pi * f * T)
drone = norm(lp(drone, 300)) * 0.06 * (T < S[5])
sfx += riser(S[5] + 0.05, 1.6, 0.22) + boom(S[5] + 0.1, 0.5) + whoosh(S[7] - 0.25) + whoosh(MSTART - 0.3, gain=0.15)
cta = [w["s"] for m in meta for w in m["words"] if w["w"].startswith("HUSS.")]
if cta: sfx += boom(cta[0], 0.35)
rain = crick; drone = drone + hb * 0.25 + beat
hum = np.zeros(N, np.float32); black = np.zeros(N, bool)
# --- duck the bed under the voice
env = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same")
duck = 1 - 0.45 * np.clip(env / 0.05, 0, 1)
bed = (rain + drone + hum) * duck * np.where(black, 0.0, 1.0)
mix = voice * 1.0 + bed + sfx * 0.9
mix = np.tanh(mix * 1.1) * 0.92
sf.write("mix.wav", mix.astype(np.float32), SR)
print("mix", len(mix) / SR, "peak", float(np.max(np.abs(mix))))
