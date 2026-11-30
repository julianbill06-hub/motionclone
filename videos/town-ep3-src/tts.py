import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M = os.environ.get("KOKORO_DIR", "./models").rstrip("/") + "/"
k = Kokoro(M + "kokoro-v1.0.onnx", M + "voices-v1.0.bin")
NARR, LEO, GRAN = "am_michael", "am_puck", "bf_emma"
SCENES = [  # (voice, text, speed, fx)
    [(NARR, "In this town, nobody husses louder than our neighbors.", 0.95, None)],
    [(NARR, "Every night. Three A.M. The same sound.", 0.92, None)],
    [(NARR, "The whole street heard it. Nobody slept.", 0.95, None)],
    [(NARR, "Leo thought they were fighting. Mia thought... something way worse.", 0.95, None)],
    [(LEO, "Okay. On three... we look.", 0.85, "whisper")],
    [(NARR, "It was Grandma Rose. Eighty-three years old.", 0.93, None)],
    [(GRAN, "You two. Gloves on.", 0.82, "old")],
    [(NARR, "Three weeks later...", 0.9, None)],
    [(NARR, "Now the whole town husses. Would you train with Grandma? Comment HUSS.", 1.0, None)],
]
LEADS = [1.45, 0.12, 0.12, 0.12, 0.2, 0.5, 0.25, 0.1, 0.1]
MIN = [4.2, 3.6, 2.8, 4.0, 3.0, 5.2, 2.6, 7.4, 5.0]
TAIL, SR = 0.35, 24000
def trim(a, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]; return a[max(0, idx[0] - 240): idx[-1] + 480] if len(idx) else a
def fx(a, kind):
    if kind == "old": n = int(len(a) * 1.07); a = np.interp(np.arange(n) / 1.07, np.arange(len(a)), a)
    if kind == "whisper": a = a * 0.7
    return a.astype(np.float32)
audio, meta, t = [], [], 0.0
for si, parts in enumerate(SCENES):
    start = t; clip = [np.zeros(int(LEADS[si] * SR), np.float32)]; words = []; cur = LEADS[si]
    for v, text, sp, kind in parts:
        a, sr = k.create(text, voice=v, speed=sp, lang="en-us"); a = fx(trim(a.astype(np.float32)), kind); d = len(a) / SR
        toks = text.split(); w = [max(1, sum(c.isalnum() for c in tk)) + 1.5 for tk in toks]; acc = 0.0
        for tk, wt in zip(toks, w):
            words.append({"w": tk, "s": round(start + cur + d * acc / sum(w), 3), "e": round(start + cur + d * (acc + wt) / sum(w), 3), "leo": v != NARR, "voice": v}); acc += wt
        clip.append(a); cur += d
    dur = max(MIN[si], cur + TAIL); body = np.concatenate(clip)
    body = np.concatenate([body, np.zeros(max(0, int(dur * SR) - len(body)), np.float32)])
    audio.append(body); meta.append({"scene": si, "start": round(start, 3), "dur": round(len(body) / SR, 3), "words": words}); t += len(body) / SR
sf.write("voice.wav", np.concatenate(audio), SR); json.dump(meta, open("timeline.json", "w"), indent=1)
# huss bank: several voices shouting "Huss!" for the sound design
bank = {}
for v in ["bf_emma", "am_fenrir", "am_adam", "af_bella", "am_puck", "af_nicole", "am_eric", "bf_isabella"]:
    a, _ = k.create("Huss!", voice=v, speed=1.1, lang="en-us"); a = trim(a.astype(np.float32))
    if v == "bf_emma": a = fx(a, "old")
    sf.write(f"huss_{v}.wav", a, SR); bank[v] = round(len(a) / SR, 3)
print("bank", bank); print("total", round(t, 2))
for m in meta: print(m["scene"], m["start"], m["dur"], " ".join(f"{w['w']}@{w['s'] - m['start']:.2f}" for w in m["words"]))
