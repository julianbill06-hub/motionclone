import json

meta = json.load(open("timeline.json"))
TOTAL = meta[-1]["start"] + meta[-1]["dur"]

def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display Black,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,1,0,1,8,4,5,60,60,0,1
Style: Hook,Inter Display Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,7,4,5,60,60,0,1
Style: Big,Inter Display Black,300,&H001AD2FF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,6,0,1,12,0,5,0,0,0,1
Style: Glow,Inter Display Black,300,&H001AD2FF,&H00FFFFFF,&H001AD2FF,&H00000000,-1,0,0,0,100,100,6,0,1,30,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
YEL, WHITE, CYAN, RED = r"\c&H1AD2FF&", r"\c&HFFFFFF&", r"\c&HFFE79F&", r"\c&H3B3BFF&"
POS = r"\pos(540,1190)"
ev = []

# chunk words: break after punctuation or every 3 words
words = []
for s in meta:
    for w in s["words"]:
        words.append(dict(w, scene=s["scene"]))
LAST = meta[-1]["scene"]
cta = [w for w in words if w["scene"] == LAST and w["w"].upper().startswith(("COMMENT", "HUZZ"))]
words = [w for w in words if w not in cta]
chunks, cur = [], []
for w in words:
    if cur and (cur[-1]["leo"] != w["leo"] or cur[-1]["scene"] != w["scene"]):
        chunks.append(cur); cur = []
    cur.append(w)
    if len(cur) == 3 or w["w"][-1] in ".,?!" :
        chunks.append(cur); cur = []
if cur: chunks.append(cur)

for ci, ch in enumerate(chunks):
    end_chunk = ch[-1]["e"] + 0.25
    if ci + 1 < len(chunks): end_chunk = min(end_chunk, chunks[ci + 1][0]["s"])
    for wi, w in enumerate(ch):
        s0 = w["s"] if wi else ch[0]["s"]
        e0 = ch[wi + 1]["s"] if wi + 1 < len(ch) else end_chunk
        parts = []
        for wj, x in enumerate(ch):
            txt = x["w"].upper().replace("...", "…")
            base = CYAN if x["leo"] else WHITE
            if wj == wi:
                col = RED if ("HUZZ" in txt or "BRUZZ" in txt) else YEL
                parts.append("{" + col + "}" + txt)
            else:
                parts.append("{" + base + "}" + txt)
        pop = r"\fscx70\fscy70\t(0,110,\fscx104\fscy104)\t(110,180,\fscx100\fscy100)" if wi == 0 else ""
        ital = r"\i1" if ch[0]["leo"] else ""
        ev.append(f"Dialogue: 1,{ts(s0)},{ts(e0)},Cap,,0,0,0,,{{{POS}{pop}{ital}}}" + " ".join(parts))

# hook text at the very first frame
ev.append(r"Dialogue: 2,0:00:00.00,0:00:03.80,Hook,,0,0,0,,{\pos(540,400)\fscx80\fscy80\t(0,120,\fscx100\fscy100)}THIS TOWN BANNED\N{\c&H1AD2FF&\fs120}ONE WORD")

# CTA: COMMENT + giant glowing TOWN
c0 = cta[0]["s"] if cta else TOTAL - 1.5
ev.append(f"Dialogue: 2,{ts(c0)},{ts(TOTAL)},Hook,,0,0,0,,{{\\pos(540,760)\\fs96\\fscx60\\fscy60\\t(0,120,\\fscx100\\fscy100)}}COMMENT")
t_town = cta[-1]["s"] if cta else c0 + 0.5
anim = r"\fscx20\fscy20\t(0,140,\fscx118\fscy118)\t(140,260,\fscx100\fscy100)"
ev.append(f"Dialogue: 3,{ts(t_town)},{ts(TOTAL)},Glow,,0,0,0,,{{\\pos(540,1000){anim}\\blur18\\alpha&H60&}}HUZZ")
ev.append(f"Dialogue: 4,{ts(t_town)},{ts(TOTAL)},Big,,0,0,0,,{{\\pos(540,1000){anim}}}HUZZ")

# huzz counter 1/3, 2/3, 3/3 on each spoken "huzz" by Jayden
huzz = [w for w in words if w.get("voice") == "am_liam" and "HUZZ" in w["w"].upper()]
for i, w in enumerate(huzz):
    end = huzz[i + 1]["s"] - 0.05 if i + 1 < len(huzz) else w["s"] + 0.6
    ev.append(f"Dialogue: 2,{ts(w['s'])},{ts(end)},Hook,,0,0,0,,{{\\pos(540,430)\\fs150\\c&H3B3BFF&\\fscx40\\fscy40\\t(0,120,\\fscx112\\fscy112)\\t(120,220,\\fscx100\\fscy100)}}{i + 1}/3")
open("captions.ass", "w").write(HEAD + "\n".join(ev) + "\n")
print(len(ev), "events; CTA", c0, t_town, "total", TOTAL)
