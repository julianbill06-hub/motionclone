import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

M = os.environ.get("KOKORO_DIR", "./models").rstrip("/") + "/"
k = Kokoro(M + "kokoro-v1.0.onnx", M + "voices-v1.0.bin")
NARR, JAY, LEO, REFL, WHIS = "am_michael", "am_liam", "am_puck", "am_onyx", "af_nicole"

# one list per scene: (voice, text, speed, fx)
SCENES = [
    [(NARR, "In this town, there's one word you never say three times.", 0.95, None)],
    [(NARR, "Not in school. Not at night. And never... in front of a mirror.", 0.95, None)],
    [(NARR, "Leo's cousin Jayden thought it was a joke.", 0.97, None)],
    [(NARR, "He walked into the school bathroom, looked in the mirror, and said it.", 1.0, None)],
    [(JAY, "Huzz.", 0.9, None)],
    [(NARR, "The lights flickered.", 0.9, None)],
    [(JAY, "Huzz?", 0.85, None)],
    [(NARR, "The rain stopped. Every phone in the building went silent.", 0.93, None)],
    [(NARR, "Leo burst through the door, screaming,", 1.0, None), (LEO, "Don't!", 0.9, "loud")],
    [(JAY, "Huzz!", 0.9, "loud")],
    [(NARR, "His reflection didn't move with him anymore. It just smiled... and said,", 0.93, None), (REFL, "Bruzz.", 0.75, "deep")],
    [(NARR, "Jayden hasn't been seen since. But if you walk past that mirror at night... you can still hear it.", 0.93, None)],
    [(WHIS, "huzz... huzz... huzz...", 0.7, "echo")],
    [(NARR, "Part three? Comment HUZZ.", 1.0, None)],
]
MIN = [3.0, 2.6, 2.4, 3.4, 1.5, 1.8, 1.7, 3.0, 2.6, 1.7, 5.0, 5.6, 3.2, 2.6]
LEAD, TAIL, GAP = 0.12, 0.35, 0.22
SR = 24000

def trim(a, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    return a[max(0, idx[0] - 240): idx[-1] + 480] if len(idx) else a

def fx(a, kind):
    if kind == "deep":  # lower pitch by stretching
        n = int(len(a) * 1.22); a = np.interp(np.arange(n) / 1.22, np.arange(len(a)), a).astype(np.float32)
    if kind == "echo":
        out = np.concatenate([a, np.zeros(int(1.2 * SR), np.float32)])
        for d, g in [(0.22, 0.45), (0.44, 0.25), (0.66, 0.12)]:
            o = int(d * SR); out[o:o + len(a)] += a * g
        a = out * 0.75
    if kind == "loud":
        a = np.tanh(a * 2.2) * 0.9
    return a.astype(np.float32)

audio, meta, t = [], [], 0.0
for si, parts in enumerate(SCENES):
    start = t
    clip = [np.zeros(int(LEAD * SR), np.float32)]
    words, cur = [], LEAD
    for pi, (v, text, sp, kind) in enumerate(parts):
        a, sr = k.create(text, voice=v, speed=sp, lang="en-us")
        a = fx(trim(a.astype(np.float32)), kind)
        d = len(a) / SR
        spoken = d - (1.2 if kind == "echo" else 0)
        toks = text.split()
        w = [max(1, sum(ch.isalnum() for ch in tk)) + 1.5 for tk in toks]
        acc = 0.0
        for tk, wt in zip(toks, w):
            words.append({"w": tk, "s": round(start + cur + spoken * acc / sum(w), 3), "e": round(start + cur + spoken * (acc + wt) / sum(w), 3),
                          "leo": v != NARR, "voice": v})
            acc += wt
        clip.append(a); cur += d
        if pi < len(parts) - 1:
            clip.append(np.zeros(int(GAP * SR), np.float32)); cur += GAP
    dur = max(MIN[si], cur + TAIL)
    body = np.concatenate(clip)
    body = np.concatenate([body, np.zeros(max(0, int(dur * SR) - len(body)), np.float32)])
    audio.append(body); meta.append({"scene": si, "start": round(start, 3), "dur": round(len(body) / SR, 3), "words": words})
    t += len(body) / SR

sf.write("voice.wav", np.concatenate(audio), SR)
json.dump(meta, open("timeline.json", "w"), indent=1)
print("total", round(t, 2))
for m in meta: print(m["scene"], m["start"], m["dur"], " ".join(f"{w['w']}@{w['s'] - m['start']:.2f}" for w in m["words"]))
