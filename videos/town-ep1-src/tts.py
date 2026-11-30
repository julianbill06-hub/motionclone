import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

M = "/tmp/claude-0/-home-user-motionclone/b151ffe6-851e-572e-a18f-8cb5e02cfa22/scratchpad/tts/"
k = Kokoro(M + "kokoro-v1.0.onnx", M + "voices-v1.0.bin")
NARR = sys.argv[1] if len(sys.argv) > 1 else "am_michael"
LEO = "am_puck"

# one entry per scene: list of (voice, text, speed)
SCENES = [
    [(NARR, "In this town... you never share your umbrella.", 0.95)],
    [(NARR, "Nobody knows why. It's just the rule.", 0.95)],
    [(NARR, "Mia was new. Nobody told her.", 0.95)],
    [(NARR, "So when the rain hit after school, and Leo was standing there, soaked...", 1.0)],
    [(NARR, "she held her umbrella over both of them.", 0.95)],
    [(NARR, "The whole street went quiet.", 0.9)],
    [(NARR, "Every window. Every face. Watching.", 0.9)],
    [(NARR, "Then the clock tower struck... thirteen.", 0.9)],
    [(NARR, "Leo didn't look at her. He just whispered,", 0.95), (LEO, "You shouldn't have done that.", 0.85)],
    [(NARR, "Because the last girl who shared her umbrella here... is still standing in the rain. Every single night.", 0.93)],
    [(NARR, "Want part two? Comment TOWN.", 1.0)],
]
MIN = [2.6, 2.4, 2.4, 4.0, 2.4, 1.9, 2.6, 3.0, 4.2, 5.4, 2.6]
LEAD, TAIL, GAP = 0.12, 0.35, 0.25
SR = 24000

def trim(a, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    return a[max(0, idx[0] - 240): idx[-1] + 480] if len(idx) else a

audio, meta, t = [], [], 0.0
for si, parts in enumerate(SCENES):
    start = t
    clip = [np.zeros(int(LEAD * SR), np.float32)]
    words = []
    cur = LEAD
    for pi, (v, text, sp) in enumerate(parts):
        a, sr = k.create(text, voice=v, speed=sp, lang="en-us")
        assert sr == SR
        a = trim(a.astype(np.float32))
        if v == LEO: a *= 0.8
        d = len(a) / SR
        toks = text.split()
        w = [max(1, sum(ch.isalnum() for ch in tk)) + 1.5 for tk in toks]
        acc = 0.0
        for tk, wt in zip(toks, w):
            words.append({"w": tk, "s": round(start + cur + d * acc / sum(w), 3), "e": round(start + cur + d * (acc + wt) / sum(w), 3), "leo": v == LEO})
            acc += wt
        clip.append(a); cur += d
        if pi < len(parts) - 1:
            clip.append(np.zeros(int(GAP * SR), np.float32)); cur += GAP
    dur = max(MIN[si], cur + TAIL)
    body = np.concatenate(clip)
    body = np.concatenate([body, np.zeros(int(dur * SR) - len(body), np.float32)])
    audio.append(body); meta.append({"scene": si, "start": round(start, 3), "dur": round(dur, 3), "words": words})
    t += len(body) / SR

sf.write("voice.wav", np.concatenate(audio), SR)
json.dump(meta, open("timeline.json", "w"), indent=1)
print("total", round(t, 2), "durs", ",".join(str(m["dur"]) for m in meta))
