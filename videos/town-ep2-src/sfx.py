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

# --- rain: filtered noise + random droplet ticks; quieter during "the street went quiet"
rain = hp(lp(rng.standard_normal(N).astype(np.float32), 5000), 400)
rain = norm(rain) * 0.5
ticks = np.zeros(N, np.float32)
for p in rng.integers(0, N - 400, 9000): ticks[p:p + 200] += rng.uniform(0.2, 1) * np.exp(-np.arange(200) / 30) * rng.choice([-1, 1])
rain += hp(ticks, 2500) * 0.25
# outdoors full rain, indoors muffled; the rain "stops" in scene 7 and only returns faintly at the end
outdoor = ((T >= S[1]) & (T < S[3])) | ((T >= S[7]) & (T < S[8]))
stopped = (T >= S[7] + 0.69) & (T < S[11])
rain = np.where(outdoor, rain, lp(rain, 900) * 1.6)
rain_env = np.where(outdoor, 1.0, 0.45) * np.where(stopped, 0.0, 1.0) * np.where(T >= S[11], 0.5, 1.0)
rain_env = np.convolve(rain_env, np.ones(2400) / 2400, mode="same").astype(np.float32)
rain *= rain_env * 0.085

# --- low drone (music bed): detuned fifths with slow swell, darker in the quiet part
drone = np.zeros(N, np.float32)
for f, a in [(55, 0.5), (55.4, 0.4), (82.4, 0.3), (110, 0.18), (130.8, 0.08)]:
    drone += a * np.sin(2 * np.pi * f * T + rng.uniform(0, 6))
drone *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * T)) * np.clip(T / 1.5, 0, 1)
drone = norm(lp(drone, 400)) * 0.08
# heartbeat under "every window, every face"
hb = np.zeros(N, np.float32)
for t0 in np.arange(S[7] + 0.8, S[9], 0.7):
    for dt, a in [(0, 1), (0.2, 0.7)]:
        i = int((t0 + dt) * SR); L = int(0.25 * SR)
        if i + L < N: hb[i:i + L] += a * np.sin(2 * np.pi * 52 * np.arange(L) / SR) * np.exp(-np.arange(L) / (0.05 * SR))
drone += hb * 0.5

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

# fluorescent hum indoors + crackles where the lights flicker
indoor = ~(((T >= S[1]) & (T < S[3])) | ((T >= S[7]) & (T < S[8])))
hum = sum(a * np.sin(2 * np.pi * f * T) for f, a in [(120, 1), (240, 0.5), (360, 0.25)]).astype(np.float32)
hum = hum * indoor * 0.018
def crackles(t0, t1, n=6, gain=0.12):
    out = np.zeros(N, np.float32)
    for c in np.linspace(t0, t1, n) + rng.uniform(-0.05, 0.05, n):
        i = int(c * SR); L = int(0.06 * SR)
        if 0 <= i and i + L < N: out[i:i + L] += hp(rng.standard_normal(L).astype(np.float32), 2000) * np.exp(-np.arange(L) / (0.012 * SR)) * gain
    return out
sfx = thunder(0.05, gain=0.4) + crackles(0.2, S[1] - 0.2, 7)
sfx += crackles(S[5] + 0.2, S[6] + DUR6, 10, 0.16) if (DUR6 := 1.5) else 0
sfx += crackles(S[10] + 3.6, S[11] - 0.3, 6)
sfx += crackles(S[13], S[13] + 2.4, 5)
sfx += whoosh(S[1] - 0.2) + whoosh(S[7] - 0.2, gain=0.12) + whoosh(S[11] - 0.25)
hz = [W[(4, "Huzz.")], W[(6, "Huzz?")], W[(9, "Huzz!")]]
sfx += boom(hz[0] + 0.05, 0.25) + boom(hz[1] + 0.05, 0.4)
sfx += boom(hz[2] + 0.05, 0.8) + bell(hz[2] + 0.55, 0.6, f0=164.8, dur=5) + thunder(hz[2] + 0.5, 3.0, 0.5)
sfx += boom(W[(10, "Bruzz.")], 0.6)
sfx += riser(W[(13, "HUZZ.")]) + boom(W[(13, "HUZZ.")])
# blackout after the third huzz: everything but the bell drops out
black = (T >= S[9] + 0.72) & (T < S[10])
# --- duck the bed under the voice
env = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same")
duck = 1 - 0.45 * np.clip(env / 0.05, 0, 1)
bed = (rain + drone + hum) * duck * np.where(black, 0.0, 1.0)
mix = voice * 1.0 + bed + sfx * 0.9
mix = np.tanh(mix * 1.1) * 0.92
sf.write("mix.wav", mix.astype(np.float32), SR)
print("mix", len(mix) / SR, "peak", float(np.max(np.abs(mix))))
